#!/usr/bin/env python3
"""Code Sentinel: hook engine that audits each edit before and after it lands.

Usage: sentinel.py hook <session-start|pre-edit|post-edit|post-bash|stop>  (event JSON on stdin)
       sentinel.py langs [--markdown]
       sentinel.py status [project_dir]
Stdlib only. A hook that crashes exits 1 (non-blocking), so a bug here never stops work.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = json.loads((ROOT / "lib" / "languages.json").read_text(encoding="utf-8"))
ATLAS = ROOT / "skills" / "project-atlas" / "scripts" / "atlas.py"
DEFAULTS = {"fix_chars": True, "autoformat": True, "verify_timeout": 300, "max_blocks": 3}

# Characters that are invisible in a diff and never belong in source.
INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"))
QUOTE = re.compile("[\"'`]")
MAX_FINDINGS = 12
BIDI = re.compile("[\u202a-\u202e\u2066-\u2069]")
CONFLICT = re.compile(r"^(<{7} |={7}$|>{7} )", re.M)
SECRETS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{20,}\b")),
    ("API secret key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{32,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
]
PLACEHOLDER = re.compile(
    r"^\s*(?:#|//|/\*|--|<!--)\s*(?:\.\.\.|…)?\s*(?:the\s+)?"
    r"(?:rest|remainder|remaining|existing|previous)\b[^\n]{0,40}"
    r"\b(?:code|implementation|logic|methods?|functions?|imports?|file)\b[^\n]{0,20}?"
    r"(?:\b(?:here|unchanged|omitted|as before|as above|remains?(?: the same| unchanged)?|stays the same)"
    r"|\.\.\.|…)\s*(?:\.\.\.|…)?\s*(?:\*/|-->)?\s*$",
    re.I | re.M,
)
LINE_COL = re.compile(r":\d+(?::\d+)?")


def language(path):
    """Return (key, profile) for a file path, or (None, None)."""
    name = Path(path).name
    suffix = Path(path).suffix.lower()
    for key, lang in LANGS.items():
        if suffix in lang["exts"] or any(re.fullmatch(p, name) for p in lang.get("names", [])):
            return key, lang
    return None, None


def config(cwd):
    try:
        user = json.loads((Path(cwd) / ".sentinel" / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        user = {}
    return {**DEFAULTS, **user}


def state_path(cwd, session):
    base = Path(os.environ.get("CLAUDE_PLUGIN_DATA") or Path.home() / ".cache" / "code-sentinel")
    return base / hashlib.sha1(str(cwd).encode()).hexdigest()[:12] / f"{session or 'default'}.json"


def load_state(cwd, session):
    blank = {"files": {}, "langs": [], "edits": 0, "verified": {}, "blocks": {}}
    try:
        return {**blank, **json.loads(state_path(cwd, session).read_text(encoding="utf-8"))}
    except (OSError, ValueError):
        return blank


def save_state(cwd, session, state):
    path = state_path(cwd, session)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state), encoding="utf-8")
    tmp.replace(path)


def goal(cwd):
    """Return (text, verify_commands) from .sentinel/GOAL.md; ('', []) when absent."""
    try:
        text = (Path(cwd) / ".sentinel" / "GOAL.md").read_text(encoding="utf-8")
    except OSError:
        return "", []
    cmds = re.findall(r"^\s*[-*]?\s*verify:\s*`?([^`\n]+?)`?\s*$", text, re.M)
    return text, [c for c in cmds if not c.startswith("<")]


def fix_chars(text, path, whole_file):
    """Return (clean_text, notes). Only removes characters that cannot change meaning."""
    notes = []

    def step(new, note):
        nonlocal text
        if new != text:
            text = new
            notes.append(note)

    # A line with a quote may hold string data, where these characters can be real: leave it alone.
    code = is_code(path)

    def on_plain(fix):
        return "\n".join(fix(ln) if code and not QUOTE.search(ln) else ln for ln in text.split("\n"))

    step(on_plain(lambda ln: ln.translate(INVISIBLE)), "removed zero-width or soft-hyphen characters")
    step(on_plain(lambda ln: ln.replace("\u00a0", " ")), "replaced non-breaking spaces")
    if not Path(path).exists() or b"\r\n" not in Path(path).read_bytes()[:65536]:
        step(text.replace("\r\n", "\n"), "converted CRLF to LF")
    if Path(path).suffix.lower() not in (".md", ".mdx", ".markdown"):
        # An Edit fragment may end mid-line, where a trailing space can be real: skip its last line.
        body, sep, tail = text.rpartition("\n")
        if whole_file:
            body, sep, tail = text, "", ""
        step(re.sub(r"[ \t]+$", "", body, flags=re.M) + sep + tail, "stripped trailing whitespace")
    if whole_file and text.strip():
        step(re.sub(r"\n{4,}", "\n\n\n", text), "collapsed runs of 3+ blank lines")
        step(text.rstrip("\n") + "\n", "set exactly one final newline")
    return text, notes


def hard_violations(text, is_code):
    found = [f"possible {name}" for name, rx in SECRETS
             if any("EXAMPLE" not in hit.group(0) for hit in rx.finditer(text))]
    if BIDI.search(text):
        found.append("bidirectional control character (Trojan Source risk)")
    if is_code and CONFLICT.search(text):
        found.append("merge conflict marker")
    if is_code and (hit := PLACEHOLDER.search(text)):
        found.append(f"placeholder instead of real code: {hit.group(0).strip()[:80]!r}")
    return found


def run(cmd, cwd, timeout=20):
    """Run a command; return (exit_code, combined_output). Missing tool or timeout -> (None, why)."""
    try:
        done = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                              shell=isinstance(cmd, str), errors="replace")
    except FileNotFoundError:
        return None, "tool not found"
    except subprocess.TimeoutExpired:
        return None, f"timed out after {timeout}s"
    return done.returncode, (done.stdout + done.stderr).strip()


def builtin_check(kind, path):
    """Syntax checks that need no external tool. Return an error string or ''."""
    try:
        if kind == "python":  # bytes: Python applies its own BOM and encoding-declaration rules
            compile(Path(path).read_bytes(), path, "exec")
            return ""
        text = Path(path).read_text(encoding="utf-8")
        if kind == "json":
            json.loads(text)
        elif kind == "toml":
            import tomllib  # Python 3.11+
            tomllib.loads(text)
        elif kind == "yaml":
            import yaml  # optional: PyYAML
            list(yaml.compose_all(text))  # syntax only: custom tags such as !Ref are valid
    except ImportError:
        return ""
    except SyntaxError as err:
        return f"{path}:{err.lineno}: {err.msg}"
    except (OSError, ValueError) as err:
        return f"{path}: {err}"
    except Exception as err:  # yaml.YAMLError without importing yaml at module level
        return f"{path}: {' '.join(str(err).split())}"
    return ""


def applies(when, cwd):
    """A formatter runs only when the project opted in: one marker `file` or `file:text` exists."""
    for marker in when:
        name, _, needle = marker.partition(":")
        try:
            if needle in (Path(cwd) / name).read_text(encoding="utf-8", errors="replace"):
                return True
        except OSError:
            continue
    return not when


def resolve(tool, cwd):
    local = Path(cwd) / "node_modules" / ".bin" / tool
    return str(local) if local.exists() else shutil.which(tool)


def check_file(path, cwd, kinds=("syntax", "lint")):
    """Run the language's per-file checks. Return {'syntax': [...], 'lint': [...]}."""
    _, lang = language(path)
    out = {"syntax": [], "lint": []}
    if not lang or not Path(path).is_file():
        return out
    for check in lang["checks"]:
        if (check["kind"] not in kinds or not applies(check.get("when", []), cwd)
                or "exts" in check and Path(path).suffix.lower() not in check["exts"]):
            continue
        if "builtin" in check:
            if err := builtin_check(check["builtin"], path):
                out[check["kind"]].append(err)
            continue
        tool = resolve(check["cmd"][0], cwd)
        if not tool:
            continue
        code, text = run([tool, *[a.replace("{file}", path) for a in check["cmd"][1:]]], cwd)
        if code:
            lines = [ln for ln in text.splitlines() if ln.strip()]
            # Keep the lines that point at a place; a summary footer ("13 problems") is not a finding.
            located = [ln for ln in lines if LINE_COL.search(ln)] if check["kind"] == "lint" else []
            out[check["kind"]] += located or lines or [
                f"{check['cmd'][0]} failed with exit code {code}"]
    return out


def normal(line):
    """Drop line/column numbers so a finding survives the code moving."""
    return LINE_COL.sub("", line).strip()


def new_findings(path, cwd, baseline):
    found = check_file(path, cwd)
    old, fresh = Counter(baseline), []
    for line in found["lint"]:
        if old[normal(line)] > 0:
            old[normal(line)] -= 1  # one old finding excuses one occurrence, not every copy
        else:
            fresh.append(line)
    return (found["syntax"] + fresh)[:MAX_FINDINGS]


def card(lang):
    return (f"[code-sentinel] {lang['name']} guardrails. Weak spots: {' '.join(lang['weaknesses'])} "
            f"Do: {' '.join(lang['guardrails'])}")


def is_code(path):
    key, _ = language(path)
    return key is not None and key != "markdown"


# ---------------------------------------------------------------- hooks

def session_start(ev, cwd, state, cfg):
    text, cmds = goal(cwd)
    parts = []
    if text:
        parts.append("[code-sentinel] End state for this project (.sentinel/GOAL.md). "
                     "Every edit must move toward it:\n" + text[:2000].strip())
        if not cmds:
            parts.append("GOAL.md has no `verify:` line, so nothing proves done. Add one.")
    else:
        parts.append("[code-sentinel] No .sentinel/GOAL.md. Before the first code edit, run the "
                     "end-in-mind skill to write the goal, deliverable, and proof commands.")
    open_ = {p: f["findings"] for p, f in state["files"].items() if f.get("findings")}
    if open_:
        parts.append("Open findings to fix first:\n" + "\n".join(
            f"- {p}: {'; '.join(v[:3])}" for p, v in open_.items()))
    if (Path(cwd) / "docs" / "atlas").is_dir():
        parts.append("Project atlas: docs/atlas/ (MINDMAP.md, REFERENCE.md, INDEX.md). "
                     "Read REFERENCE.md before changing structure; update it when structure changes.")
    return {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                   "additionalContext": "\n\n".join(parts)}}


def edit_texts(tool, ti):
    """Yield (container, key, whole_file) for every new-text field in the tool input."""
    if tool == "Write":
        yield ti, "content", True
    elif tool == "Edit":
        yield ti, "new_string", False
    elif tool == "MultiEdit":
        for edit in ti.get("edits", []):
            yield edit, "new_string", False


def pre_edit(ev, cwd, state, cfg):
    tool, ti = ev.get("tool_name"), json.loads(json.dumps(ev.get("tool_input") or {}))
    path = ti.get("file_path")
    if not path:
        return None
    path = str(Path(cwd, path))
    key, lang = language(path)
    out = {"hookEventName": "PreToolUse"}
    notes, bad = [], []
    for box, field, whole in edit_texts(tool, ti):
        text = box.get(field)
        if not isinstance(text, str):
            continue
        bad += hard_violations(text, is_code(path))
        if cfg["fix_chars"] and key:
            box[field], fixed = fix_chars(text, path, whole)
            notes += [n for n in fixed if n not in notes]
    if bad:
        out.update(permissionDecision="deny", permissionDecisionReason=(
            f"[code-sentinel] Blocked before write to {path}: {'; '.join(dict.fromkeys(bad))}. "
            "Write the complete, real content and retry."))
        return {"hookSpecificOutput": out}
    context = []
    if notes:
        out["updatedInput"] = ti
        context.append(f"[code-sentinel] Cleaned your text before it landed in {path}: "
                       f"{', '.join(notes)}. The file on disk has the clean version.")
    if key and key not in state["langs"]:
        state["langs"].append(key)
        context.append(card(lang))
    if key and path not in state["files"]:
        state["files"][path] = {"baseline": [normal(ln) for ln in check_file(path, cwd, ("lint",))["lint"]],
                                "findings": []}
    if context:
        out["additionalContext"] = "\n".join(context)
    return {"hookSpecificOutput": out} if len(out) > 1 else None


def post_edit(ev, cwd, state, cfg):
    path = (ev.get("tool_input") or {}).get("file_path")
    state["edits"] += 1  # every edit, profiled or not, makes earlier proof stale
    if not path or not language(path)[0]:
        return None
    path = str(Path(cwd, path))
    entry = state["files"].setdefault(path, {"baseline": [], "findings": []})
    entry["findings"] = new_findings(path, cwd, entry["baseline"])
    if not entry["findings"]:
        return None
    return {"decision": "block", "reason": (
        f"[code-sentinel] {path} has {len(entry['findings'])} new problem(s) from your edit. "
        "Fix them now, before any other step:\n" + "\n".join(f"- {f}" for f in entry["findings"]))}


def post_bash(ev, cwd, state, cfg):
    cmd = " ".join(str((ev.get("tool_input") or {}).get("command", "")).split())
    proved = [verify for verify in goal(cwd)[1] if " ".join(verify.split()) == cmd]
    if not proved and state["edits"]:
        state["edits"] += 1  # any other command may have changed files: earlier proof is stale
    for verify in proved:
        state["verified"][verify] = state["edits"]
    return None


def format_files(paths, cwd):
    """Run each language's formatter in fix mode. Return the files it changed."""
    changed = []
    for path in paths:
        _, lang = language(path)
        if not lang or not Path(path).is_file():
            continue
        before = Path(path).read_bytes()
        for fmt in lang["format"]:
            tool = resolve(fmt["cmd"][0], cwd)
            if tool and applies(fmt["when"], cwd):
                run([tool, *[a.replace("{file}", path) for a in fmt["cmd"][1:]]], cwd)
                break
        if Path(path).read_bytes() != before:
            changed.append(path)
    return changed


def stop(ev, cwd, state, cfg):
    if not ev.get("stop_hook_active"):
        state["blocks"] = {}  # a fresh attempt to finish gets a fresh count
    files = [p for p in state["files"] if Path(p).is_file()]
    if not state["edits"]:
        return None
    problems = []
    if cfg["autoformat"] and format_files(files, cwd):
        state["verified"] = {}
    for path in files:
        entry = state["files"][path]
        entry["findings"] = new_findings(path, cwd, entry["baseline"])
        problems += [f"{path}: {f}" for f in entry["findings"]]
    for cmd in goal(cwd)[1]:
        if state["verified"].get(cmd) == state["edits"]:
            continue
        code, text = run(cmd, cwd, cfg["verify_timeout"])
        if code == 0:
            state["verified"][cmd] = state["edits"]
        else:
            tail = "\n".join(text.splitlines()[-25:])
            problems.append(f"proof command failed (`{cmd}`, exit {code}):\n{tail}")
    if (Path(cwd) / "docs" / "atlas").is_dir():
        code, text = run([sys.executable, str(ATLAS), "refresh", cwd], cwd, 60)
        if code:
            problems.append(f"project atlas (docs/atlas) has broken links or footnotes:\n{text[-1500:]}")
    if not problems:
        state["blocks"] = {}
        return None
    mark = hashlib.sha1("\n".join(problems).encode()).hexdigest()[:12]
    state["blocks"] = {mark: state["blocks"].get(mark, 0) + 1}
    if state["blocks"][mark] > cfg["max_blocks"]:
        return {"systemMessage": f"[code-sentinel] Gave up after {cfg['max_blocks']} identical blocks. "
                                 f"NOT DONE. Still failing:\n" + "\n".join(problems)[:1500]}
    return {"decision": "block", "reason": (
        "[code-sentinel] Not done. The end state is not proven yet. Fix these, then finish:\n"
        + "\n".join(f"- {p}" for p in problems)[:6000])}


HOOKS = {"session-start": session_start, "pre-edit": pre_edit, "post-edit": post_edit,
         "post-bash": post_bash, "stop": stop}


def hook(name):
    if os.environ.get("SENTINEL_OFF") == "1":
        return
    ev = json.load(sys.stdin)
    cwd = os.environ.get("CLAUDE_PROJECT_DIR") or ev.get("cwd") or os.getcwd()
    state = load_state(cwd, ev.get("session_id"))
    out = HOOKS[name](ev, cwd, state, config(cwd))
    save_state(cwd, ev.get("session_id"), state)
    if out:
        print(json.dumps(out))


def langs_markdown():
    rows = ["# Language profiles", "",
            "Generated from `lib/languages.json` by `sentinel.py langs --markdown`. Do not edit by hand.",
            "", "## Contents", ""]
    rows += [f"- [{v['name']}](#{re.sub(r'[^a-z0-9 -]', '', v['name'].lower()).replace(' ', '-')})"
             for v in LANGS.values()]
    for lang in LANGS.values():
        checks = ", ".join(f"`{c.get('builtin') and 'built-in ' + c['builtin'] or c['cmd'][0]}` ({c['kind']})"
                           for c in lang["checks"]) or "none per file; rely on the proof command"
        fmt = ", ".join(f"`{c['cmd'][0]}`" for c in lang["format"]) or "none"
        rows += ["", f"## {lang['name']}", "",
                 f"Files: {', '.join(f'`{e}`' for e in lang['exts'] + lang.get('names', []))}", "",
                 "**Strengths**", "", *[f"- {s}" for s in lang["strengths"]], "",
                 "**Weaknesses**", "", *[f"- {s}" for s in lang["weaknesses"]], "",
                 "**Guardrails**", "", *[f"- {s}" for s in lang["guardrails"]], "",
                 f"**Per-edit checks:** {checks}", "", f"**Formatter at stop:** {fmt}", "",
                 f"**Proof commands to put in GOAL.md:** {', '.join(f'`{c}`' for c in lang['proof'])}", "",
                 "**Sources:** " + ", ".join(f"<{u}>" for u in lang["sources"])]
    return "\n".join(rows) + "\n"


def status(cwd):
    text, cmds = goal(cwd)
    print(f"goal: {'yes' if text else 'MISSING'}; proof commands: {cmds or 'none'}")
    base = state_path(cwd, "x").parent
    for file in sorted(base.glob("*.json")) if base.is_dir() else []:
        state = json.loads(file.read_text(encoding="utf-8"))
        open_ = sum(bool(f.get("findings")) for f in state["files"].values())
        print(f"session {file.stem}: {state['edits']} edits, {len(state['files'])} files, "
              f"{open_} with open findings, verified {sorted(state['verified'])}")


def main(argv):
    if argv[:1] == ["hook"] and argv[1:2] and argv[1] in HOOKS:
        try:
            hook(argv[1])
        except Exception as err:  # fail open: a sentinel bug must never block the session
            print(f"code-sentinel {argv[1]} error: {err!r}", file=sys.stderr)
            return 1
        return 0
    if argv[:1] == ["langs"]:
        print(langs_markdown() if "--markdown" in argv else "\n".join(
            f"{k}: {', '.join(v['exts'] + v.get('names', []))}" for k, v in LANGS.items()), end="")
        return 0
    if argv[:1] == ["status"]:
        status(str(Path(argv[1] if argv[1:] else os.getcwd()).resolve()))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
