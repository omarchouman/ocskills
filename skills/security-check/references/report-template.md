# The report

Two files that say the same thing. `docs/security/report.md` is the source of record and the
thing you edit. `docs/security/report.html` is the branded copy, generated from it, which is
what gets read and forwarded.

## The first four lines

These are the state the next check resumes from, so keep their form exactly.

```
Covers commit: <id, or the date where there is no git>
Checked: <YYYY-MM-DD>
Awaiting your choice: F2, F4
Waiting for fixes: none
```

`Awaiting your choice` is `none` once the owner has decided. `Waiting for fixes` is `none`
once every chosen fix is verified. Findings are numbered once, across all levels, and keep
their numbers for the life of the report: a later check appends with the next numbers rather
than resequencing, so that a conversation about "F3" means the same thing in six months.

## The markdown

```markdown
# Security check: <app name>

Two or three lines: what was checked, when, which parts of the app, and what the owner said
matters most. Then this, once, in these words or close to them:

This check lowers risk. It does not replace a professional security review, which an app
handling money or personal data should have.

## Summary

<n> high, <n> medium, <n> low. One line on the shape of it.

## Findings

### F1 · high · <a title that states the problem, not the category>
- **What someone gains:** one line, from the attacker's side.
- **What it takes:** one line on what they need first.
- **Evidence:** proved, or read-the-code. The request and response, or the file and line.
- **Proof in the repo:** <test name, marked expected failure>, or <repro script path>.
- **A fix must:** one to three points a test can check.
- **Standard:** `security-check` §<n>.
- **State:** open

### F2 · medium · <title>
...

### F3 · low · <title>
- **What someone gains:** one line.
- **A fix would:** one line.
- **State:** open

## Noted

Things seen that are not findings, one line each. Nothing here needs a decision.

## Tested

Each area and what was established. This section is what makes the next one credible.

## Not tested

What this check did not cover: the hosting and network setup, the live environment, anything
needing a person to try, any pass skipped and why, and anything blocked by missing access.
```

A level with no findings says "None found." Never write that the app is secure: say what was
tested and what was found. A state is one of `open`, `fixing`, `fixed`, or
`declined by the owner`.

## Branding it

`scripts/recon.py --brand` returns the product name, a logo path and a primary colour read
from the codebase: `package.json` or the equivalent manifest, the web app manifest, Tailwind
config or CSS custom properties, and the favicon. Use them for the HTML copy: the name in the
title and heading, the logo at the top, the primary colour on the heading rule and the level
badges.

- **Ask rather than invent.** Where nothing is detected, ask for the name and use plain
  defaults. A report branded as the wrong product is worse than an unbranded one.
- **Keep the severity colours independent of the brand.** Red, amber and grey for high,
  medium and low, whatever the brand colour is. A reader scanning for the red rows should not
  have to learn a palette first.
- **One self-contained file.** No external stylesheet, no web font, no script. It gets
  emailed, opened offline, and printed to PDF, and it has to survive all three. Print
  styles matter: that is how it reaches the person who signs off the work.
- **Put the four state lines in an HTML comment** at the top of the generated file, so the
  branded copy can be regenerated without reparsing prose.
