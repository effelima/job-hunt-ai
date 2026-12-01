# Using other agents

Claude Code is the default and the most tested, but nothing here is Claude-specific except `CLAUDE.md` and `.claude/`. The contract is:

- **Instructions:** `AGENTS.md` (+ the file in `workflows/` the request calls for).
- **Tools the agent must have:** a shell (for `jobhunt`), file read/write, web search/fetch. For applying: a browser it can drive. For the inbox: email access.

| Agent | Instructions | Browser | Notes |
|---|---|---|---|
| Claude Code | `CLAUDE.md` imports `AGENTS.md`; slash commands in `.claude/commands/` | Claude in Chrome (`/chrome`) | No subagents by default; bounded delegation only when justified under `workflows/autonomy.md`. |
| OpenAI Codex CLI | Reads `AGENTS.md` natively | Playwright MCP | Ask for a workflow by name: "follow workflows/apply.md for <url>". |
| Gemini CLI | Add `{"context": {"fileName": ["AGENTS.md", "GEMINI.md"]}}` to `.gemini/settings.json` | Playwright MCP | |
| Cursor | Reads `AGENTS.md`; or add a rule that points to it | Playwright MCP or the built-in browser | |
| Aider | `aider --read AGENTS.md --read workflows/apply.md` | none built in | Good for `setup` and drafting; apply by hand. |
| GitHub Copilot (agent mode) | Reads `AGENTS.md` | Playwright MCP | |

Tool support changes quickly; check your agent's docs if a file isn't picked up. A one-line fallback that works everywhere: start the session with "Read AGENTS.md and follow it."

For consumption, follow the bounded execution and measurement rules in `workflows/autonomy.md`. Optional worker/review agents are distinct from the host's automatic approval reviewer. [Auto-review](https://learn.chatgpt.com/docs/sandboxing/auto-review) can route an approval request to a reviewer agent through `approvals_reviewer`; tool approval settings and managed policy also affect routing. The checked-in Playwright configuration requests approval (`prompt`); neither that file nor the inspected local user configuration explicitly selects an approval reviewer. This does not establish the effective host/managed setting or the trigger for every historical review. Preserve these protections. Reduce redundant requests by checking one complete package per version and resolving a recorded denial before retrying, not by disabling approvals or changing tools to bypass them. Keep exact action/evidence references in private logs, never whole transcripts in review prompts.

## Browser automation without Claude in Chrome

[Playwright MCP](https://github.com/microsoft/playwright-mcp) gives any MCP-capable agent a real browser:

```json
{
  "mcpServers": {
    "playwright": { "command": "npx", "args": ["@playwright/mcp@latest"] }
  }
}
```

Use a dedicated browser profile, stay logged out of sites you don't want the agent touching, and keep the safety rules in `AGENTS.md` (no CAPTCHAs, no passwords, no IDs).

## Email

This project uses the confirmed dedicated Gmail through a visible persistent Playwright MCP session. See [browser onboarding](browser-onboarding.md) for manual authentication, safe session reuse and official OAuth fallback if Google blocks browser access. Never collect passwords or bypass protections. Existing portal accounts can use another mailbox with user-relayed updates. Sending and sensitive links require specific approval; LinkedIn is manual only.

## Model choice

The workflows are written to be followed by mid-size models, but tailoring and form-filling are judgment-heavy. Use the strongest model you can for `apply`, `prep` and `outreach`; a cheaper one is fine for `inbox` and `status`.
