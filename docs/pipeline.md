# Pipeline with the existing tracker

`me/tracker.csv` remains the only posting register. Use `jobhunt track add/set`, never edit CSV directly. Detailed phases use the existing dated notes and application logs, avoiding a second tracker or schema migration.

Each operational note uses: `pipeline=<phase>; event_at=<ISO date/time/timezone>; contact=<known or unknown>; next=<action>; due=<ISO deadline or unknown>; evidence=<private log reference or non-sensitive official URL>`. Record event time separately from processing time; do not backdate unrelated tracker updates. Keep messages/approval details in the private log and reference it. Never store token-bearing verification URLs.

| Detailed phase | Existing CLI stage | Evidence required |
|---|---|---|
| oportunidade_encontrada | found | Real posting/source |
| em_investigacao | found | Current research and unresolved requirements |
| curriculo_preparado | found | Correct CV/target version checked |
| aguardando_aprovacao | pending | Prepared answers/attachment, specific approval needed |
| candidatura_enviada | applied | Success screen or receipt, actual submission date, author and reviewed version |
| aguardando_retorno | applied | Earlier proven submission; never just elapsed time |
| contato_recrutador | found, applied or interviewing | Actual received message or user-confirmed action; preserve proven stage, do not invent a sent application |
| entrevista_agendada | interviewing | Explicit confirmed event with date/time/timezone; invitation alone is proposed/pending |
| teste_solicitado | pending | Actual request, deadline and handoff; do not start/complete without appropriate permission |
| em_negociacao | interviewing | Actual discussion; do not imply a formal offer |
| proposta_recebida | offer | Actual written offer, exact terms, no automatic acceptance |
| rejeitada | rejected | Rejection evidence or user report |
| encerrada | withdrawn, or skipped if never pursued | Closure/cancellation reason; keep prior sent evidence |

For authentication, registration or technical blocks use `pending` with `pipeline=em_investigacao` or `curriculo_preparado` and exact blocker. Do not call an incomplete package awaiting final approval. A saved/autosaved portal draft is not a submitted application. If submission is ambiguous, keep `pending` with `submission=unknown` until verified, without retrying blindly.

Inbound interviews/offers can exist without an application. Keep `applied_on` empty until submission evidence supplies a date. For historical imported mail, identify the process as pre-agent/user activity; do not infer current activity or a new deadline from an old invitation. If a receipt proves an old submission but no later outcome is known, record that historical uncertainty instead of marking a rejection or active interview.

After changes run `jobhunt status`. Its sections show coarse stages and dated notes supply the detailed phase and next step. Do not hand-edit generated `me/STATUS.md`. A Daily report should foreground deadlines, blockers and required user actions.

Standing-authorized ready applications use `pipeline=pronta_para_envio_autorizado` with stagefound until actual submission. Approvalpending is only for uncovered decisions, not every application. Use `pipeline=sinal_de_contratacao`,stagefound for a supported hiring signal, without asserting an open vacancy. Unique pending IDs and authorization/evidence/confidence belong in dated notes and private logs. Raw discoveries and company radar are research files, not a second tracker. See workflows/autonomy.md.

## Panel fields: `cat=` and `verificado=`

A pipeline note can carry two optional fields read by `jobhunt panel`:

- `cat=` groups items in "Do now" by what blocks them: `entrevista`, `login`, `consentimento`, `fato`, `decisao`. Two values move a row out of "Do now": `terceiros` (waiting only on the company) and `baixa_prioridade` (60-69 band or terms below the reference; no autonomous send).
- `verificado=YYYY-MM-DD ...` is the date of the last real check (portal, API or mailbox). The panel shows it as "Last check"; without it, the row's update date is used.

Every tracker row appears in exactly one panel section: interviews, do now, waiting, low priority, LinkedIn manual queue, other pending, discarded (with the recorded reason) or rejected. Discarded and rejected rows never appear in "Do now", even if an old pipeline note asked for an action.

Panel counters: discovered = all rows; sent = rows with an application date; confirmed = sent rows whose notes record a receipt; active = applied, interviewing or offer; interviews done/scheduled come from the interview phase; waiting = applied rows with nothing for the user to do.
