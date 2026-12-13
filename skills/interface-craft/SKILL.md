---
name: interface-craft
description: >-
  Turns an interface that looks machine-generated into one that looks designed, and gives it a
  character only this product could have. Covers the tells (violet gradients, glows, gradient
  text, emoji labels, uppercase tracked labels, exclamation marks, weight-900 headings,
  pulsing elements, arbitrary spacing, rainbow charts, stock blobs) and the method for fixing
  them: find a direction from the product, then work one layer at a time through spacing,
  color, type, copy, layout, detail and motion. Use this whenever the user says a screen looks
  AI-generated, vibecoded, generic, cheap or templated, asks to polish, clean up, unslop or
  redesign a UI, or wants a landing page or dashboard to stop looking like every other one.
  Read references/signs.md to run the audit, references/tokens.md for the exact values every
  pass uses, and references/review-checklist.md before calling the work finished.
---

# Interface Craft

A redline pass over a screen that already exists. The work is not adding taste to something
plain: it is removing the decoration a generator reaches for by default, then putting the
richness back in one or two places that mean something.

Two failures, not one. The first is slop, the screen that glows and shouts. The second is
what an unconsidered cleanup produces: a screen with nothing wrong and nothing of its own,
which is the next template. A pass that only removes has done half the job.

This skill is about how a screen looks. For what it does, how fast it is and whether it is
fit to ship, see `remove-slop`, which audits the same app from the other side and hands
visual findings here. General interface rules, including accessibility and layout shift,
stay in `frontend-practices`.

**Read this before:** polishing or redesigning a screen, judging why a UI looks generated,
or building a landing page or dashboard that has to look like someone made it.

**Prior art:** the pass-by-pass method and the idea of deriving a direction before editing
are adapted from Damir Sokolovsky's unslop (CC BY 4.0). The rules below are written here
independently, and the engineering half of this plugin is MIT.

---

## 1. How to run this

- **Look at the rendered screen, not only the code.** Open it in a browser and take a
  screenshot. Spacing rhythm, contrast and visual weight are properties of the output, and a
  model reading class names will confidently describe a screen it has never seen.
- **Audit before deciding anything.** Walk [references/signs.md](references/signs.md) and
  write down each sign with where it lives. The audit is what makes the work checkable at the
  end, and without it a redesign is just a different set of opinions.
- **Write the direction, show it, and stop.** §2 says what it contains. Direction decided
  late means redoing every pass, so this is the one place the work waits for an answer.
- **Fix one layer at a time across the whole screen.** Finish spacing everywhere before
  starting color. Working screen-region by screen-region produces a page where each area is
  internally consistent and no two areas agree.
- **Keep the product.** Features, content and section order stay unless the user asks
  otherwise. This is a craft pass, not a product redesign, and the moment it becomes one the
  user cannot tell which change broke what they liked.
- **Verify against the audit.** §11 is the close: render again, walk the list, and fix what
  is still on it.

## 2. Direction

Five short lines, written before any edit and derived from what the product does. The cost of
skipping this is the generic-clean screen, which is harder to fix than slop because nothing
about it is identifiably wrong.

- **Product.** What it does and for whom, in one plain sentence taken from the page.
- **Character.** Two or three concrete words, such as `exact, quiet, slightly warm`. Words
  that describe every template are banned: clean, modern, sleek, minimal, premium. If the
  words would fit a competitor, they are not a direction.
- **World.** The physical place or material the product belongs near. A payroll tool lives
  near ledgers and paper, a monitoring tool near instruments and night shifts. The world sets
  the tint of the neutrals and the accent, which is how a palette comes to mean something
  rather than being picked.
- **Moments.** The one or two places that get real color and detail, chosen from what the
  product already shows: a chart that carries the story, a rendered object, real content.
  Everything else stays quiet so these read instantly.
- **Signature.** One detail only this product would have, used consistently. A live status
  dot, a route line, keycaps. One, not five, or it becomes decoration again.

If the product has a real brand, build around it. A violet gradient and a sparkle in the logo
are slop that happens to be in a logo, so they count as brand only if the user says so.

## 3. Scale the change to the audit

Read the audit honestly before planning, and say which of these you are doing.

- **Heavy.** Signs across color, type, copy and spacing. Run every pass.
- **Light.** A screen that is mostly designed with a few signs left. Fix what the audit
  found, take the direction from the existing brand rather than inventing one, and keep the
  palette, type and layout. Larger ideas go in the report as suggestions, not edits.
- **Clean.** Say so plainly, offer two or three refinements with exact values, and apply them
  only if the user agrees. Changing a good screen to demonstrate effort is the worst outcome
  this skill can produce, because the user loses something they chose and gets activity in
  return.

## 4. Spacing

First, because every other judgment changes once the rhythm is right.

- **Put every value on a 4px grid.** Arbitrary values like `mt-[13px]` are the clearest
  evidence that no system exists, and they make every later decision a negotiation. A 2px
  step inside small controls is fine, as is an odd value that exactly centers something.
- **Give equal things equal values.** All rows in a list share one height and one gap, all
  cards in a row share one padding. Unequal siblings read as broken before anyone works out
  why.
- **Make space show grouping.** Space inside a group is smaller than space between groups. A
  label sitting closer to the section above it than to its own items tells the eye the wrong
  structure, and no amount of color fixes that.
- **Align into columns.** Icons in one column, labels from one line, numbers right-aligned in
  one column. Scan down the left edge of the screenshot: anything out of line is a finding.
- **Measure the navigation last and expect it to be wrong.** It is the densest region, so
  rows of 32 to 36 with 2 to 4 between them, and it is where spacing breaks most often.

Exact steps are in [references/tokens.md](references/tokens.md).

## 5. Color

- **Build everything from one neutral ramp, tinted toward the world.** Background, surfaces,
  borders and text all come from it. A palette assembled per element is what produces five
  slightly different lavenders.
- **Keep app surfaces neutral.** People look at a dashboard for hours, and a background that
  reads as orange or violet fights the content for the whole session. The world shows in the
  accent and the moments. Landing pages can tint further.
- **Use three text roles, primary, secondary and muted.** More than three is not hierarchy,
  it is drift.
- **Spend the accent once or twice per screen.** It marks the primary action, the selection,
  or the number that matters. An accent on everything is the same as no accent.
- **Let the moments be rich and nowhere else.** Inside a chart or a rendered object, several
  hues are fine when each one means something. That contrast with the quiet chrome is what
  makes a screen look designed rather than merely tidy.
- **Delete hue gradients, gradient text, colored glows, colored shadows, radial washes and
  neon borders.** These are the single strongest signal of generated UI. A gradient inside
  one neutral, as a small tone shift, is allowed.
- **Draw borders as hairlines**, the ramp's text color at 6 to 10% opacity.
- **Check contrast on the accent.** Text on it reaches 4.5:1, and so does the accent used as
  text on a light surface. See `frontend-practices` §6.

## 6. Type and icons

- **Choose the family for the character, not the trend.** Keep a real brand face. A default
  nobody chose, such as untouched Inter, can be swapped when another family fits better.
- **Use a few sizes and two weights.** 400 and 500, with 600 for rare emphasis. Headings at
  800 or 900 are a generated-UI tell, and hierarchy that depends on weight collapses as soon
  as two things need emphasis.
- **Get hierarchy from size and color.**
- **Write labels in sentence case.** `NAVIGATION` with wide tracking is the most common
  single tell in a dashboard.
- **Never put negative tracking on small text.** Tight tracking belongs to large display
  text; on small text it costs legibility for nothing.
- **Set figures in tabular numerals and one format.** `$48,210` next to `$124,860.40` reads
  as two systems.
- **Replace every emoji with a line icon from one set**, one size and one stroke, taking the
  color of its text role. An emoji in an interface is decoration carrying no meaning, and it
  renders differently on every platform.
- **Drop icons that add nothing.** An icon before every section label is noise.

## 7. Copy

- **Say what the product does for whom, in words that could not fit a competitor.** Use facts
  already on the page. Inventing a claim to make a headline land is how a craft pass turns
  into a liability.
- **Remove exclamation marks and greeting headlines.** `Welcome back, Omar! 👋` names nothing;
  the period or the page does.
- **Remove hype.** Supercharge, seamless, unlock, revolutionize, game-changing, and
  `AI-powered` on everything. They are filler that says the writer had nothing specific.
- **Make a change say what it compares to.** `+12% vs last month`, not `+12%`.
- **Drop the trailing period on headlines, labels, buttons and captions.** Only multi
  sentence paragraphs keep them.
- **Make unverifiable claims specific or delete them.** `Loved by 10,000+ teams` either has a
  real number behind it, in which case ask and use it, or it does not, in which case it is a
  lie in the product's own voice. List them in the report either way.
- **Make mock data plausible.** `123,456` and `[X]` tell a visitor the screen is a mock.

## 8. Layout

- **Keep the sections and their order.** Alignment and proportion inside a section are fair
  game.
- **Give apps real app proportions.** The shell fills the viewport, the sidebar runs 240 to
  280, content is fluid and capped around 1440 to 1600. An app squeezed into a narrow centered
  column reads as a mockup of an app.
- **Give the hero an asymmetric composition or a real scene.** Everything stacked and centered
  is the generator default. Centered works for one or two short lines with no visual.
- **Allow one primary action and at most one secondary.** More than two means the page has
  not decided what it wants.
- **Compose the first screen as a whole.** No dead band between the fold and the content.
- **Stack in reading order on small screens** and simplify dense previews rather than scaling
  them down. Nothing goes below 11px. See `frontend-practices` §7.3 for the layout-shift side
  of this.

## 9. Details and data display

- **Nest radii so they add up.** Inner radius equals outer minus the padding between, never
  below 4. Not everything is a pill.
- **Give one chart the lead.** One main chart is clearly the largest considered thing on the
  screen; anything else showing data is smaller and different in kind. Two equal charts side
  by side is a layout with no opinion.
- **Use one accent per chart.** The series that matters takes it, the rest sit in neutral
  steps. Rainbow bars within one series are decoration pretending to be information.
- **Pick the chart type from the data.** A trend is a line, a comparison is bars, a share is
  one stacked bar, a goal is a progress bar.
- **Keep stat cards to a label, a figure and a compared change.** Sparklines and mini bars
  added to fill the space read as padding.
- **Vary the grid.** Equal cards in a row, each with the same kind of content, is the template
  shape. Three compact stats above one wide chart has rhythm.
- **Make the active state a surface step with a hairline**, not a gradient with a glow, and
  keep a visible focus ring for keyboard users.

## 10. Motion

- **Remove motion that loops for no reason.** Pulsing elements that are not live, shimmer on
  headings, breathing glows, floating cards. Permanent motion is the strongest signal that
  motion was added as decoration.
- **Remove `transition-all`, bouncy springs and hover scaling on cards.**
- **Keep motion that explains.** A hover changes color, a press scales down slightly, a menu
  rises a few pixels from where it opens, a changed number tweens.
- **Name the properties you transition**, and never animate width, height, top, left or
  margins, which stutter on weak devices. Transform and opacity are the cheap ones.
- **Allow one entrance on load.** A short fade and rise with a small stagger, not every card
  arriving from a different edge.

## 11. Verify

- **Render the screen again and walk the audit list.** Anything still on it is unfinished
  work, not a judgment call.
- **Run the template check.** Swap the product name for a competitor's and look again. If the
  screen would fit them just as well, the direction never reached the surface: push it into
  the copy, the moment and the signature, not into more decoration. This is the one test that
  catches the second failure mode, and it is the last thing to do because it only works on a
  finished screen.
- **Compare before and after side by side.** A pass that cannot be seen in a before and after
  did not happen, and the comparison is also how the user judges whether to keep it.

## 12. Anti-patterns

- **Replacing decoration with different decoration.** Swapping glow for glass, grain, noise
  or a bento grid is a change of trend, not a change of quality.
- **Redesigning instead of fixing.** The user asked for a craft pass on a product they chose.
- **Inventing features, claims or data** to make a composition work.
- **Running every screen toward the same look.** If the output palette and type are the same
  whatever the product, the direction step was skipped.
- **Judging from the code.** Spacing rhythm and visual weight live in the rendered pixels.
- **Polishing a screen that was fine**, which trades something the user chose for activity.
- **Calling it done without the template check**, which is where clean-but-generic survives.

## Review pass

Before reporting, walk [references/review-checklist.md](references/review-checklist.md). The
report carries the direction, a line or two per pass, the before and after, and anything left
as a suggestion rather than a change.
