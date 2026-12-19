#!/usr/bin/env python3
"""Structural checks for a bilingual artifact page.

Catches the half-translated page: body text that switches with the toggle while a table
header, an SVG label or an alt attribute stays in one language. That failure is invisible
until a reader flips the toggle, which is exactly when it is too late, so it is checked
mechanically rather than remembered.

Standard library only, offline, read-only. Checks the page's own markup; it deliberately does
not check whether the file is a main page or a supporting one, so rules that differ between
those two (the document skeleton) are left to `artifact-design`.

Run:  python3 check-artifact.py page.html
      python3 check-artifact.py --self-test
"""
import io
import os
import re
import sys
import tempfile
from html.parser import HTMLParser

EN = "en"
AR = "ar-Latn-LB"

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr"}

# Text in these never needs a translation: it is code, a machine value, or the page title,
# which can hold only one language anyway.
NO_TEXT_CHECK = {"code", "pre", "kbd", "samp", "var", "tt", "script", "style", "title"}

ATTR_PAIRS = ("alt", "title", "aria-label", "placeholder")

COLOR = r"(#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|oklch\([^)]*\))"

ALLOWED_CDN = ("cdnjs.cloudflare.com", "cdn.jsdelivr.net/npm/", "unpkg.com",
               "cdn.tailwindcss.com", "code.jquery.com")
# Tailwind's play CDN carries no version in its URL, so pinning does not apply to it.
UNPINNED_OK = ("cdn.tailwindcss.com",)

CHECKS = [
    ("toggle-missing", "the page carries a language toggle"),
    ("toggle-buttons", "the toggle has an English and an Arabizi button"),
    ("switch-css-missing", "CSS hides the inactive language"),
    ("lang-tag-unknown", "every lang attribute is one the CSS switches on"),
    ("lang-pair-missing", "every tagged string has its counterpart beside it"),
    ("untranslated-text", "every visible string is tagged or exempt"),
    ("attr-pair-missing", "alt, title, aria-label and placeholder are paired"),
    ("rtl-on-arabizi", "Arabizi is left to right, as Latin script"),
    ("localstorage-unguarded", "every localStorage call is inside try and catch"),
    ("theme-states-missing", "the page defines a dark theme both ways"),
    ("body-background-missing", "body has an explicit background"),
    ("color-literal", "colours go through a token, not a literal"),
    ("fixed-width-container", "no fixed width wide enough to break a phone"),
    ("img-alt-missing", "every image has an alt attribute"),
    ("title-missing", "the page has a title"),
    ("cdn-host", "external scripts come from an allowed host"),
    ("cdn-unpinned", "external scripts name an exact version"),
]


class Node(object):
    def __init__(self, tag, attrs, line, parent):
        self.tag = tag
        self.attrs = attrs
        self.line = line
        self.parent = parent
        self.children = []
        self.text = []

    def attr(self, name):
        return self.attrs.get(name)

    def has(self, name):
        return name in self.attrs

    def ancestors(self):
        n = self.parent
        while n is not None:
            yield n
            n = n.parent


class Tree(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.root = Node("#root", {}, 0, None)
        self.stack = [self.root]
        self.elements = []
        self.styles = []
        self.scripts = []

    def _open(self, tag, attrs):
        node = Node(tag, dict(attrs), self.getpos()[0], self.stack[-1])
        self.stack[-1].children.append(node)
        self.elements.append(node)
        return node

    def handle_starttag(self, tag, attrs):
        node = self._open(tag, attrs)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self._open(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        node = self.stack[-1]
        if node.tag == "style":
            self.styles.append(data)
        elif node.tag == "script":
            self.scripts.append(data)
        node.text.append((data, self.getpos()[0]))


def has_letters(s):
    return any(ch.isalpha() for ch in s)


def is_acronym(s):
    """A single token with no lowercase letters, such as API or HTTP.

    These read identically in both languages and are left untagged on purpose, so flagging
    them would push an author toward tagging words that must not be tagged.
    """
    t = s.strip()
    return bool(t) and " " not in t and not any(ch.islower() for ch in t)


def exempt(node):
    for n in [node] + list(node.ancestors()):
        if n.tag in NO_TEXT_CHECK:
            return True
        if n.has("data-lang-exempt") or n.has("data-lang-toggle"):
            return True
        if n.attr("lang") in (EN, AR):
            return True
    return False


# Only the properties where a literal actually breaks the dark theme. A raw rgba inside a
# box-shadow is ordinary practice and flagging it would train an author to ignore the check.
COLOR_PROPS = re.compile(
    r"^(color|background|background-color|background-image|border[\w-]*|outline[\w-]*"
    r"|fill|stroke|accent-color|caret-color)$")


def innermost_blocks(css):
    """(selector, body) for every ruleset with no nested braces, @media children included.

    A declaration inside a :root block is where literals belong, so the selector is what
    decides whether a literal is a finding.
    """
    return [(m.group(1), m.group(2)) for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", css)]


def media_spans(css):
    """Character ranges covered by an @media block, by brace matching.

    A fixed width inside a media query is a deliberate desktop rule, so those ranges are
    excluded from the width check rather than reported and then dismissed every time.
    """
    spans = []
    for m in re.finditer(r"@media\b", css):
        i = css.find("{", m.start())
        if i < 0:
            continue
        depth, j = 0, i
        while j < len(css):
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        spans.append((m.start(), j))
    return spans


def siblings(node):
    parent = node.parent
    return [] if parent is None else [c for c in parent.children if c is not node]


def analyze(html):
    t = Tree()
    t.feed(html)
    css = "\n".join(t.styles)
    js = "\n".join(t.scripts)
    found = dict((cid, []) for cid, _ in CHECKS)

    def fail(cid, msg):
        found[cid].append(msg)

    # The toggle itself.
    toggles = [n for n in t.elements if n.has("data-lang-toggle")]
    if not toggles:
        fail("toggle-missing", "no element carries data-lang-toggle")
    setters = set()
    for n in t.elements:
        if n.has("data-set-lang"):
            setters.add(n.attr("data-set-lang"))
    for want in ("en", "ar"):
        if want not in setters:
            fail("toggle-buttons", 'no button with data-set-lang="%s"' % want)

    # Without the switching rules the page renders both languages at once.
    if ':root:not([data-lang="ar"])' not in css.replace("'", '"'):
        fail("switch-css-missing", 'no :root:not([data-lang="ar"]) rule hiding the Arabizi')
    if ':root[data-lang="ar"]' not in css.replace("'", '"'):
        fail("switch-css-missing", 'no :root[data-lang="ar"] rule hiding the English')

    # Language tags, and their pairing.
    for n in t.elements:
        lang = n.attr("lang")
        if lang is None:
            continue
        if lang not in (EN, AR):
            fail("lang-tag-unknown",
                 'line %d: <%s lang="%s">, the CSS only switches on "%s" and "%s"'
                 % (n.line, n.tag, lang, EN, AR))
            continue
        want = AR if lang == EN else EN
        if not any(s.attr("lang") == want for s in siblings(n)):
            fail("lang-pair-missing",
                 'line %d: <%s lang="%s"> has no lang="%s" beside it'
                 % (n.line, n.tag, lang, want))

    # Visible text with no language at all.
    for n in t.elements:
        if exempt(n):
            continue
        for data, line in n.text:
            s = " ".join(data.split())
            if not s or not has_letters(s) or is_acronym(s):
                continue
            fail("untranslated-text",
                 'line %d: <%s> "%s" is in neither language' % (line, n.tag, s[:48]))

    # Attributes cannot hold two values, so they pair through data-ar-*.
    for n in t.elements:
        if any(a.has("data-lang-toggle") or a.has("data-lang-exempt")
               for a in [n] + list(n.ancestors())):
            continue
        for a in ATTR_PAIRS:
            v = n.attr(a)
            if v and has_letters(v) and not is_acronym(v) and not n.has("data-ar-" + a):
                fail("attr-pair-missing",
                     'line %d: <%s %s="%s"> has no data-ar-%s'
                     % (n.line, n.tag, a, v[:32], a))

    # Arabizi is Latin script, so it reads left to right.
    for n in t.elements:
        if (n.attr("dir") or "").lower() == "rtl":
            fail("rtl-on-arabizi",
                 'line %d: <%s dir="rtl">, Arabizi is Latin script and stays ltr' % (n.line, n.tag))
    if re.search(r"direction\s*:\s*rtl", css, re.I):
        fail("rtl-on-arabizi", "a CSS rule sets direction: rtl")

    # localStorage throws in a private window and with site data blocked.
    for m in re.finditer(r"localStorage", js):
        window = js[max(0, m.start() - 200):m.start()]
        if "try" not in window:
            line = js[:m.start()].count("\n") + 1
            fail("localstorage-unguarded",
                 "script line %d: localStorage with no try above it" % line)

    # Theme states and background, which decide whether the page is readable at all.
    if "prefers-color-scheme" not in css:
        fail("theme-states-missing", "no prefers-color-scheme block")
    if '[data-theme="dark"]' not in css.replace("'", '"'):
        fail("theme-states-missing", 'no :root[data-theme="dark"] block')
    if not re.search(r"(^|[,{}\s])body\s*(,[^{]*)?\{[^}]*background", css, re.S | re.I | re.M):
        fail("body-background-missing", "no body rule setting a background")

    # A literal colour outside a token block cannot be redefined for dark mode, so the page
    # half-switches and reads as broken rather than as dark.
    for selector, body in innermost_blocks(css):
        if ":root" in selector or "[data-theme" in selector:
            continue
        for decl in body.split(";"):
            if ":" not in decl:
                continue
            prop, _, value = decl.partition(":")
            if not COLOR_PROPS.match(prop.strip().lower()):
                continue
            lit = re.search(COLOR, value)
            if lit:
                fail("color-literal",
                     '%s { %s: %s } is a literal, not a token'
                     % (" ".join(selector.split())[:40], prop.strip(), lit.group(1)))

    for n in t.elements:
        for a in ("fill", "stroke"):
            v = n.attr(a)
            if v and re.match(COLOR + "$", v.strip()):
                fail("color-literal",
                     'line %d: <%s %s="%s">, use currentColor or a var so dark mode reaches it'
                     % (n.line, n.tag, a, v.strip()))

    skip = media_spans(css)
    for m in re.finditer(r"(?<![-\w])width\s*:\s*(\d+)px", css):
        if any(a <= m.start() <= b for a, b in skip):
            continue
        if int(m.group(1)) > 480:
            fail("fixed-width-container",
                 "width: %spx outside a media query, wider than a phone" % m.group(1))

    for n in t.elements:
        if n.tag == "img" and not n.has("alt"):
            fail("img-alt-missing",
                 'line %d: <img src="%s"> has no alt' % (n.line, (n.attr("src") or "")[:40]))

    titles = [n for n in t.elements if n.tag == "title"]
    if not titles or not any("".join(d for d, _ in n.text).strip() for n in titles):
        fail("title-missing", "no non-empty <title>")

    # External scripts.
    for n in t.elements:
        if n.tag != "script":
            continue
        src = n.attr("src")
        if not src or src.startswith(("/", ".")) or "//" not in src:
            continue
        if not any(host in src for host in ALLOWED_CDN):
            fail("cdn-host", 'line %d: %s is not an allowed host' % (n.line, src[:70]))
            continue
        if any(host in src for host in UNPINNED_OK):
            continue
        if not re.search(r"[@/]\d+\.\d+\.\d+", src):
            fail("cdn-unpinned", 'line %d: %s names no exact version' % (n.line, src[:70]))

    return found


def report(found, label):
    print(label)
    failed = 0
    for cid, description in CHECKS:
        msgs = found[cid]
        if msgs:
            failed += 1
            print("FAIL  %s" % description)
            for m in msgs[:8]:
                print("        %s" % m)
            if len(msgs) > 8:
                print("        ... and %d more" % (len(msgs) - 8))
        else:
            print("ok    %s" % description)
    print()
    if failed:
        print("%d of %d checks failed" % (failed, len(CHECKS)))
    else:
        print("all %d checks passed" % len(CHECKS))
    return failed


DIRTY = """<style>
  :root { --bg: #fff; }
  .rtl { direction: rtl; }
  .card { background: #ffffff; border: 1px solid #e2e8f0; }
  .shell { width: 900px; }
</style>
<div class="langbar"><button>EN</button></div>
<h2><span lang="en">How a request travels</span></h2>
<p lang="ar">El browser byes2al el server.</p>
<table><tr><th>Status</th></tr></table>
<svg><text x="10" y="20" fill="#ff0000">Request</text></svg>
<img src="a.png" alt="Login screen">
<img src="b.png">
<p dir="rtl" lang="en">Wrong direction</p>
<script src="https://evil.example.com/x.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/d3.min.js"></script>
<script>var v = localStorage.getItem("k");</script>
"""

CLEAN = """<title>Request Flow</title>
<style>
  :root { --bg: #f8fafc; --line: #e2e8f0; --accent: #2563eb; --on-accent: #fff; --muted: #64748b; }
  :root:not([data-theme="light"]) { }
  @media (prefers-color-scheme: dark) {
    :root:not([data-theme="light"]) { --bg: #0a0f1a; --line: #1e293b; --muted: #94a3b8; }
  }
  :root[data-theme="dark"] { --bg: #0a0f1a; --line: #1e293b; --muted: #94a3b8; }
  body { background: var(--bg); margin: 0; }
  :root:not([data-lang="ar"]) [lang="ar-Latn-LB"] { display: none; }
  :root[data-lang="ar"] [lang="en"] { display: none; }
</style>
<div class="langbar">
  <div class="langtoggle" data-lang-toggle role="group" aria-label="Language / Logha">
    <button type="button" data-set-lang="en" aria-pressed="true">EN</button>
    <button type="button" data-set-lang="ar" aria-pressed="false">3arabi</button>
  </div>
</div>
<h2>
  <span lang="en">How a request travels</span>
  <span lang="ar-Latn-LB">Kif el request byemshe</span>
</h2>
<p lang="en">The browser asks the server over HTTP.</p>
<p lang="ar-Latn-LB">El browser byes2al el server 3a HTTP.</p>
<table>
  <tr><th><span lang="en">Status</span><span lang="ar-Latn-LB">El 7ale</span></th></tr>
  <tr><td data-lang-exempt><code>200</code></td></tr>
</table>
<svg viewBox="0 0 200 40">
  <text x="10" y="20" lang="en">Request</text>
  <text x="10" y="20" lang="ar-Latn-LB">Talab</text>
</svg>
<img src="a.png" alt="Login screen" data-ar-alt="Shashet el login">
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>
<script>
  try { var v = localStorage.getItem("oc-artifact-lang"); } catch (e) { v = null; }
</script>
"""


def self_test():
    want_dirty = set(cid for cid, _ in CHECKS)
    dirty = analyze(DIRTY)
    fired = set(cid for cid in dirty if dirty[cid])
    missing = want_dirty - fired
    clean = analyze(CLEAN)
    noise = dict((cid, msgs) for cid, msgs in clean.items() if msgs)

    print("dirty fixture: %d of %d checks fired" % (len(fired), len(want_dirty)))
    for cid in sorted(missing):
        print("        did not fire: %s" % cid)
    print("clean fixture: %d checks fired" % len(noise))
    for cid, msgs in sorted(noise.items()):
        for m in msgs[:4]:
            print("        %s: %s" % (cid, m))
    print()
    if missing or noise:
        print("self-test failed")
        return 1
    print("self-test passed: every check fires on the broken page and none on the good one")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    paths = [a for a in argv[1:] if not a.startswith("-")]
    if not paths:
        print(__doc__.strip())
        return 2
    worst = 0
    for p in paths:
        if not os.path.isfile(p):
            print("no such file: %s" % p)
            worst = 2
            continue
        html = io.open(p, encoding="utf-8", errors="replace").read()
        worst = max(worst, 1 if report(analyze(html), p) else 0)
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv))
