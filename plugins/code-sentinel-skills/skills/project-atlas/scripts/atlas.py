#!/usr/bin/env python3
"""Project atlas: a mind map, a living reference, and an index for one project.

Usage: atlas.py init    [project_dir]   create docs/atlas/ (never overwrites your text)
       atlas.py refresh [project_dir]   rebuild the generated blocks
       atlas.py check   [project_dir]   exit 1 if a block is stale or a link, image, or footnote is broken
Add --no-git to run no git: the mind map, which lists the files git tracks, is then left as it is
(the stop hook does this in a project the user has not trusted).
Stdlib only. Generated text lives between `<!-- atlas:begin NAME -->` and `<!-- atlas:end NAME -->`.
"""

import bisect
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote, unquote

HERE = Path(__file__).resolve().parent
try:
    LANGS = json.loads((HERE.parents[2] / "lib" / "languages.json").read_text(encoding="utf-8"))
except OSError:  # the skill was copied out of the plugin: fall back to file suffixes
    LANGS = {}
SKIP = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", ".next", ".sentinel"}
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp", ".avif"}
FENCE = re.compile(r" *(`{3,}|~{3,})(.*)")
LIST_ITEM = re.compile(r" *(?:[-*+]|\d+[.)]) ")
URL = re.compile(r"https?://(?:[^\s<>()\[\]\"'`]|\([^\s<>()\"'`]*\))+", re.IGNORECASE)
LABEL = r"((?:[^\[\]]|\[[^\[\]\n]{0,200}\]){0,300})"  # bounded, so a file of `[` costs no more than its length
DEST = r"(<[^<>\n]*>|(?:[^()\s]|\([^()\s]*\))+)"
LINK = re.compile(rf"(!?)(?<!\\)\[{LABEL}\]\(\s*{DEST}" r"""(?:\s+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?\s*\)""")
LINK_DEF = re.compile(r"^ {0,3}\[(?!\^)([^\]\n]{1,200})\]:[ \t]*(<[^<>\n]*>|\S+)", re.MULTILINE)
LINK_REF = re.compile(rf"(!?)\[{LABEL}\]\[([^\]\n]{{0,200}})\]")
SPACED = re.compile(r"\]\(([^()<>\n\"']*\S[ \t]+[^()<>\n\"' \t]+\.\w{1,8})\)")
# Bounded, so a file of `<img ` costs no more than its length.
HTML_REF = re.compile(
    r"""<(img|a)\b[^>]{0,500}?\b(?:src|href)\s*=\s*(?:["']([^"'\n]+)["']|([^\s"'<>]+))""", re.IGNORECASE
)
RAW = re.compile(r"<(pre|code)\b[^>]{0,500}>", re.IGNORECASE)
RANGE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z0-9]-[A-Za-z0-9]|[^\w.-]")  # in `[^a-z]`: a pattern, not a footnote
SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]+:")
FOOT_DEF = re.compile(r"^[ >]{0,6}\[\^([^\]\n]{1,80})\]:[ \t]*(.*)$", re.MULTILINE)
FOOT_REF = re.compile(r"\[\^([^\]\n]{1,80})\](?!:)")
BLOCK = re.compile(r"<!-- atlas:begin (\w+) -->.*?<!-- atlas:end \1 -->", re.DOTALL)
HEADING = re.compile(r"^[ >]{0,6}(#{1,6})\s+(.+?)\s*$|^(?=\S)([^\n]+)\n(=+|-{2,})[ \t]*$", re.MULTILINE)
INLINE = re.compile(r"(`+)(?!`).*?(?<!`)\1(?!`)", re.DOTALL)  # inline code
# The same pattern as VERIFY in lib/sentinel.py; a test compares the 2 readers.
VERIFY = re.compile(
    r"^[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(?:\[[ xX]\][ \t]+)?[*_]{0,2}verify:[*_]{0,2}[ \t]*"
    r"(?:`([^`\n]*)`[^\n]*|([^`\n]*?))[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)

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
            [
                "git",
                "-c",
                "core.fsmonitor=false",
                "-c",
                "core.hooksPath=/dev/null",
                "ls-files",
                "-z",
                "-co",
                "--exclude-standard",
            ],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):  # no git on this machine, or one that does not answer
        done = None
    if done and done.returncode == 0:
        paths = [Path(p) for p in done.stdout.split("\0") if p]  # `-z`: names as they are, not quoted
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
        text = (root / ".sentinel" / "GOAL.md").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "No goal yet: run the end-in-mind skill", []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith(("#", "<!--"))]
    cmds = [(hit.group(1) or hit.group(2) or "").strip() for hit in VERIFY.finditer(text)]
    return (lines[0] if lines else "Goal file is empty"), [
        c for c in cmds if c and not (c.startswith("<") and c.endswith(">"))
    ]


def mindmap(root, files):
    summary, proofs = goal(root)
    langs = Counter(filter(None, map(lang_of, files)))
    tree = {}
    for path in files:
        if len(path.parts) > 1:
            tree.setdefault(path.parts[0], Counter())[path.parts[1] if len(path.parts) > 2 else "."] += 1
    out = [
        "```mermaid",
        "mindmap",
        f"  root(({clean(root.name)}))",
        "    Goal",
        f"      {clean(summary)[:90]}",
        "    Proof",
        *[f"      {clean(p)}" for p in proofs or ["none yet"]],
        "    Languages",
        *[f"      {clean(n)}: {c} files" for n, c in langs.most_common(8) or [("none", 0)]],
        "    Structure",
    ]
    for top in sorted(tree)[:14]:
        out.append(f"      {clean(top)}/")
        out += [f"        {clean(sub)}/: {n} files" for sub, n in tree[top].most_common(6) if sub != "."]
    return "\n".join([*out, "    Atlas", "      REFERENCE.md", "      INDEX.md", "```"])


def prose(text):
    """Blank out fenced code so examples are not indexed as real links or footnotes."""
    out, fence, item, bullet = [], None, 0, None  # bullet: indent of the list item we may be inside
    code, note, gap = False, False, True  # in an indented code block; in a footnote's text; after a blank line
    for line in text.split("\n"):
        hit = FENCE.match(line)
        indent = len(line) - len(line.lstrip(" "))
        if fence and line.strip() and indent < item:
            fence = None  # the list item that held the fence ended, and so did the fence
        if (
            fence is None
            and hit
            and (indent < 4 or bullet is not None)
            and not (hit.group(1)[0] == "`" and "`" in hit.group(2))
        ):
            fence, item = hit.group(1), bullet + 1 if bullet is not None and indent > bullet else 0
        elif fence and hit and hit.group(1).startswith(fence) and not hit.group(2).strip():
            fence = None  # closed by the same character, at least as many, and nothing after
        elif fence is None:
            if LIST_ITEM.match(line):
                bullet = indent
            elif line.strip() and bullet is not None and indent <= bullet:
                bullet = None
            deep = line.startswith(("    ", "\t")) and bool(line.strip())
            if line.strip() and not deep:
                note = line.startswith("[^")
            # 4 spaces after a blank line, outside a list and a footnote, is code, as a fence is
            code = deep and bullet is None and not note and (code or gap)
            gap = not line.strip()
            out.append("" if code else line)
            continue
        out.append("")
    return "\n".join(out)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def blank(hit):
    """The same text with every character but the line ends made a space, so line numbers hold."""
    return re.sub(r"[^\n]", " ", hit if isinstance(hit, str) else hit.group(0))


def hide(text):
    """Blank comments, and what `<pre>` and `<code>` hold. Each is found by a plain search: no pattern can stall."""
    low, cuts, pos = text.lower(), [], 0
    while (start := text.find("<!--", pos)) >= 0 and (end := text.find("-->", start + 4)) >= 0:
        cuts.append((start, end + 3))
        pos = end + 3
    open_ended = set()  # tags with no closing tag after some point: no later one of the kind can close
    for hit in RAW.finditer(text):
        tag = hit.group(1).lower()
        end = -1 if tag in open_ended else low.find(f"</{tag}", hit.end())
        if end < 0:
            open_ended.add(tag)
        else:
            cuts.append((hit.end(), end))
    for start, end in cuts:
        text = text[:start] + blank(text[start:end]) + text[end:]
    return text


def read(path):
    """A file's text with its line ends as they are, so a write puts back what it did not change."""
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def documents(atlas):
    """Every Markdown file of the atlas, in every folder but assets/."""
    found = [p for p in atlas.rglob("*") if p.suffix.lower() in (".md", ".markdown") and p.is_file()]
    return sorted(p for p in found if "assets" not in p.relative_to(atlas).parts[:-1])


def scan(atlas):
    """Return (rows per index table, problems)."""
    docs, heads, shots, cites, foots, problems = [], [], [], [], [], []
    for doc in documents(atlas):
        name = doc.relative_to(atlas).as_posix()
        try:
            text = doc.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as err:
            problems.append(f"{name}: cannot be read as UTF-8 text ({type(err).__name__})")
            continue
        size = len(BLOCK.sub("", text).splitlines())  # hand-written lines: the count must not depend on this index
        text = INLINE.sub(blank, hide(prose(BLOCK.sub(blank, text))))
        breaks = [hit.start() for hit in re.finditer("\n", text)]

        def line_of(_, pos, breaks=breaks):
            return bisect.bisect_left(breaks, pos) + 1

        found = [(h or ("#" if under[0] == "=" else "##"), t or title) for h, t, title, under in HEADING.findall(text)]
        docs.append(f"| [{name}]({name}) | {len(found)} | {size} |")
        heads += [f"| {name} | {'&nbsp;' * 2 * (len(h) - 1)}{t.strip()} |" for h, t in found]
        defs = FOOT_DEF.findall(text)
        refs = Counter(FOOT_REF.findall(text))  # a note used inside another note's text is used
        for mark, body in dict(defs).items():
            foots.append(f"| `[^{mark}]` | {name} | {refs[mark]} | {body.replace('|', '/')} |")
            if not refs[mark]:
                problems.append(f"{name}: footnote [^{mark}] is defined but never used")
        problems += [
            f"{name}: footnote [^{n}] is defined {c} times" for n, c in Counter(n for n, _ in defs).items() if c > 1
        ]
        problems += [
            f"{name}: footnote [^{n}] is used but never defined"
            for n in refs
            if n not in dict(defs) and not RANGE.search(n)
        ]
        named = {key.strip().lower(): target for key, target in LINK_DEF.findall(text)}
        links = [(bool(h.group(1)), h.group(2), h.group(3), h.start()) for h in LINK.finditer(text)]
        links += [  # an image that is the text of a link
            (True, inner.group(2), inner.group(3), h.start())
            for h in LINK.finditer(text)
            for inner in LINK.finditer(h.group(2))
            if inner.group(1)
        ]
        links += [(False, "", target, h.start()) for h in LINK_DEF.finditer(text) for target in [h.group(2)]]
        links += [
            (h.group(1).lower() == "img", "", h.group(2) or h.group(3), h.start()) for h in HTML_REF.finditer(text)
        ]
        for hit in LINK_REF.finditer(text):
            key = (hit.group(3) or hit.group(2)).strip().lower()
            if key not in named and not key.startswith("^") and not hit.group(2).startswith("^"):
                problems.append(f"{name}:{line_of(text, hit.start())}: link label [{key}] is never defined")
        for image, label, target, pos in links:
            where = f"{name}:{line_of(text, pos)}"
            target = target.strip("<>")
            if target.startswith(("#", "//")) or SCHEME.match(target):
                continue
            kind = "image" if image else "link"
            file = (doc.parent / unquote(re.split(r"[#?]", target)[0])).resolve()
            if target.startswith("/") or atlas.parent.parent.resolve() not in (file, *file.parents):
                problems.append(f"{where}: {kind} leaves the project -> {target}")
            elif not file.exists() or image and not file.is_file():
                problems.append(f"{where}: broken {kind} -> {target}")
            elif image or file.suffix.lower() in IMAGES:
                shown = quote(Path(os.path.relpath(file, atlas)).as_posix())  # as seen from INDEX.md, not from the page
                shots.append(f"| ![{label}]({shown}) | {label or '(no alt text)'} | {where} |")
        for hit in SPACED.finditer(text):
            problems.append(
                f"{name}:{line_of(text, hit.start())}: link target holds a space, so it is not a link; "
                f"write it as [text](<{hit.group(1)}>)"
            )
        for hit in URL.finditer(text):
            cites.append(f"| <{hit.group(0).rstrip('.,;:')}> | {name}:{line_of(text, hit.start())} |")
    used = "\n".join(shots)
    assets = atlas / "assets"
    for img in sorted(assets.rglob("*")) if assets.is_dir() else []:
        rel = img.relative_to(atlas).as_posix()
        if img.is_file() and f"({quote(rel)})" not in used:
            shots.append(f"| ![{img.stem}]({quote(rel)}) | {img.stem} | not referenced yet |")
    return docs, heads, shots, cites, foots, problems


def table(title, header, rows):
    cols = header.count("|") - 1
    body = rows or [f"| none yet {'| ' * cols}".rstrip()]
    return [f"## {title} ({len(rows)})", "", header, "|" + "---|" * cols, *body, ""]


def index(atlas):
    docs, heads, shots, cites, foots, problems = scan(atlas)
    out = [
        *table("Documents", "| Document | Headings | Lines |", docs),
        *table("Screenshots and images", "| Image | Caption | Used in |", shots),
        *table("Citations", "| URL | Where |", cites),
        *table("Footnotes", "| Footnote | Defined in | Uses | Text |", foots),
        *table("Headings", "| Document | Heading |", heads),
    ]
    return "\n".join(out).rstrip(), problems


def put(text, name, body):
    block = re.compile(rf"(<!-- atlas:begin {name} -->\r?\n).*?(<!-- atlas:end {name} -->)", re.DOTALL)
    if not block.search(text):
        raise SystemExit(f"missing `<!-- atlas:begin {name} -->` block; restore it or re-run init")
    body = body.replace("<!--", "<!- -")  # generated text never ends its own block
    return block.sub(lambda m: f"{m.group(1)}{body}\n{m.group(2)}", text, count=1)


def build(root, use_git=True):
    """Return ({path: new_text}, problems) without writing."""
    atlas = root / "docs" / "atlas"
    old = read(atlas / "MINDMAP.md")
    kept = re.search(r"<!-- atlas:begin mindmap -->\r?\n(.*?)\n?<!-- atlas:end mindmap -->", old, re.DOTALL)
    body = mindmap(root, project_files(root)) if use_git else kept.group(1) if kept else ""  # no git: no new map
    new = {atlas / "MINDMAP.md": put(old, "mindmap", body)}
    body, problems = index(atlas)
    new[atlas / "INDEX.md"] = put(read(atlas / "INDEX.md"), "index", body)
    return new, problems


def main(argv):
    if not argv or argv[0] not in ("init", "refresh", "check"):
        print(__doc__, file=sys.stderr)
        return 2
    use_git = "--no-git" not in argv
    argv = [arg for arg in argv if arg != "--no-git"]
    root = Path(argv[1] if argv[1:] else ".").resolve()
    atlas = root / "docs" / "atlas"
    linked = [p for p in (atlas, *(documents(atlas) if atlas.is_dir() else [])) if root not in p.resolve().parents]
    if linked:  # a link out of the project would make refresh write to someone else's file
        print(
            "\n".join(f"{p}: is a link that leaves the project; not read or written" for p in linked), file=sys.stderr
        )
        return 1
    if argv[0] == "init":
        (atlas / "assets").mkdir(parents=True, exist_ok=True)
        for name, text in (("MINDMAP.md", MINDMAP), ("REFERENCE.md", REFERENCE), ("INDEX.md", INDEX)):
            if not (atlas / name).exists():
                (atlas / name).write_text(text, encoding="utf-8")
    if not all((atlas / name).is_file() for name in ("MINDMAP.md", "INDEX.md")):
        print(f"no atlas at {atlas}; run `atlas.py init` first", file=sys.stderr)
        return 1
    try:
        new, problems = build(root, use_git)
        stale = [p for p, text in new.items() if read(p) != text]
    except (OSError, UnicodeDecodeError, RuntimeError) as err:
        print(f"atlas: cannot read the atlas at {atlas} ({err}); restore the file or re-run init", file=sys.stderr)
        return 1
    if argv[0] == "check":
        problems += [f"{p.name}: generated block is stale; run `atlas.py refresh`" for p in stale]
    else:
        for path in stale:
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(new[path])
        print(f"atlas: {len(stale)} file(s) updated in {atlas}")
    print("\n".join(problems), file=sys.stderr, end="\n" if problems else "")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
