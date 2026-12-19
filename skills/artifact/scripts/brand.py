#!/usr/bin/env python3
"""Read a project's branding out of its codebase, for an artifact built about that project.

Detected, never invented. Every field that cannot be resolved comes back null and is named in
"missing", so the caller asks for it instead of guessing a product's colour wrong. A guessed
brand is worse than a plain one: the reader trusts it, forwards it, and the owner has to
correct it.

Standard library only, offline, read-only. Every value carries the file it came from, because
some of the probes are heuristics over configuration files and a human has to be able to check
them.

Run:  python3 brand.py [path]          JSON
      python3 brand.py [path] --css    a paste-ready :root block
      python3 brand.py --self-test
"""
import glob
import io
import json
import os
import re
import shutil
import sys
import tempfile

SKIP_DIRS = {"node_modules", ".git", ".next", ".nuxt", "dist", "build", "out", "vendor",
             "target", "__pycache__", ".venv", "venv", "coverage", ".turbo", ".cache"}

STYLE_GLOBS = [
    "app/globals.css", "app/global.css", "src/app/globals.css", "src/index.css",
    "src/main.css", "src/styles/*.css", "styles/*.css", "assets/css/*.css",
    "src/assets/css/*.css", "public/css/*.css", "resources/css/*.css", "css/*.css",
    "*.css",
]

MANIFESTS = ["public/manifest.json", "public/site.webmanifest", "public/manifest.webmanifest",
             "static/manifest.json", "src/manifest.json", "app/manifest.json",
             "manifest.json", "site.webmanifest"]

LOGO_DIRS = ["public", "static", "assets", "src/assets", "app/assets", "resources/images",
             "src/images", "public/images", "public/img", "src/public"]
LOGO_EXT = (".svg", ".png", ".webp", ".jpg", ".jpeg")

COLOR = r"(#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)|oklch\([^)]*\))"

FIELDS = ["name", "logo", "accent", "accent_dark", "bg", "surface", "fg", "muted", "line",
          "font_sans", "font_mono", "radius"]


def read(path, limit=400000):
    try:
        return io.open(path, encoding="utf-8", errors="replace").read(limit)
    except (IOError, OSError):
        return ""


def walk(root, want_ext, cap=4000):
    """Files under root with one of want_ext, skipping dependency and build directories."""
    seen = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            if f.lower().endswith(want_ext):
                yield os.path.join(base, f)
                seen += 1
                if seen >= cap:
                    return


class Brand(object):
    def __init__(self):
        self.values = dict((f, None) for f in FIELDS)
        self.sources = {}

    def set(self, field, value, source):
        """First writer wins. Probes run most authoritative first, so a later heuristic
        never overwrites a value taken from a declared token."""
        if value and not self.values.get(field):
            self.values[field] = value.strip() if isinstance(value, str) else value
            self.sources[field] = source

    def missing(self):
        return [f for f in FIELDS if not self.values.get(f)]

    def as_dict(self):
        return {
            "name": self.values["name"],
            "logo": self.values["logo"],
            "colors": {k: self.values[k] for k in
                       ("accent", "accent_dark", "bg", "surface", "fg", "muted", "line")},
            "fonts": {"sans": self.values["font_sans"], "mono": self.values["font_mono"]},
            "radius": self.values["radius"],
            "sources": self.sources,
            "missing": self.missing(),
        }


def probe_package(root, b):
    p = os.path.join(root, "package.json")
    if not os.path.exists(p):
        return
    try:
        data = json.loads(read(p))
    except ValueError:
        return
    b.set("name", data.get("displayName") or data.get("productName") or data.get("name"),
          "package.json")


def probe_composer(root, b):
    p = os.path.join(root, "composer.json")
    if not os.path.exists(p):
        return
    try:
        data = json.loads(read(p))
    except ValueError:
        return
    name = data.get("name") or ""
    b.set("name", name.split("/")[-1] or None, "composer.json")


def probe_manifest(root, b):
    for rel in MANIFESTS:
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            continue
        try:
            data = json.loads(read(p))
        except ValueError:
            continue
        b.set("name", data.get("name") or data.get("short_name"), rel)
        b.set("accent", data.get("theme_color"), rel)
        b.set("bg", data.get("background_color"), rel)
        icons = data.get("icons") or []
        if isinstance(icons, list) and icons:
            best = sorted(
                [i for i in icons if isinstance(i, dict) and i.get("src")],
                key=lambda i: -len(str(i.get("sizes") or "")))
            if best:
                b.set("logo", {"path": best[0]["src"], "from": rel}, rel)


# Custom properties, in the order a project is most likely to have named them.
CSS_VARS = [
    ("accent", ("--color-primary", "--primary", "--brand", "--brand-primary", "--color-brand",
                "--accent", "--color-accent", "--brand-color", "--primary-color")),
    ("bg", ("--background", "--color-background", "--bg", "--color-bg", "--body-bg")),
    ("surface", ("--surface", "--color-surface", "--card", "--color-card", "--panel")),
    ("fg", ("--foreground", "--color-foreground", "--text", "--color-text", "--body-color")),
    ("muted", ("--muted", "--color-muted", "--text-muted", "--muted-foreground", "--secondary-text")),
    ("line", ("--border", "--color-border", "--line", "--divider", "--color-line")),
]


def probe_css(root, b):
    files = []
    for g in STYLE_GLOBS:
        files.extend(sorted(glob.glob(os.path.join(root, g))))
    files.extend(sorted(walk(root, (".css", ".scss"), cap=400)))
    seen = set()
    for p in files:
        rp = os.path.relpath(p, root)
        if rp in seen or not os.path.isfile(p):
            continue
        seen.add(rp)
        text = read(p)
        for field, names in CSS_VARS:
            for name in names:
                m = re.search(re.escape(name) + r"\s*:\s*" + COLOR, text)
                if m:
                    b.set(field, m.group(1), rp)
                    break
        m = re.search(r"--(?:radius|border-radius|rounded)[\w-]*\s*:\s*([\d.]+(?:px|rem|em))", text)
        if m:
            b.set("radius", m.group(1), rp)
        # A dark block's accent, for the page's own dark theme.
        dark = re.search(r"(?:prefers-color-scheme\s*:\s*dark|\[data-theme=[\"']?dark|\.dark\b)(.{0,1200})",
                         text, re.S)
        if dark:
            for name in CSS_VARS[0][1]:
                m = re.search(re.escape(name) + r"\s*:\s*" + COLOR, dark.group(1))
                if m:
                    b.set("accent_dark", m.group(1), rp + " (dark block)")
                    break
        for fam, field in (("mono", "font_mono"), ("sans", "font_sans")):
            m = re.search(r"--font[\w-]*-?" + fam + r"[\w-]*\s*:\s*([^;]+);", text)
            if m:
                b.set(field, m.group(1).strip(), rp)


def probe_tailwind(root, b):
    """Heuristic: find a primary, brand or accent key and take the first colour near it.

    Tailwind configs nest arbitrarily and are JavaScript rather than data, so this is a read
    of the text and not of the real config. It is reported with its file so a human can check,
    which is the whole reason every value carries a source.
    """
    for p in sorted(glob.glob(os.path.join(root, "tailwind.config.*"))):
        text = read(p)
        rp = os.path.relpath(p, root)
        m = re.search(r"[\"']?(?:primary|brand|accent)[\"']?\s*:\s*(.{0,240})", text, re.S)
        if m:
            c = re.search(COLOR, m.group(1))
            if c:
                b.set("accent", c.group(1), rp)
        m = re.search(r"fontFamily\s*:\s*\{(.{0,400})", text, re.S)
        if m:
            s = re.search(r"sans\s*:\s*\[?\s*[\"']([^\"']+)", m.group(1))
            if s:
                b.set("font_sans", s.group(1), rp)
            mo = re.search(r"mono\s*:\s*\[?\s*[\"']([^\"']+)", m.group(1))
            if mo:
                b.set("font_mono", mo.group(1), rp)
        m = re.search(r"borderRadius\s*:\s*\{[^}]*?[\"']?(?:DEFAULT|md|lg)[\"']?\s*:\s*[\"']([^\"']+)",
                      text, re.S)
        if m:
            b.set("radius", m.group(1), rp)


def probe_fonts(root, b):
    for p in list(walk(root, (".js", ".jsx", ".ts", ".tsx"), cap=600)):
        text = read(p, 60000)
        if "next/font" not in text:
            continue
        m = re.search(r"from\s+[\"']next/font/google[\"']", text)
        if m:
            names = re.findall(r"import\s*\{\s*([A-Z][A-Za-z_0-9, ]*)\}\s*from\s*[\"']next/font/google",
                               text)
            if names:
                first = names[0].split(",")[0].strip().replace("_", " ")
                b.set("font_sans", first, os.path.relpath(p, root))
                return
    for p in list(walk(root, (".html",), cap=200)):
        m = re.search(r"fonts\.googleapis\.com/css2\?family=([A-Za-z0-9+]+)", read(p, 60000))
        if m:
            b.set("font_sans", m.group(1).replace("+", " "), os.path.relpath(p, root))
            return


def probe_logo(root, b):
    candidates = []
    for d in LOGO_DIRS:
        base = os.path.join(root, d)
        if not os.path.isdir(base):
            continue
        for p in walk(base, LOGO_EXT, cap=800):
            candidates.append(p)
    named = [p for p in candidates if "logo" in os.path.basename(p).lower()]
    marks = [p for p in candidates
             if re.search(r"(brand|wordmark|icon|favicon|apple-touch)", os.path.basename(p).lower())]
    for pool in (named, marks):
        if pool:
            # Prefer SVG: it scales into a page header without a second asset.
            pool.sort(key=lambda p: (0 if p.lower().endswith(".svg") else 1, len(p)))
            rp = os.path.relpath(pool[0], root)
            b.set("logo", {"path": rp, "from": "file tree"}, rp)
            return
    for rel in ("public/favicon.svg", "public/favicon.ico", "favicon.ico", "static/favicon.ico"):
        p = os.path.join(root, rel)
        if os.path.exists(p):
            b.set("logo", {"path": rel, "from": "favicon"}, rel)
            return


def probe_readme(root, b):
    p = os.path.join(root, "README.md")
    if not os.path.exists(p):
        return
    m = re.search(r"^#\s+(.+?)\s*$", read(p, 4000), re.M)
    if m:
        b.set("name", re.sub(r"[`*_]", "", m.group(1)), "README.md")


def detect(root):
    b = Brand()
    # Declared data first, heuristics after, so a real token is never overwritten by a guess.
    probe_manifest(root, b)
    probe_css(root, b)
    probe_tailwind(root, b)
    probe_package(root, b)
    probe_composer(root, b)
    probe_fonts(root, b)
    probe_logo(root, b)
    probe_readme(root, b)
    return b


def to_css(b):
    """A :root block, with the file each value came from beside it.

    The source is part of the output rather than a nicety: three of the probes read
    configuration as text, so a value has to be checkable without rerunning the script.
    """
    pairs = [("--brand-accent", "accent"), ("--brand-accent-dark", "accent_dark"),
             ("--brand-bg", "bg"), ("--brand-surface", "surface"), ("--brand-fg", "fg"),
             ("--brand-muted", "muted"), ("--brand-line", "line"),
             ("--brand-radius", "radius"), ("--brand-font", "font_sans"),
             ("--brand-font-mono", "font_mono")]
    rows = [(name, b.values[field], b.sources.get(field, "detected"))
            for name, field in pairs if b.values.get(field)]
    width = max([len("  %s: %s;" % (n, v)) for n, v, _ in rows] or [0]) + 2
    out = [":root {"]
    for name, value, source in rows:
        out.append(("  %s: %s;" % (name, value)).ljust(width) + "/* %s */" % source)
    out.append("}")
    miss = b.missing()
    if miss:
        out.append("")
        out.append("/* not detected, ask rather than invent: %s */" % ", ".join(miss))
    return "\n".join(out)


def fixture_branded(root):
    os.makedirs(os.path.join(root, "public"))
    os.makedirs(os.path.join(root, "app"))
    io.open(os.path.join(root, "package.json"), "w").write(
        '{"name": "acme-web", "displayName": "Acme Rentals"}')
    io.open(os.path.join(root, "public", "manifest.json"), "w").write(
        '{"name": "Acme Rentals", "theme_color": "#1d4ed8", "background_color": "#f8fafc",'
        ' "icons": [{"src": "/logo-512.png", "sizes": "512x512"}]}')
    io.open(os.path.join(root, "tailwind.config.js"), "w").write(
        "module.exports = { theme: { extend: { colors: { primary: { 500: '#1d4ed8' } },"
        " fontFamily: { sans: ['Inter', 'sans-serif'], mono: ['IBM Plex Mono'] },"
        " borderRadius: { DEFAULT: '12px' } } } }")
    io.open(os.path.join(root, "app", "globals.css"), "w").write(
        ":root { --color-primary: #1d4ed8; --background: #f8fafc; --surface: #ffffff;\n"
        "  --foreground: #0f172a; --muted: #64748b; --border: #e2e8f0; --radius: 12px; }\n"
        "@media (prefers-color-scheme: dark) { :root { --color-primary: #60a5fa; } }\n")
    io.open(os.path.join(root, "public", "logo.svg"), "w").write("<svg></svg>")


def fixture_bare(root):
    io.open(os.path.join(root, "main.py"), "w").write("print('hello')\n")


def self_test():
    problems = []
    branded = tempfile.mkdtemp()
    bare = tempfile.mkdtemp()
    try:
        fixture_branded(branded)
        fixture_bare(bare)
        b = detect(branded)
        want = {"name": "Acme Rentals", "accent": "#1d4ed8", "bg": "#f8fafc",
                "surface": "#ffffff", "fg": "#0f172a", "muted": "#64748b",
                "line": "#e2e8f0", "radius": "12px", "accent_dark": "#60a5fa",
                "font_sans": "Inter", "font_mono": "IBM Plex Mono"}
        for field, expected in sorted(want.items()):
            got = b.values.get(field)
            if got != expected:
                problems.append("branded: %s is %r, expected %r" % (field, got, expected))
        if not b.values.get("logo"):
            problems.append("branded: no logo found")
        for field in sorted(want) + ["logo"]:
            if field not in b.sources:
                problems.append("branded: %s carries no source" % field)

        n = detect(bare)
        for field in FIELDS:
            if n.values.get(field):
                problems.append("bare: invented %s = %r" % (field, n.values[field]))
        if sorted(n.missing()) != sorted(FIELDS):
            problems.append("bare: missing list does not name every field")
    finally:
        shutil.rmtree(branded, ignore_errors=True)
        shutil.rmtree(bare, ignore_errors=True)

    for p in problems:
        print("        %s" % p)
    print()
    if problems:
        print("self-test failed: %d problem(s)" % len(problems))
        return 1
    print("self-test passed: every field read from a branded project, none invented for a bare one")
    return 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    args = [a for a in argv[1:] if not a.startswith("-")]
    root = args[0] if args else "."
    if not os.path.isdir(root):
        print("no such directory: %s" % root)
        return 2
    b = detect(root)
    if "--css" in argv:
        print(to_css(b))
    else:
        print(json.dumps(b.as_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
