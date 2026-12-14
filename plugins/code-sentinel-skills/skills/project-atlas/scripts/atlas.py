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
import contextlib
import json
import os
import re
import signal
import subprocess
import sys
import threading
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
ATTRS = r"""(?:[^>"']|"[^"]{0,2000}"|'[^']{0,2000}'){0,200}?"""  # a `>` inside a quoted value does not end the tag
MATH_LEAD = re.compile(r"[ \t>]*(?:(?:[-*+]|\d{1,9}[.)])[ \t]+)?")  # what may stand before `$$`: quote and list marks
WRAP = re.compile(r"[\t\r\n]")  # a browser drops these from a URL, so a wrapped value is one address
HTML_TAG = re.compile(
    rf"""<([A-Za-z][\w-]{{0,40}})\b({ATTRS})/?>""",
    re.IGNORECASE,  # `src` and `href` of any tag are read
)
MEDIA = ("img", "video", "audio", "source", "track")  # what these name is listed with the screenshots
ATTR = re.compile(r"""([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'<>]+))""")  # each attribute in turn, with its value
SRCSET = re.compile(rf"""<(?:img|source)\b{ATTRS}(?<![\w-])srcset\s*=\s*(?:"([^"\n]+)"|'([^'\n]+)')""", re.IGNORECASE)
ANCHOR = re.compile(rf"""<\w+\b{ATTRS}(?<![\w-])(?:id|name)\s*=\s*["']?([^\s"'<>]+)""", re.IGNORECASE)
RAW = re.compile(r"<(pre|code|script|style|textarea)\b[^>]{0,500}>", re.IGNORECASE)
RANGE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z0-9]-[A-Za-z0-9]|[^\w.-]")  # in `[^a-z]`: a pattern, not a footnote
SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]+:")
FOOT_DEF = re.compile(r"^ {0,3}(?:> {0,3})*\[\^([^\]\n]{1,80})\]:[ \t]*(.*)$", re.MULTILINE)
FOOT_REF = re.compile(r"(?<!\\)\[\^([^\]\n]{1,80})\]")
BEGIN = re.compile(r"<!-- atlas:begin (\w+) -->")
GIT_WAIT = 30  # seconds
MAX_GIT = 50_000_000  # bytes of file names read from git; a project with more is mapped from the first of them
HEAD_LINE = re.compile(r" {0,3}#{1,6}(?:[ \t]|$)")
MARKDOWN_BREAK = re.compile(r" {0,3}(?:=+|-(?:[ \t]*-){2,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,})[ \t]*$")
QUOTED = re.compile(r" {0,3}(?:> ?)+")
MARKER = re.compile(r" *(?:[-*+]|\d+[.)]) +")
# The same table as FOLD in lib/sentinel.py: a space or colon that only looks plain must not hide a `verify:` line.
FOLD = str.maketrans(
    {
        **dict.fromkeys(
            "\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f\u205f\u3000", " "
        ),
        "\uff1a": ":",
        "\ufe55": ":",
        "\u200b": None,
        "\ufeff": None,
    }
)

SEEMS = "".join(chr(code) for code, to in FOLD.items() if to != ":")  # spaces that only look plain, and what is unseen


def fold_labels(text):
    """Fold what only looks plain in each line up to its first colon and just after it: a command stays as written."""
    lines = []
    for line in text.split("\n"):
        cut = next((at for at, char in enumerate(line) if char in ":\uff1a\ufe55"), -1)
        if cut < 0:
            lines.append(line)
            continue
        tail = line[cut + 1 :]
        lead = len(tail) - len(tail.lstrip(SEEMS + "*_ \t"))
        lines.append(line[:cut].translate(FOLD) + ":" + tail[:lead].translate(FOLD) + tail[lead:])
    return "\n".join(lines)


HEADING = re.compile(r"^[ >]{0,6}(#{1,6})\s+(.+?)\s*$|^(?=\S)([^\n]+)\n(=+|-{2,})[ \t]*$", re.MULTILINE)
INLINE = re.compile(r"(`+)(?!`).*?(?<!`)\1(?!`)", re.DOTALL)  # inline code
# The same pattern as VERIFY in lib/sentinel.py; a test compares the 2 readers.
VERIFY = re.compile(
    r"^[ \t>]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(?:\[[ xX]\][ \t]+)?[*_]{0,2}verify:[*_]{0,2}[ \t]*"
    r"(?:`([^`\n]*)`[^\n]*|([^`\n]*?))[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)

MINDMAP = """# Mind map

A compact outline of project files. Goal text is a word-boundary excerpt with an ellipsis.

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

Markdown pages under `docs/atlas/`, excluding `assets/`, with their headings and handwritten
source-line counts. Generated blocks are not counted. The index also lists image targets and files
under `assets/`, URLs, and footnotes from those pages. Outside URLs need a separate review.

<!-- atlas:begin index -->
<!-- atlas:end index -->
"""


def project_files(root):
    cmd = [
        "git",
        "-c",
        "core.fsmonitor=false",
        "-c",
        "core.hooksPath=/dev/null",
    ]  # `-c`: no program of the repository's
    names = None
    try:
        with subprocess.Popen(
            [*cmd, "ls-files", "-z", "-co", "--exclude-standard"],
            cwd=root,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        ) as proc:
            timer = threading.Timer(GIT_WAIT, end, [proc])  # a git that does not answer is ended, with what it started
            timer.start()
            try:
                out = proc.stdout.read(MAX_GIT + 1)
                if len(out) > MAX_GIT:  # more names than any map can show: stop reading, keep whole names
                    end(proc)
                    out = out[: out.rfind(b"\0") + 1]
                    names = out
                elif proc.wait() == 0 and timer.is_alive():
                    names = out
            finally:
                timer.cancel()
                end(proc)
    except (OSError, subprocess.SubprocessError):  # no git on this machine
        names = None
    if names is not None:
        paths = [Path(p) for p in names.decode("utf-8", "surrogateescape").split("\0") if p]  # `-z`: names as they are
    else:
        paths = [p.relative_to(root) for p in root.rglob("*") if p.is_file()]
    return sorted(p for p in paths if not SKIP & set(p.parts) and (root / p).is_file())


def end(proc):
    """End a process and every process it started."""
    with contextlib.suppress(OSError):
        os.killpg(proc.pid, signal.SIGKILL) if os.name == "posix" else proc.kill()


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
        file = root / ".sentinel" / "GOAL.md"
        if not file.is_file():  # a pipe or a folder is never opened
            raise OSError
        text = fold_labels(file.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return "No goal yet: run the end-in-mind skill", []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith(("#", "<!--"))]
    cmds = [(hit.group(1) or hit.group(2) or "").strip() for hit in VERIFY.finditer(text)]
    return (lines[0] if lines else "Goal file is empty"), [
        c for c in cmds if c and not (c.startswith("<") and c.endswith(">"))
    ]


def excerpt(text, limit=90):
    if len(text) <= limit:
        return text
    end = text.rfind(" ", 0, limit)
    return text[: end if end > 0 else limit].rstrip() + "…"


def count_label(count):
    return f"{count} file" if count == 1 else f"{count} files"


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
        "    Goal excerpt",
        f"      {excerpt(clean(summary))}",
        "    Proof",
        *[f"      {clean(p)}" for p in proofs or ["none yet"]],
        "    Languages",
        *[f"      {clean(n)}: {count_label(c)}" for n, c in langs.most_common(8) or [("none", 0)]],
        "    Structure",
    ]
    for top in sorted(tree)[:14]:
        out.append(f"      {clean(top)}/")
        out += [f"        {clean(sub)}/: {count_label(n)}" for sub, n in tree[top].most_common(6) if sub != "."]
    return "\n".join([*out, "    Atlas", "      REFERENCE.md", "      INDEX.md", "```"])


def prose(text):
    """Blank out fenced code so examples are not indexed as real links or footnotes."""
    out, fence, item, bullet, column = [], None, 0, None, 0  # bullet, column: the list item's indent and text column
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
            quoted = QUOTED.match(line)
            inner = line[quoted.end() :] if quoted else line  # a quote's text is measured from after its `>`
            indent = len(inner) - len(inner.lstrip(" "))
            if mark := MARKER.match(inner):
                bullet, column = indent, len(mark.group(0))
            elif inner.strip() and bullet is not None and indent <= bullet:
                bullet = None
            base = column if bullet is not None else 0  # where the text of the item, or of the page, starts
            deep = bool(inner.strip()) and (indent >= base + 4 or bullet is None and inner.startswith("\t"))
            if inner.strip() and not deep:
                note = inner.startswith("[^")
            # 4 spaces past the text's column, after a blank line and outside a footnote, is code, as a fence is
            code = deep and not mark and not note and (code or gap)
            gap = (
                not inner.strip() or bool(HEAD_LINE.match(inner)) or bool(MARKDOWN_BREAK.match(inner))
            )  # code may follow a heading or thematic break with no blank line
            out.append("" if code else line)
            continue
        out.append("")
    return "\n".join(out)


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def blank(hit):
    """The same text with every character but the line ends made a space, so line numbers hold."""
    return re.sub(r"[^\n]", " ", hit if isinstance(hit, str) else hit.group(0))


def blocks(text):
    """[(name, start, body_start, body_end, end)] of each generated block, found by plain search: no text can stall it."""
    found, pos, ends = [], 0, {}
    for hit in BEGIN.finditer(text):
        name = hit.group(1)
        if hit.start() < pos or ends.get(name, 0) < 0:
            continue
        close = f"<!-- atlas:end {name} -->"
        at = text.find(close, hit.end())
        ends[name] = at  # -1: no later block of this name can close either
        if at >= 0:
            found.append((name, hit.start(), hit.end(), at, at + len(close)))
            pos = at + len(close)
    return found


def without_blocks(text, fill=blank):
    for _, start, _, _, stop in reversed(blocks(text)):
        text = text[:start] + fill(text[start:stop]) + text[stop:]
    return text


def slug(title):
    """The fragment GitHub gives a heading."""
    title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", title).rstrip("#").strip()
    return re.sub(r"[^\w\- ]", "", re.sub(r"[`*]|<[^>]*>", "", title).lower()).replace(" ", "-")


def anchors(text):
    """(heading fragments, numbered when repeated; `id=` and `name=` as written): a browser matches an id by case."""
    seen, found = Counter(), set()
    for hashes, title, under_title, _ in HEADING.findall(text):
        name = slug(title if hashes else under_title)
        found.add(f"{name}-{seen[name]}" if seen[name] else name)
        seen[name] += 1
    return found | {""}, {hit.group(1) for hit in ANCHOR.finditer(text)}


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
    seen, pos, line, bad = blanked(text, cuts), 0, 0, -1  # `$$` inside a comment or raw text opens no math
    while (start := seen.find("$$", pos)) >= 0 and (end := seen.find("$$", start + 2)) >= 0:  # display math
        if (at := seen.rfind("\n", line, start) + 1) > 0:
            line = at  # the start of this line, sought from the last one found: 1 pass over the text
        if line == bad or not MATH_LEAD.fullmatch(seen, line, start):  # `echo $$` in a sentence is not math
            pos, bad = start + 2, line  # nor is any later `$$` of that line
            continue
        cuts.append((start, end + 2))
        pos = end + 2
    return blanked(text, cuts)


def blanked(text, cuts):
    """The text with each (start, end) blanked, built once: its cost is the length of the text."""
    out, pos = [], 0
    for start, end in sorted(cuts):
        start = max(start, pos)
        if end > start:
            out += [text[pos:start], blank(text[start:end])]
            pos = end
    return "".join(out) + text[pos:]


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
    marks, jumps, target_cache, candidate_cache, anchor_cache, prefix_cache = {}, {}, {}, {}, {}, {}
    project_root = os.path.realpath(os.fspath(atlas.parent.parent))

    def inside(path):
        try:
            return os.path.commonpath((project_root, path)) == project_root
        except ValueError:
            return False

    def has_symlink(parent, target, include_final):
        path = os.path.sep if os.path.isabs(target) else parent
        parts = target.split(os.path.sep)
        for index, part in enumerate(parts):
            if not part or part == ".":
                continue
            if part == "..":
                path = os.path.dirname(path)
                continue
            path = os.path.join(path, part)
            if (include_final or index < len(parts) - 1) and os.path.islink(path):
                return True
        return False

    def parents_exist(parent, target):
        if ".." not in target:
            return True
        parts = target.split(os.path.sep)
        if os.path.altsep:
            parts = [subpart for part in parts for subpart in part.split(os.path.altsep)]
        for index, part in enumerate(parts):
            if part == "..":
                prefix = os.path.join(parent, *parts[:index]) if index else parent
                key = os.path.normcase(prefix)
                if key not in prefix_cache:
                    prefix_cache[key] = os.path.isdir(prefix)
                if not prefix_cache[key]:
                    return False
        return True

    for doc in documents(atlas):
        name = doc.relative_to(atlas).as_posix()
        try:
            text = doc.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as err:
            problems.append(f"{name}: cannot be read as UTF-8 text ({type(err).__name__})")
            continue
        size = len(without_blocks(text, lambda _: "").splitlines())  # hand-written lines: not this index's own
        text = hide(prose(without_blocks(text))).replace("\\\\", "  ")  # `\\\\` is a backslash and escapes nothing
        doc_path = doc.resolve()
        doc_parent = os.path.realpath(os.fspath(doc.parent))
        marks[doc_path] = anchors(text)
        text = INLINE.sub(blank, text)
        breaks = [hit.start() for hit in re.finditer("\n", text)]

        def line_of(_, pos, breaks=breaks):
            return bisect.bisect_left(breaks, pos) + 1

        found = [(h or ("#" if under[0] == "=" else "##"), t or title) for h, t, title, under in HEADING.findall(text)]
        docs.append(f"| [{name}]({name}) | {len(found)} | {size} |")
        heads += [f"| {name} | {'&nbsp;' * 2 * (len(h) - 1)}{t.strip()} |" for h, t in found]
        definition_matches = list(FOOT_DEF.finditer(text))
        definition_spans = {hit.span(1) for hit in definition_matches}

        def normalize_footnote(label):
            return " ".join(label.split()).casefold()

        defs = [(normalize_footnote(hit.group(1)), hit.group(2)) for hit in definition_matches]
        notes_text = dict(defs)
        refs = Counter(
            normalize_footnote(hit.group(1)) for hit in FOOT_REF.finditer(text) if hit.span(1) not in definition_spans
        )
        # Used: named in the text, or in the text of a note that is used. 2 notes that only name each other are not.
        todo = [normalize_footnote(hit.group(1)) for hit in FOOT_REF.finditer(FOOT_DEF.sub(blank, text))]
        notes = {mark: [normalize_footnote(hit.group(1)) for hit in FOOT_REF.finditer(body)] for mark, body in defs}
        reached = set(todo)
        while todo:
            more = [inner for inner in notes.get(todo.pop(), ()) if inner not in reached]
            reached.update(more)
            todo += more
        for mark, body in notes_text.items():
            foots.append(f"| `[^{mark}]` | {name} | {refs[mark]} | {body.replace('|', '/')} |")
            if mark not in reached:
                problems.append(f"{name}: footnote [^{mark}] is defined but never used")
        problems += [
            f"{name}: footnote [^{n}] is defined {c} times" for n, c in Counter(n for n, _ in defs).items() if c > 1
        ]
        problems += [
            f"{name}: footnote [^{n}] is used but never defined"
            for n in refs
            if n not in notes_text and not RANGE.search(n)
        ]
        named = {key.strip().lower(): target for key, target in LINK_DEF.findall(text)}
        links = [
            (bool(h.group(1)) and text[h.start() - 1 : h.start()] != "\\", h.group(2), h.group(3), h.start())
            for h in LINK.finditer(text)
        ]
        links += [  # an image that is the text of a link
            (True, inner.group(2), inner.group(3), h.start())
            for h in LINK.finditer(text)
            for inner in LINK.finditer(h.group(2))
            if inner.group(1)
        ]
        links += [(False, "", target, h.start()) for h in LINK_DEF.finditer(text) for target in [h.group(2)]]
        links += [
            (
                h.group(1).lower() in MEDIA,
                "",
                WRAP.sub("", attr.group(2) or attr.group(3) or attr.group(4) or ""),
                h.start(),
            )
            for h in HTML_TAG.finditer(text)
            for attr in ATTR.finditer(h.group(2))
            if attr.group(1).lower() in ("src", "href", "poster") + ("data",) * (h.group(1).lower() == "object")
        ]
        links += [
            (True, "", part.split()[0], h.start())
            for h in SRCSET.finditer(text)
            for part in (h.group(1) or h.group(2)).split(",")
            if part.split()
        ]
        for hit in LINK_REF.finditer(text):
            key = (hit.group(3) or hit.group(2)).strip().lower()
            if key not in named and not key.startswith("^") and not hit.group(2).startswith("^"):
                problems.append(f"{name}:{line_of(text, hit.start())}: link label [{key}] is never defined")
        for image, label, target, pos in links:
            where = f"{name}:{line_of(text, pos)}"
            target = target.strip("<>")
            if target.startswith("//") or SCHEME.match(target):
                continue
            kind = "image" if image else "link"
            if "#" in target and not image:
                jump_key = (doc_path, target)
                if jump_key not in jumps:
                    jump_file = doc if target[0] == "#" else doc.parent / unquote(target.split("#")[0].split("?")[0])
                    jumps[jump_key] = (jump_file.resolve(), unquote(target.split("#", 1)[1]), [])
                jumps[jump_key][2].append((where, target))
            if target.startswith("#"):
                continue
            target_key = (doc_path, target)
            if target_key not in target_cache:
                target_path = unquote(re.split(r"[#?]", target)[0])
                candidate = os.path.join(doc_parent, target_path)
                absolute = target.startswith("/")
                candidate_key = (candidate, absolute)
                if candidate_key not in candidate_cache:
                    normalized = os.path.normpath(candidate)
                    outside = absolute or not inside(normalized)
                    if not absolute and not parents_exist(doc_parent, target_path):
                        path, outside, exists = normalized, False, False
                    else:
                        linked = False if absolute else has_symlink(doc_parent, target_path, outside)
                        resolve = linked or not outside and os.path.lexists(normalized)
                        if resolve:
                            path = os.path.realpath(candidate)
                            outside = absolute or not inside(path)
                            exists = os.path.exists(path) if not outside else False
                        else:
                            path, exists = normalized, False
                    candidate_cache[candidate_key] = (path, outside, exists)
                path, outside, exists = candidate_cache[candidate_key]
                file = Path(path)
                target_cache[target_key] = [file, outside, exists, None]
            file, outside, exists, regular = target_cache[target_key]
            if image and exists and regular is None:
                regular = target_cache[target_key][3] = file.is_file()
            if target.startswith("/") or outside:
                problems.append(f"{where}: {kind} leaves the project -> {target}")
            elif not exists or image and not regular:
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
    for (
        file,
        part,
        references,
    ) in jumps.values():  # a fragment must name a heading or an anchor of the page it points at
        key = (file, part)
        if key not in anchor_cache:
            found = marks.get(file)
            anchor_cache[key] = found is None or part.lower() in found[0] or part in found[1]
        if not anchor_cache[key]:
            problems.extend(f"{where}: broken link -> {target} (no such heading)" for where, target in references)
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
        *table("Documents", "| Document | Headings | Handwritten source lines |", docs),
        *table("Screenshots and images", "| Image | Caption | Used in |", shots),
        *table("Citations", "| URL | Where |", cites),
        *table("Footnotes", "| Footnote | Defined in | Uses | Text |", foots),
        *table("Headings", "| Document | Heading |", heads),
    ]
    return "\n".join(out).rstrip(), problems


def put(text, name, body):
    span = next((found for found in blocks(text) if found[0] == name), None)
    if not span:
        raise SystemExit(f"missing `<!-- atlas:begin {name} -->` block; restore it or re-run init")
    body = body.replace("<!--", "<!- -")  # generated text never ends its own block
    start = span[2] + len(re.match(r"\r?\n?", text[span[2] : span[2] + 2]).group(0))
    return f"{text[:start]}{body}\n{text[span[3] :]}"


def build(root, use_git=True):
    """Return ({path: new_text}, problems) without writing."""
    atlas = root / "docs" / "atlas"
    old = read(atlas / "MINDMAP.md")
    kept = next((old[found[2] : found[3]].strip("\r\n") for found in blocks(old) if found[0] == "mindmap"), "")
    body = mindmap(root, project_files(root)) if use_git else kept  # no git: no new map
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
    made = [atlas / name for name in ("assets", "MINDMAP.md", "REFERENCE.md", "INDEX.md")]  # a dangling link too
    pages = {atlas, *made, *(documents(atlas) if atlas.is_dir() else [])}
    linked = sorted(p for p in pages if root not in p.resolve().parents)  # one not made yet too: `docs` may be a link
    if linked:  # a link out of the project would make refresh write to someone else's file
        print(
            "\n".join(f"{p}: is a link that leaves the project; not read or written" for p in linked), file=sys.stderr
        )
        return 1
    if argv[0] == "init":
        (atlas / "assets").mkdir(parents=True, exist_ok=True)
        for name, text in (("MINDMAP.md", MINDMAP), ("REFERENCE.md", REFERENCE), ("INDEX.md", INDEX)):
            if not os.path.lexists(atlas / name):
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
    failed = bool(problems)
    if argv[0] in ("check", "refresh") and len(problems) > 200:
        problems = problems[:200] + [f"... and {len(problems) - 200} more problems"]
    print("\n".join(problems), file=sys.stderr, end="\n" if problems else "")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
