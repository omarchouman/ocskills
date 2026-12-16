# Rating a finding

Severity is a claim about this app, not about a class of bug. The same missing ownership
check is critical in a payroll system and close to irrelevant in a single-user note-taking
app nobody else can reach. Rating against a generic table produces a report whose high
findings the owner has learned to ignore.

## Ask first

Two questions, before any pass runs, with your own recommended answers drawn from whatever
the repository already tells you:

1. What here would hurt most if a stranger read it, or changed it?
2. Who would want to misuse this app, and what would they be after?

Say why you are asking, in one line: effort goes where the damage would be worst, and every
rating is made against these answers. The answers go verbatim into each pass brief.

## The levels

- **High.** Someone who should not be able to can reach money, private data or another
  person's account, or can change something they do not own, and needs nothing special to do
  it. "Nothing special" means an account anyone can register, or no account at all.
- **Medium.** Real damage, but only behind a condition: a configuration left wrong, an
  account the attacker must already hold, exact timing, or a second mistake elsewhere. Also
  where the damage is real but bounded to the attacker's own data.
- **Low.** Hardening. Nothing was found that does harm in this app as it is used. Worth
  doing eventually, worth nobody's week now.

A high finding requires `confidence: proved`. Where you believe something is critical but
could not reproduce it, report it as medium with one line on what stopped you, and say so in
the report. An unreproduced claim rated high is the fastest way to lose the reader on the
finding that mattered.

## The rules that keep ratings honest

- **Every finding says what the attacker gains.** Not what the rule says, not what the
  scanner called it: what someone walks away with. A good practice that was skipped, with
  nothing gained by skipping it, is low at most.
- **Where you cannot say what goes wrong, it is not a finding.** Put it in "Noted" in one
  line, or leave it out. A report padded to look thorough costs the reader their trust in the
  findings that were real, and trust is the only thing a report has.
- **Rate once, across all passes.** Each pass rated in isolation; you see all of them. The
  same bug from two passes is one finding, and two findings that are only dangerous together
  are one finding that says so.
- **Never lower a rating to shorten the list, and never raise one to look thorough.**
- **A finding the owner declines keeps its rating.** Declining is a decision about risk, not
  a correction to the severity.

## The block to paste into a pass brief

Copy this into every brief with the three bracketed parts filled in. The reviewer reads only
its brief, so a brief without this rates against nothing.

```
How to rate what you find, against this app as it is really used: [who uses it, where it
runs, what it holds].
What would hurt most: [the user's first answer].
Who would try: [the user's second answer].

- high:   someone who should not be able to can reach money, private data or another
          person's account, or change what they do not own, and needs nothing special
          to do it. Requires a request you sent that should not have worked.
- medium: real damage, but only behind a condition: a setting left wrong, an account the
          attacker must already hold, exact timing, or a second mistake. Also anything you
          believe is critical but could not reproduce, with a line saying what stopped you.
- low:    hardening. Nothing was found that does harm in this app.

Every finding states what an attacker gains. A good practice that was skipped, with nothing
gained by skipping it, is low at most. If you cannot say what goes wrong, it is not a
finding: put it under Noted in one line, or leave it out.

Fix nothing and create no fix task. The owner reads the report and chooses.
```
