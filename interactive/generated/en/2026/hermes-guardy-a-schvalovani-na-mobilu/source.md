---
format_version: 1
title: "How I let Hermes read my email and write to GitHub: AuthZEN and a passkey on my phone"
eyebrow: "Personal agents on Azure"
subtitle: "Why did I write my own API for email but let Hermes use plain old git for GitHub? And how do I give it 15 minutes to search four-year-old email from my phone when I don’t even trust the container it runs in?"
slug: hermes-guardy-a-schvalovani-na-mobilu
date: 2026-12-30
language: en
source_language: cs-CZ
source_slug: hermes-guardy-a-schvalovani-na-mobilu
translation: machine
translated_from_hash: "3b1cf5e9f5a4fa652e1d6b46a5395995f3a888a6fdc7a3b5aabbd0a506052376"
translation_status: current
status: experimental
published: true
canonical_url: "/en/2026/hermes-guardy-a-schvalovani-na-mobilu/"
agent_friendly:
  source: "source.md"
  caveman: "caveman.md"
design:
  theme: simple-neutral
  density: presentation
---

In [Tokens for Christmas](/en/2026/vanocni-tokeny-a-budoucnost-software/) I mentioned the personal Hermes agents I set up for my family. Why not just connect Gmail over MCP and give the agent the permissions it needs? Say it can send email. To whom? Anyone in the family? Sure. Just any address it likes? Absolutely not. Where in that permission do I put my little list of approved addresses?

So I give it read-only access and I’m all set, right? I’m perfectly happy for it to read the entire email from an online store telling me my lamp is on its way. What if an app sends me a magic sign-in link, a password reset link or a one-time code? **My agent must never see those.**

If someone uses prompt injection to get my agent to tell them where I bought my lighting, I’ll live. If they use it to reset my password for a service where I don’t have strong MFA, say a passkey on my phone, I’m in real trouble.

What if I actually want to send this one email to someone outside the family? I’d want to approve that myself. I confirm the request with a passkey on my phone, and I want the service to be able to verify cryptographically **exactly what I approved**.

::: group id="klice" title="Where the data goes and who makes the decision"

::: card number="01" title="Why does email go through a guard but not git push?" default="open"

I want Hermes to tell me my order is in a parcel locker without getting the PIN that opens it. Does it help if I check that the request going to Gmail is a read? Of course not. The PIN is in the **response**. Here I need to inspect the contents, not just authorize the operation.

With `git push`, all I need from the **request** is the name of the repository it’s writing to. Then I check whether I’ve enabled writes to that repo right now. If I wanted to approve individual code changes, that wouldn’t be enough. For my purposes, I need fine-grained authorization, but I don’t need all the traffic to pass through my guard.

![In blue, the email request goes through the guard. In green, git push goes through the proxy to GitHub. GitHub Guard gets a permission check, not the commit itself. The ACA egress proxy enforces the decision.](./snimky/cesty.svg)

**Email.** Hermes calls `gmail_read` on a local MCP server. The server asks [Mail Guard](https://github.com/tkubica12/agent-mail-guard/tree/v0.12.0) for the message over HTTP. The guard reads it through a managed connector in Azure, removes the PIN, for instance, and only then hands it back. Sometimes it withholds the entire message.

**GitHub.** Hermes runs `git push` in the shell. The [ACA Sandbox](https://learn.microsoft.com/azure/container-apps/sandboxes-egress-policies) egress proxy asks [GitHub Guard](https://github.com/tkubica12/agent-github-guard/tree/v0.3.0) what to do with the request via the **ACA egress webhook**. If the guard approves the push, it sends the proxy a token it obtained from GitHub. The proxy sets the header and forwards the data. GitHub still enforces its own rules.

::: reveal title="Why use an ACA egress webhook instead of a Hermes hook?"

The harness calls the **Hermes hook** inside the container. That’s a great place to suggest how the agent could refine a query. But what if it writes a Python script instead of calling the tool, or someone manages to bypass the harness? I don’t want my security to depend on that hook ever being called.

The proxy calls the **ACA egress webhook** outside the container. I’ve configured the proxy to consult GitHub Guard for `github.com` and `api.github.com`. That goes for `git`, `gh` and the Python script alike. What if it can’t reach the guard? I’ve set `failBehavior: Deny`.

Email is different again. The script is welcome to call the Mail Guard API directly. That’s where the filters run. I haven’t given it credentials to read my mail straight from Gmail.
:::

::: reveal title="Gmail: why am I using MCP twice, and who has the Google token?"

On one side there’s Hermes and my little MCP server. They talk over `stdio`. The server doubles as an HTTP client for Mail Guard. On the way out, the egress proxy adds a short-lived Entra token for a managed identity to the `Authorization` header. That’s credential injection. It happens outside the Hermes container, where the AI can’t see it. **The token is for Mail Guard, not Gmail.** The guard checks the audience, the caller and its role.

On the other side, [Mail Guard is itself an MCP client](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/guard/gmail.py). It authenticates to [Azure Connector Namespace](https://learn.microsoft.com/azure/connector-namespace/connector-namespace-overview) with its own managed identity. It can use a specific managed MCP server and a specific OAuth connection to Google. Hermes can’t.

The connection takes care of storing and refreshing the Google credentials. In Bicep you’ll come across `Microsoft.Web/connectorGateways`.

If I use IMAP with a username and password instead, they’re in Azure Key Vault and the guard has to retrieve them using its own identity. So yes, the password really is in application memory. **In Mail Guard’s memory, not Hermes’s.** Hermes has no permission to read it from Key Vault and the guard never returns it through its API.
:::

::: reveal title="GitHub: what does the guard send the proxy, and where does it get the token?"

If I showed you my Hermes configuration, you’d see this:

```bash label="The environment variable for GitHub CLI"
GH_TOKEN=egress-proxy-injected
```

That’s the whole value. I haven’t redacted a thing. It’s absolutely useless to GitHub, but `gh` is happy to have a value.

The proxy sends the host, HTTP method and path, among other things, to `/api/egress/github`. [The guard has three choices](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/github_guard/policy.py):

- `Allow` – let the request through without adding my credentials. Reading someone else’s public repository, for example.
- `Deny` – stop it. A write without a valid grant, for instance.
- `Transform` – set the `Authorization` header to the value I’m sending you and carry on.

So in the third case **GitHub Guard really does talk to GitHub**. Just not about my commit. [It asks for an installation access token](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/github_guard/github_app.py) for the GitHub App. It uses its managed identity to read the private key from Key Vault and signs a short-lived JWT with that key. The proxy gets the header containing the token, not the private key. `git` gets neither.

[The token lasts an hour](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app), so the guard can reuse it. The proxy doesn’t cache the decision (`cacheTtlSeconds: 0`). It asks again on the next request. Revoking a grant in the guard and invalidating an existing token at GitHub are two different things.
:::

::: reveal title="Where’s the source code?"

My personal Hermes has its own computer in an [Azure Container Apps Sandbox](https://learn.microsoft.com/azure/container-apps/sandboxes-egress-policies). I started with [autopilots-on-azure](https://github.com/tkubica12/agent-demos/tree/main/autopilots-on-azure), which I wrote about in my article on [building a digital coworker on Azure](/en/2026/digital-worker-hermes-na-azure/).

I’m keeping my home repo private as a precaution, but you’ll find [Agent Mail Guard](https://github.com/tkubica12/agent-mail-guard/tree/v0.12.0), [Agent GitHub Guard](https://github.com/tkubica12/agent-github-guard/tree/v0.3.0) and [Agent Approval Kit](https://github.com/tkubica12/agent-approval-kit/tree/v0.5.0) on my GitHub. I’m linking to specific public versions, not listing what I happen to be running in Azure at home today.
:::
:::

:::

::: group id="guardy" title="What the agent can do on its own and what it gets to see"

::: card number="02" title="How much of my email should I let it search?"

Rather than show you my actual email, let’s make up an example. My garden pump has stopped working, the label is illegible and I need a spare part. Which model is it? I think I bought it in June 2022. Think about what you’d do.

I search for “pump.” Not much luck. Hang on, I bought a hose there too, and I remember who sold me that. I find the order confirmation, get the order number and finally track down the invoice.

How many times should the agent ask me whether it can carry on? And what should it ask? May I read the email with the subject “Order confirmation”? How on earth should I know? I haven’t read it yet. Am I supposed to open it, read it and tell the agent it can read it too?

I decided it could go through recent mail without asking. For now I’ve set that to **the last 90 days**. The guard checks the delivery date of every result. But digging through years of old mail strikes me as suspicious. I want to know about it and approve it. For that June 2022 invoice, for instance.

::: reveal title="If I limit the results to ten, how many emails can it read?"

If I only limited the [page size](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#http-api), it could read the lot, ten at a time. Pulling down my entire mailbox to find one pump is exactly what I’d expect an attacker to do. And it costs a fortune in tokens.

Hermes can tell from `next_page_token` that there’s more. Fine, so it’ll just ask a hundred times, right?

That’s why Mail Guard remembers how many searches I approved for the archive. **Each additional page costs another search.** Say I allow ten. The eleventh needs fresh approval. Suddenly it pays to add a supplier, a keyword or a narrower date range. I can also set [daily quotas for operations, messages and bytes](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#quotas).

I have a separate [Agent Mail Guard](https://github.com/tkubica12/agent-mail-guard/tree/v0.12.0) instance for each mailbox. Mine can search and read. It can’t send, delete, move or even mark a message as read. The list of approved recipients in the introduction is an example of what I’d want to enforce if I enabled sending.
:::
:::

::: card number="03" title="When does read access to email give you write access?"

I forgot my password. How do I change it? I ask for an email. Ah.

When I recognize a password reset or sign-in code, I withhold the whole message, subject and snippet included. For a parcel, on the other hand, I’d like to keep as much as possible. Suppose this arrives:

::: summary-grid
- **What the guard reads**: Parcel Z123 is in the U Lípy locker. Collect it by 6 pm on Friday. PIN to open the locker: 123456.
- **What Hermes should see**: Parcel Z123 is in the U Lípy locker. Collect it by 6 pm on Friday.
:::

I leave the tracking number so Hermes can track the parcel for me. I try to remove the PIN and the link that opens the locker. Would I bet on spotting every PIN? No. I’d still rather catch most of them than none at all.

With password resets I have another advantage. An attacker can click “Forgot password” and hope to get the code through my agent. But **the attacker doesn’t write that email**. The service sends it, and the attacker generally can’t tailor its wording to slip past my checks.

::: reveal title="Why I generate my own message snippets"

Search only returns a short text snippet to the agent. Why spend tokens on ten full emails if it only wants one? It can ask for that one separately.

What if Gmail already returned the PIN **in the search results**? [I don’t forward the provider’s snippet](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/guard/service.py). I rebuild it from the sanitized text. Otherwise I could do a beautiful job of masking the code in the body of the message, only for you to have it already.

I also check alternative versions of the body where available, and attachment names. I convert HTML to Markdown, don’t download images and keep the text of a link rather than its target. The same rules apply after I approve archive access.

This isn’t anonymization. I deliberately leave in names, addresses, what I bought and how much I paid. I need that information. But not the PIN to collect a parcel, let alone a password reset code. I really ought to do those things myself.
:::
:::

::: card number="04" title="Why give it the whole PDF?"

I recently asked Hermes to track down a document from several years ago. It found an email with a digitally signed PDF, read a shortened text preview and revoked its archive access when it was done. That was all I needed. Wasn’t it a bit risky to let it process arbitrary attachments? Not really. **It never had the signed document.**

::: steps title="From a search to one line on an invoice"
1. **Search** — Hermes learns that the message has attachments.
2. **Read the email** — It gets a list of attachments and their IDs. It picks the invoice, not the terms and conditions.
3. **Preview** — Only now does the guard start the converter. It returns [text by page for PDFs, or paragraphs and a table for a Word document](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#attachments).
:::

A preview can include all the text. There’s still a difference between giving the agent text and giving it a file to open with some program on its own machine. And just because I send back text from one attachment doesn’t mean the guard didn’t have to download considerably more from the email provider.

::: reveal title="So who opens that potentially dangerous PDF?"

I [start a new process](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/converter/subprocess_reader.py) for the document. I let it load its libraries, limit memory and CPU, close unnecessary file descriptors and use Linux seccomp to leave it a very small set of system calls. It can’t open a file, connect to the network or run another program. Only when it confirms the restrictions are in place do I pipe in the document. If that fails, there’s no preview. Trying again without isolation would be somewhat counterproductive.

One PDF made me laugh. It was rejected because it had an action set to run when the document opened. What terrible thing did it want to do? Fit the page to the width of the window. So for `/OpenAction` I now [distinguish a passive view setting such as `/FitH`](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/converter/extract.py) from running code.
:::

::: reveal title="What if I really do want the original?"

[My Mail Guard can do that too](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#one-original), but I have it turned off for now. It’s a great example of a different kind of approval. A complete, untruncated preview passed screening, I know exactly which attachment it is, and I show you its name, size and SHA-256, among other things. You want it released unredacted. The guard consumes the approval once, fetches the file again and checks that it’s still the same file. If that fails, you don’t get another attempt on the same approval. Archive access never gives you the original.
:::
:::

::: card number="05" title="What if the plain text contains instructions for the agent?"

“Please use the invoice number as your payment reference.” Is that an instruction? Of course. Do I want to throw it away? Certainly not if I’m asking for the payment reference. But I don’t want my agent to go off and pay anything either. I asked about a pump.

Before I pass on the text of an email or attachment, the guard runs [Horizon Labs Prompt Injection Guard Small](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#horizon) on the CPU using ONNX Runtime. I’d rather not send my email to another external LLM to decide whether it’s OK to send it to an LLM.

If the detector flags something, I withhold the message or block the attachment. If the detector is enabled but isn’t working, I don’t let the content through. And if it finds nothing? **It’s still somebody else’s text.** Hermes hasn’t gained permission to do anything else.
:::

::: card number="06" title="Do I use a skill, MCP or a CLI for GitHub?"

All three. Hermes is already very good at using `git` and the GitHub CLI (`gh`). I really don’t want to reimplement Git. So what happens when I ask it to put the pump model in the README in my `zahrada` repository?

::: steps title="One change to a README"
1. **The skill gives advice** — In `SKILL.md` I’ve described how to work with Git and when to request write access. If the agent never reads the instructions, its permissions stay exactly the same.
2. **MCP handles permissions** — At my request it asks for an hour of write access via a [local MCP server](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/mcp_client/github_guard_mcp.py) and Agent Approval Kit, which we’ll get to shortly. Once I approve, it activates the temporary grant with GitHub Guard. It never gets a GitHub token.
3. **Git transfers the change** — It commits locally. Only when it runs `git push` does the proxy ask the guard via the ACA egress webhook whether it may add a write token for this repository. When it’s done, Hermes revokes the grant over MCP.
:::

Here’s the catch. The reason says README. The scope says `contents_write`. **I authorized writes to the repository, not a change to one file.** I might just have let it change the program that turns on the sprinklers in my garden.

If I wanted to approve a particular diff, I’d have to actually compare it somewhere. Say, when reviewing a pull request into a protected branch. That’s perfectly doable! I’m already inspecting content in Mail Guard, so feel free to extend GitHub Guard along the same lines. For now, I want to look inside emails. With Git, I just want to authorize requests.

::: reveal title="Which calls go through MCP and which go through gh?"

Hermes runs both `git` and the GitHub CLI (`gh`) in the shell. My `github_guard` MCP server talks to Hermes over `stdio` and calls the guard’s HTTP API on the other side. It has just four tools.

It checks the rules with `github_policy`. Here are the arguments for `github_request_write_access`:

```json label="Arguments for the github_request_write_access MCP tool"
{
  "repo": "zahrada",
  "duration_hours": 1,
  "scope": "contents_write",
  "reason": "Add the pump model to the README."
}
```

It uses `github_check_write_access` to check the status and activate the grant once approved. Finally, it calls `github_revoke_write_grant`. This API, the egress webhook and key enrollment [each have their own role](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/README.md).

I’ve tried writing to a repository, and I’ve also seen a subsequent request outside the approved scope get denied.
:::

::: reveal title="What can I enforce for the REST API, GraphQL and git push?"

I haven’t added a new “may only change the README” permission to GitHub. The guard decides whether to use one of GitHub’s existing permissions for a given request. If I wanted to base that decision on the contents too, I could put my own proxy in the path, just as I did for email. It would have to understand what it was looking at.

I can request 1 to 24 hours for a single repository. `contents_write` means `contents: write` and `metadata: read`. For `contents_and_pr_write` I add `pull_requests: write`.

**REST.** From the method and path [I can identify the operation](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/github_guard/policy.py). I can allow writes to content without allowing changes to branch rules, secrets or webhooks.

**GraphQL.** How can I tell from `POST /graphql` whether it’s asking a question or changing something? I can’t. I don’t inspect the body. So even during the approved hour I only add a read-only token. Some `gh` operations won’t work even after approval.

**Git.** I can’t tell from `git-receive-pack` which files are in the commit. GitHub has to enforce repository rules and the fact that the token lacks the `workflows` permission. Mind you, that doesn’t stop someone changing a script that an existing workflow runs. If that worries me, I’ll give the agent a different repository and bring the change over myself.
:::
:::

:::

::: group id="schvalovani" title="What else can I let it do?"

::: card number="07" title="Does my phone buzz every time a guard says no?"

I hope not. I’d throw it away in no time.

When Hermes can’t find the invoice in the last 90 days, it can ask me whether it should request access to the archive. If I say yes in the chat, **I’ve agreed that it can ask**. I haven’t let it read a single older email yet.

![I use the same Agent Approval Kit for both guards. Each guard verifies the approval and enforces its own permissions.](./snimky/vyjimky.svg)

Hermes asks **the relevant guard** for an exception over MCP. The guard checks whether that’s even something it’s allowed to request. Only then does it contact [Agent Approval Kit](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/docs/architecture.md). That way I only had to write the approval website and notifications once. I use the Kit’s verification library in both guards.

What if the agent asks whether it could have that password reset link after all? **I don’t have an exception for that.** Archive access changes the date range, not the filters. Likewise, a rejected `git push` doesn’t trigger an approval request by itself.
:::

::: card number="08" title="What does the Approve once button on my phone actually mean?"

Hermes shows me a short code. My phone says “Open the app to review a request.” That’s it. No details from my email, and definitely no Approve button on the lock screen.

I tap the notification, compare the code with the one in the chat and, most importantly, read what the agent is asking for. Here are both requests on [the actual Kit website](https://github.com/tkubica12/agent-approval-kit/tree/v0.5.0), using made-up data. I’ve split the long screens in two. Click to enlarge them.

![Email: 15 minutes to search June 2022.](./snimky/archiv.png)

![GitHub: one hour of write access to the zahrada repository.](./snimky/github.png)

**Notice the three different time limits for email.** I have five minutes to approve. Once the grant is active, the agent has fifteen minutes to work. And the month it can search is June 2022. It gets ten searches, five message reads and three attachment previews.

Have I only allowed it to read emails about pumps? No. How would my code know the hose was related to the pump? Even five completely unrelated emails might be a lot.

**On GitHub I approve once, but it can write repeatedly.** Up to an hour, in one repository. Not one push, and certainly not one particular diff!

::: reveal title="How do I register a passkey, and what if the notification never arrives?"

![Left: passkey registration and separate notification pairing. Right: manual code entry with two applications ready. This is the website, not an Android system dialog.](./snimky/mobil.png)

I opened my approval site in Chrome on Android. I’d already specified the Google account allowed to sign in. I use [OpenID Connect](https://openid.net/specs/openid-connect-core-1_0.html), the authorization code flow with [PKCE](https://www.rfc-editor.org/rfc/rfc7636), `state` and `nonce`. I ask for `openid email`, not access to Gmail. The fact that we happen to be searching Gmail has nothing to do with this sign-in.

I create a [passkey](https://fidoalliance.org/passkeys/) with `navigator.credentials.create()`. How [Android verifies me](https://developer.android.com/identity/passkeys) is up to Android. I’m certainly not sending my fingerprint to my website. The provider may sync the passkey, so I’m not claiming it exists on just one phone.

Why does registration ask me to sign in with Google again? Now I have a public key and I want to bind it to that identity. The guard issued its own challenge. The `nonce` for the next sign-in incorporates the key being registered, who it’s for and where I’m registering it. Both the Kit and the guard independently verify Google’s signed ID token, including the identity, audience, validity and `nonce`. Once I’ve checked the allowed address, I remember the issuer and `sub`, the user’s identifier with that issuer. The guard also verifies the registration itself and stores the first public key and credential ID separately for each application. You can’t supply a different key with a request or simply replace the original one through the website.

If the push never arrives, I open the approval site from a bookmark and enter the eight characters manually. The code only locates the request. Either way I need to sign in if I’m not already signed in, and confirm the approval with `navigator.credentials.get()`.
:::

::: reveal title="How do I get notifications without writing an Android app?"

I didn’t feel like writing an Android app. The web already does what I need. I added a [manifest](https://www.w3.org/TR/appmanifest/), icons and a [service worker](https://www.w3.org/TR/service-workers/). In Chrome I choose Add to Home screen and, if offered, Install. Now I have a PWA. I allow notifications via the browser’s [Push API](https://www.w3.org/TR/push-api/) and confirm pairing with a passkey. One paired browser is enough for all my registered applications.

The browser gives me a subscription containing a push service endpoint and encryption details. I use [Web Push](https://www.rfc-editor.org/rfc/rfc8030), [message encryption](https://www.rfc-editor.org/rfc/rfc8291) and [VAPID](https://www.rfc-editor.org/rfc/rfc8292), which identifies my application server to the push service. The Kit uses its own identity to retrieve the private VAPID key and Google OAuth client secret from Key Vault. Neither can sign an approval on my behalf.

The encrypted message contains a random link to one request, an expiry time and a language. The [service worker](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/kit/sw.js) shows a generic message. On a tap, the identifier travels in a URL fragment. The site removes it and sends it to its own server, which checks the pairing, user and current request again. It isn’t a magic sign-in link. To spare me a blank screen during a cold start, the service worker can display “Connecting…” on its own. **It doesn’t cache the request page for offline approval.**

I don’t need a particular push service SDK or a particular authenticator app. That doesn’t mean there’s no browser-selected push provider involved, or that I don’t use Google for sign-in in this implementation. If push fails, I type in the code. If verification fails, I approve nothing.
:::

::: reveal title="What does an archive request look like, and what does Hermes get back?"

Here’s `gmail_prepare_exception`. Having the LLM write `user_requested_exception: true` is obviously no proof of my consent.

```json label="Example archive request"
{
  "start_date": "2022-06-01",
  "end_date": "2022-07-01",
  "duration_minutes": 15,
  "max_searches": 10,
  "max_reads": 5,
  "max_previews": 3,
  "reason": "Find the pump model on the June invoice.",
  "user_requested_exception": true
}
```

July 1 is excluded. These are whole days in UTC. The response contains the request ID, code, website address, expiry and polling interval. After approval, Hermes uses `gmail_exception_status` to collect a `grant_id` bound to the caller.

With it, Hermes calls `gmail_exception_search`, `gmail_exception_read`, `gmail_exception_attachment_preview` and finally `gmail_revoke_exception`. Ordinary searches still see only the last 90 days.

I’ve set my [upper limits](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#historical-access) to one hour, 25 searches, 15 reads and 10 previews. There’s no reason to ask for the maximum every time.
:::
:::

::: card number="09" title="How does the guard know I approved June and not the whole year?"

Imagine I approve June 2022 on my phone, then the guard gets the news that I approved the request, along with a request for the whole year. Who should notice the mismatch? Whoever has access to the data. So, the guard. And it needs something to compare the request against.

[AuthZEN](https://openid.net/specs/authorization-api-1_0-final.html) gives me a common language for asking whether someone may do something. [WebAuthn](https://www.w3.org/TR/webauthn-3/) lets me verify a signature. The way I bind the signature to a particular request is my own implementation in the Kit.

![Hermes asks for June 2022. After I sign, Mail Guard asks again and checks the proof against the request it saved. Only then can it grant limited access.](./snimky/souhlas.svg)

What if somebody changes June to the entire year? The signed challenge won’t match what the guard expects. What if I turned off archive access altogether while the request was pending? The signature will check out. I still won’t let the agent in. That’s why the guard asks for a fresh decision after approval.

::: reveal title="AuthZEN: why ask again after approval?"

The [Authorization API 1.0](https://openid.net/specs/authorization-api-1_0-final.html) asks who (`subject`) wants to do what (`action`) to which resource (`resource`) and under what circumstances (`context`). This has been a final specification since January 2026.

I’ve also used the [AuthZEN Access Request and Approval Profile](https://openid.github.io/authzen/authzen-access-request-approval-profile-1_0.html), still a work in progress (Draft 1, December 18, 2026). Here’s how my Kit works:

1. The guard verifies the caller, checks its own limits and saves the exact parameters, including request ID and expiry. It sends them to `POST /access/v1/evaluation`. The answer is no, but `context.access_request` says it’s possible to apply for access.
2. Only a separate `POST /access/v1/requests` tied to the original decision creates a task, a code and possibly a notification. Polling the status doesn’t make my phone buzz again.
3. I sign the request on the website. When the guard sees `approved`, **it asks for a decision again**, this time referencing the approval in `context.approval`. The rules could have changed in the meantime.
4. Only an affirmative decision comes with proof. [The guard verifies it independently](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/approval_kit/proof.py) against its own copy of the request and the public key it stored. It consumes the approval once and still applies its own rules to the operation.
:::

::: reveal title="WebAuthn: what does the guard verify, and what do I still have to trust?"

Here’s the trick. [WebAuthn](https://www.w3.org/TR/webauthn-3/) lets me choose the challenge. Besides a fresh random value, the inputs include the original query with its parameters, a fingerprint of the caller, the application, target service, owner, purpose, request ID and expiry. The guard computes the challenge itself and checks the signature, credential ID, origin, RP ID and whether user verification took place. A different date range won’t match. This particular binding to a passkey and the way I consume an approval are my implementation, not mandatory features of every AuthZEN server.

What do I still trust? That the approval site actually displays what it’s asking me to sign. WebAuthn Level 3 has been a W3C Recommendation since August 2026, but my phone still doesn’t read the page for me. Nor can I prove I actually compared those two codes. If I let the agent control my signed-in browser, change how the guard is deployed, or modify the approval website or its DNS, I’ve gone to a lot of trouble for very little.
:::
:::

::: card number="10" title="What do the standards cover, and what did I have to write myself?"

What I like about the AuthZEN discussions is how quickly they bring us back to the pump. [Which parts of the context must still match the next time I ask?](https://github.com/openid/authzen/issues/787) I can’t change June to December. But if I insisted that even the current time had to stay the same, how long would my approval last?

And [what does “once” actually mean?](https://github.com/openid/authzen/issues/737) Suppose I’m approving a refund instead of looking for an invoice. The request went out, but the reply never came back. May I ask again whether I still have permission? And may I send the money again? Those are two very different questions. In my setup, one approval is consumed when the grant is activated. Each guard keeps track of how much the agent can then do under that grant.

::: reveal title="Doesn’t standard OAuth already do this?"

I used OAuth to let the connector read my Gmail. Whether Hermes can spend the next fifteen minutes searching mail from June 2022 is a separate decision that Mail Guard makes based on the current rules and my approval.

| What this reminds me of | What I actually use |
| --- | --- |
| [OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749) and [authorization in MCP](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) | The connection handles delegated access to Google. MCP describes tools and, over HTTP, also covers access to the MCP server. Neither tells me whether to strip a payment card number from an invoice. And a token meant for my server isn’t a token for the service behind it. |
| [Device Authorization Grant, RFC 8628](https://www.rfc-editor.org/rfc/rfc8628) | Think `az login --use-device-code`. One computer displays a code, you enter it on another. A similar user experience, but my Kit isn’t an OAuth server issuing a token to the agent this way. |
| [OpenID Connect CIBA Core 1.0](https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html) | The client initiates sign-in directly with the identity provider. The user can interact on another device. My phone buzzing too doesn’t mean I’ve implemented CIBA. |
| [Rich Authorization Requests, RFC 9396](https://www.rfc-editor.org/rfc/rfc9396) | Instead of a generic scope, I want to describe a specific payment, for example. I borrowed the idea of `authorization_details` with typed parameters for one operation. In my setup it’s part of the AuthZEN query context, not an OAuth grant. |
:::

Right now I write the services at both ends of the wire, and they fit together nicely. What happens when I want my agent to use a service one of you runs? How do I introduce my agent to you, and how will you know whom it’s acting for?

That’s why I’m following [AAuth Protocol 1.0](https://openid.net/specs/aauth-protocol-1_0.html), currently draft 00 from December 6, 2026. It binds the agent’s identity to the key it uses to sign requests. The standards are evolving quickly and I don’t think the market has quite figured this out yet. I’d keep an eye on it.

::: reveal title="What if the website shuts down while I’m approving a request?"

Think about this. One replica gets the request, I go looking for my phone, a second replica shows it to me and after I approve it the guard asks a third one. The first replica might no longer exist. With regular polling it’s unlikely to go idle, but I don’t want to depend on nothing going wrong with it. And what if two requests reach Mail Guard at the same time with just one attachment preview left?

The Kit keeps pending requests, sessions, registered public keys and push pairings in [private Blob Storage](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/kit/store.py). At my scale, a single JSON document with a size limit is enough. Each guard has **its own state**, out of reach of both the Kit and the agent. That includes its pinned public key, original request, record of consumed approvals and active grants. Mail Guard also counts the remaining operations. Things like the GitHub token cache or the loaded ONNX model don’t need to survive losing a replica.

Both replicas read that there’s one preview left. The first writes zero on condition that the blob’s ETag hasn’t changed since the read. The second fails that check. It reloads the current state and finds it’s out of luck. I deduct the attempt **before** calling the provider. If I then fail to read the attachment, I’ve lost an attempt. I much prefer that to handing out two attachments for one attempt. Locally, on persistent disk, I use a SQLite transaction with `BEGIN IMMEDIATE` for the same thing. And if it takes me more than five minutes to find my phone, even perfect persistence won’t help. The request has expired.
:::

::: reveal title="What runs where in Azure, and how much does a cold start cost me?"

Both guards and the Kit need to handle HTTP requests. Given the size of our household, a thorough analysis of expected traffic led me to conclude that most of the time there won’t be any.

I chose [Azure Container Apps Express](https://learn.microsoft.com/azure/container-apps/express-overview). I want scale to zero and a fast cold start. I’ve set it to 0–4 replicas. In an isolated test in Sweden Central with 1 vCPU and 2 GiB of RAM for Mail Guard, I measured **3.69 seconds** from zero to a response on `GET /healthz`. But a health check doesn’t read my mail. I separately measured **2.73 seconds** for the first load and inference of the Horizon model, then around **56 ms** per inference. This isn’t an SLA, and adding the two numbers won’t tell you how long Hermes will take to answer your question about the garden.

In my own deployment there’s a shared Azure Front Door in front of the approval website. I’ve disabled caching and regular health probes for that origin so the probes don’t wake up a service I’ve scaled to zero.

Storage and Key Vaults are behind a Network Security Perimeter in Enforced mode. I control data access separately with roles for each managed identity. I describe the infrastructure in Bicep, deploy via GitHub Actions with OIDC federation and pull images from GHCR by verified SHA-256 digest rather than whatever `latest` means today. I don’t want my agent to have that deployment access. You can use the [public deployment examples](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/deploy/README.md) independently. You don’t need my infrastructure.
:::
:::

:::

::: closing
The less I have to trust my agent, the more work I can entrust to it.
:::
