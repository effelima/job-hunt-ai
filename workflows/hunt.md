# Workflow: hunt

**Goal:** a shortlist of postings that pass every hard rule, with the evidence, ready for `apply`.

**Input:** role focus, source suggestions or an optional user-requested count. Under the standing broad-discovery policy there is no fixed default cap. Read `autonomy.md`.

**Checkpoint:** validated candidates are logged and handed to Apply, raw leads remain traceable, and unresolved actions enter the consolidated queue. Continue broad discovery while useful sources/resources remain; no fixed shortlist cap.

## Steps

1. **Load context.** Apply the bounded execution/context rules in `autonomy.md`; reuse unchanged sources already read this session. Read `me/profile.toml`, `me/knowledge/README.md` and relevant records/lessons; follow references to canonical facts and restrictions. Inspect a compact local tracker projection, not all historical notes. Do not score withdrawn claims or unapproved suggestions as experience.

2. **Search.** Start with `jobhunt discover --save me/research/<date>/leads.json` (Gupy search plus company boards, term families from `[discovery]`); it ranks by responsibilities and drops tracked duplicates. Then use the other sources in `docs/sources.md`, newest postings first (last 2-3 weeks). Collect up to 20 raw leads per discovery pass, deduplicate locally before fetching full descriptions, then checkpoint. Prefer existing fetch/public API data and local deterministic extraction over browser navigation. No subagent per source by default; any justified delegation follows `autonomy.md` and returns company, title, URL, posting date, location/salary text and exact eligibility evidence, with unknowns explicit.

3. **Dedupe.** For each candidate run `jobhunt track find <company>`. Drop anything already tracked unless the user asked to revisit it. Drop companies on the skip list.

4. **Screen.** Qualify up to 5 candidates per pass, then checkpoint and hand off to Apply before expanding discovery. For each remaining candidate:
   - `jobhunt fetch <url> --save me/postings/<slug>.md` (or open it in the browser if fetch fails and save the text there yourself). Postings get taken down; this snapshot is what you'll prep interviews from.
   - `jobhunt screen me/postings/<slug>.md`.
   - Read the full text anyway. Keywords miss things ("must overlap 9-5 PT", "quarterly team week in Lisbon", "this is a Python shop").
   - Check: seniority, location/hiring country, work mode, on-call, stack, contract type, salary if posted, posting still open.

5. **Score and decide.** For every shortlisted posting, record separate scores for technical fit, seniority, business domain, work mode, compensation and eligibility. Mark unverified details as `unknown`, never as a match. Treat the salary target as negotiable unless the profile says otherwise; rank PJ, temporary-project and remote preferences explicitly. Then choose one of:
   - **shortlist:** passes every rule. `jobhunt track add --stage found --note "<why it fits, one line>"`.
   - **skip:** breaks a rule. `jobhunt track add --stage skipped --note "<rule broken, quoted evidence>"`. Logging skips stops you from re-screening them next batch.
   - **pending:** ambiguous (e.g. "remote-first with optional offsites"). Queue the exact question and context for later user review; in unattended mode do not ask or wait.

6. **Report.** Write `me/log/<date>-batch-<n>.md` with the shortlist table (company, role, link, salary, fit note), the "ask" items with quotes, and the skip list with reasons. Keep the three operational deliverables updated. Qualified roles feed Apply immediately; report pending actions without waiting during an unattended run. Run `jobhunt status`.

## Tips

- LinkedIn discovery may use external search-engine indexes and permitted external public sources, including indexed jobs/posts and user exports. Never open or automate LinkedIn, guest endpoints, private data or test accounts. Indexed results are signals; validate official ATS separately. Record author/date/relation and confidence, never invent a hiring manager. Prepare CVs/messages for the manual queue, no social actions.

- Link new reusable findings in private memory, keeping company facts separate from candidate facts; do not copy unchanged evidence again. New interpretations remain pending; a scoring proposal is not an approved permanent policy. Use `workflows/apply.md` for early form inspection, answer retrieval, review gates and the retrospective. Hunt creates no CV/PDF; deep tailoring follows the viability check in Apply.

- Rules exhaust the market fast. When results dry up, tell the user which rule is filtering most and let them decide whether to relax it. Never relax it yourself.
- "Remote" in a title means little. Find the sentence that says where they hire and whether there are mandatory trips.
- A posting older than ~30 days on a fast-moving board is often closed; check before spending time.

## Continuous broad funnel

Rotate ATS (Greenhouse,Lever,Ashby,Gupy,INHIRE,Workday,SmartRecruiters,Teamtailor,Recruitee,Workable,BambooHR,Jobvite,Breezy,Pinpoint,Sólides,Abler,Vagas), direct sites, authorized public APIs, startup/community/VC sources, remote boards and external indexed hiring posts. Validate source usefulness, log blocked sources, discover new ATS domains and avoid repeated dead queries. Older roles can qualify while officially open; unknown salary/contract is not exclusion. Prioritize actual responsibilities and residency eligibility over title alone. Maintain raw findings and progressive company radar privately, with dates/source/validation state, and add only real deduped postings/signals to canonical tracker through CLI. Hand qualified roles to Apply at each microbatch checkpoint or earlier for a ready candidate; no full-market research prerequisite. References300raw/500companies are not proof of coverage or quotas. Persist metrics, checkpoints and untouched backlog using `autonomy.md`.
