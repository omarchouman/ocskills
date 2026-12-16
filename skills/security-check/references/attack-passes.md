# Attack passes

One pass per area. Each is written to be handed to a subagent whole: it names the scope, the
section of the standard that says what correct looks like, what the pass has to establish,
and what counts as evidence. A pass that arrives without its rating rules gets rated against
whatever the agent imagines, so paste the block from [rating.md](rating.md) into every brief.

Skip a pass that does not apply to this app, and say in the report that you skipped it and
why. An area nobody opened is not an area that held.

## How to brief a pass

```
Area:      <pass name>
Standard:  security-check §<n>, read it before starting
Target:    <the local instance, or the authorized target>
Establish: <the list from the pass below>
Evidence:  a request and its response for anything rated high; a file and line otherwise
Rules:     <the whole rating block from rating.md, with the user's two answers filled in>
Do not:    fix anything, touch production, use real credentials, or run a destructive probe
           without asking first
Report:    findings worst first, then what held, then what you did not cover
```

The reviewer reads only its brief. Anything it needs that the brief omits, it invents.

## Identity and sessions

**Standard:** `security-check` §2.

Establish that an account cannot be taken over by someone who does not hold its credentials:
that password handling matches `security-check` §2.1, that the login, registration and reset responses do not
reveal which addresses exist, that reset tokens are single-use and expire, that a session id
changes on login and on privilege change, that logout invalidates server-side rather than
only clearing the cookie, and that auth endpoints are rate limited.

**Evidence that proves a finding here:** a second session still authenticated after the
password changed; a reset link that works twice; a response or a timing difference that
separates a known address from an unknown one.

## Object-level authorization and tenancy

**Standard:** `security-check` §3. This pass finds the most damage per hour spent; run it
first when time is short.

Establish, for every route `recon.py` marked as reading or mutating a record, that a request
from an anonymous caller, from a different user, and from a lower-privileged user is each
denied. Establish that identity and role come from the session rather than from the request,
that a whole request body cannot be bound to a model, and that in a multi-tenant app every
query is scoped at a layer a handler cannot forget.

**Evidence that proves a finding here:** one record belonging to another account returned to
a caller who should not see it, with the request and the response recorded. Read it, do not
delete it, and stop at the one record.

## Input handling

**Standard:** `security-check` §4, apart from the upload and model subsections, which
have passes of their own below.

Establish that input is validated at the boundary against a schema rather than checked
downstream, that lengths, ranges, sizes and depths are bounded, that unexpected keys are
rejected, that every query is parameterized and any dynamic identifier is allow-listed, that
output is escaped for the context it lands in, and that a user-supplied URL cannot be used to
make the server fetch something on the attacker's behalf.

**Evidence that proves a finding here:** a request whose response shows the input was
interpreted rather than treated as data, or a query log showing a value arriving as SQL. A
grep that finds string concatenation is `read-the-code` until a request confirms the route
reaches it.

## Uploads

**Standard:** `security-check` §4.6. Skip where the app accepts no files.

Establish that type is determined by sniffing rather than by the extension or the
`Content-Type` header, that size is capped, that the stored name is generated rather than
taken from the client, that a path cannot escape the upload directory, and that uploads are
served from somewhere they cannot execute.

**Evidence that proves a finding here:** a file stored outside the intended directory, or
retrieved from the application origin in a way that would run.

## Input that reaches a model

**Standard:** `security-check` §4.7. Skip where no model is in the request path.

Establish that text arriving from users, documents, web pages or other services is labelled
by provenance before it reaches a prompt, that no action of consequence is taken purely on
how a model read untrusted text, and that a model's output derived from untrusted input
stays untrusted when it is stored or displayed. A preamble telling a model to ignore
embedded instructions is not a control, so a finding here is not answered by adding one.

**Evidence that proves a finding here:** an action taken, or private data returned, because
of content a user supplied.

## Secrets and configuration

**Standard:** `security-check` §5 and `security-check` §6.

`recon.py` has already scanned the working tree and the history. This pass establishes what a
scan cannot: that every suppression has a reason that still holds, that the values found in
the client bundle are genuinely publishable keys rather than server credentials, that secrets
differ per environment and can be rotated without a deploy, that HTTPS is enforced, that
certificate verification is never disabled, and that CORS names its origins rather than
reflecting whatever asked.

**Evidence that proves a finding here:** the secret, redacted, with the file and the commit
that introduced it. A credential in history is high the moment it is or was live, because
deleting the file does not remove it from clones, forks or CI caches, per `git-practices` §8.

## Disclosure and data protection

**Standard:** `security-check` §7 and `security-check` §8.

Establish that an error response carries a code and a request id rather than a stack trace,
query or hostname, that debug mode is off, that logs do not contain credentials, tokens or
personal data, that security events are audited well enough to answer who did what, and that
retention and deletion obligations are actually implemented rather than written down.

**Evidence that proves a finding here:** the response body or the log line, redacted.

## Dependencies

**Standard:** `security-check` §9.

`recon.py` prints the audit command for the stack rather than running it, because an audit
needs the network and recon stays offline. Run it, then establish that a lockfile is
committed, that the audit runs in CI rather than only on a laptop, that every ignored advisory has a stated reason that
still holds, and that an advisory with a known reachable path in this app is rated on that
path rather than on its published score.

**Evidence that proves a finding here:** the advisory, plus the call site in this codebase
that reaches the affected function. An advisory with no reachable path is low, and saying so
is more useful than passing the whole audit output through.

## Money and irreversible actions

**Standard:** `security-check` §3 on authority ceilings, with `backend-practices` §6 on
replay safety. Skip where the app moves no money and takes no irreversible action.

Establish that amounts and prices are decided server-side, that a webhook is verified before
it is trusted, that a retried request cannot charge or refund twice, and that a caller
permitted to take a consequential action has a ceiling on how much of it they may take
before a person decides.

**Evidence that proves a finding here:** a sandbox transaction with an amount the server
should have rejected, or the same action applied twice from one intent. Sandbox keys only,
and never the project's own.

## The finding each pass returns

```json
{
  "id": "F3",
  "area": "Object-level authorization and tenancy",
  "title": "Any signed-in user can read any invoice by id",
  "level": "high",
  "confidence": "proved",
  "gain": "Every invoice in the system, including other companies' totals and addresses",
  "precondition": "Any account. Registration is open",
  "evidence": "GET /api/invoices/8821 as user 42 returned account 7's invoice. Request and response in docs/security/repro/F3.md",
  "proof": "tests/security/test_invoice_scope.py::test_other_account_denied, expected failure",
  "standard": "security-check §3",
  "fix_must": [
    "The query filters by the caller's account, not only by id",
    "A caller from another account receives 404",
    "The test passes with the expected-failure mark removed"
  ]
}
```

`confidence` is `proved` only when a request you sent produced a result that should have been
impossible. Anything else is `read-the-code`, and cannot be rated high.
