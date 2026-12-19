---
name: artifact
description: >-
  Builds a published Artifact anyone can follow, carrying the same content twice: in plain
  English and in Lebanese Arabizi, with a toggle in the top right that switches between them.
  Covers the bilingual contract (both languages shipped in the page, parity on every visible
  string, Latin script so the Arabizi side stays ltr), how to write English simple enough for
  a reader who is new to the subject, how to write Arabizi that sounds spoken rather than
  like transliterated Modern Standard Arabic, the shape of a report, explanation, walkthrough,
  checklist or comparison, when a diagram or an infographic earns its place, how to read the
  branding (name, logo, palette, type) out of the project the artifact is about and apply it
  without making the page unreadable, and how to make it work on a phone. Use this
  whenever the user asks for an artifact, a report, an explainer, a walkthrough, a guide, a
  one-pager, a checklist, a summary page, or anything else they want published and shared,
  even when they never say the word artifact and never mention language, because the toggle
  and the reading level are the whole point and both are expensive to retrofit into a finished
  page. Read references/bilingual-toggle.md before writing any markup, references/arabizi.md
  before writing a single Arabizi line, references/types.md for the shape of the type being
  built, and references/branding.md when the artifact is about a project that has a brand. Run
  scripts/brand.py to read that brand out of the codebase and scripts/check-artifact.py before
  calling it done.
---

# Artifact

Every page this skill produces is the same content twice, in plain English and in Lebanese
Arabizi, switched by a toggle in the top right. Both languages ship inside the page. Nothing
is translated at runtime, nothing is fetched, and no reader waits.

The goal is a page someone outside the subject can read start to finish and come away able to
act. That is a content problem before it is a design problem: the reading level, the order of
the sections and the one diagram that replaces three paragraphs do more for comprehension
than any amount of visual polish.

**This skill does not own the page contract.** Title, theme states, fonts, libraries, size
limits and allowed CDN hosts belong to the built-in `artifact-design` skill, and restating
them here would drift the first time one of them changes. Read that skill as usual. This one
owns the language, the bilingual mechanics, the shape of the content and the bar for a
visual. Diagram mechanics live in `artifact-diagramming`, charts in `dataviz`, and the taste
pass that stops a page looking generated is `interface-craft`.

**Read this before:** building anything that will be published as an Artifact and read by
someone else, including a report, an explanation, a walkthrough, a guide, a checklist, a
comparison or a one-pager.

**Not for:** application UI, which is `frontend-practices` and `interface-craft`, and not for
a page nobody will read in Arabizi, such as a machine-readable file or a page whose only
audience has already said English only. Ask before dropping the second language rather than
deciding alone, because the toggle is the reason this skill exists.

---

## 1. How to build one

- **Settle the type and the reader in one line each, before any markup.** The type decides
  the skeleton in [references/types.md](references/types.md), and the reader decides the
  reading level. A page written for "whoever opens it" ends up pitched at the author, which
  is the most common reason an explainer explains nothing.
- **Read the project's brand before choosing a single colour.** Run
  `python3 scripts/brand.py <project>` and apply it per §8. A palette decided after the page
  is built means touching every rule in it, and a page built neutral and recoloured later
  keeps the neutral version's contrast decisions, which were made against different values.
- **Write the English content in full first, then the Arabizi, then the page.** Writing both
  languages into the markup as you go produces a page where the two halves say different
  things, because the second one gets written to fit the layout rather than to match the
  first. Content first also means the diagram decisions in §7 get made against finished prose.
- **Read [references/bilingual-toggle.md](references/bilingual-toggle.md) before writing any
  markup.** It carries the exact attributes, the CSS that does the switching and the toggle
  script. The mechanism has to be identical on every page, because a reader who learns the
  toggle once should not relearn it, and because `scripts/check-artifact.py` checks for that
  mechanism specifically.
- **Run [scripts/check-artifact.py](scripts/check-artifact.py) on the file before publishing**,
  then walk [references/review-checklist.md](references/review-checklist.md). The script
  catches the half-translated page, which is the failure this skill exists to prevent and the
  one that is invisible until a reader flips the toggle and hits an English table header.

## 2. Both languages, one page

- **Parity is the rule: every string a reader can see exists in both languages.** Headings,
  table headers, figure captions, diagram labels, chart axes, button text, empty states and
  alt text all count. A page where the body switches and the labels do not is worse than a
  page with no toggle, because it reads as unfinished rather than as monolingual.
- **Tag each half with a real language attribute**, `lang="en"` and `lang="ar-Latn-LB"`, and
  let CSS hide the inactive one. The tag is what makes the switch work, what tells a screen
  reader which voice to use per `frontend-practices` §6.3, and what the checker counts.
  `ar-Latn-LB` is the correct code: Arabic, Latin script, Lebanon.
- **The Arabizi side stays `ltr`.** It is written in Latin letters and digits, so it reads
  left to right like the English. Setting `dir="rtl"` on it is the single most likely wrong
  instinct here, and it produces a page where punctuation jumps to the wrong end of every
  sentence. Real Arabic script would be a different decision, and this skill does not make it.
- **Leave untagged anything that is the same in both languages.** Code, commands, file paths,
  product names, numbers, units and the toggle's own labels stay as they are, and tagging
  them would hide them from one half of the readers for no reason. Tag a node only when it is
  one side of a pair.
- **Never put a fixed height, a fixed width or `white-space: nowrap` on anything holding
  paired text.** Arabizi usually runs longer than the English for the same sentence, so a box
  sized to the English clips the other language, and the clipping only appears after the
  toggle is flipped.
- **The page title stays English.** It is the browser tab and the gallery card, it cannot
  hold two values, and a reader looking for the page later searches for the English name.

## 3. Plain English

The bar is a reader who is new to the subject and reading on a phone. `interface-craft` §7
covers interface copy; this is about explanatory prose, which has a different failure mode.

- **One idea per paragraph, and three sentences at most.** A paragraph carrying three ideas
  forces the reader to hold two of them while reading about the third, which is where
  rereading starts.
- **Define a term the first time it appears, in the same sentence.** "A migration, which is a
  file that changes the shape of the database" costs seven words and removes the need for the
  reader to already know. The second mention needs nothing.
- **Prefer the short common word.** Use, not utilise. Start, not commence. Enough, not
  sufficient. The long word signals effort rather than precision, and in a page meant to be
  understood it is a cost with no return.
- **Say the thing, then the reason.** "Do not test against production. A successful attack on
  production is an incident even when you caused it on purpose." Reason first makes the reader
  wait for the point without knowing what it serves.
- **Name the real thing.** The real command, the real number, the real screen. Abstractions
  are what a reader cannot picture, and a page they cannot picture is a page they skim.
- **Keep a sentence under about 20 words, and never stack two subordinate clauses.** Where a
  sentence needs a comma to survive, it is usually two sentences.

## 4. Lebanese Arabizi

Read [references/arabizi.md](references/arabizi.md) before writing a line of it. The letter
table, the word list and the worked sentence pairs are there. The rules that decide whether
it reads as Lebanese or as something nobody says are here.

- **Write spoken Lebanese, not Modern Standard Arabic in Latin letters.** `raye7` and not
  `sa-adhhab`, `3melet` and not `fa3altu`, `jeye` and not `qadim`. This is the single rule
  that carries the quality, because transliterated MSA is technically readable and socially
  wrong: a Lebanese reader parses it as a form they would never speak, and the page stops
  sounding like a person.
- **Keep the technical vocabulary in English, with the Lebanese article.** `el API`, `el
  database`, `el deployment`, `el bug`. This is how the words are actually said, and
  translating them produces a term the reader then has to translate back. The test is whether
  you would say it out loud to a colleague in Beirut.
- **Fix one spelling per word and keep it for the whole page.** Lebanese Arabizi has no
  official orthography, so `3melet` and `3milit` are both defensible and both appearing in
  one page is not. [references/arabizi.md](references/arabizi.md) fixes the convention this
  skill uses, and a page that needs a word the list does not carry adds it to the page's own
  glossary rather than deciding ad hoc.
- **Carry a short glossary when the page coins anything.** Two or three lines, in the Arabizi
  view only, mapping any digit letter or term the page leans on. It costs almost nothing and
  it removes the one reason a reader bounces, which is hitting a spelling they have to decode.
- **Write it as speech, in the second person.** `hek bitnaffez el fix` reads as a sentence
  someone said. The Arabizi half is where the page sounds like a person, and a formal register
  in Arabizi is the uncanny middle: neither the English nor the dialect.
- **Translate the meaning, not the sentence.** Where the English says "this is expensive to
  retrofit", the Arabizi says what that means for the reader. Matching clause for clause
  produces English grammar wearing Arabizi spelling.

## 5. The toggle

- **Top right, in a bar that sticks to the top of the page.** Sticky rather than fixed,
  because a fixed control sits on top of the text on a phone and covers the thing the reader
  is trying to read. Sticky keeps it reachable at any scroll position without overlapping.
- **Two labels, `EN` and `3arabi`, and the current one is visibly current.** Use
  `aria-pressed` so the state is announced rather than only coloured, per
  `frontend-practices` §6.3. The labels are identical in both languages, so they are not a
  pair and carry no `lang` attribute.
- **English on first open, then remember the choice.** A reader who flipped to Arabizi once
  should not flip again on the next page. The default lives in CSS and not in the script, so
  a page whose JavaScript fails still renders readable English rather than both languages
  stacked.
- **Wrap every `localStorage` call in `try` and `catch`, and render correctly when it throws.**
  It is unavailable in a private window, with site data blocked, and during thumbnail capture,
  and an uncaught throw there takes the whole toggle down with it.
- **Switch by hiding, never by rewriting.** Both halves stay in the DOM and CSS hides one, so
  the reader keeps their place in the page and the browser keeps its find-in-page state. A
  script that replaces text content loses both and gets slower with every section added.

## 6. Shape by type

[references/types.md](references/types.md) carries a skeleton per type: report, explanation,
walkthrough, checklist, comparison, and what to do when the request fits none of them. Two
rules apply across all of them.

- **Lead with what the reader came for.** A report opens on what was found, a walkthrough on
  what will exist at the end, an explanation on the one sentence the reader could repeat to
  someone else. Background, scope and method go after that, because a reader who wanted the
  conclusion has it and a reader who wanted the detail keeps reading.
- **Make every section answer a question the reader would actually ask.** A section that
  exists because the skeleton has a slot for it is filler, and filler teaches the reader to
  skim, which costs them the section that mattered.

## 7. Visuals that earn their place

- **Every visual carries information the prose does not.** A diagram that restates the
  paragraph above it is decoration, and decoration in an explanatory page is a cost: it takes
  vertical space, it adds load, and it teaches the reader that visuals here can be skipped.
  The test is whether removing it would make something harder to understand.
- **Reach for a diagram when the content is a shape.** A sequence of steps, a flow with a
  branch, a before and after, a thing made of parts, a timeline, a hierarchy. Prose is bad at
  shapes and good at reasons, so put the shape in the diagram and the reason underneath it.
- **Draw diagrams as inline SVG, and label both languages inside it.** Labels are paired the
  same way the prose is, which is the half of the work that gets forgotten: a flow chart whose
  boxes stay English is exactly the half-translated page §2 forbids. Mechanics are in
  `artifact-diagramming`.
- **Never fabricate a screenshot.** Capture a real one with a browser tool, use one the user
  supplied, or draw a diagram instead and say what it represents. An invented screenshot of a
  real product is a fabricated record: it looks like evidence, it gets forwarded as evidence,
  and the reader has no way to tell. This is not a style rule and it has no exceptions.
- **Numbers go in a chart only when the comparison is the point.** Three numbers are a
  sentence. `dataviz` owns the rest, including the palette, and `interface-craft` §9 covers
  what a chart should not do.
- **Give every visual a caption that stands alone.** A reader who skips the prose and reads
  only captions should still follow the page, and a caption is paired text like any other.

## 8. Branding

An artifact about a project should look like it belongs to that project: a reader recognises
the mark and the colour before they read a word, and a page carrying them gets forwarded to
the people who have to act on it. Run [scripts/brand.py](scripts/brand.py) against the project
root and apply what it finds with [references/branding.md](references/branding.md).

- **Detect, never invent.** The script returns `null` for anything it cannot resolve and names
  it in `missing`. A guessed brand is worse than a plain one, because the reader trusts it,
  forwards it, and the owner has to correct it. Where nothing is detected, ask once for the
  name and one colour, then build it neutral if no answer comes. A neutral artifact is a
  finished artifact.
- **The brand supplies the accent, the logo and the type. It does not supply the whole
  palette.** A product's colours are tuned for a marketing page, and applied to a document they
  produce something nobody can read for ten minutes, which the reader blames on the content.
  Keep the page's own neutral surface and text ramp and let the brand colour the things that
  point: links, the active toggle, section rules, one highlighted node per diagram, the primary
  chart series. The test is the body text: if the brand has touched the colour behind a
  paragraph, it has gone too far.
- **Keep status and severity colours out of the brand.** A product whose brand is red cannot
  have red mean "error", and a green brand cannot have green mean both the company and
  "passed". One semantic set, the same on every artifact, so a reader does not relearn the
  labels per page.
- **Check contrast after the swap, in both themes.** An accent chosen for a white marketing
  hero often fails on a document surface and fails worse on a dark one. Darken or lighten it
  for text and keep the brand value for fills, rather than shipping the failure.
  `frontend-practices` §6.3 carries the ratios.
- **Every colour goes through a token.** A literal hex inside a rule is a colour the dark theme
  cannot reach, so the page half-switches and looks broken rather than dark. `brand.py --css`
  emits the block to paste, with the file each value came from beside it.
- **Use the logo once, in the header, unmodified.** Never recoloured, never stretched. Where
  there is no logo file, set the product name as a wordmark in the brand font, which reads as
  deliberate where an invented mark does not.

## 9. Mobile

Most of these pages are opened on a phone, often from a message, and a page that only ever
rendered on a laptop has never been seen at the size most readers will use.

- **One column below 640px, and no layout that depends on two.** A two-column comparison that
  becomes two stacked columns on a phone has lost the comparison, so pair the rows instead.
- **A 16px gutter, and no horizontal scroll at 360px.** Sideways scrolling on a document is
  read as breakage, and the usual cause is one wide element: a table, a code block, or an SVG
  with a fixed width.
- **Tap targets at least 44px, the toggle included.** It is the one control on the page, it
  lives in a corner where thumbs are least accurate, and a missed tap on it looks like a page
  that does not work.
- **A wide table scrolls inside its own labelled container, and never squashes.** Say that it
  scrolls, because a reader cannot see an overflow they have not touched. Where the table is
  the content rather than a reference, give it a stacked form on narrow screens instead.
- **Diagrams scale by `viewBox` with no fixed pixel width, and their labels have a floor.**
  Text that scales with the drawing becomes unreadable on a phone, which turns the diagram
  into decoration at exactly the size where it was needed most.
- **Keep the sticky bar short.** It costs vertical space on every screen of the page, and on a
  phone a tall header leaves a window too small to read a paragraph in.
- **Never set a fixed height, a fixed width or `white-space: nowrap` on anything holding
  paired text**, per §2. Arabizi usually runs longer, and the clipping appears only after the
  toggle is flipped on a narrow screen.

## 10. Verify

- **Run `python3 scripts/check-artifact.py <file>` and fix what it reports.** It is
  deterministic, offline and finishes in under a second. It fails on a string with only one
  language, an SVG label or table header with no pair, a missing toggle, an unguarded
  `localStorage` call, `dir="rtl"` on the Arabizi side, a missing theme state and an unpinned
  or off-host CDN script.
- **Flip the toggle and read the whole page in Arabizi.** The script finds missing pairs; it
  cannot tell you that a pair exists and says the wrong thing. Reading it is the only check
  for that, and it takes a minute.
- **Open it at 360px and at 1280px, in both languages.** That is four renders, and each one
  has found something the other three did not: paired text changes the height of every block,
  and the narrow render is where a wide table or a fixed width shows up.
- **Re-run `brand.py` if the project's palette changed since the page was built.** The page
  carries detected values, not a live link to them, so a rebrand leaves the artifact wrong and
  confident.

## 11. Anti-patterns

- **Translating the page after it is built.** Retrofitting pairs into finished markup means
  touching every node, and the ones that get missed are the labels nobody rereads. Both
  languages are written before the markup, per §1.
- **A language switch that reloads or re-renders.** The reader loses their place, and on a
  long page the delay reads as a broken button.
- **Arabizi written from the English word order.** It passes a spell check and fails a reader,
  per §4.
- **Emoji as section markers, or as a stand-in for a diagram.** `interface-craft` §12 covers
  why, and in a bilingual page they also carry meaning that does not survive the switch.
- **Real customer data, credentials or personal information pasted in to make a page
  concrete.** An Artifact is a published page. Use realistic invented values, per
  `security-check` §8, and never an API key, per `security-check` §5.
- **Inventing a brand because none was detected.** A plain page is honest. A page in the wrong
  blue, with a mark nobody approved, is a correction the owner has to ask for, per §8.
- **Taking the product's hero treatment.** The gradient, the glow, the decorative blobs and the
  marketing type scale are built to sell on first sight, and an artifact is built to be read to
  the end. `interface-craft` §12 covers why they read as generated anyway.
- **Colour written as a literal instead of a token.** The page then half-switches in dark mode,
  which looks broken rather than dark, per §8.
- **A diagram that is legible only on a laptop.** At phone width it becomes decoration, and it
  was load-bearing, per §9.
- **Calling the page final without flipping the toggle.** Half the artifact has then never
  been read by anyone, including you.

## Review pass

The condensed form, for a page that is already built, is
[references/review-checklist.md](references/review-checklist.md). Run the script first: there
is no point reviewing prose on a page that is still missing half its labels.
