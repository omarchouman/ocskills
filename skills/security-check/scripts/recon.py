#!/usr/bin/env python3
"""Deterministic reconnaissance for a security check. Read-only, offline, seconds.

This runs before any pass. It does not attack anything: it sends no request, opens no
socket and changes no file. It answers the questions every later pass would otherwise
rediscover (what the stack is, which routes exist, which of them mutate state) and settles
the mechanical findings outright, so no agent spends a turn deciding whether DEBUG is on.

Everything it reports is `read-the-code` confidence by definition. A finding here is a
candidate: a request has to confirm it before it can be rated high. The exceptions are the
inventory items and the absence checks (no lockfile, no SECURITY.md), which are facts about
the repository rather than claims about its behaviour.

Usage:
    python3 recon.py [path]            report findings and inventory
    python3 recon.py [path] --json     the same, machine readable
    python3 recon.py [path] --brand    product name, logo and colour for the report
    python3 recon.py --self-test       prove every check can fire, and that none fires
                                       on a clean project
"""
import argparse
import json
import os
import re
import subprocess
import sys

# A file that defines the patterns is not a project that violates them. Without this the
# scanner reports itself, which is the first thing anyone notices and the last thing they
# trust it after.
SELF = os.path.abspath(__file__)

# CI configuration lives in dotted directories. Skipping every dot directory made the two
# CI checks structurally incapable of firing, which the self-test caught.
KEEP_DOT_DIRS = {".github", ".circleci", ".gitlab", ".buildkite"}

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build", ".next", "out", "target",
    "__pycache__", ".venv", "venv", "env", ".tox", "coverage", ".cache", ".idea",
    "test", "tests", "spec", "specs", "fixtures", "__tests__", "e2e", "cypress",
}
TEXT_EXT = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".rb", ".php", ".go", ".java",
    ".kt", ".cs", ".rs", ".ex", ".exs", ".yml", ".yaml", ".json", ".toml", ".ini",
    ".cfg", ".conf", ".env", ".sh", ".html", ".vue", ".svelte",
}

# Each: id, severity hint, section of the standard, human description, regex.
# The severity is a hint only. Rating happens against the app, per references/rating.md.
PATTERN_CHECKS = [
    ("debug-enabled", "medium", "7",
     "Debug mode enabled in committed configuration",
     r"(?i)\b(DEBUG\s*[:=]\s*True|APP_DEBUG\s*=\s*true|app\.debug\s*=\s*True"
     r"|FLASK_DEBUG\s*=\s*1|display_errors\s*=\s*On)\b"),
    ("cors-permissive", "medium", "6",
     "CORS allows any origin, or reflects whatever asked",
     r"(?i)(Access-Control-Allow-Origin[\"'\s:=,]+\*"
     r"|origin\s*[:=]\s*[\"']\*[\"']"
     r"|cors\(\s*\{\s*origin\s*:\s*true)"),
    ("tls-verify-disabled", "high", "6",
     "Certificate verification disabled",
     r"(?i)(verify\s*=\s*False|rejectUnauthorized\s*:\s*false"
     r"|InsecureSkipVerify\s*:\s*true|CURLOPT_SSL_VERIFYPEER\s*,\s*(?:0|false))"),
    ("weak-password-hash", "high", "2.1",
     "Password hashed with a general-purpose digest",
     r"(?i)(md5|sha1|sha256|sha512)\s*\(\s*[^)]*passw"),
    ("sql-concatenation", "high", "4.2",
     "Query assembled by concatenation or interpolation",
     r"(?i)(execute\s*\(\s*[\"'][^\"']*(?:SELECT|INSERT|UPDATE|DELETE)[^\"']*[\"']\s*(?:\+|%|\.)"
     r"|f[\"'][^\"']*(?:SELECT|UPDATE|DELETE)[^\"']*\{)"),
    ("token-in-localstorage", "medium", "2.3",
     "Auth token stored where any script on the page can read it",
     r"(?i)localStorage\.setItem\(\s*[\"'][^\"']*(token|jwt|auth|session)"),
    ("insecure-random", "high", "8",
     "Non-cryptographic randomness used for a security value",
     r"(?i)(Math\.random\(\)|random\.random\(\)|rand\(\))"
     r"[^\n;]{0,60}(token|secret|passw|reset|nonce|otp)"
     r"|(token|secret|passw|reset|nonce|otp)[^\n;]{0,60}"
     r"(Math\.random\(\)|random\.random\(\)|rand\(\))"),
    ("dangerous-html", "medium", "4.3",
     "Untrusted value written into the page as markup",
     r"(dangerouslySetInnerHTML|v-html\s*=|\.innerHTML\s*=\s*[^\"'\n]|\{\{\{)"),
    ("eval-on-input", "high", "4.4",
     "Code built from data at runtime",
     r"(?<![\w.])(eval\s*\(|new Function\s*\(|exec\s*\(\s*(?:request|req|input|params))"),
    ("unsafe-deserialization", "high", "4.4",
     "Untrusted data deserialized into objects",
     r"(pickle\.loads?\s*\(|yaml\.load\s*\((?![^)]*Safe)|Marshal\.load\s*\("
     r"|unserialize\s*\(\s*\$_)"),
    ("secret-in-tree", "high", "5",
     "Credential-shaped value in a tracked file",
     r"(?i)(sk_live_[0-9a-z]{10,}|AKIA[0-9A-Z]{16}"
     r"|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"
     r"|(?:api[_-]?key|secret[_-]?key|access[_-]?token|client[_-]?secret|password)"
     r"\s*[:=]\s*[\"'][^\"'\s$<{]{12,}[\"'])"),
]

ROUTE_PATTERNS = [
    # (framework hint, regex with a method group where the framework states one)
    ("express/koa", r"(?:app|router)\.(get|post|put|patch|delete)\(\s*[\"']([^\"']+)"),
    ("flask/fastapi", r"@\w+\.(get|post|put|patch|delete)\(\s*[\"']([^\"']+)"),
    ("flask", r"@\w+\.route\(\s*[\"']([^\"']+)[\"'][^)]*methods\s*=\s*\[([^\]]+)"),
    ("rails", r"^\s*(get|post|put|patch|delete)\s+[\"']([^\"']+)"),
    ("laravel", r"Route::(get|post|put|patch|delete)\(\s*[\"']([^\"']+)"),
    ("go", r"\.(?:HandleFunc|Handle)\(\s*[\"']([^\"']+)"),
]
MUTATING = {"post", "put", "patch", "delete"}

STACK_MARKERS = [
    ("package.json", "node"), ("requirements.txt", "python"),
    ("pyproject.toml", "python"), ("Gemfile", "ruby"), ("composer.json", "php"),
    ("go.mod", "go"), ("Cargo.toml", "rust"), ("pom.xml", "java"),
    ("build.gradle", "java"), ("mix.exs", "elixir"),
]
LOCKFILES = {
    "node": ["package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb"],
    "python": ["poetry.lock", "requirements.lock", "uv.lock", "Pipfile.lock"],
    "ruby": ["Gemfile.lock"], "php": ["composer.lock"], "rust": ["Cargo.lock"],
    "go": ["go.sum"], "java": [], "elixir": ["mix.lock"],
}
AUDIT_COMMAND = {
    "node": "npm audit --omit=dev", "python": "pip-audit",
    "ruby": "bundle audit", "php": "composer audit", "rust": "cargo audit",
    "go": "govulncheck ./...", "java": "mvn dependency-check:check", "elixir": "mix deps.audit",
}


class Finding(object):
    def __init__(self, cid, level, section, what, where):
        self.cid, self.level, self.section = cid, level, section
        self.what, self.where = what, where

    def as_dict(self):
        return {"id": self.cid, "level_hint": self.level, "standard": "security-check §%s" % self.section,
                "what": self.what, "where": self.where, "confidence": "read-the-code"}


def walk(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS
                   and (not d.startswith(".") or d in KEEP_DOT_DIRS)]
        for f in files:
            p = os.path.join(base, f)
            if os.path.abspath(p) == SELF:
                continue
            if os.path.splitext(f)[1].lower() in TEXT_EXT or f.startswith(".env"):
                try:
                    if os.path.getsize(p) < 600_000:
                        yield p
                except OSError:
                    pass


def read(p):
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def git(root, *args):
    try:
        out = subprocess.run(("git",) + args, cwd=root, capture_output=True,
                             text=True, timeout=60)
        return out.stdout if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def redact(line):
    """Never print a live credential in full. The report needs enough to find it, not
    enough to use it, and a report gets pasted into chat threads and ticket systems."""
    line = line.strip()[:200]
    return re.sub(r"[\"']([^\"'\s]{8,})[\"']",
                  lambda m: '"%s...redacted"' % m.group(1)[:4], line)


def scan(root):
    findings, routes, stack = [], [], set()

    for marker, lang in STACK_MARKERS:
        if os.path.exists(os.path.join(root, marker)):
            stack.add(lang)

    for p in walk(root):
        rel = os.path.relpath(p, root)
        text = read(p)
        if not text:
            continue
        for cid, level, section, what, pattern in PATTERN_CHECKS:
            for m in re.finditer(pattern, text):
                line_no = text.count("\n", 0, m.start()) + 1
                line = text.splitlines()[line_no - 1] if text.splitlines() else ""
                findings.append(Finding(cid, level, section, what,
                                        "%s:%d  %s" % (rel, line_no, redact(line))))
                break
        for hint, pattern in ROUTE_PATTERNS:
            for m in re.finditer(pattern, text, re.M):
                groups = [g for g in m.groups() if g]
                method = next((g.lower() for g in groups
                               if g.lower().strip("[]\"' ") in
                               {"get", "post", "put", "patch", "delete"}), "?")
                path = next((g for g in groups if g.startswith("/")), groups[-1])
                routes.append({"method": method, "path": path, "file": rel,
                               "framework": hint,
                               "mutates": method in MUTATING or method == "?"})

    # Absence checks. These are facts about the repository, not readings of its behaviour.
    in_git = os.path.isdir(os.path.join(root, ".git"))
    tracked = [f for f in git(root, "ls-files").split("\n") if f] if in_git else \
        [os.path.relpath(p, root) for p in walk(root)]
    for f in sorted(tracked):
        base = os.path.basename(f)
        if base.startswith(".env") and not re.search(r"(example|sample|template|dist)$", base):
            findings.append(Finding(
                "committed-env", "high", "5",
                "An environment file is %s" % ("tracked in git" if in_git else "present in the tree"),
                f))
    for lang in sorted(stack):
        wanted = LOCKFILES.get(lang, [])
        if wanted and not any(os.path.exists(os.path.join(root, w)) for w in wanted):
            findings.append(Finding("no-lockfile", "medium", "9",
                                    "No committed lockfile for %s, so builds are not reproducible" % lang,
                                    "expected one of: %s" % ", ".join(wanted)))
    if not any(os.path.exists(os.path.join(root, n))
               for n in ("SECURITY.md", ".github/SECURITY.md", "docs/SECURITY.md")):
        findings.append(Finding("no-security-md", "low", "10",
                                "No SECURITY.md, so a researcher has no route to report privately",
                                "repository root"))

    ci_files = [p for p in walk(root)
                if ".github/workflows" in p.replace(os.sep, "/")
                or os.path.basename(p) in {".gitlab-ci.yml", "Jenkinsfile", ".circleci/config.yml"}]
    ci_text = "\n".join(read(p) for p in ci_files)
    if ci_files:
        # Only where there is something to audit. A repository with no dependency manifest
        # cannot run a meaningful dependency audit, and reporting one is the kind of
        # always-true finding that teaches a reader to skim the list.
        if stack and not re.search(r"(?i)(npm audit|pip-audit|bundle audit|composer audit|cargo audit"
                         r"|govulncheck|snyk|dependabot|trivy|osv-scanner|dependency-check)", ci_text):
            findings.append(Finding("no-dependency-audit-in-ci", "medium", "9",
                                    "CI runs no dependency audit, so a new advisory is noticed by nobody",
                                    "%d CI file(s)" % len(ci_files)))
        if not re.search(r"(?i)(gitleaks|trufflehog|detect-secrets|git-secrets|secret.scan)", ci_text):
            findings.append(Finding("no-secret-scan-in-ci", "medium", "5",
                                    "CI runs no secret scan, so a committed credential ships silently",
                                    "%d CI file(s)" % len(ci_files)))

    # History. A credential deleted from the tree is still in every clone and fork.
    if os.path.isdir(os.path.join(root, ".git")):
        hist = git(root, "log", "--all", "-p", "--max-count=400", "--diff-filter=AM")
        secret_re = next(p for cid, _, _, _, p in PATTERN_CHECKS if cid == "secret-in-tree")
        seen = set()
        for m in re.finditer(secret_re, hist):
            frag = m.group(0)[:24]
            if frag not in seen:
                seen.add(frag)
                findings.append(Finding(
                    "secret-in-history", "high", "5",
                    "Credential-shaped value in git history, reachable in every clone and fork",
                    redact(m.group(0))))
            if len(seen) >= 5:
                break

    deduped, keys = [], set()
    for f in findings:
        k = (f.cid, f.where.split("  ")[0])
        if k not in keys:
            keys.add(k)
            deduped.append(f)
    return deduped, routes, sorted(stack)


def brand(root):
    """What the report should be branded as. Detected, never invented: an unresolved field
    comes back null so the caller asks instead of guessing a name wrong."""
    out = {"name": None, "logo": None, "color": None, "sources": []}
    pkg = os.path.join(root, "package.json")
    if os.path.exists(pkg):
        try:
            data = json.loads(read(pkg))
            out["name"] = data.get("displayName") or data.get("name")
            out["sources"].append("package.json")
        except ValueError:
            pass
    for manifest in ("public/manifest.json", "static/manifest.json", "manifest.json",
                     "public/site.webmanifest"):
        p = os.path.join(root, manifest)
        if os.path.exists(p):
            try:
                data = json.loads(read(p))
                out["name"] = data.get("name") or out["name"]
                out["color"] = data.get("theme_color") or out["color"]
                out["sources"].append(manifest)
            except ValueError:
                pass
    if not out["name"]:
        readme = os.path.join(root, "README.md")
        if os.path.exists(readme):
            m = re.search(r"^#\s+(.+)$", read(readme), re.M)
            if m:
                out["name"] = m.group(1).strip()
                out["sources"].append("README.md")
    for p in walk(root):
        if out["color"]:
            break
        if os.path.basename(p) in {"tailwind.config.js", "tailwind.config.ts"}:
            m = re.search(r"(?i)primary[\"']?\s*:\s*[\"'](#[0-9a-f]{3,8})", read(p))
            if m:
                out["color"], _ = m.group(1), out["sources"].append(os.path.relpath(p, root))
        elif p.endswith((".css", ".scss")):
            m = re.search(r"--(?:color-)?(?:primary|brand|accent)[^:]*:\s*(#[0-9a-f]{3,8})",
                          read(p), re.I)
            if m:
                out["color"], _ = m.group(1), out["sources"].append(os.path.relpath(p, root))
    for cand in ("public/logo.svg", "public/logo.png", "src/assets/logo.svg",
                 "assets/logo.svg", "public/favicon.svg", "public/favicon.ico",
                 "static/logo.svg"):
        if os.path.exists(os.path.join(root, cand)):
            out["logo"] = cand
            break
    return out


DIRTY = {
    "app.py": (
        "DEBUG = True\n"
        "import pickle, random\n"
        "def login(p):\n"
        "    return md5(p_password)\n"
        "def q(uid):\n"
        "    cur.execute('SELECT * FROM users WHERE id=' + uid)\n"
        "def load(b):\n"
        "    return pickle.loads(b)\n"
        "def tok():\n"
        "    token = random.random()\n"
        "    return eval(token)\n"
    ),
    "client.js": (
        "localStorage.setItem('auth_token', t)\n"
        "el.innerHTML = userInput\n"
        "fetch(u, {rejectUnauthorized: false})\n"
        "res.setHeader('Access-Control-Allow-Origin', '*')\n"
    ),
    "config.yml": "api_key: \"abcd1234efgh5678ijkl\"\n",
    ".env": "SECRET_KEY=whatever\n",
    "package.json": "{\"name\": \"dirty\"}\n",
    ".github/workflows/ci.yml": "jobs:\n  build:\n    steps:\n      - run: npm test\n",
}
CLEAN = {
    "app.py": (
        "DEBUG = False\n"
        "from argon2 import PasswordHasher\n"
        "import secrets, yaml\n"
        "def login(p):\n"
        "    return PasswordHasher().hash(p)\n"
        "def q(uid):\n"
        "    cur.execute('SELECT * FROM users WHERE id = %s', (uid,))\n"
        "def load(b):\n"
        "    return yaml.load(b, Loader=yaml.SafeLoader)\n"
        "def tok():\n"
        "    return secrets.token_urlsafe(32)\n"
    ),
    "client.js": (
        "sessionStorage.setItem('theme', t)\n"
        "el.textContent = userInput\n"
        "res.setHeader('Access-Control-Allow-Origin', 'https://app.example.com')\n"
    ),
    "package.json": "{\"name\": \"clean\"}\n",
    "package-lock.json": "{}\n",
    "SECURITY.md": "Report to security@example.com\n",
    ".env.example": "SECRET_KEY=\n",
    ".github/workflows/ci.yml": (
        "jobs:\n  build:\n    steps:\n      - run: npm audit --omit=dev\n"
        "      - run: gitleaks detect\n"
    ),
}


def self_test():
    import shutil
    import tempfile

    def build(tree):
        d = tempfile.mkdtemp()
        for name, body in tree.items():
            p = os.path.join(d, name)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(body)
        return d

    ok = True
    dirty = build(DIRTY)
    clean = build(CLEAN)
    try:
        fired = {f.cid for f in scan(dirty)[0]}
        expected = {cid for cid, _, _, _, _ in PATTERN_CHECKS} | {
            "committed-env", "no-lockfile", "no-security-md",
            "no-dependency-audit-in-ci", "no-secret-scan-in-ci"}
        # secret-in-history needs a repository; the fixture has none.
        missing = expected - fired
        if missing:
            ok = False
            print("FAIL  these checks did not fire on the dirty fixture:")
            for m in sorted(missing):
                print("        %s" % m)
        else:
            print("ok    all %d checks fire on a dirty project" % len(expected))

        stray = {f.cid for f in scan(clean)[0]}
        if stray:
            ok = False
            print("FAIL  these checks fired on the clean fixture:")
            for s in sorted(stray):
                print("        %s" % s)
        else:
            print("ok    no check fires on a clean project")
    finally:
        shutil.rmtree(dirty, ignore_errors=True)
        shutil.rmtree(clean, ignore_errors=True)
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--brand", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if getattr(args, "self_test"):
        return self_test()

    root = os.path.abspath(args.path)
    if args.brand:
        print(json.dumps(brand(root), indent=2))
        return 0

    findings, routes, stack = scan(root)
    if args.json:
        print(json.dumps({"stack": stack, "routes": routes,
                          "findings": [f.as_dict() for f in findings],
                          "audit_command": [AUDIT_COMMAND.get(s) for s in stack]}, indent=2))
        return 0

    print("Stack: %s" % (", ".join(stack) or "not detected"))
    print("Routes: %d, of which %d mutate state"
          % (len(routes), sum(1 for r in routes if r["mutates"])))
    for s in stack:
        if AUDIT_COMMAND.get(s):
            print("Dependency audit to run (needs network, so not run here): %s"
                  % AUDIT_COMMAND[s])
    print()
    if not findings:
        print("No mechanical findings. Everything left needs a request to establish.")
        return 0
    print("%d candidate finding(s). All are read-the-code: a request has to confirm" % len(findings))
    print("any of them before it can be rated high.\n")
    for f in sorted(findings, key=lambda x: {"high": 0, "medium": 1, "low": 2}[x.level]):
        print("  [%-6s] %-26s %s" % (f.level, f.cid, f.what))
        print("           %s  (security-check §%s)" % (f.where, f.section))
    return 0


if __name__ == "__main__":
    sys.exit(main())
