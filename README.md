# ocskills

Engineering standards packaged as Claude Code skills, so they load when the work calls for them
instead of sitting in every session's context.

Most "best practices" documents are written to be agreed with. These are written to be
**followed**: every rule is imperative, scoped to a trigger ("when you are doing X..."), and
paired with the reason it exists, so an agent can tell when a rule applies and when it
legitimately does not.

- [Install](#install)
- [The skills](#the-skills)
- [How triggering works](#how-triggering-works)
- [`security-check`, step by step](#security-check-step-by-step)
- [`playbook-builder`, and what it asks](#playbook-builder-and-what-it-asks)
- [Auditing what you already shipped](#auditing-what-you-already-shipped)
- [Artifacts in two languages](#artifacts-in-two-languages)
- [Short names](#short-names)
- [Reviewing with these](#reviewing-with-these)
- [Using them without Claude Code](#using-them-without-claude-code)
- [Repository layout](#repository-layout)
- [Conventions in these documents](#conventions-in-these-documents)

## Install

```
/plugin marketplace add omarchouman/ocskills
/plugin install ocskills
```

Nothing else to configure. Each skill declares when it applies and loads itself.

## The skills

| Skill | Triggers on | Covers |
|---|---|---|
| `frontend-practices` | Components, pages, forms, styling, client state | Component boundaries, state placement, effect cleanup, the four async states, forms, accessibility, performance, layout shift, design tokens |
| `backend-practices` | Endpoints, services, handlers, jobs, queues | API contracts and HTTP semantics, boundary validation, error contracts, layering, transactions, idempotency, resilient calls, background work, caching, observability |
| `database-practices` | Migrations, schema, queries, indexes | Types and constraints, indexing, query performance, keyset pagination, lost-update prevention, zero-downtime migrations, backfills, destructive changes |
| `security-check` | Auth, permissions, input, uploads, secrets, PII, and "attack this", "pen test it", "can anyone get in" | Both halves: the defensive standard (authN and sessions, object-level authorization, the injection classes, SSRF, uploads, secrets, headers, audit logging, data protection, supply chain) and the audit that attacks an app against it, proves what it finds, rates it high, medium or low, and reports it branded for the app |
| `git-practices` | Commits, messages, branches, pull requests, rebases | Atomic commits, message form, branching models, history rewriting, merge strategy, force-push safety, PR size and review, repo hygiene, recovery, protection |
| `playbook-builder` | "Codify how we work", "write our standards" | Builds a `CLAUDE.md` for **your** repo as an ordered gate pipeline, from tracked issue to closed loop, plus the standards behind it |
| `interface-craft` | "Looks AI-generated", "polish this screen" | Turns a generated-looking UI into a designed one: the tells, then a direction from the product, then spacing, color, type, copy, layout, detail and motion |
| `remove-slop` | "Audit this", "why is it slow", "is it ready to ship" | Audits an app that already exists: measured performance, payload, missing states, default templates, absent 404 and meta tags, keys in the bundle, mobile |
| `artifact` | "Make an artifact", a report, explainer, walkthrough, guide or checklist to publish | Builds a page carrying the same content in plain English and in Lebanese Arabizi, switched by a toggle in the top right: the bilingual contract, the reading level, the shape of each type, when a diagram earns its place, branding read out of the project it describes, mobile layout, and a script that fails a half-translated page |

The practice skills apply while code is written. `playbook-builder` is the one that makes
this yours. `remove-slop`, `interface-craft` and the audit half of `security-check` run
backwards, over something that already exists: what it does, how it looks, and whether it
holds up to someone trying to get in. `artifact` is the one that produces something to read
rather than something to run.

## How triggering works

**Standards that trigger themselves.** Writing a migration pulls in the migration rules,
including the safe-versus-dangerous operation list that prevents table-locking outages. Touching
auth pulls in object-level authorization. You don't have to remember to ask.

Each skill loads in three stages, so the cost of having it installed stays near zero until it
is needed. Its name and description are always in context, which is what decides whether it
fires. The rules load when it fires. The reference files under `references/` load only when a
rule points at one, which is why a checklist or an attack pass can be long without charging
every session for it.

## `security-check`, step by step

This is the one skill that runs as a procedure rather than as rules you consult, so it is
worth reading in full before you point it at anything.

**It starts by settling who owns the target.** Anything that is not the working tree, a URL, a
hostname, a client's staging environment, needs an explicit yes before a single request goes
out, because unauthorized testing is a criminal offence in most jurisdictions regardless of
intent, and a scan counts as testing. The default it pushes you toward is a local instance:
that removes the authorization question, removes the blast radius, and lets it probe hard
enough to learn something. Production, real users, real money and the project's own
credentials stay off the table, and third-party services run in sandbox mode on test keys.
Anything destructive is asked per probe, and it stops at proof rather than at impact, because
reading one record belonging to another tenant proves the same bug as pulling the table and
does not turn the test into the breach you were hired to prevent.

1. **Recon, which is deterministic and finishes in seconds.** `scripts/recon.py` reads the
   tree offline and answers what every later pass would otherwise rediscover: the stack, the
   routes, which of them mutate state, and where secrets would live if there are any. It also
   settles the mechanical findings outright, among them debug mode left on, a permissive CORS
   header, TLS verification disabled, a weak password hash, SQL built by concatenation, a
   token in `localStorage`, a committed `.env`, a missing lockfile, no dependency audit in CI,
   and a credential still reachable in git history. None of those should cost an agent a turn
   of judgement.

2. **Then the attack passes, one per area.** Identity and sessions, object-level authorization
   and tenancy, input handling, uploads, input that reaches a model, secrets and
   configuration, disclosure and data protection, dependencies, and money and irreversible
   actions. Each pass is written to be handed to a subagent whole, carrying the section of the
   standard that says what correct looks like, what the pass has to establish, and what counts
   as evidence, because a pass that arrives without its rating rules gets rated against
   whatever the agent imagines. A pass that does not apply is skipped and named as skipped: an
   area nobody opened is not an area that held.

3. **Every finding carries evidence, and the evidence carries a tier.** `proved` means a
   request you sent produced a result that should have been impossible, and the finding
   records the request and the response. `read-the-code` means you read the code and believe
   it. Both get reported, and conflating them is what makes an audit unfalsifiable. A high
   finding needs `proved`, which is the single rule separating an attack from a code review
   wearing the word, because a grep for `find(id)` turns up dozens of candidates and only a
   request tells you which of them the router actually exposes.

4. **The proof stays in the repository.** The best form is a failing test marked as an
   expected failure, so the project's check command still passes while the bug is open: it
   names the bug, survives the handover, and gives the fix an exact definition of done. Where
   the project has no test runner it saves a reproduction script with its real output, and
   says in the report that the weaker form was used and why.

5. **Rating happens once, across all passes, against two questions you answer first.** What
   here would hurt most if a stranger read or changed it, and who would want to misuse this
   app. **High** is someone who should not be able to reaching money, private data or another
   person's account, with nothing special required. **Medium** is real damage behind a
   condition: a setting left wrong, an account the attacker must already hold, exact timing, a
   second mistake. **Low** is hardening, where nothing was found that does harm in this app.
   Every finding has to say what the attacker gains; where it cannot, it is a note rather than
   a finding. The same bug found by two passes is one finding, and ratings have to agree with
   each other before the report goes out.

6. **The report is branded for the app, and it is also the state.** `recon.py --brand` pulls
   the product name, the logo and the primary colour out of `package.json`, the manifest, the
   Tailwind or CSS custom properties and the favicon, and asks rather than inventing when it
   finds nothing, because a report carrying the app's own name and mark gets read by the
   people who have to act on it. The markdown copy lands at `docs/security/report.md` with the
   branded HTML beside it. It never calls the app secure: it says what was tested, what was
   found, and what was not, and "Not tested" is a required section rather than an apology.

7. **Then it stops and asks what to fix.** Counts at each level and where the report is, then
   the high and medium findings as a numbered list with one line each on what could happen and
   what it takes, then the low ones by number and title only. Nothing is fixed before you
   choose, because a pass that fixes as it goes produces a report nobody can check and a diff
   nobody chose. A declined high finding is recorded in one line and not argued again: it is
   your risk to carry.

8. **A fix is not done until the probe that proved the finding fails.** The expected-failure
   mark comes off, the suite passes for the right reason, and the report is brought up to
   date. Running the skill again later reads the first four lines of that report, compares the
   commit it covers against `HEAD`, and picks up where it left off instead of starting over.

```
/ocskills:security-check
```

The other half of the same file is the defensive standard, numbered 1 to 11, which the passes
cite and the fixes point back at. That is the half that fires on ordinary feature work, before
there is anything to attack.

## `playbook-builder`, and what it asks

`playbook-builder` writes your repo's `CLAUDE.md` as a **gate pipeline**: numbered gates that
close in order, from opening a tracked issue through triage, design, implementation, review,
and an explicit authority boundary for commits and pull requests, to closing the loop on the
tracker. A gate names a real tool, has an exit condition you can check, and says what happens
when it cannot close, so "you skipped Gate 5" becomes a precise complaint rather than a vague
one.

It reads the repo first and infers what it can, so it asks two or three questions rather than
twenty: a decision earns a question only when the evidence is genuinely silent **and** a wrong
guess is expensive. Everything else arrives as a draft with its assumptions marked, because
people correct a concrete playbook far better than they answer abstract questions about how they
want to work.

The decisions it works through include repository topology, which issue tracker is actually
reachable, branches or a worktree per task, native execution or subagent delegation, whether
plan approval gates implementation, and who may commit and push. Topology comes first, because
separate frontend and backend repositories under one folder look exactly like a monorepo and
behave nothing like one: a task spanning both produces two pull requests that must merge in
order, and neither repo's CI can see the mismatch. Then it asks what no amount of reading
reveals: what "done" means here, which parts of the codebase are dangerous, and what looks
wrong but is deliberate.

Try it with:

> Use playbook-builder to write an engineering playbook for this repo.

## Auditing what you already shipped

`remove-slop` goes the other way from the practice skills: it starts from a running app and
asks what is wrong with it. It runs a deterministic scan first, then up to four read-only
passes over payload, data access, client behaviour and exposure, and returns a ranked list
where every finding carries the command output or the file and line that proves it. A finding
it could not measure is reported as unverified rather than as a defect.

```
/ocskills:remove-slop
```

`interface-craft` is the same shape applied to how a screen looks. It audits for the tells of a
generated interface, derives a direction from the product rather than from a trend, and then
works one layer at a time through spacing, color, type, copy, layout, detail and motion.

## Artifacts in two languages

`artifact` builds a published page that carries the same content twice, in plain English and
in Lebanese Arabizi, with a toggle in the top right. Both languages ship inside the page, so
nothing is translated at runtime and no reader waits. English is what opens first, and the
page remembers the choice after the first switch.

Two decisions do most of the work. The first is that parity covers **every** string a reader
can see, not just the prose: table headers, figure captions, SVG labels, chart axes and alt
text all pair, because a page where the body switches and the labels do not reads as
unfinished rather than as monolingual. The second is that the Arabizi is written as spoken
Lebanese rather than as Modern Standard Arabic in Latin letters. `raye7` and not
`sa-adhhab`. That one rule is the difference between a page that sounds like a person and a
page that is technically readable and socially wrong, and the skill ships the letter table,
the word list and the worked sentence pairs that keep the spelling consistent across pages.

Technical vocabulary deliberately stays in English with the Lebanese article, as `el API` and
`el database`, because that is how the words are actually said and translating them gives the
reader a term they then have to translate back.

**It brands the page from the project it describes.** A second script reads the product name,
the logo, the palette, the type and the radius out of the codebase, from the web manifest, the
Tailwind config, the CSS custom properties and the asset tree, and emits them with the file
each value came from, because three of the probes read configuration as text and a human has
to be able to check them:

```
$ python3 skills/artifact/scripts/brand.py /path/to/project --css
```

Anything it cannot resolve comes back `null` and is named in `missing`, so the skill asks once
and then ships the page neutral rather than guessing. A guessed brand is worse than a plain
one: the reader trusts it, forwards it, and the owner has to correct it.

The judgment that matters is what the brand is allowed to touch. It supplies the accent, the
logo and the type, not the whole palette, because a product's colours are tuned for a
marketing page and applied to a document they produce something nobody can read for ten
minutes. The page keeps its own neutral surface and text ramp. Status and severity colours stay
out of the brand entirely, so a product whose brand is red cannot have red mean "error".

It ships a checker for the failure that is invisible until someone flips the toggle:

```
$ python3 skills/artifact/scripts/check-artifact.py page.html
```

It fails on a string left in one language, an uncovered SVG label or table header, a missing
toggle, an unguarded `localStorage` call, `dir="rtl"` set on Arabizi (which is Latin script
and stays left to right), a missing theme state, a colour written as a literal instead of a
token, a fixed width wide enough to break a phone, an image with no alt, and an unpinned or
off-host CDN script. It is self-tested against a deliberately broken page and a correct one,
the way `recon.py` is.

```
/ocskills:artifact
```

## Short names

Plugin components are namespaced, so `/ocskills:remove-slop` is the full name and the prefix
cannot be dropped from inside a plugin. Personal commands in `~/.claude/commands` are not
namespaced, so a file there gives you a bare slash command. One script writes one per skill:

```bash
./scripts/install-aliases.sh            # /oc-remove-slop, /oc-craft, /oc-security, ...
./scripts/install-aliases.sh me         # /me-remove-slop, and so on
```

The aliases are typing shortcuts and nothing else. Each sets `disable-model-invocation`, so
Claude goes on choosing skills by their own descriptions, which is the mechanism that loads
them at the right moment. An alias that competed with its own skill would be two routes to one
place and one more thing to rank.

Re-running overwrites the files it wrote and leaves anything else alone, so a command you edit
yourself survives.

## Reviewing with these

Every practice skill ships a condensed checklist at
`skills/<name>/references/review-checklist.md`, loaded on demand rather than with the rules.
Useful as a PR template, or handed to a review agent:

> Review this diff against the review checklist in the `backend-practices` skill. Report only
> violations, with file and line.

`security-check` ships the same thing, plus a second group that applies to a finished security
report rather than to a diff, which is the gate a check passes through before it reaches the
owner.

## Using them without Claude Code

Each skill is plain Markdown with a short YAML header. Nothing needs the plugin system.

For **Codex, Cursor, or any agent that reads a project file**, point at the skills you want from
`AGENTS.md` or equivalent:

```markdown
- UI work → ocskills/skills/frontend-practices/SKILL.md
- API work → ocskills/skills/backend-practices/SKILL.md
- Schema, query or migration work → ocskills/skills/database-practices/SKILL.md
- Auth, user input, secrets, PII, or attacking an app → ocskills/skills/security-check/SKILL.md
- Before any commit or pull request → ocskills/skills/git-practices/SKILL.md
- Auditing an app that already exists → ocskills/skills/remove-slop/SKILL.md
- Polishing a screen that looks generated → ocskills/skills/interface-craft/SKILL.md
- Any report, explainer or walkthrough to publish → ocskills/skills/artifact/SKILL.md
```

Or vendor the whole thing:

```bash
git submodule add https://github.com/omarchouman/ocskills.git docs/playbook
```

Prefer this over a `CLAUDE.md` import of all of them: imports load every session whether
relevant or not, which is the cost the skill format exists to avoid.

## Repository layout

```
.claude-plugin/
  plugin.json           plugin manifest and skill registry
  marketplace.json      lets the repo be added as a marketplace directly
skills/
  <name>/
    SKILL.md            the rules; frontmatter description controls triggering
    references/         loaded on demand, not with the rules
    scripts/            deterministic checks a skill runs instead of reasoning about
scripts/
  validate.py           structural checks over this repo, run in CI
  install-aliases.sh    writes the bare slash commands
```

## Conventions in these documents

- **Rules are imperative.** "Return 409 on conflict", not "you might consider 409".
- **Every rule states its cost.** A rule you can't justify is a rule you can't override
  responsibly. Where a rule has a legitimate exception, it says so.
- **Examples are illustrative, not prescriptive.** Snippets appear in whatever language makes the
  point clearest. Translate the idea, not the syntax.
- **"Prefer X" means X unless you can name the reason.** "Never X" means never: the cases where
  it seems necessary are usually a design problem one level up.
- **No rule that a tool could enforce instead.** A linter that cannot be ignored beats a
  document that can. `scripts/validate.py` is where those live, and it runs in CI.

## Contributing

These are opinionated by design. If a rule is wrong, or right only in some contexts, open an
issue with the counter-case. A rule that survives a real counter-example is worth more than one
that was never tested.

## Prior art

`interface-craft` adapts its method, auditing first, deriving a direction from the product
before editing, then fixing one layer at a time, from Damir Sokolovsky's
[unslop](https://github.com/heydamir/unslop), which is licensed CC BY 4.0. The rules, values
and checklists here are written independently and this repository stays MIT. If you want the
design pass with a story video and a much deeper visual reference set, use unslop directly.

`security-check` takes the shape of its audit loop, attack then rate then let the owner choose
then verify, from Hasan Aboul Hasan's
[lwh-security-check](https://github.com/hassancs91/lwh-ai-coding-skills). The passes, the
evidence tiers, the rating rules, the recon script and the standard it audits against are
written here.

## License

MIT. See [LICENSE](LICENSE).
