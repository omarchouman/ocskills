# ocskills

Engineering standards packaged as Claude Code skills, so they load when the work calls for them
instead of sitting in every session's context.

Most "best practices" documents are written to be agreed with. These are written to be
**followed**: every rule is imperative, scoped to a trigger ("when you are doing X..."), and
paired with the reason it exists, so an agent can tell when a rule applies and when it
legitimately does not.

## Install

```
/plugin marketplace add omarchouman/ocskills
/plugin install ocskills
```

Nothing else to configure. Each skill declares when it applies and loads itself.

## What's in it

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

The practice skills apply while code is written. `playbook-builder` is the one that makes
this yours. `remove-slop`, `interface-craft` and the audit half of `security-check` run
backwards, over something that already exists: what it does, how it looks, and whether it
holds up to someone trying to get in.

## Two things this gives you

**Standards that trigger themselves.** Writing a migration pulls in the migration rules,
including the safe-versus-dangerous operation list that prevents table-locking outages. Touching
auth pulls in object-level authorization. You don't have to remember to ask.

**A way to capture your own conventions.** `playbook-builder` writes your repo's `CLAUDE.md` as
a **gate pipeline**: numbered gates that close in order, from opening a tracked issue through
triage, design, implementation, review, and an explicit authority boundary for commits and pull
requests, to closing the loop on the tracker. A gate names a real tool, has an exit condition
you can check, and says what happens when it cannot close, so "you skipped Gate 5" becomes a
precise complaint rather than a vague one.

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
order, and neither repo's CI can see the mismatch. Then it asks what no amount of reading reveals: what "done" means here, which parts of
the codebase are dangerous, and what looks wrong but is deliberate.

Try it with:

> Use playbook-builder to write an engineering playbook for this repo.

**Auditing what you already shipped.** `remove-slop` goes the other way: it starts from a
running app and asks what is wrong with it. It runs a deterministic scan first, then up to four
read-only passes over payload, data access, client behaviour and exposure, and returns a ranked
list where every finding carries the command output or the file and line that proves it. A
finding it could not measure is reported as unverified rather than as a defect.

> /ocskills:remove-slop

Plugin components are namespaced, so that is the full name, and the prefix cannot be dropped
from inside a plugin.

## Short names

Personal commands in `~/.claude/commands` are not namespaced, so a file there gives you a bare
slash command. One script writes one per skill:

```bash
./scripts/install-aliases.sh            # /oc-remove-slop, /oc-craft, /oc-backend, ...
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
```

Or vendor the whole thing:

```bash
git submodule add https://github.com/omarchouman/ocskills.git docs/playbook
```

Prefer this over a `CLAUDE.md` import of all seven: imports load every session whether relevant or
not, which is the cost the skill format exists to avoid.

## Layout

```
.claude-plugin/
  plugin.json           plugin manifest and skill registry
  marketplace.json      lets the repo be added as a marketplace directly
skills/
  <name>/
    SKILL.md            the rules; frontmatter description controls triggering
    references/         loaded on demand, not with the rules
```

## Conventions used in these documents

- **Rules are imperative.** "Return 409 on conflict", not "you might consider 409".
- **Every rule states its cost.** A rule you can't justify is a rule you can't override
  responsibly. Where a rule has a legitimate exception, it says so.
- **Examples are illustrative, not prescriptive.** Snippets appear in whatever language makes the
  point clearest. Translate the idea, not the syntax.
- **"Prefer X" means X unless you can name the reason.** "Never X" means never: the cases where
  it seems necessary are usually a design problem one level up.
- **No rule that a tool could enforce instead.** A linter that cannot be ignored beats a
  document that can.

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

## License

MIT. See [LICENSE](LICENSE).
