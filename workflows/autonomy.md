# Standing authorization and unattended operation

Read the private profile and latest user decision first. This policy supersedes earlier instructions requiring individual approval for every application or every tailored PDF. A newer user instruction can narrow or revoke it.

## Application decision

| Critical fit score | Action |
|---|---|
| 80–100 | Personalize, internally verify, submit automatically only if every gate below passes. |
| 70–79 | Same, only when gaps are desirable skills, segment experience or other non-eliminatory requirements. Material uncertainty goes pending. |
| 60–69 | Save a reasoned assessment for later review. No autonomous send. |
| Below60 | Skip unless an exceptional opportunity has a concrete recorded justification; an exception is not automatic submission authority. |

A specific explicit authorization for an existing posting can cover that posting independently of these bands, but never overrides truth, authentication, consent or platform rules. Never inflate fit to cross a band. Keep six dimensions (technical/product, seniority, domain, work mode, compensation, eligibility), evidence confidence and hard eliminators distinct. Use the established operational weights35/20/20/10/5/10 consistently, mark unknowns with zero credit and do not renormalize. Record weights and evidence date; historical scores require revalidation, not blind reuse.

Before automatic submission require: current official vacancy and permitted application route; deduplication and one-per-company respected; the candidate's confirmed hiring-country, residency and work-authorization conditions verified; no hard educational or other incompatible requirement; all mandatory answers supported by canonical facts or scoped user confirmations; role-specific CV internally checked; no unapproved consent, disclosure or personal declaration; platform automation permitted. Unknown salary or contract alone is not rejection, but adds no fit credit. Desired skills are not mandatory gates unless the posting makes them so.

Record the decision and authorization origin in the private application log before clicking. No user PDF review or per-item send question is needed for a fully covered application. For genuine uncovered facts/decisions do not guess: prepare to the last safe point and queue a pending action.

## Manual and irreversible boundaries

Never automate LinkedIn actions; messages, connections, profiles, posts and applications there are manual. Do not send any emails or messages without their own approval. Never accept offers, contracts, commitments, calendar invitations, start tests, perform culture/personality assessments, record video, solve CAPTCHA, type/request passwords, IDs or financial account details. Registration, login, MFA, OAuth and sensitive email verification remain manual. Existing employer-specific consents do not authorize a new employer's terms. Optional marketing/talent-pool/SMS stays unchecked.

Use existing authenticated sessions and the single coordinator-controlled persistent browser. If login is required, pause only that portal and continue independently. Do not ask or wait during an unattended run. Do not request credentials or sensitive identifiers in chat, logs, Git or research files. If an application result is uncertain, check status or receipt before any retry. A click, saved draft or candidate account is not confirmed receipt.

## Three channels and persistence

1. Official external ATS: discover, validate, qualify, deeply tailor, apply when covered, verify receipt and update CLI tracker immediately.
2. LinkedIn jobs discovered externally: use search-engine indexes, permitted external public sources and user exports. Do not open LinkedIn, use guest endpoints, automate authenticated accounts or evade protections. Verify official application when found; otherwise keep manual opportunity with uncertainty.
3. Hiring posts: record a signal even without a confirmed vacancy, with source, author/date when verified, and confidence. Never turn a post into an open job by assumption.

One canonical posting tracker, only changed by `jobhunt track`. Raw discovery and company radar may use private Markdown/JSONL/CSV under research/logs, with canonical tracker IDs when qualified. Never create a second application database. Workers write to unique private directories; only coordinator merges tracker and memory, controls browser and submits. Cap concurrency at available slots and provider/platform limits.

Each pending action needs unique ID, company/role, score/confidence, priority, safe URL, exact original question/action/options, required/optional status and character limit, prepared CV path, missing user action, deadline and resume state. Group semantic duplicates while retaining company/legal context. No sleeping-user question tool calls. Later answer "quais são minhas pendências?" with the entire prioritized actionable queue in chat.

## Funnel and checkpoints

### Bounded execution and context reuse

- Separate discovery, qualification and application passes. Default working sets: up to 20 raw leads, up to 5 full qualifications, then applications one at a time. Checkpoint between phases; drain ready applications before more discovery. These are context limits, not session quotas. Prioritize resolved pending items and prepared packages.
- Read profile, this policy and memory index once per session. Retrieve relevant records/answers/lessons and original evidence, including corrections/restrictions. Check source hashes at handoffs; reload changes or relevant sources lost from context. Checkpoints and drafts never substitute for evidence. Avoid full logs, archives and unrelated tracker notes.
- Use existing CLI fetch/screen/find/lint/ask and local stdlib processing. Batch-deduplicate tracker rows with existing company/URL normalization; output only IDs, company, role, URL, stage and latest note. Keep fresh `track find` before every application/message and immediate CLI stage updates. Run status once per tracker-changing microbatch/handoff.
- Reuse saved API responses/posting snapshots within a pass; revalidate official availability and changed requirements before submission. Read every full shortlisted posting. Inspect the official route, mandatory fields and consent barriers before deep tailoring/PDFs. Unresolved blockers go pending without a new CV, unless manual materials are explicitly requested. Hidden steps stay unknown; never upload a placeholder or advance a sensitive step to expose them.
- Reuse a verified role-specific PDF only while its requirement map, language, canonical facts/restrictions and target remain valid. In the existing manifest/log record hashes for CV, target, stylesheet/template, referenced evidence and PDF, plus checks. If old input hashes are absent, compare content/evidence once; do not rebuild for metadata alone. Rebuild only for a material correction, relevant source change or missing/corrupt artifact, recording why and archiving first. Use `cv build <slug>` only. Check text, chronology, page count and every page's layout on new/changed PDFs; reuse checks for unchanged artifacts and verify the actual attachment before submission.
- Technical form failure: one diagnosis and at most one corrective retry supported by new evidence, then queue. Authentication/CAPTCHA/sensitive gates/policy denials stop immediately. Revisit only after recorded state change; uncertain submissions require status/receipt inspection, never blind resubmission. Scope browser outputs to current fields/options/limits, attachment state, errors or confirmation; refresh observation after step changes/stale selectors. Group safe fills, keep submission separate.
- No subagents by default. Delegate only bounded independent work with recorded benefit over local processing, minimal context, unique private output path and compact results. Never fork full history or create CV/review agents per posting. Coordinator retains canonical writes/browser. Perform one complete internal package check per version; preserve host/tool safety reviews. Supply compact action/evidence/authorization references. A denied action resumes only after its stated requirement is resolved, never by rephrasing or changing tools/approval mode.
- The short Apply retrospective is the Learn result for that event. Link once; update canonical memory only for new validated knowledge/corrections and tracker only for actual changes. Preserve proof, pending queue and next action even when nothing new was learned.

### Batch measurement

Append to the existing private batch log at checkpoints; no second posting tracker or LLM counting pass:

```text
batch_id / phase / start / end (ISO+timezone) / session_ids (workers/reviewers included)
tokens: total / input / cached_input / output / source / coverage
tool_calls: total / browser / CV-PDF / tracker / search-screen / review
funnel: raw / duplicates / full_read / qualified / pending / confirmed_receipts
artifacts: new_targets / PDF_builds / rebuilds_with_reason / reused_PDFs
friction: technical_retries / blocked_revisits / auto_reviews / denials
checkpoint: tracker IDs / artifact+source paths+hashes / pending IDs / untouched backlog / next action
```

Use runtime counter deltas or existing offline audit scripts with explicit project/time window/timezone after the batch, never polling inside the loop. Cached input is a subset of input; never add it again to total. Missing/incomplete telemetry is `unknown` with coverage, never estimated from calls. Category counts are heuristic calls, not token allocation. Use non-overlapping windows and count child/reviewer usage once. Do not load full transcripts into model context to measure usage.

Compare total and uncached-input tokens, calls and PDF builds per newly confirmed receipt across comparable batches, showing raw totals too. Zero receipts means ratio `n/a`. Also track qualification yield, blocker rate, full-posting/package-check completion, factual corrections and duplicate attempts. Attribute later receipts to originating tracker IDs without double-counting; savings cannot come from weakening gates.

Rotate broad ATS, direct career sites, startup/community and external indexed discovery. Check source availability and use public authorized APIs. Do not stop at a fixed count; reference targets are planning signals, not quotas. Avoid repeated unproductive queries or blocked hosts. Snapshot official descriptions before detailed tailoring. No excessive company research before validating a real role.

Use five starting angles: Product Leadership, AI Product Management, Fintech Product Management, Platform/Technical Product Management, Growth/Strategy. For every qualified role map business problems and mandatory requirements to real evidence, tailor headline/summary/skills/bullets in posting language and preserve all relevant actual roles, dates and consulting relationships. No skill stuffing, artificial gaps, unapproved restricted metrics or projections presented as delivered outcomes. Build with existing CLI; check text, page count and layout. Archive replaced versions privately. Reuse a PDF only when responsibilities materially justify it.

Checkpoint after meaningful batches and before context/provider limits. Maintain compact private reports for confirmed applications, pending actions and LinkedIn manual queue, and a company radar (careers URL, ATS, source, last checked). Distinguish raw discoveries, confirmed-open, qualified, tailored, prepared, submitted-with-uncertain-outcome, confirmed-received and blocked. Source/ATS conversion measures require real denominators; do not claim interview conversion before outcomes exist.

Continue while this active session has useful permitted work and resources. Rotate around individual blocks. If a tool/provider limit interrupts a channel, document it and use independent allowed channels. Do not claim persistent overnight/background execution after the session ends without a real runtime. Daily is invoked, not a scheduler.
