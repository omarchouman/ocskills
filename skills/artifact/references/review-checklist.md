# Review checklist: Artifact

The condensed form of the `artifact` skill, for a page that is already built. Each item maps
to a numbered section of that skill's SKILL.md, so read the section when an item needs its
reasoning.

Run `python3 skills/artifact/scripts/check-artifact.py <file>` first. It settles everything in
the first group mechanically, and there is no point reviewing prose on a page that is still
missing half its labels. Where the artifact is about a project with a brand,
`python3 skills/artifact/scripts/brand.py <project>` is what the branding group is checked
against.

## Review checklist

**Mechanics, which the script settles**
- [ ] A toggle carrying `data-lang-toggle`, with an `en` and an `ar` button
- [ ] CSS hides the inactive language, so a script failure shows one language and not both
- [ ] Every `lang` attribute is `en` or `ar-Latn-LB`, and every tagged string has its pair
- [ ] No visible string left in neither language, in prose, a table header, an SVG label or a caption
- [ ] `alt`, `title`, `aria-label` and `placeholder` paired through `data-ar-*`
- [ ] No `dir="rtl"` and no `direction: rtl`: Arabizi is Latin script
- [ ] Every `localStorage` call inside `try` and `catch`
- [ ] Both dark-theme states defined, and `body` has an explicit background
- [ ] External scripts from an allowed host, each naming an exact version

**Language, which needs a person**
- [ ] The page was read end to end in Arabizi with the toggle flipped
- [ ] Each pair says the same thing, not merely a translation of the same length
- [ ] The Arabizi is spoken Lebanese, not Modern Standard Arabic in Latin letters
- [ ] Technical words kept in English with `el`, not translated into words nobody says
- [ ] One spelling per word across the whole page
- [ ] A short glossary where the page leans on digit letters or coins a term
- [ ] English sentences under about 20 words, one idea per paragraph
- [ ] Every term defined the first time it appears, in the same sentence

**Content**
- [ ] Section 1 is what the reader opened the page for, not background or method
- [ ] Every section answers a question the reader would actually ask
- [ ] No section kept only because the skeleton has a slot for it
- [ ] The type's own skeleton followed, or a stated reason for departing from it

**Branding**
- [ ] `brand.py` was run against the project, and its values were used rather than guessed
- [ ] Nothing invented: an undetected field was asked about or left neutral
- [ ] The brand colours the accents only, and no brand colour sits behind body text
- [ ] Status and severity colours are the semantic set, independent of the brand
- [ ] Accent contrast checked against both the light and the dark surface
- [ ] A derived dark accent where none was detected, and said to be derived
- [ ] Every colour goes through a token, with no literal hex inside a rule
- [ ] The logo appears once, in the header, unrecoloured and unstretched, with paired alt text
- [ ] No hero gradient, glow or marketing type scale carried over from the product

**Mobile**
- [ ] No horizontal scroll at 360px, with a 16px gutter
- [ ] One column below 640px, and no comparison that depends on two
- [ ] Tap targets at least 44px, the toggle included
- [ ] Wide tables scroll in a labelled container, or stack, and never squash
- [ ] Diagrams scale by `viewBox`, with a floor on label size
- [ ] The sticky bar is short enough to leave a readable window
- [ ] Rendered at 360px and 1280px, in both languages: four renders

**Visuals**
- [ ] Every visual carries information the prose does not
- [ ] Diagram and chart labels paired, not only the body text
- [ ] No fabricated screenshot: captured, supplied, or replaced by a diagram
- [ ] Every visual has a caption that stands alone, and the caption is paired
- [ ] No chart for fewer than about five numbers

**Before publishing**
- [ ] No fixed height, fixed width or `white-space: nowrap` on anything holding paired text
- [ ] No real customer data, personal information or credentials anywhere in the page
- [ ] The page title is in English and names the page in a few words
