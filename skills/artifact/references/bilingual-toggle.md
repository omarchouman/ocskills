# The bilingual toggle

The exact mechanism, identical on every page. It is fixed rather than reinvented per page for
two reasons: a reader who learns the toggle once should not relearn it, and
[../scripts/check-artifact.py](../scripts/check-artifact.py) looks for these specific
attributes, so a page that invents its own markup cannot be checked.

Read `artifact` §2 and §5 for the rules this implements.

## The contract in four lines

1. `:root` carries `data-lang="en"` or `data-lang="ar"`. No attribute means English, so the
   page renders correctly before the script runs and if it never runs.
2. Each half of a pair carries a real language attribute: `lang="en"` and `lang="ar-Latn-LB"`.
   The two halves are siblings, never nested in each other.
3. CSS hides the inactive half. Only the hidden one gets a `display` override, so the visible
   half keeps whatever display it naturally had.
4. The toggle container carries `data-lang-toggle`, and each button carries
   `data-set-lang="en"` or `data-set-lang="ar"`.

## The CSS

```css
/* English is the default, in CSS rather than in script, so a page whose JavaScript
   fails renders one readable language instead of both stacked on top of each other. */
:root:not([data-lang="ar"]) [lang="ar-Latn-LB"] { display: none; }
:root[data-lang="ar"] [lang="en"] { display: none; }

.langbar {
  position: sticky;            /* not fixed: a fixed bar covers the text on a phone */
  top: 0;
  z-index: 10;
  display: flex;
  justify-content: flex-end;   /* top right */
  padding: 10px 0;
  background: var(--bg);
  border-bottom: 1px solid var(--line);
}

.langtoggle { display: inline-flex; gap: 2px; padding: 2px; border: 1px solid var(--line); border-radius: 999px; }
.langtoggle button {
  font: inherit; font-size: 0.8125rem; line-height: 1; cursor: pointer;
  padding: 7px 14px; border: 0; border-radius: 999px;
  background: transparent; color: var(--muted);
}
.langtoggle button[aria-pressed="true"] { background: var(--accent); color: var(--on-accent); }
.langtoggle button:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
```

The bar's horizontal padding follows whatever gutter the page uses, which `artifact-design`
owns. Do not give the bar its own gutter value, or it will disagree with the content below it.

## The markup

```html
<div class="langbar">
  <div class="langtoggle" data-lang-toggle role="group" aria-label="Language / Logha">
    <button type="button" data-set-lang="en" aria-pressed="true">EN</button>
    <button type="button" data-set-lang="ar" aria-pressed="false">3arabi</button>
  </div>
</div>
```

`EN` and `3arabi` read the same in both languages, so they are not a pair and carry no `lang`
attribute. Everything else does:

```html
<h2>
  <span lang="en">How a request travels</span>
  <span lang="ar-Latn-LB">Kif el request byemshe</span>
</h2>

<p lang="en">The browser asks the server, and the server answers.</p>
<p lang="ar-Latn-LB">El browser byes2al el server, w el server byjeweb.</p>
```

Inside a table, pair the cell contents rather than the cell, so the columns stay aligned:

```html
<th><span lang="en">Status</span><span lang="ar-Latn-LB">El 7ale</span></th>
```

Inside SVG, pair the `<text>` nodes at the same coordinates. This is the half of the work that
gets forgotten, and it is what turns a finished page into a half-translated one:

```html
<text x="20" y="34" lang="en">Request</text>
<text x="20" y="34" lang="ar-Latn-LB">Talab</text>
```

Attributes cannot hold two values, so pair them with `data-ar-*` and let the script swap them:

```html
<img src="..." alt="Login screen" data-ar-alt="Shashet el login">
<button aria-label="Close" data-ar-aria-label="Sakker">&times;</button>
```

Supported: `alt`, `title`, `aria-label`, `placeholder`.

## The script

Place it at the end of the page, after the content it operates on.

```html
<script>
(function () {
  var KEY = "oc-artifact-lang";
  var ATTRS = ["alt", "title", "aria-label", "placeholder"];
  var PAIRED = "[data-ar-alt],[data-ar-title],[data-ar-aria-label],[data-ar-placeholder]";
  var root = document.documentElement;

  function read() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function write(value) {
    try { localStorage.setItem(KEY, value); } catch (e) { /* private window, blocked site data */ }
  }

  // Stash the English value once, so switching back needs no second attribute in the markup.
  document.querySelectorAll(PAIRED).forEach(function (el) {
    ATTRS.forEach(function (a) {
      if (el.hasAttribute("data-ar-" + a) && !el.hasAttribute("data-en-" + a)) {
        el.setAttribute("data-en-" + a, el.getAttribute(a) || "");
      }
    });
  });

  function apply(lang) {
    root.setAttribute("data-lang", lang);
    document.querySelectorAll(PAIRED).forEach(function (el) {
      ATTRS.forEach(function (a) {
        var from = "data-" + (lang === "ar" ? "ar" : "en") + "-" + a;
        if (el.hasAttribute(from)) el.setAttribute(a, el.getAttribute(from));
      });
    });
    document.querySelectorAll("[data-set-lang]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-set-lang") === lang));
    });
    write(lang);
  }

  document.querySelectorAll("[data-set-lang]").forEach(function (b) {
    b.addEventListener("click", function () { apply(b.getAttribute("data-set-lang")); });
  });

  apply(read() === "ar" ? "ar" : "en");
})();
</script>
```

Every `localStorage` call sits inside `try` and `catch`, and both failure paths leave the page
working: an unreadable store falls back to English, and an unwritable one just forgets the
choice. It is unavailable in a private window, with site data blocked, and during thumbnail
capture, and an uncaught throw there takes the whole toggle down with it.

## Marking something as needing no translation

`data-lang-exempt` tells the checker that a string is deliberately the same in both views. It
is for machine values the surrounding prose already explains: a status code, a version, a
measurement, a command's output.

```html
<td data-lang-exempt><code>200</code></td>
```

Code, commands and acronyms such as `API` or `HTTP` are exempt automatically and need no
attribute. Reach for `data-lang-exempt` only where a human reading the page would agree there
is nothing to translate, because every use of it is a string one half of the readers cannot
read, and an author who finds themselves adding it often is really deciding not to write the
Arabizi.

## Mistakes this mechanism prevents, and the two it does not

It prevents a reload on switch, a lost scroll position, a page that renders both languages
when the script fails, and a crash in a private window.

It does not prevent a pair whose two halves say different things, and it does not prevent a
box sized to the English clipping the Arabizi. Both need a human to flip the toggle and read,
which is why `artifact` §10 asks for that separately from running the script.
