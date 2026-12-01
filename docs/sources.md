# Where to find postings

Use several kinds of sources; each finds companies the others miss. Prefer sources with posting dates and direct ATS links.

## ATS boards (direct, structured, fresh)

Search the web restricted to the ATS domain plus your role and constraints, e.g.:

```
site:jobs.ashbyhq.com "senior full stack" remote
site:jobs.lever.co "frontend" "LATAM"
site:job-boards.greenhouse.io "product engineer" "remote"
site:apply.workable.com "senior software engineer" remote
```

Then screen each hit with `jobhunt fetch` + `jobhunt screen`. When a company looks good, list its whole board:

- Ashby: `https://api.ashbyhq.com/posting-api/job-board/<org>?includeCompensation=true`
- Lever: `https://api.lever.co/v0/postings/<org>?mode=json`
- Greenhouse: `https://boards-api.greenhouse.io/v1/boards/<org>/jobs`

## Community threads

- **Hacker News "Who is hiring?"** (first weekday of each month) and **"Freelancer? Seeking freelancer?"**. Searchable through the Algolia API: `https://hn.algolia.com/api/v1/search?tags=story,author_whoishiring` to find the thread, then `https://hn.algolia.com/api/v1/items/<id>` for every comment. Many posts say "email us", which suits the email path in `workflows/apply.md`.
- Language or framework communities (Discord/Slack job channels, newsletters). Ask the user which ones they're in.

## Remote job boards

General: We Work Remotely, Remote OK, Remotive, Working Nomads, Himalayas, Wellfound (account needed to apply). Region-focused boards exist for most regions (e.g. Getonbrd for Latin America); ask the user which ones matter for where they can be hired. Many boards block automated access. If fetching fails, use web search results and the company's own ATS link instead.

## LinkedIn

LinkedIn actions remain manual. External search-engine discovery of indexed jobs, hiring posts and public professional references is permitted; do not open LinkedIn, automate authenticated/test accounts, use guest endpoints or collect private data. Use official ATS for availability and keep index confidence/date distinct. Prepare manual queue links, named contact evidence, tailored CV and concise draft; never send.

## Direct-to-company (outreach)

For freelance or contract work: funding announcements (startup news sites, investor portfolio pages), "looking for a contractor" posts, and product launches. See `workflows/outreach.md`.

## Signals worth reading for

| Good | Needs a closer look |
|---|---|
| Salary range posted | "Competitive salary" only |
| Explicit list of countries they hire from | "Remote" with a city in the location field |
| Posted in the last 2 weeks | Older than 30 days |
| Named hiring manager or team | Agency reposts with no company name |
| Stack listed concretely | "Any language" plus a long list of buzzwords |

Progressively validate source operation and record careers URL, ATS, last check, source, discovery count, qualified count and blocked cases in the private radar. Expand to company sites, VC portfolios, accelerators, YC,Wellfound,HN,Remotive,WWR,Himalayas,RemoteOK,RemoteRocketship,Remote.com,IndieHackers,ProductHunt,Nomads,Indeed,Glassdoor and relevant public communities as permitted. No evasion or attempts around rate limits/authentication. See workflows/autonomy.md.


## Structured discovery sources (validated 30/11/2026)

| Source | Access | How to use |
|---|---|---|
| Gupy portal search | public JSON, `portal.gupy.io/api/job-search/jobs?jobName=<term>` | `jobhunt discover --source gupy`. Best incremental source for Brazilian roles in Portuguese. |
| Company boards (Greenhouse, Lever, Ashby) | public APIs | `jobhunt discover --source boards` with tokens in `[discovery].boards`. |
| InHire | public API `api.inhire.app/job-posts/public/pages/<id>` with `X-Tenant` | `jobhunt fetch`; no public cross-company search found. |
| Aworkado (remote PM Brazil) | public HTML with schema.org JSON-LD | `jobhunt discover --source aworkado`; each lead points to the employer's portal. |
| Getro-based VC boards (e.g. Valor Capital, collection 299) | public search API | `jobhunt discover --source getro:299`; leads with Greenhouse/Lever/Ashby links teach new company boards (`--learn-boards`). |
| DameTrabajo, Prototipe AI, Astella portfolio | public HTML | lead source only; many cards are stale or link to LinkedIn. |
| Vaguinhas | robots.txt blocks AI agents | do not use. |
| KASZEK and Sequoia boards (Consider), a16z | session token or JS only | do not automate; browse manually if needed. |
| Michael Page, StartupsBR, YC listings | public HTML, few or old PM roles | occasional manual check. |

Term families that produced relevant, untracked leads in the first run: `inteligência artificial`, `automação e ia`, `agentes de ia`, `forward deployed`, `product lead`, `produtos digitais`, `gerente de tecnologia`. Terms with zero or noisy results (`inovação`, `venture builder`, `product engineer`, `applied ai`, `business transformation`, `technical program manager`) were left out of the default families; re-test them occasionally.

### Growing the company list

Fund portfolios rarely have a job API. Use them to find companies, then monitor each company's own board: `--learn-boards` (on by default with `--incremental`) adds a Greenhouse, Lever or Ashby board to `me/discover/state.json` whenever a Brazil/LATAM lead points to it. Boards that stop answering show up as errors in the run file; remove them from `[discovery].boards` or the state.
