import base64
import json

from jobhunt import discover, fetch

GUPY = {
    "data": [
        {
            "id": 111,
            "name": "Senior Product Manager - Crédito",
            "careerPageName": "Acme",
            "jobUrl": "https://acme.gupy.io/job/abc?jobBoardSource=gupy_portal",
            "workplaceType": "remote",
            "type": "vacancy_type_effective",
            "publishedDate": "2026-11-20T10:00:00Z",
            "description": "<p>Discovery, roadmap, APIs B2B, crédito e pagamentos com IA.</p>",
        },
        {
            "id": 222,
            "name": "Estágio em Produto",
            "careerPageName": "Beta",
            "jobUrl": "https://beta.gupy.io/job/x",
            "description": "<p>Estágio para estudantes.</p>",
        },
    ]
}


def fake_get(url, headers=None):
    if "portal.gupy.io" in url:
        return GUPY
    if "api.lever.co" in url:
        return [
            {
                "text": "Product Lead",
                "hostedUrl": "https://jobs.lever.co/x/1",
                "id": "1",
                "categories": {"location": "São Paulo"},
            },
            {
                "text": "Product Lead",
                "hostedUrl": "https://jobs.lever.co/x/2",
                "id": "2",
                "categories": {"location": "Berlin"},
            },
            {
                "text": "Account Executive",
                "hostedUrl": "https://jobs.lever.co/x/3",
                "id": "3",
                "categories": {"location": "Brazil"},
            },
        ]
    raise AssertionError(url)


PROFILE = {
    "discovery": {"families": {"baseline": ["product manager", "produto"], "building": ["product lead"]}}
}


def test_gupy_leads_are_ranked_by_responsibilities_and_flags():
    result = discover.discover(PROFILE, [], ["gupy"], ["baseline"], pause=0, get=fake_get)
    leads = {x.external_id: x for x in result["leads"]}
    assert leads["111"].relevance > leads["222"].relevance
    assert any("est" in f.lower() for f in leads["222"].flags)
    assert leads["111"].url == "https://acme.gupy.io/job/abc"  # tracking query string dropped
    assert result["stats"]["product manager"]["hits"] == 2


def test_same_lead_from_two_terms_is_counted_once():
    result = discover.discover(PROFILE, [], ["gupy"], ["baseline"], pause=0, get=fake_get)
    assert len(result["leads"]) == 2
    assert sorted(result["leads"][0].terms) == ["product manager", "produto"]


def test_tracker_duplicates_by_external_id_url_or_company_title():
    rows = [
        {"id": "acme-spm", "company": "Acme", "role": "Senior Product Manager - Crédito", "url": ""},
        {"id": "beta-x", "company": "Other", "role": "x", "url": "https://beta.gupy.io/job/x"},
    ]
    result = discover.discover(PROFILE, rows, ["gupy"], ["baseline"], pause=0, get=fake_get)
    dup = {x.external_id: x.duplicate_of for x in result["leads"]}
    assert dup == {"111": "acme-spm", "222": "beta-x"}


def test_board_leads_need_region_and_title_term():
    result = discover.discover(PROFILE, [], ["lever:x"], ["building"], pause=0, get=fake_get)
    assert [x.url for x in result["leads"]] == ["https://jobs.lever.co/x/1"]


def test_gupy_and_inhire_urls_are_identified():
    token = base64.b64encode(json.dumps({"jobId": 1234567, "source": "gupy_portal"}).encode()).decode()
    assert fetch.identify(f"https://acme.gupy.io/job/{token}") == ("gupy", "acme", "1234567")
    assert fetch.identify("https://acme.gupy.io/jobs/123") == ("gupy", "acme", "123")
    assert fetch.identify("https://acme.inhire.app/vagas/abc-1/pm") == ("inhire", "acme", "abc-1")


def test_inhire_fetch_reads_public_api(monkeypatch):
    seen = {}

    def fake_json(url, headers=None):
        seen["url"], seen["headers"] = url, headers
        return {
            "displayName": "PM",
            "status": "published",
            "workplaceType": "Remote",
            "contractType": ["CLT"],
            "description": "<p>Discovery</p>",
        }

    monkeypatch.setattr(fetch, "_json", fake_json)
    post = fetch.fetch("https://acme.inhire.app/vagas/abc-1/pm")
    assert seen["headers"] == {"X-Tenant": "acme"}
    assert (post.title, post.status, post.employment) == ("PM", "published", "CLT")


def test_lever_fetch_includes_description_body(monkeypatch):
    job = {
        "text": "PM",
        "descriptionPlain": "Intro.",
        "descriptionBodyPlain": "Requirements: SQL.",
        "lists": [],
    }
    monkeypatch.setattr(fetch, "_json", lambda url, headers=None: job)
    post = fetch.fetch("https://jobs.lever.co/acme/123")
    assert "Requirements: SQL." in post.description
    job2 = {
        "text": "PM",
        "descriptionPlain": "Intro.",
        "descriptionBodyPlain": "",
        "descriptionBody": "<p>Needs Databricks</p>",
    }
    monkeypatch.setattr(fetch, "_json", lambda url, headers=None: job2)
    assert "Needs Databricks" in fetch.fetch("https://jobs.lever.co/acme/124").description


def test_solution_oriented_titles_escape_engineering_penalty():
    fde = discover.Lead("x", "A", "Forward Deployed Engineer", "u1")
    dev = discover.Lead("x", "A", "Backend Engineer", "u2")
    text = "Work with customers on business problems, discovery and AI agents."
    discover.score(fde, text, discover.SIGNALS, discover.FLAGS)
    discover.score(dev, text, discover.SIGNALS, discover.FLAGS)
    assert fde.relevance - dev.relevance == 5
    assert not any(f.startswith("title:") for f in fde.flags)


def test_getro_leads_filtered_by_region_and_title():
    def post(url, payload):
        assert "collections/299" in url and payload["query"]
        return {
            "results": {
                "jobs": [
                    {
                        "id": 1,
                        "title": "Senior Product Manager",
                        "url": "https://jobs.ashbyhq.com/acme/1",
                        "searchable_locations": ["São Paulo, Brazil"],
                        "organization": {"name": "Acme"},
                        "created_at": 1795521455,
                    },
                    {
                        "id": 2,
                        "title": "Senior Product Manager",
                        "url": "https://x/2",
                        "searchable_locations": ["Berlin, Germany"],
                        "organization": {"name": "Beta"},
                    },
                ]
            }
        }

    result = discover.discover(
        PROFILE, [], ["getro:299"], ["baseline"], pause=0, post=post, learn_boards=True
    )
    assert [x.company for x in result["leads"]] == ["Acme"]
    assert result["learned_boards"] == ["ashby:acme"]


LISTING = '<script type="application/ld+json">{"@type": "ItemList", "itemListElement": [{"url": "https://aworkado.co/job/a"}]}</script>'
JOBPAGE = (
    '<script type="application/ld+json">{"@type": "JobPosting", "title": "Product Lead", "datePosted": "2026-11-20",'
    ' "jobLocationType": "TELECOMMUTE", "hiringOrganization": {"name": "Acme"},'
    ' "applicantLocationRequirements": [{"@type": "Country", "name": "Brazil"}], "description": "Discovery B2B"}</script>'
    '<a href="https://acme.gupy.io/jobs/99">Candidatar</a>'
)


def test_aworkado_reads_json_ld_and_skips_seen_pages_next_time(tmp_path):
    calls = []

    def get_text(url):
        calls.append(url)
        return LISTING if url.endswith("brazil") else JOBPAGE

    state = discover.State.load(tmp_path)
    first = discover.discover(
        PROFILE, [], ["aworkado"], ["building"], pause=0, get_text=get_text, state=state
    )
    assert [(x.company, x.url, x.new) for x in first["leads"]] == [
        ("Acme", "https://acme.gupy.io/jobs/99", True)
    ]
    state.save()
    calls.clear()
    again = discover.discover(
        PROFILE,
        [],
        ["aworkado"],
        ["building"],
        pause=0,
        get_text=get_text,
        state=discover.State.load(tmp_path),
    )
    assert calls == ["https://aworkado.co/remote/product-management/brazil"]  # detail page not refetched
    assert again["leads"] == []


def test_incremental_state_marks_leads_seen_before(tmp_path):
    state = discover.State.load(tmp_path)
    discover.discover(
        PROFILE, [], ["gupy"], ["baseline"], pause=0, get=fake_get, state=state, today="2026-11-30"
    )
    state.save()
    later = discover.discover(
        PROFILE,
        [],
        ["gupy"],
        ["baseline"],
        pause=0,
        get=fake_get,
        state=discover.State.load(tmp_path),
        today="2026-12-01",
    )
    assert all(not x.new and x.first_seen == "2026-11-30" for x in later["leads"])


def test_gupy_url_variants_are_the_same_job():
    token = base64.b64encode(json.dumps({"jobId": 12951161, "source": "gupy_portal"}).encode()).decode()
    rows = [
        {"id": "franq-fde", "company": "Franq", "role": "FDE", "url": f"https://franq.gupy.io/job/{token}"}
    ]
    lead = discover.Lead(
        "getro:299", "Franq Openbank", "Forward Deployed Engineer", "https://franq.gupy.io/jobs/12951161"
    )
    assert discover.duplicate(lead, discover.tracker_index(rows)) == "franq-fde"


def test_backlog_keeps_untracked_leads_across_runs(tmp_path):
    state = discover.State.load(tmp_path)
    discover.discover(PROFILE, [], ["gupy"], ["baseline"], pause=0, get=fake_get, state=state)
    state.save()
    rows = [{"id": "x", "company": "Beta", "role": "Estágio em Produto", "url": "https://beta.gupy.io/job/x"}]
    backlog = discover.State.load(tmp_path).backlog(rows, min_relevance=0)
    assert [x["company"] for x in backlog] == ["Acme"]
