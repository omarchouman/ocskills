# Tokens

Exact values for the passes in `interface-craft`. They are a starting system, not a house
style: a direction with a different character will move them. Values this specific exist so a
pass produces one system rather than a series of judgment calls, and so a reviewer can check
the result rather than discuss it.

## Spacing

A 4px grid. `2 4 8 12 16 20 24 32 40 48 64 80 96 128`

Anything between steps is allowed when it is a multiple of 4, such as 28 or 104. A 2px nudge
inside a small control is fine.

| Where | Value |
|---|---|
| Compact panel or sidebar padding | 16 |
| Card padding | 20 to 24 |
| Page edge | 24 to 32 |
| Gap inside a group | 8 to 12 |
| Gap between groups | 24 to 32 |
| Section label, space above and below | 24 above, 8 below |

## App shell

| Where | Value |
|---|---|
| Sidebar width | 240 to 280 |
| Content max width | 1440 to 1600 |
| Nav row height | 32 to 36 |
| Gap between nav rows | 2 to 4 |
| Header height | 56 to 64 |

## Neutral ramps

Pick one and tint it toward the world from the direction. The numbers are the shape of a
ramp, not a palette to reuse everywhere.

**Dark, graphite.** `#0e0e10` page, `#141416` surface, `#1b1b1e` raised, `#26262a` active,
hairlines at white 8%, text `#f2f2f3` primary, `#a1a1a6` secondary, `#6e6e75` muted.

**Light, paper.** `#fbfbfa` page, `#ffffff` surface, `#f4f4f2` sunken, hairlines at black 8%,
text `#17171a` primary, `#5c5c63` secondary, `#8b8b93` muted.

To tint, move every step the same small amount toward one hue. A warm ramp shifts toward
`#1a1714`, an ink ramp toward `#101217`. Tinting one step and not the others is what produces
a palette that looks almost right.

## Accent

One accent, from the world. It needs 4.5:1 against the surface it carries text on, both as a
button background and as ink on a light surface, which usually means two shades of it: a
lighter one for fills on dark, a darker one for text on light.

On a dark theme an off-white button with dark text often reads as more deliberate than a
colored one, leaving the accent for the selection or the single figure that matters.

Semantic colors carry meaning only, toned to sit inside the palette rather than at full
saturation.

## Type

| Role | Value |
|---|---|
| Weights | 400, 500, and 600 for rare emphasis |
| Interface families | A grotesque or a humanist sans, one family |
| Partner, optional | One mono for figures and meta, or one display face for large headings |
| Figures | `tabular-nums`, one format per screen |
| Tracking | 0 for body and labels, negative only above 32px |

Scale, in px: `11 12 13 14 16 18 20 24 32 40 56 72`. Use four or five of them, not ten. On
mobile the largest heading drops to 32 to 40.

## Radius

| Where | Value |
|---|---|
| Control | 8 to 10 |
| Card | 12 to 16 |
| Panel or modal | 14 to 20 |
| Minimum inner radius | 4 |

Inner equals outer minus the padding between them. A 16 card with 12 padding holds an 8 inner
element, not another 16.

## Icons

16 or 18px, 1.5 stroke, one set, colored by text role. The icon box has one width in every
row and a fixed 8 or 10 gap to the label.

## Depth

Hairlines at 6 to 10% of the ramp's text color. On dark, depth comes from surface steps, not
shadows. On light, shadows are neutral, soft and small, such as `0 1px 2px` at 6% plus
`0 8px 24px` at 4%. Never colored.

## Motion

| Where | Value |
|---|---|
| Feedback, such as hover or press | 80 to 120ms |
| Entering, such as a menu or dialog | 160 to 220ms |
| Easing | One curve, roughly `cubic-bezier(0.2, 0, 0, 1)` |
| Press scale | 0.98, no lower |
| Entrance travel | 4 to 8px |

Transition `color`, `background-color`, `border-color`, `opacity` and `transform`, named
rather than `all`.
