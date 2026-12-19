# Branding an artifact

An artifact written about a project should look like it belongs to that project. A reader
recognises the mark and the colour before they read a word, and a page that carries them gets
forwarded to the people who have to act on it. A page that invents them gets corrected.

Run [../scripts/brand.py](../scripts/brand.py) against the project root, read `artifact` §8
for the rules, and come back here for how to apply what it found.

```
python3 brand.py /path/to/project          # JSON, with the file each value came from
python3 brand.py /path/to/project --css    # a paste-ready :root block
```

## The one rule that matters most

**The brand supplies the accent, the logo and the type. It does not supply the whole palette.**

A product's palette is tuned for a marketing page: saturated surfaces, a hero gradient, large
areas of brand colour. Applied to a document it produces something nobody can read for ten
minutes, and the reader blames the content. Keep the artifact's own neutral surface and text
ramp, which exist to be read, and let the brand colour the things that point: links, the
active toggle, section rules, the accent on a diagram's focus node, a chart's primary series.

The test is the body text. If the brand has touched the colour behind a paragraph, it has gone
too far.

## Mapping what the script found

| Detected | Where it goes | Where it does not |
|---|---|---|
| `accent` | Links, active toggle, focus rings, the one highlighted element per diagram, the primary chart series | Body background, large fills, every heading |
| `accent_dark` | The same, in the dark theme | Anywhere in the light theme |
| `bg`, `surface`, `fg`, `muted`, `line` | Starting values for the page's ramp, if they read well as a document | Unchanged, if the product's surfaces are saturated |
| `font_sans` | Headings, and body text if it is a text face | A display or condensed face set as body text |
| `font_mono` | Code, commands, data values | Prose |
| `radius` | Cards, buttons, the toggle | Nothing else: one radius, used consistently |
| `logo` | Once, in the header beside the title | Repeated per section, or as a watermark |

Three of the probes read configuration as text rather than as data, so every value comes back
with the file it came from. Open that file for anything that looks wrong before using it,
because a Tailwind config can name a `primary` that is not the brand colour.

## When nothing is detected

`brand.py` returns `null` for anything it cannot resolve and names it in `missing`. That is the
design: a guessed brand is worse than a plain one, because the reader trusts it and the owner
has to correct it.

Ask once, in one message, for only what is missing and actually needed:

> I could not find a brand in the repo. What is the product called, and do you have a hex for
> the primary colour and a logo file? Without them I will use a neutral page, which is fine.

Then build it neutral if the answer does not come. A neutral artifact is a finished artifact.
Never read the brand off a screenshot, a guess at the industry, or the product's name.

## Status colours stay out of the brand

Severity, status and validation colours are not brand colours. A product whose brand is red
cannot have red mean "error", and a green brand cannot have green mean both "our company" and
"passed". Keep one small set of semantic colours that is the same on every artifact, and let
the brand own the accent only. A reader who has seen one of these pages should be able to read
the next one's severity labels without relearning them.

## Contrast is checked after the swap, not assumed

A brand accent chosen for a white marketing hero often fails against a document's surface, and
in the dark theme it usually fails worse. Check the accent against both backgrounds and against
whatever text sits on it. Where it fails, darken or lighten the accent for text and keep the
brand value for fills, rather than dropping the contrast. `frontend-practices` §6.3 carries the
ratios.

Where `accent_dark` was not detected, derive one instead of reusing the light value: a brand
blue that works on white is usually too dark on a dark surface. Lighten it until it passes,
and say in one line that it was derived.

## The logo

- **Use it once, in the page header, at the size it was drawn for.** Prefer the SVG, which
  scales without a second asset.
- **Never recolour it, never stretch it, never put it on a background it was not made for.** A
  mark on the wrong ground is more obviously wrong than no mark at all, and it is the thing a
  brand owner notices first.
- **Give it alt text, paired like any other string**, per
  [bilingual-toggle.md](bilingual-toggle.md). The alt is the product's name, not "logo".
- **Where there is no logo file, set the product name as a wordmark** in the brand font at the
  same place in the header. That reads as deliberate. An invented mark does not.
- **An artifact is published**, so reference the logo as an uploaded asset rather than a path
  into the repository, which will not resolve for a reader.

## What not to take from the product

The hero gradient, the glow, the decorative blobs, the animated background and the marketing
typography scale. They are built to sell on first sight, and an artifact is built to be read
to the end. `interface-craft` §12 covers why most of them read as generated anyway, and
`artifact` §11 repeats the two that matter here.
