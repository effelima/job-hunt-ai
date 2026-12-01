# CLI reference

`jobhunt [--home DIR] <command> ...`. The workspace defaults to `./me`, or `$JOBHUNT_HOME`. Every command has `-h`.

Exit codes: `0` ok · `1` error · `2` bad usage · `3` needs review · `4` blocked.

## Setup

| Command | Does |
|---|---|
| `jobhunt init [--force]` | Creates the workspace from the example persona. |
| `jobhunt doctor` | Checks Python, browser, workspace, config validity, base CV, and whether you replaced the example persona. |

## Postings

```bash
jobhunt fetch https://jobs.ashbyhq.com/acme/1234             # markdown to stdout
jobhunt fetch <url> --save me/postings/acme-senior.md        # keep a snapshot
jobhunt fetch <url> --json                                   # structured
```

Uses the public posting APIs of Ashby, Lever and Greenhouse; other URLs are fetched as plain HTML (pages that need JavaScript will tell you to use a browser).

```bash
jobhunt screen <url|file|->            # verdict + snippets, exit 0/3/4
jobhunt screen post.md --warn kafka    # extra terms for this run
jobhunt screen post.md --json
```

Terms come from `[screen]` in `profile.toml`. Matching is case-insensitive; spaces and hyphens are interchangeable; a trailing `*` matches stems. A reject term preceded by a negation ("no on-call") is downgraded to review so you can confirm it.

## CVs

```bash
jobhunt cv new acme-senior --base fullstack --company Acme --role "Senior Engineer" --url <url>
jobhunt cv build acme-senior            # HTML + PDF in me/cvs/, fails if over the page limit
jobhunt cv build                        # all targets
jobhunt cv build --html-only            # no browser needed
jobhunt cv list
jobhunt cv css                          # copy the stylesheet to me/cv.css to customize
```

A target file sets `base` and may override `headline`, `summary`, `skills` (table) and `experience` (table of experience id → list of bullet keys, in order). Unknown ids or keys fail with the list of valid ones.

## Salary

```bash
jobhunt ask --posted "90k-160k" --period year     # midpoint by default
jobhunt ask --track frontend --period hour        # no posted range: your target, converted
jobhunt ask --currency EUR                        # uses [salary.other.EUR]
```

Exit 3 when the ask is below your target. Periods convert with 160 hours or 20 days per month.

## Writing

```bash
jobhunt lint note.txt --kind linkedin_note        # limit from [writing.limits]
pbpaste | jobhunt lint - --max 300
```

Flags banned characters (with line:col), banned phrases (whole words, any case) and length.

## Tracker

```bash
jobhunt track find acme                           # run before every application
jobhunt track add --company Acme --role "Senior Engineer" --url <url> --portal ashby --ask "USD 125k/yr" --cv <file>
jobhunt track add --company Hooli --role Staff --stage pending --note "needs a Loom video"
jobhunt track set acme-senior-engineer --stage interviewing --note "Tech interview Thu 14:00"
jobhunt track list --stage applied --stage pending
jobhunt status [--print] [--stale-days 21]
```

```
jobhunt panel [--lang en|pt] [--open]
```

Writes `me/panel.html`, a single-file control panel: counts, a "Do now" list built from the `pipeline=...; next=...` notes described in [pipeline.md](pipeline.md), then collapsible lists of applications waiting for a reply, other pending entries and closed ones. No server and no JavaScript; the page reloads itself every minute, so rerunning the command refreshes an open tab. Labels follow `person.reply_language` unless `--lang` is given. It also writes `me/panel.md` with the same sections (contact data and tokenized links removed); the "Export .md" button in the panel downloads it.

Stages: `found`, `pending` (waiting on you), `applied`, `interviewing`, `offer`, `rejected`, `skipped`, `withdrawn`.

`add` refuses a URL that's already tracked and, when `one_per_company = true`, a second active role at the same company (`--force` overrides). Notes are appended with dates, so the `notes` column is the history of each application.


## discover

```
jobhunt discover [--source gupy|boards|greenhouse:<token>|lever:<token>|ashby:<token>] [--family <name>]
                 [--limit 30] [--pause 1] [--min-relevance 0] [--include-tracked] [--save leads.json] [--json]
```

Searches public, read-only job sources with term families and ranks what it finds by responsibilities, not titles. Never writes to the tracker.

- `gupy` queries the Gupy portal search (`portal.gupy.io/api/job-search/jobs`), one request per term, with `--pause` seconds between requests.
- `boards` reads every company board listed in `[discovery].boards` (Greenhouse, Lever, Ashby public APIs). Board leads must match a term in the title and a Brazil/LATAM/Americas location (or remote with no location).
- Term families, extra signals and flags come from `[discovery]` in `profile.toml`; defaults live in `jobhunt/discover.py`.
- Each lead gets a triage rank: responsibility signals found in the text (discovery, B2B, APIs, credit, payments, agents, leadership...) minus flags (junior level, degree hints, sales quota, engineering or analyst titles). It is a reading order, not a fit score; qualify with `fetch`, `screen` and the six-dimension score.
- Duplicates are matched against the tracker by URL, external id and company + title, so a lead found by several terms is counted once.
- `--save` writes all leads plus per-term stats (hits, new, already tracked, relevant) for comparing term families.

More sources: `getro:<collection id>` (VC portfolio boards hosted on Getro, public search API; titles and locations only, then confirm on the employer's portal) and `aworkado[:<listing path>]` (schema.org JSON-LD on Aworkado listing and job pages; each lead points to the employer's own application link). The default source list is `[discovery].sources`.

### Incremental and daily

`--incremental` keeps `me/discover/state.json`: every lead seen, its first and last date, and the boards learned from leads that point to Greenhouse, Lever or Ashby in Brazil/LATAM. A lead seen before is not reported as new, Aworkado detail pages are fetched once, and leads already in the tracker are never listed for qualification again. Each run writes `me/discover/<date>.json` and `me/discover/latest.json`; `jobhunt panel` shows the untracked leads of the latest run under "Discovered, to qualify".

`bin/jobhunt-daily` runs `discover --incremental`, `status` and `panel`, with a lock against overlapping runs, and logs to `me/discover/cron.log`. Schedule it with cron, for example `30 7 * * * /path/to/job-hunt-agent/bin/jobhunt-daily`. It is read-only towards employers: it never applies or sends anything.

`fetch` also reads Gupy (`/jobs/<id>` and `/job/<base64>` links, status from the page data) and InHire (`<tenant>.inhire.app/vagas/<id>`, public API) postings.
