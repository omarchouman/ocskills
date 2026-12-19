#!/usr/bin/env python3
"""Structural checks for this repository.

Every check here replaces a written rule. If you are tempted to add a convention to
CLAUDE.md, first ask whether it belongs in this file instead: a check cannot be
forgotten, and a written rule can.

Run: python3 scripts/validate.py
"""
import glob
import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

failures = []
checks_run = 0


def check(name):
    """Register a check and return a reporter for its failures."""
    global checks_run
    checks_run += 1
    found = []

    def fail(msg):
        found.append(msg)

    def done():
        if found:
            failures.append((name, found))
            print("FAIL  %s" % name)
            for f in found[:12]:
                print("        %s" % f)
            if len(found) > 12:
                print("        ... and %d more" % (len(found) - 12))
        else:
            print("ok    %s" % name)

    return fail, done


def _strip_code(text):
    """Remove fenced code blocks and inline code.

    Markdown inside a fence is a sample, not a link: a template showing
    `[label](path)` is documenting syntax, not pointing anywhere. Scanning it
    produces failures that can only be silenced by making the documentation worse.
    """
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"~~~.*?~~~", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def _strip_fences(text):
    """Remove fenced blocks only, keeping inline code.

    Check 7 needs this rather than _strip_code: a section number inside a fence is part of
    a documented format, but inline code is what marks a reference as pointing at another
    skill, and removing it makes every qualified reference look bare.
    """
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"~~~.*?~~~", "", text, flags=re.S)


def markdown_files():
    return sorted(
        p for p in glob.glob("**/*.md", recursive=True)
        if not p.startswith(".git/")
    )


# 1. Typography. The repo deliberately contains no em-dashes or lookalikes.
fail, done = check("no em-dashes or dash lookalikes in Markdown")
BANNED = {"—": "em-dash", "―": "horizontal bar",
          "‒": "figure dash", "−": "minus sign"}
for p in markdown_files():
    for i, line in enumerate(io.open(p, encoding="utf-8"), 1):
        for ch, label in BANNED.items():
            if ch in line:
                fail("%s:%d contains %s" % (p, i, label))
done()

# 2. Cross-references between skills must resolve to a real section.
fail, done = check("cross-references resolve to an existing section")
sections = {}
for p in glob.glob("skills/*/SKILL.md"):
    name = p.split(os.sep)[1]
    body = io.open(p, encoding="utf-8").read()
    sections[name] = {
        m.group(1) for m in re.finditer(r"^#{2,3} (\d+(?:\.\d+)?)\.? ", body, re.M)
    }
# Any skill, not only the practice ones: a reference into remove-slop or
# interface-craft strands exactly as silently as one into backend-practices.
SKILL_REF = re.compile(r"`(%s)` §(\d+(?:\.\d+)?)" % "|".join(sorted(sections)))
for p in markdown_files():
    text = io.open(p, encoding="utf-8").read()
    for m in SKILL_REF.finditer(text):
        skill, sec = m.group(1), m.group(2)
        if skill not in sections:
            fail("%s references unknown skill `%s`" % (p, skill))
        elif sec not in sections[skill]:
            fail("%s references `%s` §%s which does not exist" % (p, skill, sec))
done()

# 3. Every skill needs frontmatter whose name matches its directory, because the
#    directory is how the plugin loader finds it and the name is how it is invoked.
fail, done = check("skill frontmatter present, valid and matching its directory")
skill_dirs = sorted(os.path.dirname(p) for p in glob.glob("skills/*/SKILL.md"))
for d in skill_dirs:
    text = io.open(os.path.join(d, "SKILL.md"), encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        fail("%s/SKILL.md has no YAML frontmatter" % d)
        continue
    fm = m.group(1)
    nm = re.search(r"^name:\s*(\S+)\s*$", fm, re.M)
    expected = os.path.basename(d)
    if not nm:
        fail("%s/SKILL.md frontmatter has no name" % d)
    elif nm.group(1) != expected:
        fail("%s/SKILL.md name is '%s', expected '%s'" % (d, nm.group(1), expected))
    if not re.search(r"^description:", fm, re.M):
        fail("%s/SKILL.md frontmatter has no description" % d)
done()

# 4. The manifest and the filesystem must agree, in both directions. A skill on disk
#    but absent from the manifest never loads; one in the manifest but absent from disk
#    breaks installation.
fail, done = check("plugin manifest and skills/ agree in both directions")
try:
    manifest = json.load(open(".claude-plugin/plugin.json"))
    json.load(open(".claude-plugin/marketplace.json"))
except Exception as exc:
    fail("manifest does not parse: %s" % exc)
    manifest = {"skills": []}
listed = {s.lstrip("./").rstrip("/") for s in manifest.get("skills", [])}
on_disk = {d.replace(os.sep, "/") for d in skill_dirs}
for missing in sorted(listed - on_disk):
    fail("manifest lists %s which does not exist" % missing)
for unlisted in sorted(on_disk - listed):
    fail("%s exists but is not in plugin.json skills" % unlisted)
done()

# 5. Reference files are only reachable if a SKILL.md points at them, and a pointer to
#    a missing file is a dead end mid-task.
fail, done = check("reference files are linked, and every link resolves")
for d in skill_dirs:
    text = io.open(os.path.join(d, "SKILL.md"), encoding="utf-8").read()
    linked = set(re.findall(r"references/([A-Za-z0-9._-]+\.md)", text))
    present = {os.path.basename(p) for p in glob.glob(os.path.join(d, "references", "*.md"))}
    for dangling in sorted(linked - present):
        fail("%s/SKILL.md links references/%s which is missing" % (d, dangling))
    for orphan in sorted(present - linked):
        fail("%s/references/%s is never linked from SKILL.md" % (d, orphan))
done()

# 6. Relative Markdown links must point at files that exist.
fail, done = check("relative Markdown links resolve")
for p in markdown_files():
    base = os.path.dirname(p)
    text = _strip_code(io.open(p, encoding="utf-8").read())
    for m in re.finditer(r"\[[^\]]*\]\(([^)#:]+)\)", text):
        target = m.group(1).strip()
        if target.startswith(("http", "mailto", "#", "/")):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(base, target))):
            fail("%s links %s which does not exist" % (p, target))
done()

# 7. A section reference inside a file must point at a heading in that same file, or, for a
#    reference file with no numbered headings of its own, in the SKILL.md it belongs to.
#    Renumbering sections is routine and silently strands these. The fallback exists because
#    a reference file naturally cites its own skill: without it, every such file was skipped
#    outright and a typo in one could never fail.
fail, done = check("internal section references resolve within their own file")
skill_sections = {}
for p_ in glob.glob("skills/*/SKILL.md"):
    skill_sections[p_.split(os.sep)[1]] = {
        m.group(1) for m in re.finditer(
            r"^#{2,3} (\d+(?:\.\d+)?)\.? ", io.open(p_, encoding="utf-8").read(), re.M)
    }
for p_ in markdown_files():
    # A section number inside a fenced block is part of a format being documented, not a
    # reference to follow. Checks 6 and 8 already strip code for the same reason.
    text = _strip_fences(io.open(p_, encoding="utf-8").read())
    own = {m.group(1) for m in re.finditer(r"^#{2,3} (\d+(?:\.\d+)?)\.? ", text, re.M)}
    if not own:
        parts = p_.split(os.sep)
        if len(parts) > 2 and parts[0] == "skills" and parts[1] in skill_sections:
            own = skill_sections[parts[1]]
    if not own:
        continue
    for m in re.finditer(r"(?<!`)\u00a7(\d+(?:\.\d+)?)", text):
        # Skip refs qualified by a skill name; check 2 already covers those.
        start = max(0, m.start() - 40)
        if re.search(r"`[a-z][a-z-]*` $", text[start:m.start()]):
            continue
        if m.group(1) not in own:
            fail("%s references \u00a7%s with no such section in that file"
                 % (p_, m.group(1)))
done()

# 8. In-document anchor links must match a real heading. Renumbering sections rewrites
#    the headings and silently strands every anchor pointing at them.
fail, done = check("in-document anchor links match a heading")


def _slug(heading):
    s = re.sub(r"[^\w\s-]", "", heading.lower())
    return re.sub(r"\s+", "-", s.strip())


for p_ in markdown_files():
    # Fences only. _strip_code would remove inline code too, and a heading written as
    # "`security-check`, step by step" would lose the word it is named after, so its slug
    # would never match the anchor GitHub generates, which only drops the backticks.
    text = _strip_fences(io.open(p_, encoding="utf-8").read())
    anchors = {_slug(m.group(1)) for m in re.finditer(r"^#{1,6} (.+)$", text, re.M)}
    for m in re.finditer(r"\]\(#([^)]+)\)", text):
        if m.group(1) not in anchors:
            fail("%s links #%s with no matching heading" % (p_, m.group(1)))
done()

# 10. A plugin version pins the installed copy, so a skill change that ships without a
#     version bump reaches nobody: `plugin update` reports "already at the latest version"
#     and is right. This cost a real session once, with an alias pointing at a skill the
#     installed plugin did not have.
fail, done = check("skill changes come with a version bump")


def _version_at(ref):
    try:
        blob = subprocess.check_output(
            ["git", "show", "%s:.claude-plugin/plugin.json" % ref],
            stderr=subprocess.DEVNULL).decode("utf-8")
        return json.loads(blob).get("version")
    except (subprocess.CalledProcessError, OSError, ValueError):
        return None


try:
    parents = subprocess.check_output(
        ["git", "rev-list", "--parents", "-n", "1", "HEAD"],
        stderr=subprocess.DEVNULL).decode("utf-8").split()
except (subprocess.CalledProcessError, OSError):
    parents = []

# Only a plain commit with one parent. A merge legitimately carries other people's
# skill changes, and the root commit has nothing to compare against.
if len(parents) == 2:
    changed = subprocess.check_output(
        ["git", "diff", "--name-only", "HEAD~1", "HEAD"],
        stderr=subprocess.DEVNULL).decode("utf-8").split()
    # Content only. Deleting a stray .pyc that landed under skills/ is not a change that
    # reaches an installer, and failing it forces a version published for nothing.
    def _is_content(f):
        if not f.startswith("skills/"):
            return False
        return not (f.endswith((".pyc", ".pyo")) or "__pycache__/" in f
                    or os.path.basename(f) == ".DS_Store")

    touched = [f for f in changed if _is_content(f)]
    if touched:
        before, after = _version_at("HEAD~1"), _version_at("HEAD")
        if before is not None and before == after:
            fail("HEAD changes %d file(s) under skills/ but leaves version at %s"
                 % (len(touched), after))
            fail("installers are pinned to a version, so bump it or amend this commit")
done()

# 9. No agent attribution anywhere in history. Rewriting history to remove one is
#    expensive, so catching it before it spreads is the whole point.
fail, done = check("no agent attribution in commit messages")
try:
    log = subprocess.check_output(
        ["git", "log", "--format=%B"], stderr=subprocess.DEVNULL
    ).decode("utf-8", "replace")
    for pattern in (r"Co-Authored-By:\s*Claude", r"Generated with \[?Claude Code"):
        if re.search(pattern, log, re.I):
            fail("history contains %s" % pattern)
except Exception:
    print("      (skipped history check: not a git repository)")
done()

print()
if failures:
    print("%d of %d checks failed" % (len(failures), checks_run))
    sys.exit(1)
print("all %d checks passed" % checks_run)
