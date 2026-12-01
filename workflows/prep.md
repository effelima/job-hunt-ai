# Workflow: prep

**Goal:** the user walks into the interview knowing the role, the people, their own best stories and the questions that protect their hard rules.

**Input:** company (and the interview stage if known).

**Done when:** `me/log/<date>-prep-<company>.md` exists and the user has the short version in chat.

## Steps

Before step1, read `me/profile.toml`, `me/knowledge/README.md` and relevant records, answers and lessons. Retrieve approved stories and their original evidence; do not repeat settled factual questions. Founder intentions and company-specific motivations remain pending unless explicitly approved. Record new user validations in canonical files and memory; interpretations require approval before becoming permanent. Use the retrospective template in `workflows/apply.md` after the preparation handoff.

1. **Gather.** The tracker, memory, saved/official posting, relevant email thread and company site. Read mail only in the confirmed dedicated account; portal mailbox exceptions rely on user-relayed updates. Use company bios, talks and blogs for interviewers, or LinkedIn information supplied by the user or external search indexes. Do not open or automate LinkedIn. Confirm event dates/timezones; a calendar invitation is not a confirmed booking without acceptance or explicit confirmation.

2. **Map the role to the user.** A table: what the posting asks for → the user's matching fact from `cv.toml` → gap (if any) and how to address it honestly.

3. **Questions they sent.** For each, a short answer outline in the user's voice, using facts from `cv.toml`. For behavioral questions ("a time when..."), use STAR (situation, task, action, result) and **ask the user for the real story** when `cv.toml` doesn't contain one. Offer candidate stories from their CV as prompts, never invented details.

4. **Stage-specific.**
   - Recruiter screen: pitch (30 seconds), motivation, salary answer from `jobhunt ask`, availability.
   - Hiring manager / peer: scope, how they work, what success looks like at 90 days.
   - Technical: likely topics from the stack and the format they described; a short refresher list, not a course.
   - Culture / people: values on their site, examples of feedback, conflict, ownership.
   - Executive: company direction, why now, how the role moves the business.

5. **Questions to ask.** Always include the ones that check the user's hard rules if the posting was ambiguous (on-call, travel, hiring country, contract type, stack they won't use), plus 2-3 genuine ones about the team.

6. **Write it up** in the log file and give the user a one-screen version: key facts, 3 stories to have ready, salary line, questions to ask, anything to clarify.

For tests, record format, deadline, estimated effort, permissions and AI-use rules. Prepare from known skills; do not click start, accept terms, complete personality tests, record video or violate a no-AI requirement. User performs restricted steps. Log the actual pipeline phase and run `workflows/learn.md` after handoff. Never accept an offer or commitment.

During unattended operation, missing personal stories/permissions go to the pending queue; do not ask/wait. Prepare only from known evidence and never start assessments or commit the candidate. Read autonomy.md.
