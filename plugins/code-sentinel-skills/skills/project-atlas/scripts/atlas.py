#!/usr/bin/env python3
"""Project atlas: a mind map, a living reference, and an index for one project.

Usage: atlas.py init    [project_dir]   create docs/atlas/ (never overwrites your text)
       atlas.py refresh [project_dir]   rebuild the generated blocks
       atlas.py check   [project_dir]   exit 1 if a block is stale or a link, image, or footnote is broken
Add --no-git to run no git: the mind map, which lists the files git tracks, is then left as it is
(the stop hook does this in a project the user has not trusted).
Stdlib only. Generated text lives between `<!-- atlas:begin NAME -->` and `<!-- atlas:end NAME -->`.
"""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
try:
    LANGS = json.loads((HERE.parents[2] / "lib" / "languages.json").read_text(encoding="utf-8"))
except OSError:  # the skill was copied out of the plugin: fall back to file suffixes
    LANGS = {}
SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", ".next", ".sentinel"}
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
FENCE = re.compile(r" *(`{3,}|~{3,})(.*)")
LIST_ITEM = re.compile(r" *(?:[-*+]|\d+[.)]) ")
URL = re.compile(r"https?://[^\s<>)\]\"'`]+")
LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FOOT_DEF = re.compile(r"^\[\^([^\]]+)\]:\s*(.*)$", re.MULTILINE)
FOOT_REF = re.compile(r"\[\^([^\]]+)\](?!:)")
BLOCK = re.compile(r"<!-- atlas:begin (\w+) -->.*?<!-- atlas:end \1 -->", re.DOTALL)
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)

MINDMAP = """# Mind map

The whole project on one page. Read it before you change structure.

<!-- atlas:begin mindmap -->
<!-- atlas:end mindmap -->

## Notes

Add your own branches, risks, and open questions here. `refresh` never touches this section.
"""
REFERENCE = """# Living reference

The single source of truth for how this project is built and why. Update it in the same change as the code.
Cite every outside fact with a footnote[^example].

## Goal and deliverable

See `.sentinel/GOAL.md`. State the end state in one sentence here.

## Architecture

Name each part, what it owns, and what it talks to.

## Decisions

| Date | Decision | Why | Source |
|---|---|---|---|

## Constraints and risks

## Glossary

## Sources

[^example]: Replace this with a real source: author, title, URL, and the date you read it.
"""
INDEX = """# Index

Every document, heading, screenshot, citation, and footnote in the atlas. Generated; do not edit by hand.

<!-- atlas:begin index -->
<!-- atlas:end index -->
"""


def project_files(root):
    try:  # `-c`: a repository's own configuration must not make git run a program
        done = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "ls-files", "-co",
             "--exclude-standard"], cwd=root, capture_output=True, text=True, check=False)
    except OSError:  # no git on this machine
        done = None
    if done and done.returncode == 0:
        paths = [Path(p) for p in done.stdout.splitlines()]
    else:
        paths = [p.relative_to(root) for p in root.rglob("*") if p.is_file()]
    return sorted(p for p in paths if not SKIP & set(p.parts) and (root / p).is_file())


def lang_of(path):
    for lang in LANGS.values():
        if path.suffix.lower() in lang["exts"] or any(re.fullmatch(p, path.name) for p in lang.get("names", [])):
            return lang["name"]
    return None if LANGS or not path.suffix else path.suffix


def clean(text):
    """Mermaid mind-map nodes break on brackets and quotes."""
    return re.sub(r"[()\[\]{}\"`]", "", text).strip() or "-"


def goal(root):
    try:
        text = (root / ".sentinel" / "GOAL.md").read_text(encoding="utf-8")
    except OSError:
        return "No goal yet: run the end-in-mind skill", []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith(("#", "<!--"))]
    # The same pattern as goal() in lib/sentinel.py; a test compares the 2 readers.
    cmds = re.findall(r"^\s*[-*]?\s*verify:\s*`?([^`\n]+?)`?\s*$", text, re.MULTILINE)
    return (lines[0] if lines else "Goal file is empty"), [c for c in cmds if not c.startswith("<")]


def mindmap(root, files):
    summary, proofs = goal(root)
    langs = Counter(filter(None, map(lang_of, files)))
    tree = {}
    for path in files:
        if len(path.parts) > 1:
            tree.setdefault(path.parts[0], Counter())[path.parts[1] if len(path.parts) > 2 else "."] += 1
    out = ["```mermaid", "mindmap", f"  root(({clean(root.name)}))", "    Goal", f"      {clean(summary)[:90]}",
           "    Proof", *[f"      {clean(p)}" for p in proofs or ["none yet"]],
           "    Languages", *[f"      {clean(n)}: {c} files" for n, c in langs.most_common(8) or [("none", 0)]],
           "    Structure"]
    for top in sorted(tree)[:14]:
        out.append(f"      {clean(top)}/")
        out += [f"        {clean(sub)}/: {n} files" for sub, n in tree[top].most_common(6) if sub != "."]
    return "\n".join([*out, "    Atlas", "      REFERENCE.md", "      INDEX.md", "```"])


def prose(text):
    """Blank out fenced code so examples are not indexed as real links or footnotes."""
    out, fence, item, bullet = [], None, 0, None  # bullet: indent of the list item we may be inside
    for line in text.split("\n"):
        hit = FENCE.match(line)
        indent = len(line) - len(line.lstrip(" "))
        if fence and line.strip() and indent < item:
            fence = None  # the list item that held the fence ended, and so did the fence
        if fence is None and hit and (indent < 4 or bullet is not None) \
                and not (hit.group(1)[0] == "`" and "`" in hit.group(2)):
            fence, item = hit.group(1), bullet + 1 if bullet is not None and indent > bullet else 0
        elif fence and hit and hit.group(1).startswith(fence) and not hit.group(2).strip():
            fence = None  # closed by the same character, at least as many, and nothing after
        elif fence is None:
            if LIST_ITEM.match(line):
                bullet = indent
            elif line.strip() and bullet is not None and indent <= bullet:
                bullet = None
            out.append(line)
            continue
        out.append("")
    return "\n".join(out)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def scan(atlas):
    """Return (rows per index table, problems)."""
    docs, heads, shots, cites, foots, problems = [], [], [], [], [], []
    for doc in sorted(atlas.glob("*.md")):
        text = prose(BLOCK.sub("", doc.read_text(encoding="utf-8")))
        found = HEADING.findall(text)
        docs.append(f"| [{doc.name}]({doc.name}) | {len(found)} | {len(text.splitlines())} |")
        heads += [f"| {doc.name} | {'&nbsp;' * 2 * (len(h) - 1)}{t} |" for h, t in found]
        defs = dict(FOOT_DEF.findall(text))
        refs = Counter(FOOT_REF.findall(FOOT_DEF.sub("", text)))
        for name, body in defs.items():
            foots.append(f"| `[^{name}]` | {doc.name} | {refs[name]} | {body.replace('|', '/')} |")
            if not refs[name]:
                problems.append(f"{doc.name}: footnote [^{name}] is defined but never used")
        problems += [f"{doc.name}: footnote [^{n}] is used but never defined" for n in refs if n not in defs]
        for hit in LINK.finditer(text):
            bang, label, target = hit.groups()
            where = f"{doc.name}:{line_of(text, hit.start())}"
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            file = (doc.parent / target.split("#")[0]).resolve()
            if not file.exists():
                problems.append(f"{where}: broken {'image' if bang else 'link'} -> {target}")
            elif bang or file.suffix.lower() in IMAGES:
                shots.append(f"| ![{label}]({target}) | {label or '(no alt text)'} | {where} |")
        for hit in URL.finditer(text):
            cites.append(f"| <{hit.group(0).rstrip('.,;:')}> | {doc.name}:{line_of(text, hit.start())} |")
    used = "\n".join(shots)
    assets = atlas / "assets"
    for img in sorted(assets.rglob("*")) if assets.is_dir() else []:
        rel = img.relative_to(atlas).as_posix()
        if img.suffix.lower() in IMAGES and f"({rel})" not in used:
            shots.append(f"| ![{img.stem}]({rel}) | {img.stem} | not referenced yet |")
    return docs, heads, shots, cites, foots, problems


def table(title, header, rows):
    cols = header.count("|") - 1
    body = rows or [f"| none yet {'| ' * cols}".rstrip()]
    return [f"## {title} ({len(rows)})", "", header, "|" + "---|" * cols, *body, ""]


def index(atlas):
    docs, heads, shots, cites, foots, problems = scan(atlas)
    out = [*table("Documents", "| Document | Headings | Lines |", docs),
           *table("Screenshots and images", "| Image | Caption | Used in |", shots),
           *table("Citations", "| URL | Where |", cites),
           *table("Footnotes", "| Footnote | Defined in | Uses | Text |", foots),
           *table("Headings", "| Document | Heading |", heads)]
    return "\n".join(out).rstrip(), problems


def put(text, name, body):
    block = re.compile(rf"(<!-- atlas:begin {name} -->\n).*?(<!-- atlas:end {name} -->)", re.DOTALL)
    if not block.search(text):
        raise SystemExit(f"missing `<!-- atlas:begin {name} -->` block; restore it or re-run init")
    return block.sub(lambda m: f"{m.group(1)}{body}\n{m.group(2)}", text)


def build(root, use_git=True):
    """Return ({path: new_text}, problems) without writing."""
    atlas = root / "docs" / "atlas"
    old = (atlas / "MINDMAP.md").read_text(encoding="utf-8")
    kept = re.search(r"<!-- atlas:begin mindmap -->\n(.*?)\n?<!-- atlas:end mindmap -->", old, re.DOTALL)
    body = mindmap(root, project_files(root)) if use_git else kept.group(1) if kept else ""  # no git: no new map
    new = {atlas / "MINDMAP.md": put(old, "mindmap", body)}
    body, problems = index(atlas)
    new[atlas / "INDEX.md"] = put((atlas / "INDEX.md").read_text(encoding="utf-8"), "index", body)
    return new, problems


def main(argv):
    if not argv or argv[0] not in ("init", "refresh", "check"):
        print(__doc__, file=sys.stderr)
        return 2
    use_git = "--no-git" not in argv
    argv = [arg for arg in argv if arg != "--no-git"]
    root = Path(argv[1] if argv[1:] else ".").resolve()
    atlas = root / "docs" / "atlas"
    if argv[0] == "init":
        (atlas / "assets").mkdir(parents=True, exist_ok=True)
        for name, text in (("MINDMAP.md", MINDMAP), ("REFERENCE.md", REFERENCE), ("INDEX.md", INDEX)):
            if not (atlas / name).exists():
                (atlas / name).write_text(text, encoding="utf-8")
    if not all((atlas / name).is_file() for name in ("MINDMAP.md", "INDEX.md")):
        print(f"no atlas at {atlas}; run `atlas.py init` first", file=sys.stderr)
        return 1
    linked = [p for p in (atlas, *atlas.glob("*.md")) if root not in p.resolve().parents]
    if linked:  # a link out of the project would make refresh write to someone else's file
        print("\n".join(f"{p}: is a link that leaves the project; not read or written" for p in linked),
              file=sys.stderr)
        return 1
    new, problems = build(root, use_git)
    stale = [p for p, text in new.items() if p.read_text(encoding="utf-8") != text]
    if argv[0] == "check":
        problems += [f"{p.name}: generated block is stale; run `atlas.py refresh`" for p in stale]
    else:
        for path in stale:
            path.write_text(new[path], encoding="utf-8")
        print(f"atlas: {len(stale)} file(s) updated in {atlas}")
    print("\n".join(problems), file=sys.stderr, end="\n" if problems else "")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
