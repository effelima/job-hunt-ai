# Visible browser and authentication

The project uses the official [Playwright MCP](https://github.com/microsoft/playwright-mcp), pinned to0.0.86. Private runtime configuration is `me/browser/playwright.json`; Codex connects to the local HTTP MCP endpoint configured in `.codex/config.toml`. The existing CLI/workflows remain responsible for facts and tracking. No custom application or mailbox service was added.

## Start and reuse

From this repository, run `make browser` only if the dedicated MCP is not already listening on `http://127.0.0.1:8931/mcp`. The agent can start that command through its shell when authorized, then reconnect the MCP client if needed. Do not launch duplicate servers or browser processes with the same profile. The server binds to loopback only; it is not a remotely published service or an automatically installed daemon. Its version is pinned in the Makefile. Keep the server running while using the browser.

The configuration explicitly sets `browser.launchOptions.headless=false`, `browser.isolated=false` and a dedicated persistent `browser.userDataDir`. On this workstation it reuses the existing workspace-specific MCP profile, preserving cookies/sessions without copying or exporting them. That directory is outside Git and restricted to the owner. Private output is under `me/browser/artifacts/`. On another machine, create/update the private config with an exclusive profile, not the user's general Chrome profile.

Session recording is disabled and automatic snapshots are off. WebMCP page tools are disabled so pages cannot supply additional agent tools. Sensitive URL parameters are redacted as a convenience, not a guarantee. Do not collect raw network logs, cookies, local-storage state, auth codes or credential screenshots. Explicitly inspect only the minimum relevant page content; automatic console output is private but can still contain sensitive URLs and should not be copied into reports.

Codex reads MCP configuration when connecting. An already-loaded old connector can keep its prior settings; reconnect/reload the Playwright MCP through the client's MCP controls or a fresh session after saving configuration. Verify the actual profile/headed process rather than assuming the file took effect. During this onboarding the official HTTP server was called directly with a temporary JSON-RPC client while the old in-session connector was left unused. That temporary client is not a project dependency or durable tool.

## Manual authentication handoff

1. Verify intended platform/domain and registry `me/platforms.md`; reuse authenticated accounts first.
2. On login/password/CAPTCHA/MFA, stop that operation and let the user act directly in the visible window. Never request/type passwords or capture verification codes. Resume only after confirmation.
3. Confirm the intended account with minimal interface evidence. Record platform/account status without cookies, credentials, token-bearing URLs or codes. Sessions can expire, so recheck when needed.
4. Existing portal accounts may use another address. Do not create a duplicate, change its email or ask for access to its mailbox unless explicitly requested. Honor manual user-relayed updates.
5. New registration: check that no account exists; fill validated non-secret information if authorized; user handles authentication/password. Obtain specific approval before creating the account or following a verification link. Explain sender, target domain and effect without showing the secret. Record only status and pending action.

## Gmail

Open `https://mail.google.com/` in this profile and let the user log in. Confirm the dedicated account before reading/classifying. Reversible labels are authorized; deletion is prohibited. Reading a thread may mark it read. Inbox can prepare drafts locally and update the tracker from evidence; sending, sensitive verification links, test starts, scheduling or commitments require specific approval. Filling/uploading to an official ATS may autosave/transmit data there even before final submission; assisted preparation authorization covers only validated data and the selected CV.

If Google denies the login because of browser/automation restrictions, stop. Do not hide automation, change fingerprints, extract another browser's cookies, disable protections or use app passwords as a workaround. Use an available authorized official Gmail OAuth integration, or guide a manual official OAuth setup.

Official fallback: [Gmail API quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python) and [OAuth scopes](https://developers.google.com/workspace/gmail/api/auth/scopes). Requires a Google Cloud project with Gmail API enabled, an OAuth consent screen and desktop OAuth client, plus the user's consent in a normal browser. These have not been created or authorized here because visible login succeeded. Account/consent actions remain manual. Prefer an existing maintained integration over writing a new client.

Request least privilege: `gmail.readonly` for reading; labels can be managed with `gmail.labels`, but applying labels to messages requires `gmail.modify` (which also grants more power). Request only when needed and explain permissions; never use delete despite API capability. Do not request full-mail scope or sending access merely to read/classify. If sending is later enabled through OAuth, `gmail.send` still does not override per-message approval. Store OAuth client configuration/tokens only in private owner-protected storage outside Git; never print them or put them in logs.

## LinkedIn

Actions strictly manual: no browser/tool access inside LinkedIn, profile collection, applications, messages, connections or post interactions. External search indexes and permitted external public references can discover jobs/posts; see workflows/autonomy.md. Prepare CVs, text and known links; user executes actions and reports the result. Configured origin blocks supplement instructions and do not guarantee blocking every subdomain/redirect. Do not test the block by navigating to LinkedIn.

## Pipeline and checks

See [pipeline mapping](pipeline.md), [Daily](../workflows/daily.md), [Inbox](../workflows/inbox.md) and [Apply](../workflows/apply.md). A successful login or autosaved form is not a successful application. Validate persistent settings and session after reconnecting; never restart or close the live browser during manual login, unsaved forms or pending approval just to test persistence.

## Standing application authority

For ordinary external ATS submission use workflows/autonomy.md and the private profile, superseding old per-application approval language. New consent, login/registration, security verification and messages remain human gates, queued without waiting in unattended mode. Never change the authenticated browser transport/profile or restart it merely to apply this policy.

## Runtime recovery

If the MCP process exits or reaches a memory limit, checkpoint first. Check that no process still owns the dedicated profile before restarting the same `make browser` command; never start a competing browser or silently increase limits. Reuse the existing profile rather than exporting sessions. A restart can preserve authentication cookies while losing all form tabs. Verify active account and each draft again, reconstruct only validated fields, and do not repeat any submission with confirmed or uncertain outcome. Saved PDFs/tracker/evidence remain the recovery basis. Do not dump mail, browser storage, credentials or crash memory to diagnose.
