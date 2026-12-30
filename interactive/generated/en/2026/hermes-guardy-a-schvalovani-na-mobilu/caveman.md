# How I let Hermes read my email and write to GitHub: AuthZEN and a passkey on my phone

META
- December 30, 2026. [Full English text](./source.md), machine-translated from the [Czech original](/2026/hermes-guardy-a-schvalovani-na-mobilu/).
- Personal Hermes on Azure. Links pin public releases, not a live inventory. [Previous article](/en/2026/vanocni-tokeny-a-budoucnost-software/).
- Don’t rely on the container or harness hooks. Credentials, policy enforcement and approvals outside the agent. The agent requests an exception; a person approves a bounded operation with a passkey.
- A family-only recipient list is an example, not an enabled send feature. Learning where I bought a lamp is different from getting a password reset link.

## 01 Data and decisions
- [Two paths](./snimky/cesty.svg). For mail, inspect the response. For GitHub, authorize the request; the guard doesn’t carry the commit. Based on [autopilots-on-azure](https://github.com/tkubica12/agent-demos/tree/main/autopilots-on-azure), see [digital coworker](/en/2026/digital-worker-hermes-na-azure/).
- `gmail_read` on local stdio MCP server → Mail Guard HTTP API. [ACA Sandbox egress](https://learn.microsoft.com/azure/container-apps/sandboxes-egress-policies) injects a short-lived managed identity token for the guard. Check audience, caller and role. Same rules for custom Python.
- [Mail Guard as MCP client](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/guard/gmail.py) uses its own identity for a managed MCP server and connection in [Azure Connector Namespace](https://learn.microsoft.com/azure/connector-namespace/connector-namespace-overview) (`Microsoft.Web/connectorGateways`); the connection handles Google OAuth credentials and refresh. IMAP: guard retrieves password from Key Vault, holds it in its own memory, never returns it to Hermes.
- `GH_TOKEN=egress-proxy-injected` is a placeholder. Proxy calls [Agent GitHub Guard v0.3.0](https://github.com/tkubica12/agent-github-guard/tree/v0.3.0) at `/api/egress/github` for `github.com` and `api.github.com`. `Allow` without adding credentials, `Deny`, or `Transform` to set `Authorization`. Webhook unavailable → deny.
- [GitHub App](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/github_guard/github_app.py): managed identity retrieves signing key from Key Vault. Guard signs JWT and requests a scoped [one-hour installation token](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app). Token goes to proxy, not `git`. Guard caches tokens, proxy doesn’t cache decisions (`cacheTtlSeconds: 0`). Revoking a grant ≠ invalidating a GitHub token.

## 02 Search scope
- Fictional task: find the garden pump model from an invoice. Approving each tool call would defeat delegation.
- Last 90 days by default here. Check each delivery date. Older messages need an explicit grant.
- [Page size](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#http-api) with `next_page_token` ≠ [quota](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#quotas). Mass retrieval wastes tokens and exposes mail. Each archive page spends a search. With ten approved, the eleventh needs new approval. Narrow by supplier, keyword or date. Optional daily operation, message and byte quotas.

## 03 Read-only can enable action elsewhere
- [Agent Mail Guard v0.12.0](https://github.com/tkubica12/agent-mail-guard/tree/v0.12.0): one per mailbox. No sending, deleting, moving or marking as read. Withhold recognized reset and sign-in messages, including subject and snippet. An attacker may trigger a reset but usually doesn’t write its template.
- Keep tracking information, try to remove locker PINs and unlock links. Not anonymization or perfect detection. Check alternative bodies and attachment names. HTML → Markdown, no image downloads, keep link text. [Rebuild short snippets from sanitized text](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/guard/service.py); read selected messages separately. An archive grant changes dates only.

## 04 Attachments
- Real case: retrieved an old message with a signed PDF. Only a shortened text preview, no original or signature verification. Access revoked afterwards.
- Search indicates attachments; [read lists IDs](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#attachments); preview selected file. Provider may return more to the guard. [Separate process](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/converter/subprocess_reader.py): preload libraries, restrict RAM and CPU, close descriptors, seccomp, no new files, network or programs. Pipe in document only after isolation, never retry unisolated.
- [Passive PDF view](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/converter/extract.py): `/OpenAction` with `/FitH` may just fit the window. Visible text ≠ full document.
- [One original](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#one-original): disabled here, never available through archive access. Requires complete successful preview, separate approval including SHA-256, consume once before refetch and verification. No retry on same approval.

## 05 Prompt injection
- [Horizon Labs Prompt Injection Guard Small](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#horizon), local ONNX Runtime on CPU. Detection or unavailable enabled detector → block. Negative result does not authorize actions.

## 06 GitHub writes
- Skill = instructions. `git` and `gh` do the work. [Local MCP server](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/mcp_client/github_guard_mcp.py) `github_guard` via stdio → HTTP API: `github_policy`, `github_request_write_access`, `github_check_write_access` for polling and activation, `github_revoke_write_grant`. [Separate roles](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/README.md) for agent, proxy and enrollment.
- [Example](./snimky/github.png): `github_request_write_access(repo="zahrada", duration_hours=1, scope="contents_write", reason="Add the pump model to the README.")`. One approval permits multiple writes for 1–24 hours to one repo, not just README. `contents: write`, `metadata: read`; `contents_and_pr_write` adds `pull_requests: write`.
- [Policy](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/github_guard/policy.py): selected REST methods and paths, no secrets, webhooks or branch rule changes. GraphQL always read-only here. `git-receive-pack` path doesn’t identify files. GitHub enforces branch rules and lack of `workflows`. Existing workflow scripts can still change. Diff approval needs content inspection or review.

## 07 Exceptions
- [One approval service](./snimky/vyjimky.svg), two guards. No automatic escalation from a failed search or push. Explicit request to the relevant guard, local policy check, eligible requests only to Kit. No mail or commits through Kit. Guards independently verify proof and enforce grants.

## 08 On the phone
- [Agent Approval Kit v0.5.0](https://github.com/tkubica12/agent-approval-kit/tree/v0.5.0): [website, API and verification library](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/docs/architecture.md). [Screenshots](./snimky/mobil.png) use the real web UI with fictitious data, not Android dialogs.
- Allowlisted Google address, then issuer and `sub`. [OIDC](https://openid.net/specs/openid-connect-core-1_0.html) authorization code + [PKCE](https://www.rfc-editor.org/rfc/rfc7636), `state`, `nonce`, `openid email`, no Gmail access.
- [Passkey](https://fidoalliance.org/passkeys/) in Chrome on [Android](https://developer.android.com/identity/passkeys): `navigator.credentials.create()`, local verification, possible sync. Second Google sign-in binds key, app, owner and guard challenge via nonce. Kit and guard verify ID token. Guard verifies enrollment and pins first key and credential ID per app. Enrollment ≠ approval.
- [Manifest](https://www.w3.org/TR/appmanifest/), [service worker](https://www.w3.org/TR/service-workers/), PWA. [Push API](https://www.w3.org/TR/push-api/), one browser paired via passkey. [Web Push](https://www.rfc-editor.org/rfc/rfc8030), [encryption](https://www.rfc-editor.org/rfc/rfc8291) and [VAPID](https://www.rfc-editor.org/rfc/rfc8292). Private VAPID key and Google client secret in Key Vault, neither can approve.
- [Worker](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/kit/sw.js): generic notification, encrypted locator, expiry and language. Fragment removed, server rechecks pairing, user and request. No offline approval. Compare chat code or enter eight characters on bookmarked site. Verify parameters and use fresh `navigator.credentials.get()`.
- [Historical access](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#historical-access), [example](./snimky/archiv.png): `gmail_prepare_exception`, `start_date=2022-06-01`, `end_date=2022-07-01` exclusive UTC, `duration_minutes=15`, `max_searches=10`, `max_reads=5`, `max_previews=3`, `user_requested_exception=true` not proof. Reason doesn’t filter by topic. Five minutes to approve. Configured caps here: 60 minutes, 25 searches, 15 reads, 10 previews.
- `gmail_exception_status` returns caller-bound `grant_id`; use `gmail_exception_search`, `gmail_exception_read`, `gmail_exception_attachment_preview`, then `gmail_revoke_exception`. Ordinary access unchanged.

## 09 Verifying approval
- [Flow](./snimky/souhlas.svg): [AuthZEN Authorization API 1.0 Final, January 2026](https://openid.net/specs/authorization-api-1_0-final.html) and experimental [Access Request and Approval Profile, Draft 1, December 18, 2026](https://openid.github.io/authzen/authzen-access-request-approval-profile-1_0.html).
- Guard saves `subject`, `resource`, `action`, `context`, ID and expiry. `POST /access/v1/evaluation` → denial with `context.access_request`. Separate `POST /access/v1/requests` → task. `approved` is not permission. Re-evaluate with `context.approval`, require current allow and [verify proof independently](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/approval_kit/proof.py).
- [WebAuthn Level 3, W3C Recommendation August 2026](https://www.w3.org/TR/webauthn-3/): challenge bound to original request and fresh randomness. Verify signature, pinned key and ID, origin, RP ID and user verification. Consume once; enforce local rules. Kit-specific binding, not a universal AuthZEN requirement. Cannot prove what the user saw. Protect browser, site, DNS and deployment.

## 10 Standards and open questions
- [OAuth](https://www.rfc-editor.org/rfc/rfc6749) delegates Gmail access to the connector, not a specific June grant to Hermes. [MCP](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) doesn’t sanitize mail. [Device Authorization Grant](https://www.rfc-editor.org/rfc/rfc8628) (`az login --use-device-code`) and [CIBA](https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html) are analogies. [RAR](https://www.rfc-editor.org/rfc/rfc9396) inspired typed `authorization_details`, not a Kit-issued OAuth grant.
- AuthZEN discussions: [context binding](https://github.com/openid/authzen/issues/787), [single use](https://github.com/openid/authzen/issues/737). Retrying an evaluation ≠ repeating an operation. Watch [AAuth draft 00, December 6, 2026](https://openid.net/specs/aauth-protocol-1_0.html) on agent identity, signing keys and delegation.

### Azure operations
- [ACA Express](https://learn.microsoft.com/azure/container-apps/express-overview) for guards and Kit, 0–4 replicas. Sweden Central Mail Guard, 1 vCPU, 2 GiB: cold `GET /healthz` 3.69 s. Separate Horizon load + first inference 2.73 s, then ~56 ms. Not an SLA or end-to-end latency.
- Front Door without origin probes or caching. Storage and Key Vault behind enforced NSP, managed identities, Bicep, GitHub Actions OIDC and verified GHCR SHA-256 digest. [Deployment example](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/deploy/README.md).
- [Kit state in Blob Storage](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/kit/store.py). Separate guard state: keys, pending requests, spent approvals, grants and budgets. ETag conditional writes, reread on collision. Local SQLite `BEGIN IMMEDIATE`. Charge before provider call; no refund on failure. Persistence doesn’t extend expiry.
- Takeaway: The less I have to trust my agent, the more work I can entrust to it.
