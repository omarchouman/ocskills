# Signs

The audit list. Walk every group, note each sign with the file and line or the region of the
screen it lives in, and pair it with its fix. The list is the record the work is checked
against in `interface-craft` §11, so a sign left unwritten is a sign that survives the pass.

Signs are evidence, not verdicts. Three of these on a screen is a style you disagree with.
Fifteen is a generator default nobody revisited.

## Color and surfaces

| Sign | Fix |
|---|---|
| Violet to blue or pink gradient on a background, card, button or active row | One neutral surface, accent only where it means something |
| Gradient text in a heading, figure or logo | Solid primary text color |
| Colored glow, such as a violet box-shadow at 0 blur 20 | Remove, depth from surface steps and hairlines |
| Blurred color blob or radial wash behind content | Remove |
| Neon or saturated border | Hairline at 6 to 10% opacity |
| Five near-identical tints of one hue used as text colors | Three text roles from one ramp |
| Glass card with a white inner highlight and a colored shadow | Plain raised surface with a hairline |
| Everything emphasised, so nothing is | One accent, once or twice per screen |
| Dark theme using shadows for depth | Surface steps and hairlines |

## Type

| Sign | Fix |
|---|---|
| Headings at weight 800 or 900 | 400 to 500, hierarchy from size |
| Uppercase label with wide tracking, such as `NAVIGATION` | Sentence case, normal tracking |
| Six sizes and four weights on one screen | A few sizes from the scale, two weights |
| Mixed number formats, such as `$48,210` beside `$124,860.40` | One format, tabular figures |
| Negative letter spacing on body or label text | Zero or slightly positive |
| Italic used for emphasis | Color or weight |
| A default family nobody chose, with no brand reason | A family picked for the character |

## Icons

| Sign | Fix |
|---|---|
| Emoji as a nav icon, label decoration or status | One line icon set, or nothing |
| Emoji inside a count or pill, such as `18 👤` | Plain number |
| A sparkle for anything AI-related | Remove |
| Icons at several sizes, strokes or colors | One size, one stroke, text role color |
| Icons not sharing a column | One icon box width in every row |

## Spacing and alignment

| Sign | Fix |
|---|---|
| Arbitrary values, such as `mt-[13px]` or `h-[31px]` | Steps on the 4px scale |
| Rows in one list with different heights or gaps | One height, one gap |
| Sibling cards with different padding | One padding |
| A section label closer to the section above than to its own items | Smaller gaps inside groups |
| An element nudged with a stray translate or odd margin | Align it properly |
| A dead empty band between the fold and the content | Compose the first screen as a whole |

## Copy

| Sign | Fix |
|---|---|
| Exclamation marks in interface text | Remove |
| Greeting headline, such as `Welcome back, Omar! 👋` | Name the context or the period |
| Hype words: supercharge, seamless, unlock, revolutionize, game-changing | Say what it does |
| `AI-powered` attached to everything | Remove, or name the specific capability |
| An unverifiable claim, such as `Loved by 10,000+ teams` | Confirm and make specific, or delete |
| A percentage with nothing to compare against | `+12% vs last month` |
| Trailing periods on headlines, labels and buttons | Remove |
| Placeholder data, such as `123,456`, `Lorem ipsum` or `[X]` | Plausible values |
| A badge like `New ✨`, `PRO` or `Beta 🚀` with no function | Remove, or quiet text |
| A long placeholder in a search field, such as `Search anything...` | `Search` |

## Layout

| Sign | Fix |
|---|---|
| An app squeezed into a narrow centered column | Full shell, 240 to 280 sidebar, fluid content |
| Hero stacked and centered with everything in a column | Asymmetric split, or a scene |
| Three or more calls to action in a hero | One primary, at most one secondary |
| A floating pill header because the template had one | Quiet navigation |
| Equal cards in a row, each with the same kind of content | Vary the grid |
| A dense table or preview scaled down on mobile | Simplify it instead |

## Data display

| Sign | Fix |
|---|---|
| Rainbow bars inside one series | One accent, the rest in neutral steps |
| Two charts of equal size and kind side by side | One leads, the other differs in kind |
| Chart type that does not match the data | Trend is a line, comparison is bars |
| Placeholder chart noise | Data that says something, or remove the chart |
| Sparklines and mini bars added to stat cards to fill them | Label, figure, compared change |
| Uppercase axis labels, glowing bars, a loud grid | Muted mono labels on a muted grid |

## Motion and state

| Sign | Fix |
|---|---|
| Pulsing or pinging elements that are not live | Remove |
| Shimmer on a heading, breathing glow, floating card, parallax | Remove |
| `transition-all` | Name the properties |
| Hover scaling on cards, bouncy springs | Color or surface change |
| Animating width, height, top, left or margin | Transform and opacity |
| Every card entering from a different direction | One entrance, short, small stagger |
| No visible focus state | A focus ring that stays inside the palette |

## Visual filler

| Sign | Fix |
|---|---|
| Glossy blob, orb, nebula, floating cube or glowing grid | Remove |
| Holographic brain or robot standing in for "AI" | Something true about the product |
| A labelled placeholder box where a visual should be | A real product view, or nothing |
| A stock illustration unrelated to the product | A moment taken from what the product shows |
| A gradient tile or glossy ball as the logo | The wordmark flat, or one solid glyph |
