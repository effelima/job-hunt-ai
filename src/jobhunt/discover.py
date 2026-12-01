"""Competency-based discovery: search public job sources with term families, then triage.

Sources are public, read-only endpoints:

- ``gupy``: the Gupy portal search (``portal.gupy.io/api/job-search/jobs``), Brazilian jobs in Portuguese.
- ``greenhouse:<token>``, ``lever:<token>``, ``ashby:<token>``: one company's public job board.
- ``boards``: every board in ``[discovery].boards`` plus the boards learned from earlier runs.
- ``getro:<collection id>``: a VC portfolio job board hosted on Getro (public search API).
- ``aworkado[:<listing path>]``: Aworkado listing pages (schema.org JSON-LD), linked to the employer's portal.

Titles only start the search. Each lead is ranked by responsibility signals found in its text
(what the job does), penalized by mismatch flags (junior level, degree hints, sales quota), and
deduplicated against the tracker by URL, external id and company + title. Discovery never writes
to the tracker: qualification and the decision stay with the agent and the user.

Incremental mode keeps a ``seen`` index (``me/discover/seen.json``): a lead already seen is not
reported as new, detail pages are not refetched, and leads already in the tracker are never
re-qualified unless the user asks.
"""

from __future__ import annotations

import html
import json
import re
import time
import unicodedata
import urllib.parse
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

from jobhunt import fetch
from jobhunt.tracker import url_key

GUPY_SEARCH = "https://portal.gupy.io/api/job-search/jobs?jobName={term}&limit={limit}&offset=0"
GETRO_SEARCH = "https://api.getro.com/api/v2/collections/{cid}/search/jobs"
AWORKADO = "https://aworkado.co/"
AWORKADO_DEFAULT = "remote/product-management/brazil"

# Defaults; `[discovery]` in profile.toml overrides any of them.
FAMILIES: dict[str, list[str]] = {
    "baseline": ["product manager", "gerente de produto", "head de produto", "product owner"],
    "product_building": ["product lead", "product builder", "ai native", "ai product", "founding product"],
    "ai_adoption": [
        "forward deployed",
        "agentes de ia",
        "automação e ia",
        "ai transformation",
        "gerente de ia",
        "inteligência artificial",
        "ai solutions",
        "ai implementation",
    ],
    "strategy_ops": ["produtos digitais", "gerente de tecnologia", "transformação digital"],
}
SIGNALS: dict[str, int] = {
    # what the candidate has done (cv.toml), weighted by how central it is
    r"\bdiscovery\b": 2,
    r"\broadmap\b": 1,
    r"\bb2b\b": 2,
    r"\bsaas\b": 2,
    r"\bapis?\b": 2,
    r"integra(ç|c)(ã|a)o|integrations?\b": 1,
    r"plataforma|platform": 1,
    r"\bllms?\b|agent(e|s)? de ia|ai agents?": 3,
    r"intelig(ê|e)ncia artificial|\bia\b|\bai\b|genai|ia generativa": 2,
    r"automa(ç|c)(ã|a)o|automation": 1,
    r"cr(é|e)dito|credit\b": 2,
    r"cart(ã|a)o|cards?\b": 1,
    r"pagamentos?|payments?|\bpix\b": 2,
    r"fintech|banking|baas|conta digital": 2,
    r"zero ao um|0 ?(a|to) ?1|do zero|from scratch|founding": 2,
    r"lideran(ç|c)a|lideran|lead(ing)? (a )?team|gest(ã|a)o de pessoas|people management": 1,
    r"\bpms?\b|product managers": 1,
    r"clientes|customers?|implanta(ç|c)(ã|a)o|implementation": 1,
    r"\bsql\b": 1,
    r"python": 1,
    r"mobile|aplicativo|\bapp\b": 1,
    r"transforma(ç|c)(ã|a)o|transformation": 1,
    # client-facing problem solving, typical of solution-oriented FDE / AI solutions seats
    r"customer[- ]facing|junto (a|aos|com os?) clientes?|with customers|stakeholders|workshops?|"
    r"problemas? de neg(ó|o)cio|business problems?": 2,
}
FLAGS: dict[str, int] = {
    r"\bj(ú|u)nior\b|\bjr\.?\b|\best(á|a)gi(o|ário|ária)\b|trainee|jovem aprendiz": -6,
    r"\bpleno\b|\bmid[- ]level\b|analista (de|jr|pl)": -3,
    r"(ensino superior|gradua(ç|c)(ã|a)o|bacharelado|bachelor'?s?) (completo|completa|required|obrigat)": -2,
    r"meta de vendas|sales quota|quota-carrying|comissionad": -4,
    r"\bsap\b|salesforce admin|\babap\b": -2,
}
# Title-only mismatches: classic engineering or analyst seats rank below product/leadership seats.
TITLE_FLAGS: dict[str, int] = {
    r"engenheir|engineer\b|developer|desenvolvedor|cientista de dados|data scientist": -5,
    r"^analista|\banalyst\b|assistente|auxiliar": -4,
    r"exclusiva para pessoas com defici|vaga afirmativa|banco de talentos|talent pool": -3,
    r"europe only|us only|usa only|u\.s\. only|emea only|apac only": -10,
}
# Titles that are often about solving business problems with customers, not classic engineering.
# They escape the engineering penalty; the text signals and qualification decide.
SOLUTION_TITLE = re.compile(
    r"product|produto|forward deployed|solutions?|solu(ç|c)(õ|o)es|implementa(tion|ção|cao)|implanta|deployment|"
    r"enablement|transforma",
    re.I,
)
SENIOR = re.compile(
    r"s(ê|e)nior|\bsr\.?\b|staff|principal|lead|head|gerente|manager|director|diretor|group", re.I
)
REGION = re.compile(r"brazil|brasil|s(ã|a)o paulo|latam|latin america|americas|anywhere|global", re.I)
ATS_URL = re.compile(
    r"(?:job-boards|boards)(?:\.eu)?\.greenhouse\.io/(?P<gh>[\w-]+)/jobs|jobs\.lever\.co/(?P<lv>[\w-]+)/"
    r"|jobs\.ashbyhq\.com/(?P<ab>[\w.-]+)/",
    re.I,
)


@dataclass
class Lead:
    source: str
    company: str
    title: str
    url: str
    external_id: str = ""
    location: str = ""
    workplace: str = ""
    contract: str = ""
    published: str = ""
    families: list[str] = field(default_factory=list)
    terms: list[str] = field(default_factory=list)
    signals: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    relevance: int = 0
    duplicate_of: str = ""
    first_seen: str = ""
    new: bool = True

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def key(self) -> str:
        return (self.external_id and f"{self.source}:{self.external_id}") or url_key(self.url)


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _text(markup: str) -> str:
    return fetch.html_to_text(html.unescape(markup or ""))


def config(profile: dict) -> tuple[dict, dict, dict, list[str]]:
    d = profile.get("discovery", {}) if profile else {}
    families = d.get("families") or FAMILIES
    signals = {**SIGNALS, **{k: int(v) for k, v in (d.get("signals") or {}).items()}}
    flags = {**FLAGS, **{k: int(v) for k, v in (d.get("flags") or {}).items()}}
    return families, signals, flags, list(d.get("boards") or [])


def score(lead: Lead, text: str, signals: dict, flags: dict) -> None:
    """Triage rank from responsibilities, not titles. Not a fit score."""
    body = f"{lead.title}\n{text}".lower()
    total = 0
    for rx, w in signals.items():
        if re.search(rx, body, re.I):
            total += w
            lead.signals.append(rx.split("|")[0].strip("\\b()"))
    for rx, w in flags.items():
        m = re.search(rx, body, re.I)
        if m:
            total += w
            lead.flags.append(m.group(0))
    for rx, w in TITLE_FLAGS.items():
        m = re.search(rx, lead.title, re.I)
        if m and not (w == -5 and SOLUTION_TITLE.search(lead.title)):
            total += w
            lead.flags.append(f"title:{m.group(0)}")
    if SENIOR.search(lead.title):
        total += 2
    lead.relevance = total


def in_region(lead: Lead) -> bool:
    """Brazil/LATAM/Americas by location; a bare 'remote' counts only when no location is given."""
    if lead.location.strip():
        return bool(REGION.search(lead.location))
    return "remote" in lead.workplace.lower() or "telecommute" in lead.workplace.lower()


def search_gupy(term: str, limit: int, get=None) -> list[tuple[Lead, str]]:
    get = get or fetch._json
    data = get(GUPY_SEARCH.format(term=urllib.parse.quote(term), limit=limit))
    out = []
    for job in data.get("data", []) if isinstance(data, dict) else []:
        lead = Lead(
            source="gupy",
            company=(job.get("careerPageName") or "").strip(),
            title=(job.get("name") or "").strip(),
            url=(job.get("jobUrl") or "").split("?")[0],
            external_id=str(job.get("id") or ""),
            location=", ".join(x for x in (job.get("city"), job.get("state")) if x),
            workplace=job.get("workplaceType") or "",
            contract=job.get("type") or "",
            published=(job.get("publishedDate") or "")[:10],
        )
        out.append((lead, _text(job.get("description") or "")))
    return out


def search_getro(cid: str, term: str, limit: int, post=None) -> list[tuple[Lead, str]]:
    """Getro (VC portfolio) search. Only titles and locations come back; text comes from the employer page."""
    post = post or fetch.post_json
    data = post(GETRO_SEARCH.format(cid=cid), {"hitsPerPage": limit, "page": 0, "query": term, "filters": ""})
    out = []
    for job in ((data or {}).get("results") or {}).get("jobs", []):
        org = job.get("organization") or {}
        locs = job.get("searchable_locations") or job.get("locations") or []
        created = job.get("created_at")
        lead = Lead(
            source=f"getro:{cid}",
            company=org.get("name", ""),
            title=job.get("title", ""),
            url=job.get("url", ""),
            external_id=str(job.get("id", "")),
            location=" / ".join(locs),
            workplace=(job.get("work_mode") or "").replace("_", " "),
            published=date.fromtimestamp(created).isoformat() if isinstance(created, (int, float)) else "",
        )
        out.append((lead, " ".join(org.get("industry_tags") or [])))
    return out


def _ld_blocks(page: str) -> list:
    blocks = []
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            blocks.append(json.loads(raw))
        except json.JSONDecodeError:
            continue
    return blocks


def aworkado_listing(path: str, get_text=None) -> list[str]:
    get_text = get_text or (lambda u: fetch._get(u).decode("utf-8", errors="ignore"))
    page = get_text(AWORKADO + path.strip("/"))
    urls = []
    for block in _ld_blocks(page):
        if isinstance(block, dict) and block.get("@type") == "ItemList":
            urls += [i.get("url", "") for i in block.get("itemListElement", []) if i.get("url")]
    return urls


def aworkado_job(url: str, get_text=None) -> tuple[Lead, str] | None:
    """One Aworkado job page: schema.org JobPosting plus the employer's own application link."""
    get_text = get_text or (lambda u: fetch._get(u).decode("utf-8", errors="ignore"))
    page = get_text(url)
    job = next((b for b in _ld_blocks(page) if isinstance(b, dict) and b.get("@type") == "JobPosting"), None)
    if not job:
        return None
    official = next(
        (
            u
            for u in re.findall(r'href="(https?://[^"]+)"', page)
            if "aworkado" not in u and "google" not in u
        ),
        url,
    )
    where = job.get("applicantLocationRequirements") or []
    where = where if isinstance(where, list) else [where]
    lead = Lead(
        source="aworkado",
        company=(job.get("hiringOrganization") or {}).get("name", ""),
        title=job.get("title", ""),
        url=official,
        location=" / ".join(w.get("name", "") for w in where if isinstance(w, dict)),
        workplace="remote" if job.get("jobLocationType") == "TELECOMMUTE" else "",
        published=(job.get("datePosted") or "")[:10],
    )
    return lead, _text(job.get("description") or "")


def _board_jobs(spec: str, get) -> list[tuple[Lead, str]]:
    kind, _, token = spec.partition(":")
    out = []
    if kind == "greenhouse":
        data = get(f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true")
        for j in data.get("jobs", []):
            lead = Lead(
                "greenhouse",
                token,
                j.get("title", ""),
                j.get("absolute_url", ""),
                str(j.get("id", "")),
                (j.get("location") or {}).get("name", ""),
                published=(j.get("updated_at") or "")[:10],
            )
            out.append((lead, _text(j.get("content", ""))))
    elif kind == "lever":
        for j in get(f"https://api.lever.co/v0/postings/{token}?mode=json"):
            cats = j.get("categories") or {}
            lead = Lead(
                "lever",
                token,
                j.get("text", ""),
                j.get("hostedUrl", ""),
                j.get("id", ""),
                cats.get("location", ""),
                j.get("workplaceType", ""),
                cats.get("commitment", ""),
            )
            out.append((lead, j.get("descriptionPlain", "") + "\n" + j.get("additionalPlain", "")))
    elif kind == "ashby":
        data = get(f"https://api.ashbyhq.com/posting-api/job-board/{token}")
        for j in data.get("jobs", []):
            lead = Lead(
                "ashby",
                token,
                j.get("title", ""),
                j.get("jobUrl", ""),
                j.get("id", ""),
                " / ".join(
                    [j.get("location", "")]
                    + [x.get("location", "") for x in j.get("secondaryLocations") or []]
                ),
                j.get("workplaceType", ""),
                j.get("employmentType", ""),
                (j.get("publishedAt") or "")[:10],
            )
            out.append((lead, j.get("descriptionPlain", "")))
    else:
        raise fetch.FetchError(f"Unknown board '{spec}'. Use greenhouse:, lever: or ashby:")
    return out


def board_of(url: str) -> str:
    """'greenhouse:acme' for an official ATS job URL, else ''."""
    m = ATS_URL.search(url or "")
    if not m:
        return ""
    if m.group("gh"):
        return f"greenhouse:{m.group('gh').lower()}"
    if m.group("lv"):
        return f"lever:{m.group('lv').lower()}"
    return f"ashby:{m.group('ab')}"


def job_key(url: str) -> str:
    """ATS job identity that survives URL variants (Gupy /jobs/<id> vs /job/<base64>, apply suffixes)."""
    if not url:
        return ""
    source, org, job_id = fetch.identify(url)
    if source == "web":
        return ""
    return f"j:{source}:{(job_id if source == 'gupy' else f'{org}/{job_id}').lower()}"


def tracker_index(rows: list[dict]) -> dict[str, str]:
    """Keys a lead can collide with: URL key, external id, company + title."""
    idx: dict[str, str] = {}
    for r in rows:
        if r.get("url"):
            idx[f"u:{url_key(r['url'])}"] = r["id"]
            if job_key(r["url"]):
                idx[job_key(r["url"])] = r["id"]
        for num in re.findall(
            r"\b\d{7,}\b|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
            f"{r.get('url', '')} {r.get('role', '')}",
        ):
            idx[f"x:{num}"] = r["id"]
        idx[f"t:{norm(r.get('company', ''))}|{norm(r.get('role', ''))}"] = r["id"]
    return idx


def duplicate(lead: Lead, idx: dict[str, str]) -> str:
    keys = [
        f"u:{url_key(lead.url)}",
        job_key(lead.url),
        f"x:{lead.external_id}",
        f"t:{norm(lead.company)}|{norm(lead.title)}",
    ]
    return next((idx[k] for k in keys if k and k in idx and k not in ("u:", "x:")), "")


@dataclass
class State:
    """Incremental memory between runs: what was seen and which boards were learned."""

    path: Path | None = None
    seen: dict = field(default_factory=dict)
    boards: list[str] = field(default_factory=list)

    @classmethod
    def load(cls, folder: Path | None) -> State:
        if not folder:
            return cls()
        path = folder / "state.json"
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            return cls(path, data.get("seen", {}), data.get("boards", []))
        return cls(path)

    def backlog(self, rows: list[dict], min_relevance: int = 8, top: int = 25) -> list[dict]:
        """Seen leads still waiting for qualification: not in the tracker, ranked, newest runs included."""
        idx = tracker_index(rows)
        out = []
        for key, item in self.seen.items():
            if item.get("listing") or item.get("relevance", 0) < min_relevance:
                continue
            lead = Lead(
                item.get("source", ""), item.get("company", ""), item.get("title", ""), item.get("url", "")
            )
            if duplicate(lead, idx):
                continue
            out.append({**item, "key": key})
        return sorted(out, key=lambda x: (-x.get("relevance", 0), x.get("first_seen", "")))[:top]

    def save(self) -> None:
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            data = {"seen": self.seen, "boards": sorted(set(self.boards))}
            self.path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def discover(
    profile: dict,
    rows: list[dict],
    sources: list[str],
    families: list[str] | None = None,
    limit: int = 30,
    pause: float = 1.0,
    get=None,
    post=None,
    get_text=None,
    state: State | None = None,
    learn_boards: bool = False,
    today: str | None = None,
) -> dict:
    """Run every term of the chosen families against every source. Returns leads plus per-term stats."""
    get = get or fetch._json
    state = state or State()
    today = today or date.today().isoformat()
    fam_terms, signals, flags, boards = config(profile)
    chosen = {f: t for f, t in fam_terms.items() if not families or f in families}
    idx = tracker_index(rows)
    leads: dict[str, Lead] = {}
    stats: dict[str, dict] = {}
    errors: list[str] = []
    learned: set[str] = set()

    def stat(term: str, fam: str) -> dict:
        return stats.setdefault(term, {"family": fam, "hits": 0, "new": 0, "tracked": 0, "relevant": 0})

    def add(lead: Lead, text: str, fam: str, term: str) -> None:
        st = stat(term, fam)
        st["hits"] += 1
        key = lead.key
        if key in leads:
            known = leads[key]
            if fam not in known.families:
                known.families.append(fam)
            if term not in known.terms:
                known.terms.append(term)
            return
        lead.families, lead.terms = [fam], [term]
        lead.duplicate_of = duplicate(lead, idx)
        score(lead, text, signals, flags)
        seen = state.seen.get(key)
        lead.first_seen = seen["first_seen"] if seen else today
        lead.new = seen is None
        state.seen[key] = {
            "first_seen": lead.first_seen,
            "last_seen": today,
            "source": lead.source,
            "company": lead.company,
            "title": lead.title,
            "url": lead.url,
            "location": lead.location or lead.workplace,
            "relevance": lead.relevance,
        }
        leads[key] = lead
        if lead.new:
            st["new"] += 1
        st["tracked"] += bool(lead.duplicate_of)
        st["relevant"] += lead.relevance >= 8 and not lead.duplicate_of
        board = board_of(lead.url)
        if learn_boards and board and in_region(lead):
            learned.add(board)

    def match(title: str) -> tuple[str, str] | None:
        hay = norm(title)  # board and portfolio texts carry company boilerplate
        for fam, terms in chosen.items():
            hit = next((t for t in terms if norm(t) in hay), None)
            if hit:
                return fam, hit
        return None

    for src in sources:
        kind, _, arg = src.partition(":")
        if kind == "gupy":
            for fam, terms in chosen.items():
                for term in terms:
                    try:
                        found = search_gupy(term, limit, get)
                    except fetch.FetchError as exc:
                        errors.append(f"gupy '{term}': {exc}")
                        continue
                    for lead, text in found:
                        add(lead, text, fam, term)
                    time.sleep(pause)
        elif kind == "getro":
            for fam, terms in chosen.items():
                for term in terms:
                    try:
                        found = search_getro(arg, term, limit, post)
                    except fetch.FetchError as exc:
                        errors.append(f"getro:{arg} '{term}': {exc}")
                        continue
                    for lead, text in found:
                        if not in_region(lead):
                            continue
                        if learn_boards and board_of(lead.url):
                            learned.add(board_of(lead.url))  # portfolio company with a monitorable board
                        if match(lead.title):
                            add(lead, text, fam, term)
                    time.sleep(pause)
        elif kind == "aworkado":
            try:
                urls = aworkado_listing(arg or AWORKADO_DEFAULT, get_text)
            except fetch.FetchError as exc:
                errors.append(f"aworkado: {exc}")
                urls = []
            for url in urls:
                key = url_key(url)
                if key in state.seen:  # detail page already read in an earlier run
                    continue
                try:
                    item = aworkado_job(url, get_text)
                except fetch.FetchError as exc:
                    errors.append(f"aworkado {url}: {exc}")
                    continue
                time.sleep(pause)
                state.seen[key] = {"first_seen": today, "last_seen": today, "url": url, "listing": True}
                if not item:
                    continue
                lead, text = item
                hit = match(lead.title)
                if hit:
                    add(lead, text, hit[0], hit[1])
        else:
            specs = sorted(set(boards + state.boards)) if src == "boards" else [src]
            for spec in specs:
                try:
                    jobs = _board_jobs(spec, get)
                except fetch.FetchError as exc:
                    errors.append(f"{spec}: {exc}")
                    continue
                for lead, text in jobs:
                    if not in_region(lead):
                        continue
                    hit = match(lead.title)
                    if hit:
                        add(lead, text, hit[0], hit[1])
                time.sleep(pause)
    new_boards = sorted(learned - set(boards) - set(state.boards))
    state.boards += new_boards
    ranked = sorted(leads.values(), key=lambda x: (bool(x.duplicate_of), not x.new, -x.relevance))
    return {"leads": ranked, "stats": stats, "errors": errors, "learned_boards": new_boards}
