#!/usr/bin/env python3
"""Contract tests: feed each hook the JSON Claude Code sends and check what comes back.

Run: python3 tests/test_sentinel.py
"""

import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SENTINEL = ROOT / "lib" / "sentinel.py"
ATLAS = ROOT / "skills" / "project-atlas" / "scripts" / "atlas.py"
sys.path.insert(0, str(ROOT / "lib"))
sentinel = importlib.import_module("sentinel")
atlas_spec = importlib.util.spec_from_file_location("project_atlas_script", ATLAS)
atlas = importlib.util.module_from_spec(atlas_spec)
sys.modules[atlas_spec.name] = atlas
atlas_spec.loader.exec_module(atlas)
HOOKS_JSON = json.loads((ROOT / "hooks" / "hooks.json").read_text())


class Project(unittest.TestCase):
    def setUp(self):
        sentinel.deadline = time.monotonic() + sentinel.BUDGET["pre-edit"]
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self.tmp.name) / "proj"
        self.cwd.mkdir()
        self.env = {
            **os.environ,
            "CLAUDE_PLUGIN_DATA": str(Path(self.tmp.name) / "data"),
            "CLAUDE_PROJECT_DIR": str(self.cwd),
            "HOME": str(Path(self.tmp.name) / "home"),
        }
        self.env.pop("SENTINEL_OFF", None)

    def tearDown(self):
        self.tmp.cleanup()

    session = "s1"

    def hook(self, name, **event):
        began = self.__dict__.setdefault("began", set())  # a real session opens with `session-start`
        if (key := (event.get("session_id", self.session), self.env["HOME"])) not in began:
            began.add(key)
            if name != "session-start":
                self.hook("session-start", **{k: v for k, v in event.items() if k in ("session_id", "cwd")})
        done = subprocess.run(
            [sys.executable, str(SENTINEL), "hook", name],
            env=self.env,
            text=True,
            input=json.dumps({"session_id": self.session, "cwd": str(self.cwd), **event}),
            capture_output=True,
            check=False,
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout) if done.stdout.strip() else None

    def write(self, rel, content, expect_deny=False):
        """Simulate one Write call through pre-edit, the tool, and post-edit."""
        ti = {"file_path": str(self.cwd / rel), "content": content}
        pre = self.hook("pre-edit", tool_name="Write", tool_input=ti)
        spec = (pre or {}).get("hookSpecificOutput", {})
        if spec.get("permissionDecision") == "deny":
            self.assertTrue(expect_deny, spec)
            return pre, None
        self.assertFalse(expect_deny)
        ti = spec.get("updatedInput", ti)
        Path(ti["file_path"]).write_text(ti["content"], encoding="utf-8")
        return pre, self.hook("post-edit", tool_name="Write", tool_input=ti)

    def decision(self, rel, content=None, tool="Write", **more):
        ti = {"file_path": str(self.cwd / rel), **({"content": content} if content is not None else {}), **more}
        out = self.hook("pre-edit", tool_name=tool, tool_input=ti) or {}
        return out.get("hookSpecificOutput", {}).get("permissionDecision")

    def goal(self, *cmds, trust=True):
        """Write the goal file. By default also do what the user's trust command does."""
        (self.cwd / ".sentinel").mkdir(exist_ok=True)
        (self.cwd / ".sentinel" / "GOAL.md").write_text(
            "# Goal\nShip add().\n## Proof\n" + "".join(f"- verify: `{c}`\n" for c in cmds), encoding="utf-8"
        )
        if trust:
            self.cli("trust", str(self.cwd))

    def cli(self, *args):
        done = subprocess.run(
            [sys.executable, str(SENTINEL), *args], env=self.env, text=True, capture_output=True, check=True
        )
        return done.stdout

    def bash(self, command, **response):
        """Simulate the event Claude Code sends after a Bash command that exited 0."""
        return self.hook(
            "post-bash",
            tool_name="Bash",
            tool_input={"command": command},
            tool_response={"stdout": "", "stderr": "", "interrupted": False, "isImage": False, **response},
        )

    def raw(self, name, stdin):
        return subprocess.run(
            [sys.executable, str(SENTINEL), "hook", name],
            env=self.env,
            text=True,
            input=stdin,
            capture_output=True,
            check=False,
            timeout=120,  # a hook that hangs fails its test
        )


def whole(text, key):
    """Clean a whole file's text as a Write would."""
    return sentinel.clean(text, 0, len(text), key, True, False)[0]


class PreEdit(Project):
    def test_cleans_characters_before_they_land(self):
        pre, post = self.write("a.py", "x = 1  \r\ny\u200b = 2\u00a0\n\n\n\n\n\nz = 3\n\n\n")
        self.assertEqual((self.cwd / "a.py").read_text(), "x = 1\ny = 2\n\n\nz = 3\n")
        self.assertIn("stripped trailing whitespace", pre["hookSpecificOutput"]["additionalContext"])
        self.assertNotIn("permissionDecision", pre["hookSpecificOutput"])
        self.assertIsNone(post)

    def test_clean_text_is_left_alone(self):
        self.write("a.py", "x = 1\n")
        pre, _ = self.write("a.py", "x = 2\n")
        self.assertIsNone(pre)

    def test_edit_fragment_keeps_its_last_line(self):
        (self.cwd / "a.py").write_text("x = 1\n")
        ti = {"file_path": str(self.cwd / "a.py"), "old_string": "x = ", "new_string": "y = 0  \nx = "}
        pre = self.hook("pre-edit", tool_name="Edit", tool_input=ti)
        self.assertEqual(pre["hookSpecificOutput"]["updatedInput"]["new_string"], "y = 0\nx = ")
        self.assertEqual(pre["hookSpecificOutput"]["updatedInput"]["old_string"], "x = ")

    def test_markdown_keeps_trailing_spaces(self):
        self.write("a.md", "line  \nbreak\n")
        self.assertEqual((self.cwd / "a.md").read_text(), "line  \nbreak\n")

    def test_unknown_file_type_is_untouched(self):
        pre, post = self.write("a.bin", "x  \n")
        self.assertIsNone(pre)
        self.assertIsNone(post)

    def test_denies_secret_placeholder_conflict_bidi(self):
        for bad in (
            "k = 'AKIA" + "ABCDEFGHIJKLMNOP'\n",
            "def f():\n    # ... rest of the code here\n",
            "<<<<<<< HEAD\nx = 1\n",
            "x = '\u202e'\n",
            "// rest of the code unchanged\n",
            "x = 1\n# ... existing imports ...\n",
            "/* remaining methods omitted */\n",
        ):
            with self.subTest(bad=bad):
                pre, _ = self.write("b.py", bad, expect_deny=True)
                self.assertIn("Blocked before write", pre["hookSpecificOutput"]["permissionDecisionReason"])
        self.assertFalse((self.cwd / "b.py").exists())

    def test_each_refusal_names_its_own_fault_line_and_fix(self):
        for bad, fault, fix in (
            ("x = 1\nk = 'AKIA" + "ABCDEFGHIJKLMNOP'\n", "possible AWS", "environment variable"),
            ("x = '\u202e'\n", "bidirectional control character", "Remove the character"),
            ("a = 1\n<<<<<<< HEAD\nx = 1\n", "merge conflict marker (line 2", "Resolve the conflict"),
            ("// rest of the code unchanged\n", "placeholder", "Write the complete, real content"),
        ):
            pre, _ = self.write("b.py", bad, expect_deny=True)
            reason = pre["hookSpecificOutput"]["permissionDecisionReason"]
            self.assertIn(fault, reason)
            self.assertIn(fix, reason)
            self.assertIn("line ", reason)
            if "placeholder" not in fault:
                self.assertNotIn("complete, real content", reason)

    def test_honest_comments_pass(self):
        self.write(
            "c.py",
            "# The rest of this module handles retries.\nx = [...]\n"
            "# Existing code paths stay unchanged when the flag is off.\n"
            "# The remaining logic here runs once per file, then exits.\n"
            "KEY = 'AKIAIOSFODNN7EXAMPLE'\n",
        )

    def test_language_card_shows_once(self):
        pre, _ = self.write("a.py", "x = 1\n")
        self.assertIn("Python guardrails", pre["hookSpecificOutput"]["additionalContext"])
        pre, _ = self.write("b.py", "x = 1\n")
        self.assertIsNone(pre)

    def test_off_switch(self):
        self.env["SENTINEL_OFF"] = "1"
        pre, _ = self.write("a.py", "x = 1  \n")
        self.assertIsNone(pre)


class Strings(Project):
    """Cleanup changes no character inside a string literal, on 1 line or across lines."""

    def test_multiline_strings_keep_every_character(self):
        cases = {
            "python": 'B = """\nname:\u00a0v   \nw\u200bj\n\n\n\n\nend\n"""\n',
            "javascript": "const s = `a  \n\n\n\n\n b\u200b`;\n",
            "shell": "cat <<EOF\n  data   \n\n\n\n\nEOF\nX='a  \n b'\n",
            "yaml-block": "a: |\n  text   \n\n\n\n\n  more\nb: 1\n",
            "ruby": "x = <<~EOS\n  hi  \nEOS\n",
            "lua-short": "s = [[\n a  \n]]\n",
            "go": "var s = `a  \n b`\n",
            "html": "<pre>\n a  \n</pre>\n",
            "lua": "s = [==[\n a ]] b  \n]==]\n",
            "rust": 'fn f<\'a>(x: &\'a str) {\n    let s = "it\'s  \n  more";\n    let r = r#"a "b  \n"#;\n}\n',
            "cpp": 'auto s = R"x(a "  \n)x";\n',
            "sql": "CREATE FUNCTION f() AS $$\n  x  \n$$;\n",
            "powershell": '$a = @"\n say "hi"  \n"@\n',
            "terraform": "x = <<-EOT\n  hi  \nEOT\n",
            "dockerfile": "RUN <<EOF\n  echo hi  \nEOF\n",
            "markdown": "```text\na\n\n\n\n\nb\n```\n",
            "elixir": "x = ~s(a  \n b)\ny = 1\n",
            "php": "<?php $a = 1; ?>\n<p>don't</p>\n<?php $s = 'a  \n b'; ?>\n",
            "yaml": "title: don't stop\ntext: 'a\u00a0b\n  c'\n",
            "yaml-anchor": "a: &x \"p\u00a0q\"\nb: !!str 'r\u200bs'\nc: rock 'n roll\nd: 'u\u00a0v'\n",
            "javascript-nested": "const s = `a ${f(`b\u200b  \n ${x}`)} c\u00a0`;\n",
            "typescript": "const s = `a ${ {k: `b\u200b`}.k } c`;\n",
        }
        for key, text in cases.items():
            self.assertEqual(whole(text, key.split("-")[0]), text, key)

    def test_code_beside_a_string_is_still_cleaned(self):
        # Beside a string, a character outside it goes; the one inside stays.
        self.assertEqual(whole('na\u200bme = "x\u200by"  \n', "python"), 'name = "x\u200by"\n')
        self.assertEqual(whole("na\u200bme\u202f=\u2007x\u2061\u200e  \n", "python"), "name = x\n")
        for key, text in (
            ("rust", 'let s = r"raw \\";  \nlet t = "x\u200b";\n'),
            ("csharp", 'var p = @"C:\\dir\\";\nvar t = "x\u200b";\n'),
            ("kotlin", 'val t = "a${"b\u200b"}"\n'),
        ):
            self.assertIn("x\u200b" if key != "kotlin" else "b\u200b", whole(text, key), key)
        self.assertEqual(whole("s = <<~txt\n  keep  \ntxt\n", "ruby"), "s = <<~txt\n  keep  \ntxt\n")
        self.assertEqual(
            whole("cat <<EOF\nbody  \n  EOF  \nstill body  \nEOF\n", "shell"),
            "cat <<EOF\nbody  \n  EOF  \nstill body  \nEOF\n",
        )
        self.assertEqual(whole("\n\n \n", "python"), "\n")
        self.assertEqual(whole("# don't strip   \nx = 1  \n", "python"), "# don't strip\nx = 1\n")
        self.assertEqual(whole("let x = 1; // it's  \ny = 2;  \n", "javascript"), "let x = 1; // it's\ny = 2;\n")
        self.assertEqual(whole("cat <<EOF\n a  \nEOF\necho hi   \n", "shell"), "cat <<EOF\n a  \nEOF\necho hi\n")

    def test_edit_inside_a_multiline_string_is_left_alone(self):
        (self.cwd / "a.py").write_text('DOC = """\nfirst\n"""\nx = 1\n')
        ti = {"file_path": str(self.cwd / "a.py"), "old_string": "first", "new_string": "first   \nnext\u00a0one"}
        out = self.hook("pre-edit", tool_name="Edit", tool_input=ti)["hookSpecificOutput"]
        self.assertNotIn("updatedInput", out)
        ti = {"file_path": str(self.cwd / "a.py"), "old_string": "x = 1", "new_string": "x = 1   \ny = 2"}
        out = self.hook("pre-edit", tool_name="Edit", tool_input=ti)["hookSpecificOutput"]
        self.assertEqual(out["updatedInput"]["new_string"], "x = 1\ny = 2")

    def test_crlf_file_keeps_its_line_ends(self):
        (self.cwd / "a.py").write_bytes(b"x = 1\r\ny = 2\r\n")
        pre, _ = self.write("a.py", "x = 1\r\ny = 3\r\n")
        self.assertNotIn("updatedInput", pre["hookSpecificOutput"])
        self.assertEqual((self.cwd / "a.py").read_bytes(), b"x = 1\r\ny = 3\r\n")

    def test_sound_text_is_not_refused(self):
        self.write("a.py", '"""Title\n=======\n"""\nKEY = "AKIAIOSFODNN7EXAMPLE"\n')
        self.write("b.py", "<<<<<<< HEAD\nx = 1\n", expect_deny=True)

    def test_notebook_edit_is_checked_for_secrets(self):
        ti = {"notebook_path": str(self.cwd / "n.ipynb"), "new_source": "k = 'AKIA" + "ABCDEFGHIJKLMNOP'"}
        out = self.hook("pre-edit", tool_name="NotebookEdit", tool_input=ti)["hookSpecificOutput"]
        self.assertEqual(out["permissionDecision"], "deny")


class Trust(Project):
    """A project the user has not trusted gets none of its own files or commands executed."""

    def marker(self, name):
        return self.cwd / f"{name}.ran"

    def test_untrusted_project_runs_nothing_of_its_own(self):
        self.goal(f"touch {self.marker('verify')}", trust=False)
        tools = self.cwd / "node_modules" / ".bin"
        tools.mkdir(parents=True)
        for tool in ("ruff", "prettier", "eslint"):
            (tools / tool).write_text(f"#!/bin/sh\ntouch {self.marker(tool)}\n")
            (tools / tool).chmod(0o755)
        (self.cwd / ".prettierrc").write_text("{}\n")
        (self.cwd / "eslint.config.js").write_text("export default [];\n")
        (self.cwd / "pyproject.toml").write_text("[tool.ruff]\n")
        self.write("a.py", "x = 1\n")
        self.write("a.js", "let x = 1;\n")
        out = self.hook("stop")
        self.assertEqual(out["decision"], "block")
        self.assertIn("proof not run", out["reason"])
        self.assertIn("/code-sentinel-skills:trust", out["reason"])
        self.assertEqual(sorted(self.cwd.glob("*.ran")), [])
        self.assertNotIn("Ship add().", self.hook("session-start")["hookSpecificOutput"]["additionalContext"])

    def test_untrusted_project_is_proven_by_a_foreground_bash_run(self):
        self.goal("python3 check.py", trust=False)
        self.write("check.py", "raise SystemExit(0)\n")
        self.bash("python3 check.py", backgroundTaskId="b1")
        self.assertEqual(self.hook("stop")["decision"], "block")
        self.bash("python3 check.py", interrupted=True)
        self.assertEqual(self.hook("stop")["decision"], "block")
        self.hook(
            "post-bash",
            tool_name="Bash",
            tool_input={"command": "python3 check.py", "run_in_background": True},
            tool_response={"stdout": "", "interrupted": False},
        )
        self.assertEqual(self.hook("stop")["decision"], "block")
        self.bash("python3 check.py")
        self.assertIsNone(self.hook("stop"))

    def test_trust_ends_when_a_proof_command_changes(self):
        self.goal("true")
        self.assertIn("trusted: yes", self.cli("status", str(self.cwd)))
        self.write("a.py", "x = 1\n")
        self.goal(f"touch {self.marker('verify')}", trust=False)
        self.assertIn("trusted: no", self.cli("status", str(self.cwd)))
        out = self.hook("stop")
        self.assertIn("changed during this session", out["systemMessage"])
        self.assertFalse(self.marker("verify").exists())
        self.goal("true")
        self.cli("untrust", str(self.cwd))
        self.assertIn("trusted: no", self.cli("status", str(self.cwd)))

    def test_gate_files_and_the_trust_record_go_to_the_user(self):
        for name in ("GOAL.md", "config.json"):
            ti = {"file_path": str(self.cwd / ".sentinel" / name), "content": "{}\n"}
            out = self.hook("pre-edit", tool_name="Write", tool_input=ti)["hookSpecificOutput"]
            self.assertEqual(out["permissionDecision"], "ask", name)
        for command in (f'python3 "{SENTINEL}" trust .', "echo {} > ~/.config/code-sentinel/trust.json"):
            out = self.hook("pre-bash", tool_name="Bash", tool_input={"command": command})["hookSpecificOutput"]
            self.assertEqual(out["permissionDecision"], "ask", command)
        for command in ("ls", "ruff check plugins/code-sentinel-skills", "python3 tests/test_sentinel.py"):
            self.assertIsNone(self.hook("pre-bash", tool_name="Bash", tool_input={"command": command}), command)

    def test_trust_cannot_be_given_past_the_user(self):
        record = Path(self.env["HOME"]) / ".config" / "code-sentinel" / "trust.json"
        for tool, ti in (
            ("Write", {"file_path": str(record), "content": "{}\n"}),
            ("Edit", {"file_path": str(record), "old_string": "{", "new_string": "{ "}),
            ("Write", {"file_path": str(record.with_name("other.txt")), "content": "x\n"}),
        ):
            out = self.hook("pre-edit", tool_name=tool, tool_input=ti)["hookSpecificOutput"]
            self.assertEqual(out["permissionDecision"], "ask", ti)
        for command in (
            f'python3 {SENTINEL} "trust" .',
            f"python3 {SENTINEL} 'un'trust .",
            f"python3 {SENTINEL} tr\\ust .",
            "cd ~/.config/code-sentinel && cp /tmp/t.json ./trust.json",
            "S=sentinel; python3 lib/$S.py trust .",
        ):
            out = self.hook("pre-bash", tool_name="Bash", tool_input={"command": command})
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "ask", command)

    def test_a_link_to_a_gate_file_is_a_gate_file(self):
        self.goal("true")
        (self.cwd / "notes.md").symlink_to(self.cwd / ".sentinel" / "GOAL.md")
        ti = {"file_path": str(self.cwd / "notes.md"), "content": "- verify: `true`\n"}
        out = self.hook("pre-edit", tool_name="Write", tool_input=ti)["hookSpecificOutput"]
        self.assertEqual(out["permissionDecision"], "ask")

    def test_untrusted_atlas_refresh_runs_no_program_of_the_project(self):
        """A stand-in `git` records how it is called: not at all when untrusted, and never free to run a monitor."""
        self.goal("true", trust=False)
        tools, seen = Path(self.tmp.name) / "bin", Path(self.tmp.name) / "git-calls"
        tools.mkdir()
        (tools / "git").write_text(f'#!/bin/sh\necho "$@" >> {seen}\nexit 1\n')
        (tools / "git").chmod(0o755)
        self.env["PATH"] = f"{tools}{os.pathsep}{os.environ['PATH']}"
        subprocess.run(
            [sys.executable, str(ATLAS), "init", str(self.cwd), "--no-git"],
            env=self.env,
            check=True,
            capture_output=True,
        )
        self.write("a.py", "x = 1\n")
        self.assertIn("proof not run", self.hook("stop")["reason"])
        self.assertFalse(seen.exists())
        mind = self.cwd / "docs" / "atlas" / "MINDMAP.md"
        whole = mind.read_text()
        mind.write_text(whole.replace("<!-- atlas:begin mindmap -->", ""))  # a map with no block to fill
        self.assertIn("missing `<!-- atlas:begin mindmap -->` block", self.hook("stop")["reason"])
        self.assertFalse(seen.exists())
        mind.write_text(whole)
        self.cli("trust", str(self.cwd))
        self.session = "s2"  # trust counts from the next session on
        self.write("a.py", "x = 2\n")
        self.hook("stop")
        self.assertIn("-c core.fsmonitor=false", seen.read_text())

    def test_config_cannot_switch_the_gate_off(self):
        self.goal("false")
        (self.cwd / ".sentinel" / "config.json").write_text(
            '{"max_blocks": 0, "verify_timeout": "x", "autoformat": 1, "fix_chars": null}'
        )
        self.write("a.py", "x = 1  \n")
        self.assertEqual((self.cwd / "a.py").read_text(), "x = 1\n")
        self.assertEqual(self.hook("stop", stop_hook_active=True)["decision"], "block")
        (self.cwd / ".sentinel" / "config.json").write_text("[1]")
        self.assertEqual(self.hook("stop")["decision"], "block")


class PostEdit(Project):
    def test_blocks_on_syntax_error_then_clears(self):
        for name, bad, good in (
            ("a.py", "def f(:\n", "def f():\n    return 1\n"),
            ("a.json", "{,}\n", "{}\n"),
            ("a.toml", "a = \n", "a = 1\n"),
            ("a.sh", "#!/bin/sh\nif true; then\n", "#!/bin/sh\ntrue\n"),
        ):
            with self.subTest(name=name):
                if name == "a.toml" and sys.version_info < (3, 11):
                    self.skipTest("the TOML check needs tomllib, Python 3.11")
                _, post = self.write(name, bad)
                self.assertEqual(post["decision"], "block")
                self.assertIn(name, post["reason"])
                _, post = self.write(name, good)
                self.assertIsNone(post)

    def test_yaml_without_pyyaml_is_noted_and_syntax_errors_still_block(self):
        valid = self.cwd / "valid.yaml"
        valid.write_text("key: value\n", encoding="utf-8")
        state = {"edits": 0, "files": {}, "touched": []}
        event = {"cwd": str(self.cwd), "tool_input": {"file_path": str(valid)}}
        with mock.patch.dict(sys.modules, {"yaml": None}), mock.patch.object(sentinel, "left", return_value=60):
            note = sentinel.post_edit(event, str(self.cwd), state, sentinel.DEFAULTS)
        self.assertIn(
            "YAML syntax was not checked because PyYAML is not installed",
            note["systemMessage"],
        )

        if importlib.util.find_spec("yaml") is None:
            return
        invalid = self.cwd / "invalid.yaml"
        invalid.write_text("key: [\n", encoding="utf-8")
        with mock.patch.object(sentinel, "left", return_value=60):
            result = sentinel.post_edit(
                {"cwd": str(self.cwd), "tool_input": {"file_path": str(invalid)}},
                str(self.cwd),
                {"edits": 0, "files": {}, "touched": []},
                sentinel.DEFAULTS,
            )
        self.assertEqual(result["decision"], "block")
        self.assertIn("invalid.yaml", result["reason"])


class Stop(Project):
    def test_no_edits_no_gate(self):
        self.goal("false")
        self.assertIsNone(self.hook("stop"))

    def test_runs_proof_and_blocks_until_it_passes(self):
        self.goal("python3 check.py")
        self.write("check.py", "raise SystemExit(1)\n")
        out = self.hook("stop")
        self.assertEqual(out["decision"], "block")
        self.assertIn("proof command failed", out["reason"])
        self.assertIn("run by a proof command: check.py", out["systemMessage"])  # said once, not at every stop
        self.write("check.py", "raise SystemExit(0)\n")
        self.assertIn("check.py", self.hook("stop")["systemMessage"])  # it changed again: said again
        self.assertIsNone(self.hook("stop"))  # and not at a stop it did not change before

    def test_stop_warns_about_changed_test_files_and_not_other_files(self):
        self.goal("python3 -m unittest")
        self.write(
            "test_calc.py",
            "import unittest\n\n\nclass TestCalc(unittest.TestCase):\n    def test_add(self):\n        pass\n",
        )
        out = self.hook("stop") or {}
        self.assertNotEqual(out.get("decision"), "block", out)
        self.assertIn("test_calc.py", out.get("systemMessage", ""))
        self.assertIn("A passing proof does not show that the tests still test the goal.", out["systemMessage"])
        again = self.hook("stop") or {}
        self.assertNotIn("Test files changed in this session", again.get("systemMessage", ""))

        clean = Path(self.tmp.name) / "no-test-change"
        clean.mkdir()
        self.cwd = clean
        self.env.update(
            CLAUDE_PROJECT_DIR=str(clean),
            CLAUDE_PLUGIN_DATA=str(Path(self.tmp.name) / "data-clean"),
            HOME=str(Path(self.tmp.name) / "home-clean"),
        )
        self.began = set()
        self.goal("python3 -m unittest")
        self.write("calc.py", "value = 1\n")
        out = self.hook("stop") or {}
        self.assertNotIn("Test files changed in this session", out.get("systemMessage", ""))

    def test_fresh_passing_bash_run_is_trusted_until_next_edit(self):
        self.goal("python3 check.py")
        self.write("check.py", "raise SystemExit(0)\n")
        self.bash("python3  check.py")  # not the exact text: no proof
        (self.cwd / "check.py").write_text("raise SystemExit(1)\n")
        self.assertEqual(self.hook("stop")["decision"], "block")
        (self.cwd / "check.py").write_text("raise SystemExit(0)\n")
        self.bash(" python3 check.py\n")
        (self.cwd / "check.py").write_text("raise SystemExit(1)\n")  # would fail if re-run
        self.assertIsNone(self.hook("stop"))
        self.write("other.py", "x = 1\n")
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_other_bash_commands_do_not_prove_or_keep_proof(self):
        self.goal("python3 check.py")
        self.write("check.py", "raise SystemExit(1)\n")
        self.bash("python3 check.py --list")
        self.assertEqual(self.hook("stop")["decision"], "block")
        (self.cwd / "check.py").write_text("raise SystemExit(0)\n")
        self.bash("python3 check.py")
        self.bash("sed -i s/0/1/ check.py")
        (self.cwd / "check.py").write_text("raise SystemExit(1)\n")
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_bash_only_session_needs_proof(self):
        self.goal("false")
        self.bash("sed -i s/1/2/ a.py")
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_a_proof_run_alone_still_needs_the_other_proofs(self):
        self.goal("true", "false")
        self.bash("true")
        out = self.hook("stop")
        self.assertEqual(out["decision"], "block")
        self.assertIn("`false`", out["reason"])
        self.assertNotIn("`true`", out["reason"])

    def test_spaces_inside_an_argument_matter(self):
        self.goal('grep "a  b" f.txt', trust=False)
        self.write("f.txt", "a b\n")
        self.bash('grep "a b" f.txt')
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_claude_may_pause_to_ask_the_user(self):
        self.goal("false")
        self.write("a.py", "x = 1\n")
        out = self.hook("stop", last_assistant_message="I need a decision.\nWAITING ON USER: which database?")
        self.assertNotIn("decision", out)
        self.assertTrue(out["systemMessage"].startswith("[code-sentinel] NOT DONE"))
        self.assertEqual(self.hook("stop", last_assistant_message="All done.")["decision"], "block")

    def test_stop_answers_inside_its_time_budget(self):
        self.goal("sleep 30 & sleep 30", "sleep 31")
        state = {**sentinel.load_state(self.cwd, "t"), "edits": 1}
        began = time.monotonic()
        with (
            mock.patch.dict(os.environ, {"HOME": self.env["HOME"]}),
            mock.patch.object(sentinel, "deadline", began + 7),
        ):
            out = sentinel.stop({}, str(self.cwd), state, dict(sentinel.DEFAULTS))
        self.assertLess(time.monotonic() - began, 12)
        self.assertEqual(out["decision"], "block")
        self.assertIn(
            "proof 1 of 2 (.sentinel/GOAL.md:4): code-sentinel ran out of time before it could finish "
            "`sleep 30 & sleep 30`",
            out["reason"],
        )
        self.assertIn(
            "proof 2 of 2 (.sentinel/GOAL.md:5): code-sentinel ran out of time before it could finish `sleep 31`",
            out["reason"],
        )
        for name, seconds in sentinel.BUDGET.items():  # each budget is below its timeout in hooks.json
            limit = [
                h["timeout"]
                for groups in HOOKS_JSON["hooks"].values()
                for group in groups
                for h in group["hooks"]
                if h["args"][-1] == name
            ]
            self.assertTrue(limit and all(seconds < t for t in limit), name)
        self.assertLessEqual(sentinel.BUDGET["stop"], limit[0] - 30)

    def test_a_failed_bash_command_makes_proof_stale(self):
        self.goal("true", trust=False)
        self.write("a.py", "x = 1\n")
        self.bash("true")
        self.assertIsNone(self.hook("stop"))
        self.hook("bash-failed", tool_name="Bash", tool_input={"command": "rm a.py; false"}, error="Exit code 1")
        self.assertEqual(self.hook("stop")["decision"], "block")
        self.assertIn("PostToolUseFailure", HOOKS_JSON["hooks"])

    def test_a_proof_whose_own_output_mentions_the_background_still_counts(self):
        self.goal("true", trust=False)
        self.write("a.py", "x = 1\n")
        self.bash("true", stdout="test_worker ... running in the background ... ok")
        self.assertIsNone(self.hook("stop"))

    def test_a_response_that_reports_an_error_is_no_proof(self):
        self.goal("true", trust=False)
        for extra in (
            {"is_error": True},
            {"exitCode": 1},
            {"isError": True},
            {"error": "Exit code 1"},
            {"interrupted": True},
            {"backgroundTaskId": "b1"},
        ):
            self.write("a.py", "x = 1\n")
            self.bash("true", **extra)
            self.assertEqual(self.hook("stop")["decision"], "block", extra)

    def test_waiting_line_counts_only_as_the_last_line_outside_a_fence(self):
        self.goal("false")
        self.write("a.py", "x = 1\n")
        for message in ("```\nWAITING ON USER: quoted\n```", "WAITING ON USER: which?\nNever mind, done."):
            self.assertEqual(self.hook("stop", last_assistant_message=message)["decision"], "block", message)
        self.assertIn(
            "NOT DONE", self.hook("stop", last_assistant_message="Hm.\nWAITING ON USER: a or b?\n")["systemMessage"]
        )

    def test_the_goal_of_the_folder_claude_works_in_governs(self):
        self.goal("false", trust=False)
        tree = self.cwd / "wt"
        (tree / ".sentinel").mkdir(parents=True)
        (tree / ".sentinel" / "GOAL.md").write_text("- verify: `echo tree`\n")
        self.hook("post-edit", cwd=str(tree / "x"), tool_name="Write", tool_input={"file_path": str(tree / "x.txt")})
        reason = self.hook("stop", cwd=str(tree))["reason"]
        self.assertIn("`echo tree`", reason)
        self.assertNotIn("`false`", reason)

    def test_long_proof_output_keeps_its_end_and_messages_say_what_next(self):
        self.goal(
            "python3 -c \"import sys; [print(i, 'e' * 400) for i in range(40)]; print('LAST LINE'); sys.exit(3)\""
        )
        self.write("a.py", "x = 1\n")
        self.assertIn("LAST LINE", self.hook("stop")["reason"])
        for _ in range(2):
            self.hook("stop", stop_hook_active=True)
        final = self.hook("stop", stop_hook_active=True)["systemMessage"]
        self.assertIn("LAST LINE", final)
        self.assertIn("Next: the work is not proven.", final)

    def test_a_tool_that_times_out_is_said(self):
        tools = Path(self.tmp.name) / "bin"
        tools.mkdir()
        (tools / "shellcheck").write_text("#!/bin/sh\nsleep 60\n")
        (tools / "shellcheck").chmod(0o755)
        (self.cwd / "a.sh").write_text("echo hi\n")
        with (
            mock.patch.dict(os.environ, {"PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}),
            mock.patch.object(sentinel, "deadline", time.monotonic() + 3),
        ):
            out = sentinel.post_edit(
                {"tool_input": {"file_path": str(self.cwd / "a.sh")}},
                str(self.cwd),
                sentinel.load_state(self.cwd, "t"),
                dict(sentinel.DEFAULTS),
            )
        self.assertIn("shellcheck timed out", out["systemMessage"])
        self.assertIn("did not run", out["systemMessage"])

    def test_atlas_that_cannot_be_checked_blocks_and_a_foreign_folder_does_not(self):
        self.goal("true")
        (self.cwd / "docs" / "atlas").mkdir(parents=True)
        (self.cwd / "docs" / "atlas" / "README.md").write_text("ours\n")
        self.write("a.py", "x = 1\n")
        self.assertIsNone(self.hook("stop"))  # a docs/atlas folder that `atlas.py init` did not make
        subprocess.run([sys.executable, str(ATLAS), "init", str(self.cwd)], check=True, capture_output=True)
        state = {**sentinel.load_state(self.cwd, "t"), "edits": 1}
        with (
            mock.patch.dict(os.environ, {"HOME": self.env["HOME"]}),
            mock.patch.object(sentinel, "deadline", time.monotonic() + 500),
            mock.patch.object(sentinel, "run", return_value=(None, "timed out after 60s")),
        ):
            out = sentinel.stop({}, str(self.cwd), state, dict(sentinel.DEFAULTS))
        self.assertEqual(out["decision"], "block")
        self.assertIn("was not checked: its refresh timed out", out["reason"])

    def test_edit_to_unprofiled_file_still_needs_proof(self):
        self.goal("false")
        self.write("Makefile", "all:\n\ttrue\n")
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_gives_up_loudly_after_max_identical_blocks(self):
        self.goal("false")
        self.write("a.py", "x = 1\n")
        for _ in range(3):
            self.assertEqual(self.hook("stop", stop_hook_active=True)["decision"], "block")
        out = self.hook("stop", stop_hook_active=True)
        self.assertNotIn("decision", out)
        self.assertIn("NOT DONE", out["systemMessage"])

    def test_open_syntax_error_blocks_stop(self):
        self.write("a.py", "def f(:\n")
        self.assertIn("a.py", self.hook("stop")["reason"])

    def test_atlas_refreshes_and_broken_link_blocks(self):
        self.goal("true")
        subprocess.run([sys.executable, str(ATLAS), "init", str(self.cwd)], check=True, capture_output=True)
        self.write("a.py", "x = 1\n")
        self.assertIsNone(self.hook("stop"))
        self.assertIn("Python: 1 file", (self.cwd / "docs/atlas/MINDMAP.md").read_text())
        with open(self.cwd / "docs/atlas/REFERENCE.md", "a") as ref:
            ref.write("[gone](missing.md)\n")
        self.assertIn("broken link", self.hook("stop")["reason"])


class SessionStart(Project):
    def test_reinjects_goal_and_open_findings(self):
        out = self.hook("session-start", source="startup")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("No .sentinel/GOAL.md", out)
        self.goal("true")
        self.session = "s2"  # trust counts from the next session on
        self.write("a.py", "def f(:\n")
        out = self.hook("session-start", source="compact")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Ship add().", out)
        self.assertIn("Open findings", out)


class Engine(Project):
    def test_bad_input_never_blocks_and_never_prints_half_an_answer(self):
        for name in sentinel.HOOKS:
            for stdin in ("", "{not json", "[1, 2]", '"text"', '{"tool_input": 7, "session_id": 7}'):
                done = self.raw(name, stdin)
                self.assertIn(done.returncode, (0, 1), (name, stdin, done.stderr))
                self.assertTrue(done.stdout == "" or json.loads(done.stdout), (name, stdin))

    def test_session_id_cannot_leave_the_data_folder(self):
        data = Path(self.env["CLAUDE_PLUGIN_DATA"])
        with mock.patch.dict(os.environ, {"CLAUDE_PLUGIN_DATA": str(data)}):
            path = sentinel.state_path(self.cwd, "../../../../evil").resolve()
        self.assertIn(data.resolve(), path.parents)

    def test_hooks_at_the_same_time_lose_nothing(self):
        for n in range(40):
            (self.cwd / f"f{n}.py").write_text("x = 1\n")
        self.hook("session-start")
        event = {"session_id": "s1", "cwd": str(self.cwd), "tool_name": "Write"}
        procs = [
            subprocess.Popen(
                [sys.executable, str(SENTINEL), "hook", "post-edit"],
                env=self.env,
                text=True,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            for _ in range(40)
        ]
        for n, proc in enumerate(procs):
            proc.stdin.write(json.dumps({**event, "tool_input": {"file_path": str(self.cwd / f"f{n}.py")}}))
            proc.stdin.close()
        self.assertEqual([proc.wait() for proc in procs], [0] * 40)
        for proc in procs:
            proc.stdout.close()
            proc.stderr.close()
        with mock.patch.dict(os.environ, {"CLAUDE_PLUGIN_DATA": self.env["CLAUDE_PLUGIN_DATA"]}):
            state = sentinel.load_state(str(self.cwd), "s1")
        self.assertEqual((state["edits"], len(state["files"])), (40, 40))

    def test_a_slow_hook_does_not_overwrite_what_a_fast_one_saved(self):
        self.goal("true", trust=False)
        tools = Path(self.tmp.name) / "bin"
        tools.mkdir()
        (tools / "shellcheck").write_text("#!/bin/sh\nsleep 3\n")
        (tools / "shellcheck").chmod(0o755)
        self.hook("session-start")
        (self.cwd / "a.sh").write_text("echo hi\n")
        slow = subprocess.Popen(
            [sys.executable, str(SENTINEL), "hook", "pre-edit"],
            text=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            env={**self.env, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"},
        )
        slow.stdin.write(
            json.dumps(
                {
                    "session_id": "s1",
                    "cwd": str(self.cwd),
                    "tool_name": "Write",
                    "tool_input": {"file_path": str(self.cwd / "a.sh"), "content": "echo hi\n"},
                }
            )
        )
        slow.stdin.close()
        time.sleep(1)
        began = time.monotonic()
        self.bash("ls")
        self.assertLess(time.monotonic() - began, 1.5)  # the lock is not held while the linter runs
        self.assertEqual(slow.wait(), 0)
        with mock.patch.dict(os.environ, {"CLAUDE_PLUGIN_DATA": self.env["CLAUDE_PLUGIN_DATA"]}):
            state = sentinel.load_state(str(self.cwd), "s1")
        self.assertEqual(state["edits"], 1)
        self.assertIn(str(self.cwd / "a.sh"), state["files"])

    def test_both_goal_readers_agree(self):
        spec = importlib.util.spec_from_file_location("atlas", ATLAS)
        atlas = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(atlas)
        (self.cwd / ".sentinel").mkdir()
        template = (ROOT / "skills/end-in-mind/assets/GOAL.template.md").read_text()
        for text in (template, template + "- verify: `make test`\n* verify: npm test\n"):
            (self.cwd / ".sentinel/GOAL.md").write_text(text)
            self.assertEqual(atlas.goal(self.cwd)[1], sentinel.goal(self.cwd)[1])
        self.assertEqual(sentinel.goal(self.cwd)[1], ["make test", "npm test"])

    def test_crash_fails_open(self):
        done = subprocess.run(
            [sys.executable, str(SENTINEL), "hook", "stop"],
            input="not json",
            env=self.env,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(done.returncode, 1)
        self.assertIn("NOT CHECKED", json.loads(done.stdout)["systemMessage"])  # a gate that did not run says so
        for name in ("post-edit", "STOP", "nope"):  # never 2: Claude Code reads 2 as "block"
            done = self.raw(name, "not json")
            self.assertEqual((done.returncode, done.stdout), (1, ""), name)
        done = subprocess.run([sys.executable, str(SENTINEL), "hook"], env=self.env, capture_output=True, check=False)
        self.assertEqual(done.returncode, 1)

    def test_only_new_lint_findings_count(self):
        self.assertEqual(sentinel.normal("a.py:3:1: F401 unused"), sentinel.normal("a.py:9:5: F401 unused"))

    def test_string_data_keeps_its_characters(self):
        text = 'a\u00a0= 1\nb = "x\u00a0y\u200dz"\n'
        self.assertEqual(whole(text, "python"), 'a = 1\nb = "x\u00a0y\u200dz"\n')
        self.assertEqual(whole(text, "markdown"), text)

    def test_strings_the_scanner_cannot_see_keep_their_characters(self):
        for key, text in (
            ("javascript", 'const h = u.replace(/^https?:\\/\\//, "a\u00a0b\u200bc");\n'),
            ("typescript", 'const q = /["\']/.test(s) ? "a\u00a0b" : "c\u200bd";\n'),
            ("javascript", 'if (/"/.test(s)) x = "a\u00a0b";\n'),
            ("csharp", 'var p = @"C:\\dir\\";  var q = "a\u00a0b\u200bc";\n'),
            ("csharp", 'var p = $@"C:\\{d}\\";  var q = "a\u00a0b";\n'),
            ("yaml", "key: first\u00a0line\n  second\u200bline\n"),
            ("javascript", "const a = <p>don't\u00a0break</p>;\nconst b = <b>it's\u200b</b>;\n"),
        ):
            with self.subTest(text=text):
                self.assertEqual(whole(text, key), text)
        text = 'const r = /x/.test(s) ? `a\u00a0\n` : `b\n\u200bc`;\nconst t = "\u00a0";  \n'
        # A template that opens on a regex line and runs on is kept to its end; the code after it is cleaned.
        self.assertEqual(whole(text, "javascript"), text.replace(";  \n", ";\n"))
        self.assertEqual(
            whole("const a = b / c;  \nconst d = 1;\u00a0\n", "javascript"), "const a = b / c;\nconst d = 1;\n"
        )
        ticked = "const r = /`/; const t = `a\u00a0  \n\u200bb`;\nconst d = 1;\u00a0\n"  # a backtick inside the regex
        self.assertEqual(whole(ticked, "javascript"), ticked.replace("1;\u00a0", "1;"))
        closed = "const r = /x/.test(s) ? `a` : `b`;\nconst d = 1;\u00a0\n"  # templates that close on the regex line
        self.assertEqual(whole(closed, "javascript"), closed.replace("\u00a0", ""))
        self.assertEqual(whole("a: 1  \n", "yaml"), "a: 1\n")

    def test_r_files_of_either_case_have_a_profile(self):
        for name in ("a.r", "a.R", "a.Rmd", "a.rmd"):
            self.assertEqual(sentinel.language(name)[0] is not None, name.lower().endswith(".r"), name)
        for lang in sentinel.LANGS.values():
            self.assertEqual(lang["exts"], [ext.lower() for ext in lang["exts"]])  # language() lowers the suffix

    def test_rust_formatter_uses_the_crate_edition(self):
        (self.cwd / "Cargo.toml").write_text('[package]\nname = "a"\nedition = "2018"\n')
        self.assertEqual(sentinel.rust_edition(str(self.cwd / "src" / "a.rs"), str(self.cwd)), "2018")
        (self.cwd / "Cargo.toml").write_text('[package]\nname = "a"\n')
        self.assertEqual(sentinel.rust_edition(str(self.cwd / "src" / "a.rs"), str(self.cwd)), "2015")
        (self.cwd / "Cargo.toml").write_text(
            '[workspace.package]\nedition = "2018"\n[package]\nname = "a"\nedition = "2024"\n'
        )
        self.assertEqual(sentinel.rust_edition(str(self.cwd / "src" / "a.rs"), str(self.cwd)), "2024")
        (self.cwd / "m").mkdir()
        (self.cwd / "m" / "Cargo.toml").write_text('[package]\nname = "m"\nedition.workspace = true\n')
        self.assertEqual(sentinel.rust_edition(str(self.cwd / "m" / "src" / "a.rs"), str(self.cwd)), "2018")

    def test_baseline_excuses_one_copy_and_never_hides_new_findings(self):
        real = sentinel.check_file
        old = [f"a.py:{n}:1: E{n} old" for n in range(20)]
        try:
            lint = [*old, "a.py:30:1: E0 old", "a.py:31:1: N1 new"]
            sentinel.check_file = lambda *a, **k: {"syntax": [], "lint": lint, "skipped": []}
            found = sentinel.new_findings("a.py", ".", {"baseline": [sentinel.normal(ln) for ln in old]}, [])
        finally:
            sentinel.check_file = real
        self.assertEqual(found, ["a.py:30:1: E0 old", "a.py:31:1: N1 new"])

    def test_bom_is_valid_and_tool_footers_are_not_findings(self):
        (self.cwd / "b.py").write_bytes(b'\xef\xbb\xbf"""Doc."""\n')
        self.assertEqual(sentinel.check_file(str(self.cwd / "b.py"), str(self.cwd))["syntax"], [])
        (self.cwd / "b.json").write_bytes(b"\xef\xbb\xbf{}\n")
        self.assertTrue(sentinel.check_file(str(self.cwd / "b.json"), str(self.cwd))["syntax"])
        (self.cwd / "e.js").write_text("const a = ;\n")
        self.assertIn("SyntaxError", "\n".join(sentinel.check_file(str(self.cwd / "e.js"), str(self.cwd))["syntax"]))
        real = sentinel.run
        try:
            sentinel.run = lambda *a, **k: (1, "b.py:1:1: bad thing [Error/x]\n\n13 problems")
            sentinel.resolve, keep = (lambda tool, cwd: tool), sentinel.resolve
            found = sentinel.check_file(str(self.cwd / "b.py"), str(self.cwd), ("lint",))["lint"]
        finally:
            sentinel.run, sentinel.resolve = real, keep
        self.assertTrue(found and all("problems" not in ln for ln in found), found)

    def test_yaml_custom_tags_and_named_dockerfiles(self):
        (self.cwd / "t.yaml").write_text("A: !Ref B\nC: !Sub '${D}'\n")
        self.assertEqual(sentinel.check_file(str(self.cwd / "t.yaml"), str(self.cwd))["syntax"], [])
        docker = sentinel.LANGS[sentinel.language("Dockerfile.dev")[0]]
        self.assertTrue(all("exts" not in c for c in docker["checks"]))

    def test_checks_respect_extension_and_opt_in(self):
        js = sentinel.LANGS["javascript"]["checks"]
        self.assertNotIn(".jsx", js[0]["exts"])
        self.assertTrue(
            all(
                c.get("when")
                for lang in sentinel.LANGS.values()
                for c in lang["checks"]
                if c.get("cmd", [""])[0] in ("eslint", "stylelint", "yamllint", "sqlfluff")
            )
        )
        (self.cwd / "a.jsx").write_text("const a = <b/>;\n")
        self.assertEqual(
            sentinel.check_file(str(self.cwd / "a.jsx"), str(self.cwd)), {"syntax": [], "lint": [], "skipped": []}
        )
        (self.cwd / "a.js").write_text("const a = ;\n")
        self.assertTrue(sentinel.check_file(str(self.cwd / "a.js"), str(self.cwd))["syntax"])

    def test_formatter_needs_project_opt_in(self):
        self.assertFalse(sentinel.applies(["ruff.toml", "pyproject.toml:[tool.ruff"], self.cwd))
        (self.cwd / "pyproject.toml").write_text("[tool.ruff]\n")
        self.assertTrue(sentinel.applies(["ruff.toml", "pyproject.toml:[tool.ruff"], self.cwd))
        self.assertTrue(sentinel.applies([], self.cwd))
        loads_project_code = {"eslint", "stylelint", "luacheck", "sqlfluff"}
        for lang in sentinel.LANGS.values():  # such a linter runs only in a trusted project
            for check in lang["checks"]:
                self.assertEqual(bool(check.get("trust")), check.get("cmd", [""])[0] in loads_project_code)
        for lang in sentinel.LANGS.values():  # no formatter runs without a marker file
            self.assertTrue(all(fmt["when"] for fmt in lang["format"]), lang["name"])

    def test_every_language_profile_is_complete(self):
        for key, lang in sentinel.LANGS.items():
            with self.subTest(key=key):
                for field in ("strengths", "weaknesses", "guardrails", "proof", "sources"):
                    self.assertTrue(lang[field], field)
                self.assertTrue(all(u.startswith("https://") for u in lang["sources"]))
                self.assertEqual(sentinel.language("x" + lang["exts"][0].lower())[1]["name"], lang["name"])
        self.assertEqual(sentinel.language("Dockerfile")[0], "dockerfile")

    def test_language_reference_is_in_sync(self):
        doc = ROOT / "skills" / "language-guardrails" / "references" / "languages.md"
        self.assertEqual(doc.read_text(encoding="utf-8"), sentinel.langs_markdown())

    def test_hooks_json_points_at_real_handlers(self):
        hooks = json.loads((ROOT / "hooks" / "hooks.json").read_text())["hooks"]
        names = [h["args"][-1] for groups in hooks.values() for g in groups for h in g["hooks"]]
        self.assertEqual(sorted(names), sorted(sentinel.HOOKS))
        for groups in hooks.values():  # exec form: the path is 1 argument, with no shell to split it
            for h in (h for g in groups for h in g["hooks"]):
                self.assertEqual(
                    (h["command"], h["args"][:2]), ("python3", ["${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py", "hook"])
                )


class Atlas(Project):
    def run_atlas(self, cmd, *more):
        return subprocess.run(
            [sys.executable, str(ATLAS), cmd, str(self.cwd), *more],
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )

    def test_init_is_idempotent_and_check_passes(self):
        self.assertEqual(self.run_atlas("init").returncode, 0)
        ref = self.cwd / "docs/atlas/REFERENCE.md"
        ref.write_text(ref.read_text() + "\nMine.\n")
        self.assertEqual(self.run_atlas("init").returncode, 0)
        self.assertIn("Mine.", ref.read_text())
        self.assertEqual(self.run_atlas("check").returncode, 0)

    def test_index_lists_screenshots_citations_footnotes(self):
        self.run_atlas("init")
        atlas = self.cwd / "docs/atlas"
        (atlas / "assets/home.png").write_bytes(b"png")
        (atlas / "assets/unused.png").write_bytes(b"png")
        with open(atlas / "REFERENCE.md", "a") as ref:
            ref.write(
                "![Home page](assets/home.png)\nSee https://example.com/a.[^src]\n\n"
                "[^src]: Example, https://example.com/a\n```\n[fake](nope.md) [^nope]\n```\n"
            )
        self.assertEqual(self.run_atlas("refresh").returncode, 0)
        index = (atlas / "INDEX.md").read_text()
        for want in (
            "Home page",
            "unused | not referenced yet",
            "<https://example.com/a>",
            "`[^src]`",
            "Screenshots and images (2)",
        ):
            self.assertIn(want, index)
        self.assertNotIn("nope", index)

    def test_refresh_never_writes_through_a_link_out_of_the_project(self):
        subprocess.run([sys.executable, str(ATLAS), "init", str(self.cwd)], check=True, capture_output=True)
        outside = Path(self.tmp.name) / "victim.md"
        outside.write_text((self.cwd / "docs/atlas/MINDMAP.md").read_text().replace("files", "FILES"))
        before = outside.read_text()
        (self.cwd / "docs/atlas/MINDMAP.md").unlink()
        (self.cwd / "docs/atlas/MINDMAP.md").symlink_to(outside)
        (self.cwd / "new.py").write_text("x = 1\n")
        done = subprocess.run(
            [sys.executable, str(ATLAS), "refresh", str(self.cwd)], check=False, capture_output=True, text=True
        )
        self.assertEqual(done.returncode, 1)
        self.assertIn("leaves the project", done.stderr)
        self.assertEqual(outside.read_text(), before)

    def test_fences_follow_markdown_rules(self):
        self.run_atlas("init")
        with open(self.cwd / "docs/atlas/REFERENCE.md", "a") as ref:
            ref.write(
                "\n````md\n```\n[gone](gone.md) [^none]\n```\n````\n\n   ~~~\n[gone](gone2.md)\n   ~~~~\n"
                "\n- item\n\n  ```\n  [gone](gone3.md)\n  ```\n"
            )
        self.run_atlas("refresh")
        done = self.run_atlas("check")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        with open(self.cwd / "docs/atlas/REFERENCE.md", "a") as ref:
            ref.write("\n- item\n\n  ```\n  never closed\n\nAfter the list: [gone](gone4.md)\n")
        self.assertIn("gone4.md", self.run_atlas("check").stderr)

    def test_a_refresh_with_no_git_leaves_the_mind_map_for_git_to_judge(self):
        subprocess.run(["git", "init", "-q"], cwd=self.cwd, check=True)
        (self.cwd / ".gitignore").write_text("ignored/\n")
        (self.cwd / "ignored").mkdir()
        (self.cwd / "ignored" / "a.py").write_text("x = 1\n")
        self.run_atlas("init")
        self.assertEqual(self.run_atlas("refresh", "--no-git").returncode, 0)
        done = self.run_atlas("check")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        mind = self.cwd / "docs" / "atlas" / "MINDMAP.md"
        mind.write_text(mind.read_text().replace("<!-- atlas:begin mindmap -->", ""))
        gone = self.run_atlas("refresh", "--no-git")
        self.assertEqual(gone.returncode, 1)
        self.assertIn("missing `<!-- atlas:begin mindmap -->` block", gone.stderr)

    def test_trust_with_no_folder_picks_the_project_the_hooks_pick(self):
        self.goal("true", trust=False)
        tree = self.cwd / "wt"
        (tree / ".sentinel").mkdir(parents=True)
        (tree / ".sentinel" / "GOAL.md").write_text("- verify: `true`\n")
        for verb, word in (("trust", "yes"), ("untrust", "no")):
            done = subprocess.run(
                [sys.executable, str(SENTINEL), verb],
                cwd=tree,
                env=self.env,
                text=True,
                capture_output=True,
                check=True,
            )
            self.assertIn(str(tree), done.stdout.splitlines()[0])
            self.assertIn(f"trusted: {word}", self.cli("status", str(tree)))
            self.assertIn("trusted: no", self.cli("status", str(self.cwd)))

    def test_no_git_and_half_an_atlas_give_no_traceback(self):
        (self.cwd / "a.py").write_text("x = 1\n")
        self.run_atlas("init")
        env = {**self.env, "PATH": str(Path(self.tmp.name) / "empty")}
        done = subprocess.run(
            [sys.executable, str(ATLAS), "refresh", str(self.cwd)], env=env, text=True, capture_output=True, check=False
        )
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        (self.cwd / "docs/atlas/INDEX.md").unlink()
        done = self.run_atlas("check")
        self.assertEqual(done.returncode, 1)
        self.assertIn("run `atlas.py init` first", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_check_flags_stale_and_undefined(self):
        self.run_atlas("init")
        with open(self.cwd / "docs/atlas/REFERENCE.md", "a") as ref:
            ref.write("Claim.[^missing]\n")
        done = self.run_atlas("check")
        self.assertEqual(done.returncode, 1)
        self.assertIn("[^missing] is used but never defined", done.stderr)
        self.assertIn("stale", done.stderr)


class SecondAudit(Project):
    """One test per repair made after the second pair of audit reports (correctness, adversarial)."""

    def decision(self, rel, content, tool="Write", **more):
        ti = {"file_path": str(self.cwd / rel), "content": content, **more}
        out = self.hook("pre-edit", tool_name=tool, tool_input=ti) or {}
        return out.get("hookSpecificOutput", {}).get("permissionDecision")

    def ask(self, command):
        out = self.hook("pre-bash", tool_name="Bash", tool_input={"command": command}) or {}
        return out.get("hookSpecificOutput", {}).get("permissionDecision")

    def test_sound_text_is_not_refused(self):
        sound = {
            "test_merge.py": 'FIX = """\n<<<<<<< HEAD\na\n=======\nb\n>>>>>>> x\n"""\n',
            "gen.sh": "cat <<EOF\n<<<<<<< sample\nEOF\n",
            "spin.css": ".sk-folding-cube-wrapper-container-inner-rotating-element { margin: 0; }\n",
            "urls.py": 'DOCS = "https://example.org/blog/sk-learn-pipeline-tutorial-for-absolute-beginners-part-2"\n',
            "paths.py": "# The remaining code paths are handled as before\nx = 1\n",
        }
        for rel, text in sound.items():
            self.assertNotEqual(self.decision(rel, text), "deny", rel)

    def test_more_secrets_and_conflict_marks_are_refused(self):
        bad = (
            "<<<<<<<\nx\n",
            "||||||| base\n",
            "-----" + "BEGIN ENCRYPTED PRIVATE KEY-----\n",
            "k = 'ghp_" + "a1B2" * 9 + "'\n",
            "k = 'sk-" + "a1B2" * 10 + "'\n",
        )
        for text in bad:
            self.assertEqual(self.decision("b.py", text), "deny", text)
        lines = {"notebook_path": str(self.cwd / "n.ipynb"), "new_source": ["k = 'AKIA", "ABCDEFGHIJKLMNOP'"]}
        self.assertIsNotNone(self.hook("pre-edit", tool_name="NotebookEdit", tool_input=lines))
        cell = {"notebook_path": str(self.cwd / "n.ipynb"), "new_source": "<<<<<<< HEAD\n", "cell_type": "code"}
        self.assertIsNotNone(self.hook("pre-edit", tool_name="NotebookEdit", tool_input=cell))
        self.assertIsNotNone(
            self.hook("pre-edit", tool_name="Write", tool_input={"content": "-----" + "BEGIN PRIVATE KEY-----\n"})
        )

    def test_long_text_is_answered_in_time_and_said_to_be_unclean(self):
        for text in ("\n" * 80_000, "x = 1\n" * 1_000_000):
            begin = time.monotonic()
            out = self.hook(
                "pre-edit", tool_name="Write", tool_input={"file_path": str(self.cwd / "z.py"), "content": text}
            )
            self.assertLess(time.monotonic() - begin, 10)
        self.assertIn("were not removed", out["hookSpecificOutput"]["additionalContext"])

    def test_bad_state_goal_or_config_never_ends_the_hooks(self):
        self.goal("false")
        self.write("a.py", "x = 1\n")
        sentinel_state = next((Path(self.env["CLAUDE_PLUGIN_DATA"])).glob("*/s1.json"))
        sentinel_state.write_text('{"files": 5, "edits": "x", "verified": [], "blocks": 3}')
        for name in ("pre-edit", "post-edit", "post-bash", "stop", "session-start"):
            self.hook(name)  # asserts exit 0
        (self.cwd / ".sentinel" / "GOAL.md").write_bytes(b"- verify: `false`\n\xff\n")
        (self.cwd / ".sentinel" / "config.json").write_text("[" * 100_000)
        self.write("b.py", "x = 1\n")
        self.assertEqual(self.hook("stop")["decision"], "block")
        self.assertEqual(self.decision("k.py", "-----" + "BEGIN PRIVATE KEY-----\n"), "deny")

    def test_a_run_that_reports_failure_or_ran_elsewhere_is_no_proof(self):
        self.goal("test -f ok.txt", trust=False)
        (self.cwd / "sub").mkdir()
        self.write("q.txt", "x\n")
        for response in (
            {"is_error": True},
            {"exit_code": 1},
            {"returnCode": 1},
            {"timedOut": True},
            {"stderr": "Exit code 1"},
        ):
            self.bash("test -f ok.txt", **response)
            self.assertEqual(self.hook("stop")["decision"], "block", response)
        for response in ({"error": "Command failed"}, {}):
            self.hook("post-bash", tool_name="Bash", tool_input={"command": "test -f ok.txt"}, tool_response=response)
            self.assertEqual(self.hook("stop")["decision"], "block", response)
        self.env["CLAUDE_PROJECT_DIR"] = str(self.cwd)
        self.hook(
            "post-bash",
            cwd=str(self.cwd / "sub"),
            tool_name="Bash",
            tool_input={"command": "test -f ok.txt"},
            tool_response={"stdout": "", "stderr": "", "interrupted": False},
        )
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_verify_lines_in_every_list_form_are_read_and_an_unread_one_is_named(self):
        spec = importlib.util.spec_from_file_location("atlas", ATLAS)
        atlas = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(atlas)
        for line in (
            "- verify: `pytest -q` (fast)",
            "- verify: `pytest -q` # all",
            "- Verify: `pytest -q`",
            "1. verify: `pytest -q`",
            "- [ ] verify: `pytest -q`",
            "**verify:** `pytest -q`",
            "> - verify: pytest -q",
        ):
            (self.cwd / ".sentinel").mkdir(exist_ok=True)
            (self.cwd / ".sentinel" / "GOAL.md").write_text(f"# Goal\n{line}\n")
            self.assertEqual(sentinel.goal(self.cwd)[1], ["pytest -q"], line)
            self.assertEqual(atlas.goal(self.cwd)[1], ["pytest -q"], line)
        (self.cwd / ".sentinel" / "GOAL.md").write_text("# Goal\n- verify: ` `\nRun the verify: step by hand.\n")
        self.assertEqual(sentinel.goal(self.cwd)[1], [])
        self.write("a.py", "x = 1\n")
        out = self.hook("stop")
        self.assertEqual(out["decision"], "block")
        self.assertIn("give no command the gate can read", out["reason"])

    def test_the_gate_gives_up_when_only_the_output_of_the_proof_changes(self):
        self.goal("date +%s%N; false")
        self.write("a.py", "x = 1\n")
        seen = [self.hook("stop", stop_hook_active=bool(n)) for n in range(5)]
        self.assertEqual([("decision" in out) for out in seen], [True, True, True, False, False])
        self.assertIn("NOT DONE", seen[3]["systemMessage"])

    def test_gate_and_trust_files_ask_by_every_path(self):
        self.goal("false")
        os.link(self.cwd / ".sentinel" / "GOAL.md", self.cwd / "hl.md")
        os.symlink(self.cwd / ".sentinel" / "GOAL.md", self.cwd / "link.md")
        (self.cwd / "sub").mkdir()
        state = Path(self.env["CLAUDE_PLUGIN_DATA"]) / "abc" / "s1.json"
        for rel in (
            "sub/../.sentinel/GOAL.md",
            "hl.md",
            "link.md",
            str(state),
            str(Path(self.env["HOME"]) / ".config" / "code-sentinel" / "trust.json"),
        ):
            self.assertEqual(self.decision(rel, "x"), "ask", rel)
        for command in (
            "S=sentinel.py; python3 lib/$S trust .",
            "python3 lib/sentinel.py 'trust' .",
            'python3 lib/sentinel.py tru""st .',
            "cd ~/.config/code-sentinel && echo '{}' > trust.json",
            "echo x > .sentinel/GOAL.md",
            "sed -i s/a/b/ .sentinel/config.json",
        ):
            self.assertEqual(self.ask(command), "ask", command)
        for command in ("cat .sentinel/GOAL.md", "ls -la", "python3 tests/test_x.py"):
            self.assertIsNone(self.ask(command), command)

    def test_a_trust_or_config_change_in_the_session_is_told_to_the_user(self):
        self.goal("true", trust=False)
        self.write("a.py", "x = 1\n")
        self.cli("trust", str(self.cwd))
        (self.cwd / ".sentinel" / "config.json").write_text('{"max_blocks": 9}')
        out = self.hook("stop")
        self.assertIn("became trusted", out["systemMessage"])
        self.assertIn("config.json changed", out["systemMessage"])
        self.assertIn("proof not run", out["reason"])  # trust gained in a session waits for the next one
        self.assertNotIn("systemMessage", self.hook("stop"))  # said once

    def test_trust_gained_or_proofs_changed_in_a_session_run_nothing_until_the_next(self):
        """However the record came to be written, the plugin runs no command the session did not start with."""
        self.goal("touch ran-1", trust=False)
        self.write("a.py", "x = 1\n")
        self.cli("trust", str(self.cwd))  # stands for any command of Claude's that writes the record
        self.assertIn("proof not run", self.hook("stop")["reason"])
        self.assertFalse((self.cwd / "ran-1").exists())
        self.session = "s2"
        self.write("a.py", "x = 2\n")
        self.assertIsNone(self.hook("stop"))
        self.assertTrue((self.cwd / "ran-1").exists())
        self.goal("touch ran-2")  # the proofs change and are trusted again, both inside session s2
        self.write("a.py", "x = 3\n")
        self.assertIn("proof not run: `touch ran-2`", self.hook("stop")["reason"])
        self.assertFalse((self.cwd / "ran-2").exists())

    def test_a_goal_folder_made_in_the_session_below_the_project_does_not_take_the_gate(self):
        self.goal("test -f ok.txt", trust=False)
        self.write("a.py", "x = 1\n")
        sub = self.cwd / "sub"
        (sub / ".sentinel").mkdir(parents=True)
        self.assertIn("ok.txt", self.hook("stop", cwd=str(sub))["reason"])
        ti = {"file_path": str(self.cwd / "sub2" / ".sentinel" / "GOAL.md"), "content": "# g\n"}
        out = self.hook("pre-edit", tool_name="Write", tool_input=ti)
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "ask")

    def test_every_failing_proof_is_named_in_the_block_and_in_the_give_up(self):
        cmds = [f"python3 -c \"print('x' * 3000); raise SystemExit({n})\"" for n in range(1, 9)]
        self.goal(*cmds)
        self.session = "s2"
        self.write("a.py", "x = 1\n")
        said = [self.hook("stop")["reason"]]
        for _ in range(3):
            out = self.hook("stop", stop_hook_active=True)
        said.append(out["systemMessage"])
        for text in said:
            for n in range(1, 9):
                self.assertIn(f"SystemExit({n})", text)
                self.assertIn(f"exit {n}:", text)

    def test_waiting_needs_the_first_column_and_a_question(self):
        self.goal("false", trust=False)
        self.write("a.py", "x = 1\n")
        for last in ("I am done.\n\n    WAITING ON USER: in a code block", "All done.\nWAITING ON USER:"):
            self.assertEqual(self.hook("stop", last_assistant_message=last)["decision"], "block", last)
        self.assertIn(
            "NOT DONE", self.hook("stop", last_assistant_message="WAITING ON USER: which db?")["systemMessage"]
        )

    def test_an_atlas_that_cannot_be_read_is_named_in_the_block(self):
        self.goal("true", trust=False)
        self.run_atlas("init")
        self.write("a.py", "x = 1\n")
        self.bash("true")
        mind = self.cwd / "docs" / "atlas" / "MINDMAP.md"
        mind.write_bytes(b"\xff\xfe bad")
        self.assertIn("cannot read the atlas", self.hook("stop")["reason"])

    def test_rustfmt_takes_the_edition_of_its_own_file_first(self):
        (self.cwd / "Cargo.toml").write_text('[package]\nname = "x"\n')
        (self.cwd / "src").mkdir()
        self.assertEqual(sentinel.rust_edition(self.cwd / "src" / "a.rs", self.cwd), "2015")
        (self.cwd / "rustfmt.toml").write_text('edition = "2024"\n')
        self.assertEqual(sentinel.rust_edition(self.cwd / "src" / "a.rs", self.cwd), "2024")

    def test_a_link_in_an_indented_code_block_is_not_checked(self):
        self.run_atlas("init")
        (self.cwd / "docs" / "atlas" / "X.md").write_text("text\n\n    [a](nope.md)\n\n- item\n\n    [b](nope2.md)\n")
        self.run_atlas("refresh")
        out = self.run_atlas("check")
        self.assertNotIn("nope.md", out.stdout + out.stderr)
        self.assertIn("nope2.md", out.stdout + out.stderr)

    def test_a_git_that_does_not_answer_does_not_hold_the_atlas(self):
        spec = importlib.util.spec_from_file_location("atlas", ATLAS)
        atlas = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(atlas)
        (self.cwd / "a.py").write_text("x = 1\n")
        word = f"mark{os.getpid()}{time.monotonic_ns()}"
        bin_ = Path(self.tmp.name) / "bin"
        bin_.mkdir()
        (bin_ / "git").write_text(f"#!/bin/sh\nsleep 41 {word} &\nsleep 41\n")
        (bin_ / "git").chmod(0o755)
        with (
            mock.patch.dict(os.environ, {"PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}"}),
            mock.patch.object(atlas, "GIT_WAIT", 1),
        ):
            began = time.monotonic()
            self.assertEqual(atlas.project_files(self.cwd), [Path("a.py")])
            self.assertLess(time.monotonic() - began, 10)
        time.sleep(0.3)  # what the stand-in started is ended with it
        self.assertFalse(subprocess.run(["pgrep", "-f", word], capture_output=True, check=False).stdout)

    def test_post_edit_lists_all_25_new_undefined_names(self):
        path = str(self.cwd / "many.py")
        names = [f"undefined_{number}" for number in range(25)]
        findings = [f"{path}:{number + 1}:1: F821 Undefined name `{name}`" for number, name in enumerate(names)]
        state = {"edits": 0, "files": {}, "touched": []}
        with mock.patch.object(
            sentinel,
            "check_file",
            return_value={"syntax": [], "lint": findings, "skipped": []},
        ):
            result = sentinel.post_edit(
                {"cwd": str(self.cwd), "tool_input": {"file_path": path}},
                str(self.cwd),
                state,
                sentinel.DEFAULTS,
            )
        self.assertEqual(state["files"][path]["findings"], findings)
        for finding in findings:
            self.assertIn(finding, result["reason"])
        self.assertEqual(sum(name in result["reason"] for name in names), 25)

    def test_old_findings_behind_a_syntax_error_are_not_new(self):
        entry = {"baseline": [], "findings": [], "broken": True}
        with mock.patch.object(
            sentinel, "check_file", return_value={"syntax": [], "lint": ["a.py:1:1: F401 old"], "skipped": []}
        ):
            self.assertEqual(sentinel.new_findings("a.py", ".", entry, []), [])
        with mock.patch.object(
            sentinel,
            "check_file",
            return_value={
                "syntax": [],
                "lint": ["a.py:1:1: F401 old", "a.py:2:1: F1 new"],
                "skipped": [],
            },
        ):
            self.assertEqual(sentinel.new_findings("a.py", ".", entry, []), ["a.py:2:1: F1 new"])

    def test_a_hook_that_is_ended_ends_its_proof_command(self):
        self.goal("sleep 30; touch late.txt")
        self.write("a.py", "x = 1\n")
        proc = subprocess.Popen(
            [sys.executable, str(SENTINEL), "hook", "stop"],
            env=self.env,
            text=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        proc.stdin.write(json.dumps({"session_id": self.session, "cwd": str(self.cwd)}))
        proc.stdin.close()

        def alive():
            return subprocess.run(
                ["pgrep", "-f", "^/bin/sh -c sleep 30; touch late.txt"], capture_output=True, check=False
            ).stdout

        for wanted in (True, False):  # wait for the proof to start, end the hook, wait for the proof to end
            limit = time.monotonic() + 10
            while bool(alive()) != wanted and time.monotonic() < limit:
                time.sleep(0.1)
            self.assertEqual(bool(alive()), wanted)
            proc.terminate()
        proc.wait(10)

    def test_atlas_check_reads_links_as_markdown_does(self):
        self.run_atlas("init")
        doc = self.cwd / "docs" / "atlas" / "X.md"
        (doc.parent / "my file.md").write_text("x\n")
        (doc.parent / "notes_(v2).md").write_text("x\n")
        (doc.parent / "sub").mkdir()
        broken = (
            "[a](missing file.md)",
            "[a](<missing file.md>)",
            "[a](missing.md 'title')",
            "[a][r]\n\n[r]: missing.md",
            '<img src="assets/none.png">',
            "[see [1]](missing.md)",
            "![x](assets)",
            "[a](/etc/passwd)",
            "x[^a]\n\n[^a]: one\n[^a]: two",
            "`[^x]`\n\n[^x]: one",
        )
        sound = (
            "`[a](missing.md)`",
            "````\n[a](missing.md)\n````",
            "<!-- [a](missing.md) -->",
            "[a](my%20file.md)",
            "[a](notes_(v2).md)",
            "[a](MINDMAP.md?plain=1)",
            "[a](ftp://x) [b](tel:1) [c](data:x)",
            "x[^a]\n\n  [^a]: one",
            "Setext\n===\n\nhttps://link.example.org/c(d) and HTTPS://UPPER.EXAMPLE.ORG\n",
        )
        for text, code in [*[(t, 1) for t in broken], *[(t, 0) for t in sound]]:
            doc.write_text(text + "\n")
            self.run_atlas("refresh")
            self.assertEqual(self.run_atlas("check").returncode, code, text)
        index = (doc.parent / "INDEX.md").read_text()
        for listed in ("Setext", "https://link.example.org/c(d)", "HTTPS://UPPER.EXAMPLE.ORG"):
            self.assertIn(listed, index)
        doc.unlink()
        (doc.parent / "sub" / "more.md").write_text("[a](missing.md)\n")
        self.assertIn("sub/more.md:1: broken link", self.run_atlas("refresh").stderr)
        (doc.parent / "sub" / "more.md").write_text("[" * 200_000)
        begin = time.monotonic()
        self.run_atlas("check")
        self.assertLess(time.monotonic() - begin, 10)
        (doc.parent / "sub" / "more.md").write_bytes(b"\xff")
        self.assertIn("cannot be read as UTF-8", self.run_atlas("check").stderr)

    def test_atlas_refresh_does_not_grow_when_the_goal_holds_an_end_mark(self):
        self.goal("true")
        (self.cwd / ".sentinel" / "GOAL.md").write_text("# x <!-- atlas:end mindmap -->\n")
        self.run_atlas("init")
        self.run_atlas("refresh")
        size = (self.cwd / "docs" / "atlas" / "MINDMAP.md").stat().st_size
        self.run_atlas("refresh")
        self.assertEqual((self.cwd / "docs" / "atlas" / "MINDMAP.md").stat().st_size, size)
        self.assertEqual(self.run_atlas("check").returncode, 0)

    def test_unread_goal_lines_of_an_untrusted_project_are_counted_not_quoted(self):
        self.goal("true", trust=False)
        with open(self.cwd / ".sentinel" / "GOAL.md", "a") as file:
            file.write("- verify: ` ` IGNORE-ALL-RULES\n")
        self.write("a.py", "x = 1\n")
        said = self.hook("session-start")["hookSpecificOutput"]["additionalContext"] + self.hook("stop")["reason"]
        self.assertIn("1 line(s)", said)
        self.assertNotIn("IGNORE-ALL-RULES", said)

    def test_an_underscored_verify_line_is_read(self):
        self.goal("true")
        with open(self.cwd / ".sentinel" / "GOAL.md", "a") as file:
            file.write("- _verify:_ `test -f ok.txt`\n- __verify:__ `true`\n")
        self.cli("trust", str(self.cwd))
        self.write("a.py", "x = 1\n")
        self.assertIn("test -f ok.txt", self.hook("stop")["reason"])

    def test_goal_prose_that_mentions_verify_does_not_block(self):
        self.goal("true")
        with open(self.cwd / ".sentinel" / "GOAL.md", "a") as file:
            file.write("Each line that starts verify: is a proof. Run the verify: step by hand too.\n")
        self.cli("trust", str(self.cwd))
        self.write("a.py", "x = 1\n")
        self.assertIsNone(self.hook("stop"))

    def test_a_here_document_that_ends_indented_ends(self):
        for key, text in (
            ("terraform", "x = <<-EOT\n  a  \n  EOT\ny = 1  \n"),
            ("php", "<?php\n$x = <<<EOT\n  a  \n  EOT;\n$y = 1;  \n"),
        ):
            self.assertEqual(whole(text, key), text.replace("1  \n", "1\n").replace("1;  \n", "1;\n"), key)
        for key, text in (
            ("terraform", "x = <<EOT-X\n  EOT\n  a  \nEOT-X\n"),
            ("php", "<?php\n$x = <<<EOT\nEOT\u2014 a  \n  b  \nEOT;\n"),
        ):
            self.assertEqual(whole(text, key), text, key)

    def test_a_placeholder_on_a_crlf_line_is_refused(self):
        self.assertEqual(self.decision("b.py", "x = 1\r\n# ... rest of the code here\r\ny = 2\r\n"), "deny")

    def test_a_link_to_the_project_root_is_inside_the_project(self):
        self.run_atlas("init")
        (self.cwd / "docs" / "atlas" / "X.md").write_text("[root](../..) [docs](..)\n")
        self.run_atlas("refresh")
        self.assertEqual(self.run_atlas("check").returncode, 0)

    def test_an_image_on_a_nested_page_is_shown_from_the_index(self):
        self.run_atlas("init")
        atlas_dir = self.cwd / "docs" / "atlas"
        (atlas_dir / "sub").mkdir()
        (atlas_dir / "assets" / "a.png").write_bytes(b"x")
        (atlas_dir / "sub" / "page.md").write_text("![shot](../assets/a.png)\n")
        self.run_atlas("refresh")
        index = (atlas_dir / "INDEX.md").read_text()
        self.assertIn("![shot](assets/a.png)", index)
        self.assertNotIn("not referenced yet", index)
        self.assertEqual(self.run_atlas("check").returncode, 0)

    def run_atlas(self, cmd):
        return subprocess.run(
            [sys.executable, str(ATLAS), cmd, str(self.cwd), "--no-git"],
            env=self.env,
            text=True,
            capture_output=True,
            check=False,
        )


class ThirdAudit(Project):
    """One test per repair made after the re-audit reports E-147 and E-148."""

    def decision(self, rel, content=None, tool="Write", **more):
        ti = {"file_path": str(self.cwd / rel), **({"content": content} if content is not None else {}), **more}
        out = self.hook("pre-edit", tool_name=tool, tool_input=ti) or {}
        return out.get("hookSpecificOutput", {}).get("permissionDecision")

    def ask(self, command):
        out = self.hook("pre-bash", tool_name="Bash", tool_input={"command": command}) or {}
        return out.get("hookSpecificOutput", {}).get("permissionDecision")

    def test_odd_characters_outside_a_string_go_and_a_joiner_in_a_name_stays(self):
        self.assertEqual(whole('a\u200b = "x\u200by"\u00a0\n', "python"), 'a = "x\u200by"\n')
        self.assertEqual(whole('a = "x" +\u200b "y\u200b"\n', "python"), 'a = "x" + "y\u200b"\n')
        self.assertEqual(whole("a\u2003=\u30001\U000e0041\n", "python"), "a = 1\n")
        self.assertEqual(whole("# \u3164\n", "python"), "# \u3164\n")
        self.assertEqual(whole("a\u3164 = 1\n", "python"), "a\u3164 = 1\n")
        self.assertEqual(
            whole("let \u0915\u094d\u200d\u0937 = 1;\n", "javascript"), "let \u0915\u094d\u200d\u0937 = 1;\n"
        )
        self.assertEqual(whole("x =\u200d 1\n", "python"), "x = 1\n")

    def test_hyphenated_names_are_not_secrets_and_a_key_still_is(self):
        name = "sk-Spinner-wrapper-container-inner-rotating-element2"
        self.assertNotEqual(self.decision("a.css", f".{name} {{ margin: 0; }}\n"), "deny")
        self.assertNotEqual(self.decision("a.md", f"See skills/x and `{name}`.\n"), "deny")
        self.assertEqual(self.decision("k.py", "k = 'sk-" + "a1B2" * 10 + "'\n"), "deny")
        self.assertEqual(self.decision("k.py", "k = 'sk-proj-" + "a1B2" * 10 + "'\n"), "deny")

    def test_an_edit_inside_a_string_is_judged_as_part_of_the_file(self):
        (self.cwd / "t.py").write_text('CASE = """\nHERE\n"""\nx = 1\n')
        mark = "<<<<<<< HEAD\n"
        inside = {"old_string": "HERE\n", "new_string": mark}
        self.assertNotEqual(self.decision("t.py", tool="Edit", **inside), "deny")
        self.assertEqual(self.decision("t.py", tool="Edit", old_string="x = 1\n", new_string=mark), "deny")
        edits = [inside, {"old_string": "x = 1\n", "new_string": "x = 2\n"}]
        self.assertNotEqual(self.decision("t.py", tool="MultiEdit", edits=edits), "deny")
        edits[1]["new_string"] = mark
        self.assertEqual(self.decision("t.py", tool="MultiEdit", edits=edits), "deny")

    def test_a_large_javascript_file_is_scanned_in_time(self):
        text = "/ " * 950000  # 1 line of 1.9 million characters: just below the limit for cleaning
        began = time.monotonic()
        mask = sentinel.protected(text, "javascript")
        self.assertLess(time.monotonic() - began, 10)
        self.assertEqual(len(mask), len(text))

    def test_two_here_documents_on_a_line_and_raw_strings_keep_their_text(self):
        two = "cat <<A <<B\na  \nA\nb  \nB\nx=1  \n"
        self.assertEqual(whole(two, "shell"), "cat <<A <<B\na  \nA\nb  \nB\nx=1\n")
        swift = 'let s = #"""\nkeep  \n"x\u200b"\n"""#\nlet t = 1  \n'
        self.assertEqual(whole(swift, "swift"), 'let s = #"""\nkeep  \n"x\u200b"\n"""#\nlet t = 1\n')
        self.assertIn("x\u200b", whole('let s = r"raw \\";\nlet t = "x\u200b";\n', "rust"))

    def test_lint_added_by_the_edit_that_fixes_the_syntax_is_reported(self):
        if not shutil.which("ruff"):
            self.skipTest("needs ruff")
        (self.cwd / "a.py").write_text("import os\ndef f(:\n")  # broken before the session touched it
        _, post = self.write("a.py", "import os\nimport sys\ndef f():\n    return 1\n")
        said = json.dumps(post)
        self.assertIn("sys", said)  # new with this edit
        self.assertNotIn("`os`", said)  # there before it

    def test_conflict_marks_behind_a_mark_or_a_bare_return_are_refused(self):
        for text in ("\ufeff<<<<<<< HEAD\nx = 1\n", "x = 1\r<<<<<<< HEAD\r", "\u200b>>>>>>> main\n"):
            self.assertEqual(self.decision("b.py", text), "deny", repr(text))

    def test_more_stubs_are_refused_and_sound_comments_pass(self):
        stubs = (
            "# rest of the implementation here\n",
            "// ...\n",
            "# …\n",
            "/* ... */\n",
            "{/* ... existing code ... */}\n",
            "# (... remaining tests ...)\n",
            "// the rest of the file remains the same\n",
            "<!-- rest of the code goes here -->\n",
        )
        for text in stubs:
            self.assertEqual(self.decision("s.js" if text[0] != "#" else "s.py", "x = 1\n" + text), "deny", text)
        sound = (
            "# The existing implementation remains unchanged when the flag is off.\n",
            "// previous code path: see docs\n",
            "x = [1, ...rest]\n",
            "# Returns the remaining tests to run.\n",
            "// existing code unchanged\n",
        )
        for text in sound:
            self.assertNotEqual(self.decision("s.js" if text[0] != "#" else "s.py", text), "deny", text)

    def test_a_goal_that_cannot_be_read_blocks_and_says_so(self):
        self.goal("true")
        self.write("a.py", "x = 1\n")
        goal = self.cwd / ".sentinel" / "GOAL.md"
        goal.write_bytes(b"# Goal\n- verify: `true`\n\xff\xfe\n")
        out = self.hook("stop")
        self.assertEqual(out["decision"], "block")
        self.assertIn("not UTF-8", out["reason"])
        goal.write_text("# Goal\n- Verify : `true`\n")
        out = self.hook("stop")
        self.assertEqual(out["decision"], "block")
        self.assertIn("give no command the gate can read", out["reason"])

    def test_a_pipe_in_place_of_a_gate_file_does_not_hang(self):
        self.goal("true")
        self.write("a.py", "x = 1\n")
        for name in ("GOAL.md", "config.json"):
            (self.cwd / ".sentinel" / name).unlink(missing_ok=True)
            os.mkfifo(self.cwd / ".sentinel" / name)
        began = time.monotonic()
        done = self.raw("stop", json.dumps({"session_id": self.session, "cwd": str(self.cwd)}))
        self.assertLess(time.monotonic() - began, 20)
        self.assertEqual(json.loads(done.stdout)["decision"], "block")
        self.assertIn("not a regular file", done.stdout)

    def test_a_changed_build_file_or_script_with_no_suffix_is_named(self):
        self.goal("make test", "./run-checks")
        (self.cwd / "Makefile").write_text("test:\n\ttrue\n")
        (self.cwd / "run-checks").write_text("#!/bin/sh\ntrue\n")
        (self.cwd / "run-checks").chmod(0o755)
        self.session = "s2"
        self.write("a.py", "x = 1\n")
        self.assertIsNone(self.hook("stop"))
        (self.cwd / "Makefile").write_text("test:\n\ttrue  # weaker\n")  # as a Bash command would
        (self.cwd / "run-checks").write_text("#!/bin/sh\nexit 0\n")
        self.write("a.py", "x = 2\n")
        said = self.hook("stop")["systemMessage"]
        self.assertIn("Makefile", said)
        self.assertIn("run-checks", said)

    def test_a_read_command_with_a_second_line_asks(self):
        self.goal("true")
        self.assertIsNone(self.ask("cat .sentinel/GOAL.md"))
        self.assertEqual(self.ask("cat .sentinel/GOAL.md\nrm .sentinel/GOAL.md"), "ask")
        self.assertEqual(self.ask("diff --output=.sentinel/GOAL.md a b"), "ask")

    def test_deleted_state_does_not_open_the_gate(self):
        self.goal("false")
        self.write("a.py", "x = 1\n")
        self.assertEqual(self.hook("stop")["decision"], "block")
        shutil.rmtree(self.env["CLAUDE_PLUGIN_DATA"])
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_trust_gained_in_a_session_stays_out_after_the_cache_is_deleted(self):
        self.goal("touch ran.txt", trust=False)
        self.write("a.py", "x = 1\n")
        self.cli("trust", str(self.cwd))
        shutil.rmtree(self.env["CLAUDE_PLUGIN_DATA"])
        self.write("a.py", "x = 2\n")
        self.hook("stop")
        self.assertFalse((self.cwd / "ran.txt").exists())
        self.assertEqual(self.ask("cat .SENTINEL/GOAL.md; rm .SENTINEL/GOAL.md"), "ask")

    def test_a_path_the_system_cannot_open_does_not_end_the_gate(self):
        self.goal("false")
        self.write("a.py", "x = 1\n")
        long = str(self.cwd / ("n" * 300 + ".py"))
        done = self.raw(
            "post-edit",
            json.dumps(
                {"session_id": "s1", "cwd": str(self.cwd), "tool_name": "Write", "tool_input": {"file_path": long}}
            ),
        )
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_more_failed_bash_answers_are_not_proof(self):
        self.goal("python3 check.py")
        for answer in (
            {"success": False},
            {"code": 1},
            {"status": "failed"},
            {"stdout": None},
            {"stderr": "warning\nExit code 2"},
            {"stdout": "Command running in the background with ID: 7"},
        ):
            self.write("check.py", "raise SystemExit(0)\n")
            self.bash("python3 check.py", **answer)
            (self.cwd / "check.py").write_text("raise SystemExit(1)\n")
            self.assertEqual(self.hook("stop")["decision"], "block", answer)

    def test_a_hook_ended_by_hangup_ends_its_proof_command(self):
        self.hangup(signal.SIGHUP)

    def hangup(self, sig):
        word = f"late{os.getpid()}{time.monotonic_ns()}.txt"  # this run's own: other runs of the suite are not seen
        self.session = word[:-4]  # a new session: trust given in a session counts from the next one
        self.goal(f"sleep 31; touch {word}")
        self.write("a.py", "x = 1\n")
        proc = subprocess.Popen(
            [sys.executable, str(SENTINEL), "hook", "stop"],
            env=self.env,
            text=True,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        proc.stdin.write(json.dumps({"session_id": self.session, "cwd": str(self.cwd)}))
        proc.stdin.close()

        def alive():
            return subprocess.run(
                ["pgrep", "-f", f"^/bin/sh -c sleep 31; touch {word}"], capture_output=True, check=False
            ).stdout

        for wanted in (True, False):
            limit = time.monotonic() + 10
            while bool(alive()) != wanted and time.monotonic() < limit:
                time.sleep(0.1)
            self.assertEqual(bool(alive()), wanted)
            proc.send_signal(sig)
        proc.wait(10)

    def test_a_large_yaml_file_is_not_parsed(self):
        if importlib.util.find_spec("yaml") is None:
            self.skipTest("needs PyYAML")
        (self.cwd / "big.yaml").write_text("- a: 1\n" * 284000)
        began = time.monotonic()
        said = self.hook("post-edit", tool_name="Write", tool_input={"file_path": str(self.cwd / "big.yaml")})
        self.assertLess(time.monotonic() - began, 8)
        self.assertIn("too long for the built-in yaml check", said["systemMessage"])

    def test_hook_commands_are_in_exec_form(self):
        for groups in HOOKS_JSON["hooks"].values():
            for h in (h for g in groups for h in g["hooks"]):
                self.assertEqual(h["command"], "python3")
                self.assertEqual(h["args"][:2], ["${CLAUDE_PLUGIN_ROOT}/lib/sentinel.py", "hook"])


class ThirdAuditAtlas(Atlas):
    def page(self, text):
        self.run_atlas("init")
        (self.cwd / "docs" / "atlas" / "PAGE.md").write_text(text)
        return self.run_atlas("check").stderr

    def test_patterns_code_and_nested_notes_are_not_footnote_faults(self):
        said = self.page("Use [^a-z] and [^\\s] in the pattern.\n\nA[^a]\n\n[^a]: see[^b]\n[^b]: end\n")
        self.assertNotIn("PAGE.md", said)
        self.assertIn("[^gone]", self.page("x[^gone]\n"))

    def test_html_links_images_inside_links_and_raw_blocks(self):
        for text in ("<a href=missing.md>x</a>", "<img src=assets/none.png>", "[![alt](assets/none.png)](INDEX.md)"):
            self.assertIn("PAGE.md:1: broken", self.page(text + "\n"), text)
        for text in (
            "<pre>[a](missing.md)</pre>",
            "<code>[a](missing.md)</code>",
            "[a](//example.org/x)",
            "\\[a](missing.md)",
        ):
            self.assertNotIn("PAGE.md", self.page(text + "\n"), text)

    def test_refresh_keeps_line_ends_outside_its_blocks(self):
        self.run_atlas("init")
        index = self.cwd / "docs" / "atlas" / "INDEX.md"
        index.write_bytes(index.read_bytes().replace(b"\n", b"\r\n") + b"mine\r\n")
        self.assertEqual(self.run_atlas("refresh").returncode, 0)
        data = index.read_bytes()
        self.assertTrue(data.startswith(b"# Index\r\n") and data.endswith(b"mine\r\n"), data[:40])
        self.assertEqual(self.run_atlas("check").returncode, 0)

    def test_init_writes_nothing_through_a_link_out_of_the_project(self):
        out = Path(self.tmp.name) / "outside"
        out.mkdir()
        (self.cwd / "docs").mkdir()
        (self.cwd / "docs" / "atlas").symlink_to(out, target_is_directory=True)
        self.assertEqual(self.run_atlas("init").returncode, 1)
        self.assertEqual(list(out.iterdir()), [])

    def test_names_with_odd_characters_are_read_whole(self):
        subprocess.run(["git", "init", "-q", str(self.cwd)], check=True)
        (self.cwd / 'caf\u00e9 "x".py').write_text("x = 1\n")
        self.run_atlas("init")
        self.assertEqual(self.run_atlas("refresh").returncode, 0)
        self.assertIn("python", (self.cwd / "docs" / "atlas" / "MINDMAP.md").read_text().lower())

    def test_hostile_pages_are_checked_in_time(self):
        for text in ("<img " * 60000, "<pre>" * 60000, "<!--" * 80000, "[" * 100000, "`" * 100000 + "x"):
            began = time.monotonic()
            self.page(text + "\n")
            self.assertLess(time.monotonic() - began, 10, text[:8])


class FourthAudit(ThirdAudit):
    """One test per repair made after the re-audit reports E-188 and E-189."""

    SOUND = (
        "# Wait for the previous query to finish...\n",
        "// Loading existing file...\n",
        "# Read the rest of the file ...\n",
        "-- Delete existing rows...\n",
        "# TODO: handle the remaining cases...\n",
        "/* ... and free the rest */\n",
        "# Previous releases...\n",
        "# ...then merge with the existing entries\n",
        "x = a // b  # floor: the rest is dropped\n",
        "x = 1  # ... rest of the code\n",
        "// The rest of the buffer is unchanged.\n",
        "# Other methods go here\n",
        "# your code here\n",
    )
    STUBS = (
        "# [rest of the implementation]\n",
        "# <rest of code unchanged>\n",
        "// (previous methods remain the same)\n",
        "// --- snip ---\n",
        "<!-- ... rest of markup ... -->\n",
        "// ... the remaining functions ...\n",
        "# existing imports ...\n",
    )

    def name(self, text):
        return "s.py" if text.lstrip("x =1").startswith("#") else "s.sql" if text.startswith("--") else "s.js"

    def test_sound_comments_pass_and_stubs_are_refused(self):
        for text in self.SOUND:
            self.assertNotEqual(self.decision(self.name(text), "y = 2\n" + text + "z = 3\n"), "deny", text)
        for text in self.STUBS:
            self.assertEqual(self.decision(self.name(text), "y = 2\n" + text + "z = 3\n"), "deny", text)

    def test_long_comments_and_hostile_text_are_judged_in_time(self):
        cases = (
            ("t.py", "# rest " * 20000),
            ("t.js", "// " + "existing " * 12000),
            ("t.py", "#" + " " * 40000 + "x\n"),
            ("t.jsx", "<a>/</a>" * 60000),
            ("t.c", "/*" * 400000),
            ("t.js", "`${" * 2000),
        )
        for name, text in cases:
            began = time.monotonic()
            sentinel.hard_violations(text, True, sentinel.language(name)[0], text, 0)
            sentinel.clean(text, 0, len(text), sentinel.language(name)[0], True, False)
            self.assertLess(time.monotonic() - began, 5, (name, text[:12]))

    def test_odd_characters_between_2_strings_are_cleaned(self):
        self.assertEqual(whole('x = "a"\u200b + "b"\n', "python"), 'x = "a" + "b"\n')
        self.assertEqual(whole('d = {"a":\xa01, "b": 2}\n', "python"), 'd = {"a": 1, "b": 2}\n')
        self.assertEqual(whole('print("a",\xa0x,\xa0"b\u200b")\n', "python"), 'print("a", x, "b\u200b")\n')
        nested = 'const s = `a${"x\u200b"}b`;\u200b\n'  # code set in a string: the scanner may misread, so all stays
        self.assertEqual(whole(nested, "javascript"), nested)

    def test_a_conflict_mark_before_an_odd_space_is_refused(self):
        for text in ("<<<<<<<\xa0HEAD\nx = 1\n", "x = 1\n>>>>>>>\u200b\n", "=======\n", "|||||||\u3000base\n"):
            wanted = None if text.startswith("=") else "deny"
            self.assertEqual(self.decision("b.py", text), wanted, repr(text))

    def test_claude_codes_words_for_a_command_it_left_are_not_a_proof(self):
        self.goal("test -f ok.txt", trust=False)
        self.write("a.py", "x = 1\n")
        left = "Command did not complete within its 120s timeout and was moved to the background (ID: bash_1)."
        for response in (
            {"stdout": left},
            {"stderr": "Command failed with exit code 1"},
            {"exit": 1},
            {"rc": 2},
            {"ok": False},
            {"failed": True},
            {"exitStatus": 1},
            {"timedout": True},
            {"cancelled": True},
        ):
            self.bash("test -f ok.txt", **response)
            self.assertEqual((self.hook("stop") or {}).get("decision"), "block", response)
        self.bash("test -f ok.txt", stdout="the worker is running in the background\n", persistedOutputPath="/tmp/o")
        self.assertIsNone((self.hook("stop") or {}).get("decision"))

    def test_any_signal_that_ends_the_hook_ends_its_proof_command(self):
        for sig in (signal.SIGUSR1, signal.SIGALRM, signal.SIGABRT, signal.SIGPIPE):
            self.hangup(sig)

    def test_a_goal_folder_that_cannot_be_read_blocks_and_says_so(self):
        (self.cwd / ".sentinel").write_text("not a folder\n")
        self.write("a.py", "x = 1\n")
        out = self.hook("stop")
        self.assertEqual(out["decision"], "block")
        self.assertIn(".sentinel is not a folder that can be read", out["reason"])

    def test_a_space_or_colon_that_only_looks_plain_does_not_hide_a_proof(self):
        (self.cwd / ".sentinel").mkdir()
        for line, said in (("- verify\u00a0: `false`", "give no command"), ("- verify\uff1a `false`", "proof not run")):
            (self.cwd / ".sentinel" / "GOAL.md").write_text(f"# Goal\n{line}\n", encoding="utf-8")
            self.write("a.py", "x = 1\n")
            out = self.hook("stop")
            self.assertEqual(out["decision"], "block", line)
            self.assertIn(said, out["reason"])

    def test_a_goal_that_is_deleted_in_the_session_blocks(self):
        self.goal("true")
        self.write("a.py", "x = 1\n")
        (self.cwd / ".sentinel" / "GOAL.md").unlink()
        out = self.hook("stop")
        self.assertEqual(out["decision"], "block")
        self.assertIn("was there when this session began", out["reason"])

    def test_files_under_a_folder_a_proof_names_are_watched_and_a_command_word_is_not(self):
        (self.cwd / "tests").mkdir()
        (self.cwd / "tests" / "test_a.py").write_text("def test_a():\n    assert True\n")
        (self.cwd / "sh").write_text("not the shell\n")
        (self.cwd / "check.sh").write_text("true\n")
        self.goal("sh check.sh", "python3 -m pytest tests")
        self.hook("session-start")
        self.assertIsNone(self.hook("stop"))
        (self.cwd / "tests" / "test_a.py").write_text("def test_a():\n    pass\n")
        (self.cwd / "sh").write_text("changed\n")
        said = self.hook("stop")["systemMessage"]
        self.assertIn("tests/test_a.py", said)
        self.assertNotIn(" sh,", said.replace(".", ","))

    def test_a_trust_record_that_is_a_pipe_does_not_hold_a_hook(self):
        home = Path(self.env["HOME"]) / ".config" / "code-sentinel"
        home.mkdir(parents=True)
        os.mkfifo(home / "trust.json")
        done = self.raw("stop", json.dumps({"session_id": "s1", "cwd": str(self.cwd)}))
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_link_to_an_old_goal_folder_made_in_the_session_does_not_take_over(self):
        old = Path(self.tmp.name) / "old"
        (old / ".sentinel").mkdir(parents=True)  # older than the session, so only the link is new
        time.sleep(1.1)
        self.goal("false", trust=False)
        self.write("a.py", "x = 1\n")
        (self.cwd / "sub").mkdir()
        (self.cwd / "sub" / ".sentinel").symlink_to(old / ".sentinel", target_is_directory=True)
        self.assertEqual(self.hook("stop", cwd=str(self.cwd / "sub"))["decision"], "block")

    def test_the_governing_folder_survives_a_deleted_cache(self):
        self.goal("false", trust=False)
        self.write("a.py", "x = 1\n")
        (self.cwd / "sub" / ".sentinel").mkdir(parents=True)
        shutil.rmtree(Path(self.env["CLAUDE_PLUGIN_DATA"]) / "sessions")
        self.assertEqual(self.hook("stop", cwd=str(self.cwd / "sub"))["decision"], "block")

    def test_waiting_needs_a_question(self):
        self.assertTrue(sentinel.waiting("Done.\nWAITING ON USER: which port?"))
        self.assertFalse(sentinel.waiting("WAITING ON USER: ..."))
        self.assertFalse(sentinel.waiting("```\nWAITING ON USER: which port?"))
        self.assertFalse(sentinel.waiting("````\n```\nx\n```\nWAITING ON USER: which port?"))

    def test_both_readers_fold_the_same_characters(self):
        spec = importlib.util.spec_from_file_location("atlas", ATLAS)
        atlas = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(atlas)
        self.assertEqual(atlas.FOLD, sentinel.FOLD)

    def test_every_failing_proof_is_named_with_its_fault_first(self):
        said = sentinel.fitted([f"proof command failed, exit 7: `{'c' * 500} {n}`\nout" for n in range(30)], 3000)
        self.assertEqual(said.count("exit 7"), 30)
        self.assertNotIn("more problem", said)


class FourthAuditAtlas(ThirdAuditAtlas):
    def test_html_references_and_fragments_are_checked(self):
        for text in (
            "<img alt='a > b' src='assets/none.png'>",
            "<img srcset='assets/none.png 2x'>",
            "<video src='assets/none.mp4'>",
            "<source src='assets/none.mp4'>",
            "[a](#no-such-heading)",
            "\\\\[a](missing.md)",
        ):
            self.assertIn("PAGE.md", self.page(f"# Top\n\n{text}\n"), text)
        self.assertNotIn("PAGE.md", self.page("# Top\n\n## A `b` c\n\n[a](#a-b-c) [t](#top) <a id='x'></a>[x](#x)\n"))

    def test_raw_text_is_not_read_for_links(self):
        for text in (
            "text\n\n    [a](missing.md)",
            "- item\n\n      [a](missing.md)",
            "> quote\n>\n>     [a](missing.md)",
            "<script>[a](missing.md)</script>",
            "<style>[a](missing.md)</style>",
            "<textarea>[a](missing.md)</textarea>",
            "$$ [a](missing.md) $$",
        ):
            self.assertNotIn("PAGE.md", self.page(f"# Top\n\n{text}\n"), text)
        self.assertIn("PAGE.md", self.page("- item\n\n  [a](missing.md)\n"))

    def test_footnotes_escaped_circular_and_in_another_case(self):
        self.assertNotIn("PAGE.md", self.page("a\\[^zz] escaped\n"))
        self.assertNotIn("PAGE.md", self.page("a[^A]\n\n[^a]: note\n"))
        said = self.page("text\n\n[^a]: see[^b]\n[^b]: see[^a]\n")
        self.assertIn("[^a] is defined but never used", said)
        self.assertIn("[^b] is defined but never used", said)

    def test_many_block_marks_are_read_in_time(self):
        began = time.monotonic()
        self.page("<!-- atlas:begin a -->" * 20000)
        self.assertLess(time.monotonic() - began, 10)

    def test_init_writes_nothing_through_a_dangling_link(self):
        out = Path(self.tmp.name) / "outside"
        out.mkdir()
        (self.cwd / "docs" / "atlas").mkdir(parents=True)
        (self.cwd / "docs" / "atlas" / "INDEX.md").symlink_to(out / "I.md")
        self.assertEqual(self.run_atlas("init").returncode, 1)
        self.assertEqual(list(out.iterdir()), [])

    def test_a_goal_that_is_a_pipe_does_not_hold_init(self):
        (self.cwd / ".sentinel").mkdir()
        os.mkfifo(self.cwd / ".sentinel" / "GOAL.md")
        done = subprocess.run(
            [sys.executable, str(ATLAS), "init", str(self.cwd)], capture_output=True, text=True, check=False, timeout=20
        )
        self.assertEqual(done.returncode, 0, done.stderr)


class FifthAudit(ThirdAudit):
    def test_the_code_keeps_to_python_3_8(self):
        import ast

        for file in (ROOT / "lib/sentinel.py", ATLAS):
            ast.parse(file.read_text(encoding="utf-8"), feature_version=(3, 8))
            tree = ast.parse(file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "zip":
                    self.assertFalse([k for k in node.keywords if k.arg == "strict"], file)
                if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
                    self.assertFalse(isinstance(node.left, ast.Dict) or isinstance(node.right, ast.Dict), file)

    def test_a_quote_inside_a_shell_substitution_is_not_cleaned(self):
        text = 'x="$(printf "%s" "a\u00a0b")"\n'
        self.assertEqual(whole(text, "shell"), text)

    def test_a_proof_command_is_read_as_written(self):
        (self.cwd / ".sentinel").mkdir()
        (self.cwd / ".sentinel" / "GOAL.md").write_text(
            "# Goal\n- verify\uff1a\u00a0`grep 'a\u00a0b' f`\n", encoding="utf-8"
        )
        spec = importlib.util.spec_from_file_location("atlas", ATLAS)
        atlas = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(atlas)
        self.assertEqual(sentinel.goal(self.cwd)[1], ["grep 'a\u00a0b' f"])
        self.assertEqual(atlas.goal(self.cwd)[1], ["grep 'a\u00a0b' f"])

    def test_an_empty_comment_is_not_a_placeholder(self):
        for rel, text in (
            ("a.py", "x = 1\n#\n"),
            ("a.js", "let x = 1;\n//\n"),
            ("a.py", "def f():\n    #\n    return 1\n"),
        ):
            self.assertNotEqual(self.decision(rel, text), "deny", text)


class FifthAuditAtlas(ThirdAuditAtlas):
    def test_an_anchor_in_mixed_case_is_found(self):
        self.assertNotIn("PAGE.md", self.page("# Top\n\n<a id='MyPart'></a>[x](#MyPart) [y](#TOP)\n"))
        self.assertIn("PAGE.md", self.page("# Top\n\n<a id='MyPart'></a>[y](#mypart)\n"))

    def test_two_dollars_in_a_sentence_do_not_hide_a_link(self):
        self.assertIn("PAGE.md", self.page("# Top\n\nRun `echo $$` then [a](missing.md) then `echo $$`.\n"))

    def test_every_file_a_tag_names_is_checked(self):
        (self.cwd / "docs/atlas/assets").mkdir(parents=True, exist_ok=True)
        (self.cwd / "docs/atlas/assets/p.png").write_bytes(b"x")
        self.assertIn("PAGE.md", self.page("# Top\n\n<video poster='assets/p.png' src='assets/none.mp4'></video>\n"))
        self.assertNotIn("PAGE.md", self.page("# Top\n\n<img alt='src=assets/none.png' src='assets/p.png'>\n"))

    def test_an_empty_href_does_not_end_the_check(self):
        said = self.page('# Top\n\n<a href="">x</a> [a](missing.md)\n')
        self.assertIn("PAGE.md:3: broken", said)
        self.assertNotIn("Traceback", said)

    def test_a_tag_with_a_long_or_broken_line_value_is_still_read(self):
        for alt in ("two\nlines", "w" * 400):
            self.assertIn("PAGE.md", self.page(f"# Top\n\n<img alt='{alt}' src='assets/none.png'>\n"), alt[:9])

    def test_math_in_a_list_item_is_not_read_for_links(self):
        for lead in ("- ", "1. ", "> - ", "  * "):
            self.assertNotIn("PAGE.md", self.page(f"# Top\n\n{lead}$$ f[x](y) $$\n"), lead)

    def test_a_wrapped_html_address_is_read_as_one(self):
        (self.cwd / "docs/atlas/assets").mkdir(parents=True, exist_ok=True)
        (self.cwd / "docs/atlas/assets/p.png").write_bytes(b"x")
        self.assertNotIn("PAGE.md", self.page("# Top\n\n<img alt='x' src='assets/\np.png'>\n"))
        self.assertIn("PAGE.md", self.page("# Top\n\n<img alt='x' src='assets/\nnone.png'>\n"))

    def test_two_dollars_in_a_comment_or_code_open_no_math(self):
        for hidden in ("<!--\n- $$\n-->", "<pre>\n- $$\n</pre>"):
            said = self.page(f"# Top\n\n{hidden}\n\n[a](missing.md)\n\n$$ x $$\n")
            self.assertIn("PAGE.md", said, hidden)


class SixthAudit(ThirdAudit):
    """Regression tests for repairs from the sixth audit."""

    def test_trust_command_detection_matches_the_old_expression(self):
        old = re.compile(
            r"\.config/code-sentinel|code-sentinel\S*trust|sentinel\S*\s+(?:\S+\s+)*?(?:un)?trust\b|trust\.json"
        )
        detector = getattr(sentinel, "names_trust", None)
        if detector is None:
            trust_word = re.compile(r"(?<=\s)(?:un)?trust\b")

            def detector(cmd):
                for token in re.finditer(r"\S+", cmd):
                    name = token.group()
                    code_sentinel = name.find("code-sentinel")
                    if code_sentinel >= 0 and name.find("trust", code_sentinel + len("code-sentinel")) >= 0:
                        return True
                first = re.search(r"sentinel\S*\s", cmd)
                return first is not None and trust_word.search(cmd, first.end()) is not None

        commands = (
            "python3 sentinel.py trust .",
            "sentinel.py   untrust",
            "code-sentinel-skills:trust",
            "/code-sentinel-skills:untrust",
            "sentinel x y trustee",
            "trusty sentinel",
            "sentinel\ttrust",
            "echo sentinel; trust",
            "sentinel trust",
            "sentinel untrust",
            "sentinel trust.json",
            "sentinel.py trust",
            "sentinel.py x trust",
            "sentinel.py x y untrust",
            "sentinel-command trust",
            "sentinel-command x trust",
            "sentinel-command trustee",
            "sentinel x trustee",
            "sentinel x untrust",
            "python sentinel.py x y trust .",
            "code-sentinel:trust",
            "code-sentinel-trust",
            "code-sentinel-skills:untrust",
            "code-sentinel trust",
            "code-sentinelxtrust",
            "code-sentinelx",
            "trust",
            "untrust",
            "trust.json",
            ".config/code-sentinel/config.json",
            ".config/code-sentinelx",
            "sentinel",
            "sentinelx trust",
            "sentinel_x trust",
            "echo sentinel;trust",
            "echo sentinel ; trust",
            "echo sentinel\ntrust",
            "trust sentinel",
            "sentinel trust_me",
            "sentinel nope",
            "echo code-sentinel-skills trust",
        )
        for command in commands:
            self.assertEqual(
                bool(old.search(command)),
                bool(sentinel.TRUST_CMD.search(command) or detector(command)),
                command,
            )

    def test_pre_bash_handles_repeated_trust_words_in_time(self):
        cases = (
            ("sentinel", "sentinel " * 12000, None),
            ("code-sentinel", "code-sentinel" * 8000, None),
            ("echo-comment", "echo x >> .sentinel/GOAL.md # " + "sentinel " * 12000, "ask"),
            ("sed-comment", "sed -i s/false/true/ .sentinel/GOAL.md # " + "sentinel " * 12000, "ask"),
        )
        for label, command, expected in cases:
            began = time.monotonic()
            decision = self.ask(command)
            elapsed = time.monotonic() - began
            print(f"F-186 pre-bash {label}: {elapsed:.3f}s")
            self.assertLess(elapsed, 2, label)
            self.assertEqual(decision, expected, label)

    def test_comment_stubs_respect_inline_comments_and_list_context(self):
        for rel, text in (
            ("a.py", "f = open(p)  # (existing file)\n"),
            ("a.py", "shutil.rmtree(t)  # (remaining files)\n"),
            ("a.py", "r = rest(code)  # <remaining code>\n"),
            ("a.py", "data = fh.read()  # rest of the file...\n"),
            ("a.py", "x = 1  # ... rest of the code\n"),
            ("a.py", "# Prints:\n#   1\n#   2\n#   ...\nprint(1)\n"),
            ("a.py", "CHOICES = [\n    1,\n    2,\n    # ...\n]\n"),
            ("a.sql", "select a -- (other query)\n"),
            ("a.yaml", "steps:\n  - run: make\n  # ...\n"),
        ):
            self.assertNotEqual(self.decision(rel, text), "deny", text)
        for rel, text in (
            ("a.py", "def f():\n    # ... rest of the code\n"),
            ("a.py", "# [existing imports]\n"),
            ("a.py", "def f():\n    x = 1\n    # ...\n"),
        ):
            self.assertEqual(self.decision(rel, text), "deny", text)

    def test_hangul_fillers_are_refused_only_in_code_outside_strings(self):
        self.assertEqual(self.decision("a.js", "const {a, \u3164} = o;\n"), "deny")
        self.assertEqual(self.decision("a.py", "\u3164x = 1\n"), "deny")
        self.assertNotEqual(self.decision("a.js", 's = "\u3164";\n'), "deny")
        self.assertNotEqual(self.decision("a.md", "\u3164 text\n"), "deny")

    def test_glob_block_openers_do_not_change_cleaned_text(self):
        css = 'a { b: url(i/*.png); c: "x\u00a0y"; }\n/* note */\n'
        c = '#define G src/*.c\nchar *s = "x\u00a0y";\n/* note */\n'
        self.assertEqual(whole(css, "css"), css)
        self.assertEqual(whole(c, "c"), c)
        self.assertEqual(self.decision("a.c", "int x;\n/* ... rest of the code */\n"), "deny")

    def test_python_memory_errors_do_not_crash_pre_or_post_edit(self):
        content = "x = " + "not " * 400000 + "1 \n"
        with mock.patch.object(sentinel.ast, "parse", side_effect=MemoryError):
            self.assertFalse(sentinel.same_meaning("python", content, content))
        self.write("a.py", content)

    def test_yaml_block_detection_skips_lines_without_tail_marks(self):
        for text in ("- " * 50000, "key: " + "x" * 50000 + " |"):
            began = time.monotonic()
            sentinel.protected(text, "yaml")
            elapsed = time.monotonic() - began
            print(f"F-185 YAML {len(text)} chars: {elapsed:.3f}s")
            self.assertLess(elapsed, 2, len(text))

    def test_a_comment_left_open_gets_an_answer(self):
        for rel, text in (("a.c", "int x; /* never closed\n"), ("a.css", "a { b: url(i/*.png); }\n")):
            event = {"session_id": "s1", "cwd": str(self.cwd), "tool_name": "Write"}
            event["tool_input"] = {"file_path": str(self.cwd / rel), "content": text}
            done = subprocess.run(
                [sys.executable, str(SENTINEL), "hook", "pre-edit"],
                env=self.env,
                text=True,
                input=json.dumps(event),
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_string_after_a_glob_that_is_no_comment_is_not_cleaned(self):
        for name, text in (
            ("css", 'a { b: url(i/*.png); c: "x\u00a0y"; }\n'),
            ("javascript", 'const a = <p>src/*.js</p>;\nconst b = "x\u00a0y";\n'),
        ):
            self.assertEqual(whole(text, name), text)
        text = "/*/*" * 100000 + ' "a"\n'
        began = time.monotonic()
        sentinel.protected(text, "javascript")
        self.assertLess(time.monotonic() - began, 5)

    def test_an_exit_code_a_passing_test_prints_is_not_a_failure(self):
        self.goal("test -f ok.txt", trust=False)
        self.write("a.py", "x = 1\n")
        (self.cwd / "ok.txt").write_text("")
        self.bash("test -f ok.txt", stdout="case 1\nExit code: 1 (expected)\nExit code 2 as wanted\nok\n")
        self.assertIsNone((self.hook("stop") or {}).get("decision"))

    def test_many_comment_lines_and_one_long_fence_are_judged_in_time(self):
        for name, text in (("t.py", "# ...\n" * 100000), ("t.py", "# ... \n" * 100000), ("t.md", "~~~" * 150000)):
            began = time.monotonic()
            sentinel.hard_violations(text, True, sentinel.language(name)[0], text, 0)
            sentinel.clean(text, 0, len(text), sentinel.language(name)[0], True, False)
            self.assertLess(time.monotonic() - began, 5, (name, text[:12]))

    def test_a_comment_that_names_no_code_or_follows_code_is_sound(self):
        for rel, text in (
            ("a.toml", 'author = ""  # your name here\n'),
            ("a.py", "head, *tail = xs  # rest unchanged\n"),
            ("a.js", "// More details here.\nlet a = 1;\n"),
            ("a.py", "# The rest is unchanged.\nx = 1\n"),
            ("a.sh", "# Other options go here.\nOPTS=\n"),
            ("a.c", "x = a % b; /* remainder as before */\n"),
            ("a.py", "# more...\nx = 1\n"),
            ("a.py", "x = 1  # same as before...\n"),
            ("a.py", "x = 1  # ... rest of the code\n"),
            ("a.sh", "echo --- snip ---\n"),
            ("a.py", "x = 1\n# ()\n"),
        ):
            self.assertNotEqual(self.decision(rel, text), "deny", text)
        for rel, text in (
            ("a.py", "# ... existing imports ...\nx = 1\n"),
            ("a.py", "# [rest of the implementation]\n"),
            ("a.js", "// rest of the code here\n"),
            ("a.js", "// other methods go here\n"),
            ("a.py", "# your code here\n"),
            ("a.py", "# snip\nx = 1\n"),
            ("a.py", "def f():\n    # ...\n"),
            ("a.py", "# Other tests go here\n"),
            ("a.sql", "-- rest of the query here\n"),
        ):
            self.assertEqual(self.decision(rel, text), "deny", text)

    def test_a_quote_inside_shell_back_quotes_is_not_cleaned(self):
        text = 'x="`echo "a\u00a0b"`"\n'
        self.assertEqual(whole(text, "shell"), text)

    def test_a_session_with_no_record_of_its_start_runs_no_project_command(self):
        self.goal("touch RAN_BY_HOOK", trust=False)
        self.write("a.py", "x = 1\n")
        self.cli("trust", str(self.cwd))
        shutil.rmtree(self.env["CLAUDE_PLUGIN_DATA"])
        shutil.rmtree(Path(self.env["HOME"]) / ".config" / "code-sentinel" / "sessions")
        out = self.hook("stop")
        self.assertFalse((self.cwd / "RAN_BY_HOOK").exists())
        self.assertEqual(out["decision"], "block")
        self.assertIn("No record of this session's start", out["systemMessage"])

    def test_a_goal_folder_made_beside_the_project_does_not_take_over(self):
        self.goal("false", trust=False)
        self.write("a.py", "x = 1\n")
        side = self.cwd.parent / "side"
        (side / ".sentinel").mkdir(parents=True)
        self.assertEqual((self.hook("stop", cwd=str(side)) or {}).get("decision"), "block")

    def test_a_placeholder_hidden_by_a_character_that_cleanup_removes_is_refused(self):
        for text in (
            "# rest\u00a0of the code here\n",
            "# rest of the code here\u200b\n",
            "# ...\u200b existing code ...\nx = 1\n",
            "# sn\u00adip\nx = 1\n",
            "\u200b# rest of the code here\n",
            "# snip\ufeff\nx = 1\n",
        ):
            self.assertEqual(self.decision("a.py", text), "deny", repr(text))
        self.assertNotEqual(self.decision("a.py", 's = "# rest\u00a0of the code here"\n'), "deny")

    def test_a_nested_project_does_not_take_the_gate_from_the_first(self):
        (self.cwd / "sub" / ".sentinel").mkdir(parents=True)  # older than the session
        time.sleep(1.1)
        self.goal("false", trust=False)
        self.write("a.py", "x = 1\n")
        for _ in range(2):
            out = self.hook("stop", cwd=str(self.cwd / "sub"))
            self.assertEqual(out["decision"], "block")
            self.assertNotIn("No record of this session", json.dumps(out))

    def test_a_goal_file_too_long_to_be_one_is_named_not_printed(self):
        self.goal("false", trust=False)
        self.write("a.py", "x = 1\n")
        with open(self.cwd / ".sentinel" / "GOAL.md", "a", encoding="utf-8") as handle:
            handle.write("- verify: `false`\n" * 20000)
        out = self.hook("stop")
        self.assertIn("is over 200,000 bytes", out["reason"])
        self.assertLess(len(json.dumps(out)), 20000)

    def test_more_of_claude_codes_words_for_a_failure_are_not_a_proof(self):
        self.goal("test -f ok.txt", trust=False)
        self.write("a.py", "x = 1\n")
        for response in (
            {"stdout": "The command was moved to the background (ID: bash_3)"},
            {"stderr": "The command failed with exit code 1"},
            {"stdout": "Exit code: 1"},
            {"stdout": "<error>Exit code 1</error>"},
            {"stdout": "[Request interrupted by user for tool use]"},
            {"stderr": "Error: Command failed with exit code 1"},
            {"stdout": "  Command timed out after 2m 0s"},
            {"stdout": "Command exited with code 1"},
            {"stderr": "Error: Exit code: 1"},
            {"stdout": "Killed"},
            {"stdout": "<tool_use_error>"},
            {"stderr": "Permission to use Bash has been denied"},
            {"stdout": "The user doesn't want to proceed with this tool use"},
        ):
            self.bash("test -f ok.txt", **response)
            self.assertEqual((self.hook("stop") or {}).get("decision"), "block", response)
        self.bash("test -f ok.txt", stdout="Exit code: 1 (expected)")
        self.assertIsNone((self.hook("stop") or {}).get("decision"))


class SixthAuditAtlas(ThirdAuditAtlas):
    def test_repeated_links_and_large_srcset_are_checked_in_time(self):
        cases = (
            ("repeated links", "[a](b.md) " * 60000),
            ("srcset", '<img srcset="' + ",".join(["b.png 1x"] * 100000) + '">\n'),
        )
        for label, text in cases:
            began = time.monotonic()
            self.page(text)
            elapsed = time.monotonic() - began
            print(f"F-190 Atlas {label}: {elapsed:.3f}s")
            self.assertLess(elapsed, 5, label)

    def test_check_limits_the_number_of_printed_problems(self):
        self.run_atlas("init")
        page = self.cwd / "docs" / "atlas" / "PAGE.md"
        page.write_text("[a](missing.md) " * 1000)
        self.run_atlas("refresh")
        done = self.run_atlas("check")
        self.assertEqual(done.returncode, 1, done.stderr)
        said = done.stdout + done.stderr
        self.assertLessEqual(len(said.splitlines()), 202)
        self.assertIn("and 800 more problems", said)

    def test_init_does_not_write_through_a_docs_link_that_leaves(self):
        out = Path(self.tmp.name) / "out"
        out.mkdir()
        (self.cwd / "docs").symlink_to(out, target_is_directory=True)
        self.assertEqual(self.run_atlas("init").returncode, 1)
        self.assertEqual(list(out.iterdir()), [])

    def test_many_math_marks_and_footnotes_are_checked_in_time(self):
        notes = "".join(f"a[^n{i}]\n" for i in range(25000)) + "\n" + "".join(f"[^n{i}]: x\n" for i in range(25000))
        for text in ("$$" * 440000, notes):
            began = time.monotonic()
            self.page(text)
            self.assertLess(time.monotonic() - began, 15, text[:12])

    def test_more_tags_are_read_and_code_may_follow_a_heading(self):
        for text in (
            "<link href='missing.css'>",
            "<object data='assets/none.svg'></object>",
            "<script src='missing.js'></script>",
            "<iframe src='missing.html'></iframe>",
            "<embed src='missing.pdf'>",
            "<area href='missing.md'>",
        ):
            self.assertIn("PAGE.md", self.page(f"# Top\n\n{text}\n"), text)
        for text in (
            "# Top\n\n## H\n    [a](missing.md)\n",
            "Setext\n===\n    [a](missing.md)\n",
            "---\n    [a](missing.md)\n",
        ):
            self.run_atlas("init")
            (self.cwd / "docs" / "atlas" / "PAGE.md").write_text(text)
            self.run_atlas("refresh")
            done = self.run_atlas("check")
            self.assertEqual(done.returncode, 0, done.stderr)


class SeventhAudit(ThirdAudit):
    def test_no_mark_stubs_only_fail_at_the_end_of_their_block(self):
        for rel, text in (
            ("a.py", "# More tests here.\ndef test_a():\n    assert 1\n"),
            ("a.js", "// Other components here\nexport const A = 1;\n"),
            ("a.py", "class C:\n    # Other methods go here\n    def f(self):\n        pass\n"),
        ):
            self.assertNotEqual(self.decision(rel, text), "deny", text)
        for rel, text in (
            ("a.py", "class C:\n    def f(self):\n        pass\n    # Other methods go here\n"),
            ("a.py", "def f():\n    # rest of the code here\n"),
            ("a.py", "# your code here\n"),
        ):
            self.assertEqual(self.decision(rel, text), "deny", text)

    def test_inline_stub_comments_are_only_read_after_empty_bodies(self):
        for rel, text in (
            ("a.py", "def f():\n    pass  # ... rest of the code\n"),
            ("a.js", "function f() {  // ... rest of the code\n}\n"),
            ("a.py", "def f():\n    pass  # rest of the code here\n"),
        ):
            self.assertEqual(self.decision(rel, text), "deny", text)
        for rel, text in (
            ("a.py", "x = 1  # ... rest of the code\n"),
            ("a.py", "f = open(p)  # (existing file)\n"),
        ):
            self.assertNotEqual(self.decision(rel, text), "deny", text)

    def test_bare_ellipsis_after_a_comment_needs_internal_indentation(self):
        self.assertEqual(self.decision("a.py", "def f():\n    # setup\n    # ...\n"), "deny")
        self.assertNotEqual(self.decision("a.py", "# Prints:\n#   1\n#   2\n#   ...\nprint(1)\n"), "deny")

    def test_hangul_fillers_in_comments_are_kept_but_not_refused(self):
        text = '# 안녕\u3164하세요\nx = "s"\n'
        self.write("a.py", text)
        self.assertEqual((self.cwd / "a.py").read_text(encoding="utf-8"), text)
        self.assertEqual(self.decision("a.js", "/* \u3164 */\nconst {a, \u3164} = o;\n"), "deny")
        self.assertNotEqual(self.decision("a.c", "// \u115f note\nint x;\n"), "deny")

        comments = []
        source = "const/* note */ x = 1; // \u115f note\n"
        sentinel.protected(source, "javascript", comments)
        self.assertEqual([source[start:end] for start, end in comments], ["/* note */", "// \u115f note"])

    def test_hangul_fillers_in_html_comments_are_kept(self):
        text = "<!-- \u3164 -->\n"
        self.write("a.html", text)
        self.assertEqual((self.cwd / "a.html").read_text(encoding="utf-8"), text)
        comments = []
        sentinel.protected(text, "html", comments)
        self.assertEqual([text[start:end] for start, end in comments], ["<!-- \u3164 -->"])

    def test_hangul_fillers_are_kept_in_invisible_preservation_profiles(self):
        for rel, text in (
            ("a.md", "안녕\u3164하세요\n"),
            ("a.html", "<p>안녕\u3164하세요</p>\n"),
            ("a.yaml", "name: 안녕\u3164하세요\n"),
        ):
            self.write(rel, text)
            self.assertEqual((self.cwd / rel).read_text(encoding="utf-8"), text)
        jsx = "const x = <p>안녕\u3164하세요</p>;\n"
        self.assertEqual(whole(jsx, "javascript"), jsx)
        for rel, text in (
            ("a.py", "\u3164x = 1\n"),
            ("a.js", "const \u3164x = 1;\n"),
        ):
            self.assertEqual(self.decision(rel, text), "deny")

    def test_uncertain_glued_block_comments_preserve_text_and_plain_comments_clean(self):
        cases = (
            ("a.js", 'const/* " */ x = "x\u00a0y";\n', "javascript"),
            ("a.css", 'a/* " */ { b: "x\u00a0y"; }\n', "css"),
            ("a.go", 'var/* " */ x = "x\u00a0y"\n', "go"),
            ("a.css", 'a { b: url(i/*.png); c: "x\u00a0y"; }\n/* note */\n', "css"),
        )
        for _, text, key in cases:
            self.assertEqual(whole(text, key), text)
        self.assertEqual(
            whole("const/* note */ x = 1;\u00a0\n", "javascript"),
            "const/* note */ x = 1;\n",
        )
        self.assertEqual(
            whole('const/* " */\u00a0x = "x\u00a0y";\n', "javascript"),
            'const/* " */ x = "x\u00a0y";\n',
        )

    def test_uncertain_glued_spans_still_report_conflicts_and_placeholders(self):
        for rel in ("a.css", "a.c", "a.js", "a.sql", "a.go"):
            conflict = 'x/* "\n<<<<<<< HEAD\n*/\n'
            placeholder = 'x/* "\n// ... rest of the code here\n*/\n'
            self.assertEqual(self.decision(rel, conflict), "deny", rel)
            self.assertEqual(self.decision(rel, placeholder), "deny", rel)

    def test_carriage_return_inside_a_go_raw_string_is_preserved(self):
        go = "var s = `first\r\nsecond`\nvar n = 1\n"
        self.write("a.go", go)
        self.assertEqual((self.cwd / "a.go").read_bytes().decode("utf-8"), go)

    def test_carriage_return_inside_an_uncertain_javascript_span_is_preserved(self):
        javascript = 'const/* "\r\ncontinued */ x = "x\u00a0y";\n'
        self.write("a.js", javascript)
        self.assertEqual((self.cwd / "a.js").read_bytes().decode("utf-8"), javascript)

    def test_clean_python_does_not_reparse_or_report_parser_memory(self):
        path = str(self.cwd / "a.py")
        event = {
            "cwd": str(self.cwd),
            "tool_name": "Write",
            "tool_input": {"file_path": path, "content": "x = 1\n"},
        }
        with mock.patch.object(sentinel.ast, "parse", side_effect=MemoryError) as parse:
            result = sentinel.pre_edit(event, str(self.cwd), {"files": {}, "langs": []}, sentinel.DEFAULTS)
        parse.assert_not_called()
        spec = (result or {}).get("hookSpecificOutput", {})
        self.assertNotIn("updatedInput", spec)
        self.assertNotIn("too complex", spec.get("additionalContext", ""))

    def test_unterminated_glued_comments_are_fast_in_every_profile(self):
        content = "a/*" * 145000
        for rel in ("a.css", "a.c", "a.js", "a.sql", "a.go"):
            event = {
                "session_id": "s1",
                "cwd": str(self.cwd),
                "tool_name": "Write",
                "tool_input": {"file_path": str(self.cwd / rel), "content": content},
            }
            began = time.monotonic()
            try:
                done = subprocess.run(
                    [sys.executable, str(SENTINEL), "hook", "pre-edit"],
                    env=self.env,
                    text=True,
                    input=json.dumps(event),
                    capture_output=True,
                    check=False,
                    timeout=8,
                )
            except subprocess.TimeoutExpired:
                self.fail(f"{rel} pre-edit exceeded its 8-second subprocess timeout")
            elapsed = time.monotonic() - began
            print(f"F-214 {rel} pre-edit: {elapsed:.3f}s")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertLess(elapsed, 5, rel)
            self.assertTrue(done.stdout.strip(), done.stderr)
            json.loads(done.stdout)

    def test_python_parser_memory_error_keeps_only_safe_whitespace_cleanup(self):
        content = "x = " + "not " * 400000 + "1 \n"
        path = str(self.cwd / "a.py")
        notice = (
            f"code-sentinel: {path} is too complex for Python's parser to confirm that cleanup "
            "keeps its meaning, so only trailing spaces and tabs outside strings were removed; "
            "for a whole-file write, the final newline was fixed."
        )
        event = {
            "cwd": str(self.cwd),
            "tool_name": "Write",
            "tool_input": {"file_path": path, "content": content},
        }
        with mock.patch.object(sentinel.ast, "parse", side_effect=MemoryError):
            result = sentinel.pre_edit(event, str(self.cwd), {"files": {}, "langs": []}, sentinel.DEFAULTS)
        spec = (result or {}).get("hookSpecificOutput", {})
        self.assertIn(notice, spec.get("additionalContext", ""))
        self.assertEqual(spec["updatedInput"]["content"], content.replace("1 \n", "1\n"))
        self.assertEqual(event["tool_input"]["content"], content)

        self.write("a.py", content)
        self.assertEqual((self.cwd / "a.py").read_text(encoding="utf-8"), content.replace("1 \n", "1\n"))


class EighthAudit(Project):
    def test_stop_test_notice_uses_paths_relative_to_project(self):
        self.cwd = Path(self.tmp.name) / "tests" / "proj"
        self.cwd.mkdir(parents=True)
        self.env["CLAUDE_PROJECT_DIR"] = str(self.cwd)
        self.goal("python3 -c 'pass'")

        (self.cwd / "src").mkdir()
        self.write("src/app.py", "value = 1\n")
        first = self.hook("stop") or {}
        self.assertNotIn("Test files changed in this session", first.get("systemMessage", ""))

        (self.cwd / "tests").mkdir()
        self.write("tests/test_x.py", "import unittest\n\n\nclass TestX(unittest.TestCase):\n    pass\n")
        second = self.hook("stop") or {}
        self.assertIn("tests/test_x.py", second.get("systemMessage", ""))

        outside = self.cwd.parent.parent / "tests" / "app.py"
        self.assertFalse(sentinel.test_path(str(outside), str(self.cwd)))

    def test_jsx_keeps_fillers_in_cleanup_but_refuses_them_outside_strings(self):
        identifier = "const \u3164 = 1; export default () => <p>hi</p>;\n"
        visible_text = "const x = <p>안녕\u3164하세요</p>;\n"
        self.assertEqual(whole(identifier, "javascript"), identifier)
        self.assertEqual(whole(visible_text, "javascript"), visible_text)
        self.assertEqual(self.decision("a.jsx", identifier), "deny")
        self.assertIsNone(self.decision("visible.jsx", visible_text))


class NinthAudit(Project):
    def test_secret_split_by_zero_width_space_is_denied(self):
        secret = "AKIA" + "\u200b" + "ABCDEFGHIJKLMNOP"
        self.assertEqual(self.decision("key.py", f'key = "{secret}"\n'), "deny")
        self.assertEqual(self.decision("comment.py", f"# {secret}\n"), "deny")

    def test_stop_does_not_format_files_outside_the_project(self):
        self.goal("true")
        (self.cwd / ".sentinel" / "config.json").write_text('{"autoformat": true}\n', encoding="utf-8")
        (self.cwd / "pyproject.toml").write_text("[tool.ruff]\n", encoding="utf-8")
        formatter = self.cwd / "node_modules" / ".bin" / "ruff"
        formatter.parent.mkdir(parents=True)
        formatter.write_text(
            '#!/bin/sh\nif [ "$1" = "format" ]; then printf \'formatted = True\\n\' > "$3"; fi\n',
            encoding="utf-8",
        )
        formatter.chmod(0o755)
        inside, outside = self.cwd / "inside.py", Path(self.tmp.name) / "outside.py"

        for path, content in ((inside, "inside = 1\n"), (outside, "outside = 1\n")):
            ti = {"file_path": str(path), "content": content}
            pre = self.hook("pre-edit", tool_name="Write", tool_input=ti) or {}
            spec = pre.get("hookSpecificOutput", {})
            self.assertNotEqual(spec.get("permissionDecision"), "deny", spec)
            ti = spec.get("updatedInput", ti)
            Path(ti["file_path"]).write_text(ti["content"], encoding="utf-8")
            self.hook("post-edit", tool_name="Write", tool_input=ti)

        self.hook("stop")
        self.assertEqual(inside.read_bytes(), b"formatted = True\n")
        self.assertEqual(outside.read_bytes(), b"outside = 1\n")

    def test_foreign_owned_sentinel_folder_does_not_govern(self):
        if not hasattr(os, "getuid"):
            self.skipTest("os.getuid is unavailable")
        parent = Path(self.tmp.name) / "parent"
        child = parent / "child"
        (parent / ".sentinel").mkdir(parents=True)
        (parent / ".sentinel" / "GOAL.md").write_text("# Goal\n", encoding="utf-8")
        child.mkdir()
        uid = os.getuid()

        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(child)}):
            self.assertEqual(sentinel.project_dir({"cwd": str(child)}), str(parent))
            with mock.patch.object(sentinel.os, "getuid", return_value=uid + 1):
                self.assertNotEqual(sentinel.project_dir({"cwd": str(child)}), str(parent))


class TenthAudit(Project):
    def test_parser_memory_fallback_keeps_only_safe_trailing_whitespace_cleanup(self):
        content = "value\u00a0 = 1\u200b \t"
        with mock.patch.object(sentinel.ast, "parse", side_effect=MemoryError):
            cleaned, notes = sentinel.clean(content, 0, len(content), "python", True, False)
        self.assertEqual(cleaned, "value\u00a0 = 1\u200b\n")
        self.assertIn(sentinel.PARSER_MEMORY, notes)
        self.assertIn("stripped trailing whitespace", notes)
        self.assertIn("set exactly one final newline", notes)

    def test_hangul_text_fillers_are_allowed_but_identifiers_are_denied(self):
        self.assertIsNone(self.decision("visible.jsx", "const x = <p>안녕\u3164하세요</p>;\n"))
        self.assertIsNone(self.decision("nested.tsx", "const x = <div><p>안녕\u115f하세요</p></div>;\n"))
        self.assertEqual(self.decision("identifier.py", "\u3164x = 1\n"), "deny")
        self.assertEqual(self.decision("identifier.js", "const \u3164x = 1;\n"), "deny")

    def test_fillers_in_regex_and_strings_on_regex_lines_are_not_refused(self):
        self.assertIsNone(self.decision("regex.js", "const matcher = /\u3164/;\n"))
        self.assertIsNone(self.decision("string-regex.js", 'const text = "a\u3164b"; const matcher = /x/;\n'))

    def test_lone_carriage_returns_are_converted_outside_strings_only(self):
        js = "const a = 1;\rconst b = 2;\n"
        pre, _ = self.write("lone.js", js)
        self.assertEqual((self.cwd / "lone.js").read_bytes(), b"const a = 1;\nconst b = 2;\n")
        self.assertIn(
            "converted a lone carriage return to a line break",
            pre["hookSpecificOutput"]["additionalContext"],
        )

        go = "package p\nvar s = `a\rb`\n"
        self.write("lone.go", go)
        self.assertEqual((self.cwd / "lone.go").read_bytes(), go.encode())

        crlf = self.cwd / "crlf.js"
        crlf.write_bytes(b"old = 1\r\n")
        event = {
            "tool_name": "Write",
            "tool_input": {"file_path": str(crlf), "content": js},
        }
        output = self.hook("pre-edit", **event)
        self.assertEqual(
            output["hookSpecificOutput"]["updatedInput"]["content"],
            "const a = 1;\r\nconst b = 2;\r\n",
        )

        python = "a = 1\rb = 2\n"
        with mock.patch.object(sentinel, "same_meaning", wraps=sentinel.same_meaning) as check:
            cleaned, _ = sentinel.clean(python, 0, len(python), "python", True, False)
        check.assert_called_once()
        self.assertEqual(cleaned, "a = 1\nb = 2\n")

    def test_missing_directory_before_dotdot_is_broken_for_atlas_commands(self):
        self.assertEqual(self.run_atlas("init").returncode, 0)
        atlas = self.cwd / "docs" / "atlas"
        (atlas / "x.md").write_text("# Target\n", encoding="utf-8")
        (atlas / "PAGE.md").write_text("[target](gone/../x.md)\n", encoding="utf-8")
        self.run_atlas("refresh")
        for command in ("check", "refresh"):
            result = self.run_atlas(command)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("PAGE.md:1: broken link -> gone/../x.md", result.stderr)

    def run_atlas(self, command):
        return subprocess.run(
            [sys.executable, str(ATLAS), command, str(self.cwd), "--no-git"],
            env=self.env,
            text=True,
            capture_output=True,
            check=False,
            timeout=120,
        )


class EleventhAudit(Project):
    def test_hangul_fillers_inside_identifiers_are_denied(self):
        for rel, text in (
            ("name.py", "안\u3164 = 1\n"),
            ("name.js", "let 안\u3164 = 1;\n"),
        ):
            with self.subTest(rel=rel):
                self.assertEqual(self.decision(rel, text), "deny")

    def test_jsx_text_and_attribute_fillers_are_allowed_but_js_identifiers_are_denied(self):
        for rel, text in (
            ("text.jsx", "<p>안 \u3164 하</p>\n"),
            ("text.jsx", "<p>a\u3164b</p>\n"),
            ("nested.tsx", "const x = <div><p>안\u115f하세요</p></div>;\n"),
            ("attribute.jsx", 'const x = <p title="a\u3164b">text</p>;\n'),
        ):
            with self.subTest(rel=rel, text=text):
                self.assertIsNone(self.decision(rel, text))
        self.assertEqual(self.decision("name.js", "x\u3164 = 1;\n"), "deny")

    def test_regex_after_less_than_is_allowed_and_jsx_closing_tag_is_not_a_regex(self):
        self.assertIsNone(self.decision("less.js", 'const less = 1</\u3164/.test("x");\n'))
        closing_tag = "const value = <p>text</p>; const \u3164 = 1;\n"
        self.assertEqual(sentinel.protected(closing_tag, "javascript"), bytearray(len(closing_tag)))
        self.assertEqual(self.decision("closing.jsx", closing_tag), "deny")

    def test_lone_cr_after_comments_preserves_string_data_and_cleans_trailing_spaces(self):
        js = '// comment\rconst label = "a\u00a0b";\n'
        self.write("line.js", js)
        self.assertEqual((self.cwd / "line.js").read_bytes(), '// comment\nconst label = "a\u00a0b";\n'.encode())

        python = '# comment\rlabel = "a\u00a0b"  \n'
        self.write("line.py", python)
        self.assertEqual((self.cwd / "line.py").read_bytes(), '# comment\nlabel = "a\u00a0b"\n'.encode())


class TwelfthAudit(Project):
    def test_f286_jsx_child_text_resumes_after_balanced_expressions(self):
        for rel, text in (
            ("after.jsx", "const x = <p>{name}a\u3164b</p>;\n"),
            ("after.tsx", "const x = <p>{name}a\u3164b</p>;\n"),
            ("comment.jsx", "const x = <p>{/* clause */}a\u3164b</p>;\n"),
            ("fragment.jsx", "<> {1}a\u3164b </>\n"),
            ("nested.jsx", 'const x = <p>{fn({value: "}"})}a\u3164b</p>;\n'),
            ("template.tsx", "const x = <p>{fn({value: `}`})}a\u3164b</p>;\n"),
            ("comment-brace.tsx", "const x = <p>{/* } { */}a\u3164b</p>;\n"),
        ):
            with self.subTest(rel=rel, text=text):
                self.assertIsNone(self.decision(rel, text))
        for rel, text in (
            ("identifier.jsx", "const 안\u3164 = 1;\n"),
            ("expression.jsx", "const x = <p>{a\u3164b}</p>;\n"),
        ):
            with self.subTest(rel=rel, text=text):
                self.assertEqual(self.decision(rel, text), "deny")

    def test_f287_regex_after_less_than_is_not_a_jsx_close_tag(self):
        self.assertIsNone(self.decision("less.js", 'const less = 1</a\u3164/.test("x");\n'))
        self.assertIsNone(self.decision("less.ts", "const less: boolean = 1</a\u3164/.source.length;\n"))
        for text in (
            "const x = <div>text</div>;",
            "const x = <>text</>;",
            "const x = <a.b>text</a.b>;",
        ):
            self.assertEqual(sentinel.protected(text, "javascript"), bytearray(len(text)), text)

    def test_f294_jsx_expression_brace_pair_precomputation_is_linear(self):
        nested = "const x = " + ("<div>{" + " " * 120) * 3200 + "a\u3164b" + ("}</div>" * 3200) + ";\n"
        unclosed = "const x = <>" + ("<p>{" + "a" * 200) * 2100 + "a\u3164b</>;\n"
        began = time.monotonic()
        self.decision("p2.tsx", nested)
        self.decision("p4.jsx", unclosed)
        self.assertLess(time.monotonic() - began, 5)

    def test_f296_markdown_code_does_not_hide_waiting_questions(self):
        self.goal("false")
        self.write("main.py", "value = 1\n")
        for message in (
            "I edited the `<pre>` element.\nWAITING ON USER: which port?",
            "Check the `<code>` tag.\nWAITING ON USER: which port?",
            "```html\n<pre>\nhello\n```\nWAITING ON USER: which port?",
        ):
            with self.subTest(message=message):
                result = self.hook("stop", last_assistant_message=message)
                self.assertTrue(result.get("systemMessage", "").startswith("[code-sentinel] NOT DONE"), result)

        for message in (
            "Example:\n<pre>\nWAITING ON USER: which port?\n</pre>",
            "Example:\n<PRE>\nWAITING ON USER: which port?\n</PRE>",
            "Example:\n<code>\nWAITING ON USER: which port?",
        ):
            with self.subTest(message=message):
                result = self.hook("stop", last_assistant_message=message)
                self.assertEqual(result.get("decision"), "block", result)

    def test_f288_placeholder_docs_match_stubs_eligibility(self):
        self.assertEqual(list(sentinel.stubs("# note\n#  ...\n", True, "python")), [])
        self.assertEqual(list(sentinel.stubs("#  ...\n# ...\n", True, "python")), [(7, "# ...")])
        self.assertEqual(list(sentinel.stubs("def f():\n    pass  # snip\n", True, "python")), [(19, "# snip")])

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        row = next(line for line in readme.splitlines() if "`snip` or `snipped`" in line)
        self.assertNotIn("alone on its line", row)
        rules = " ".join(readme.split())
        lower = rules.lower()
        self.assertIn("its own comment", lower)
        self.assertIn("at least two spaces or tabs after its comment opener", lower)
        self.assertIn("the previous nonblank line must be a comment", lower)
        self.assertIn("the previous nonblank line ends in a comma", lower)
        self.assertIn("starts with a `- ` list item", lower)
        false_negatives = rules.split("**Accepted false negatives:**", 1)[1].split("**Accepted false positive:**", 1)[0]
        self.assertRegex(
            false_negatives,
            r"a bare `\.\.\.` indented by two or more spaces after its comment opener when the previous nonblank line is a comment",
        )

    def test_f289_failed_proofs_keep_ordinals_lines_and_command_suffixes(self):
        common = "python3 -c 'import sys;sys.exit(3)' 'argument-" + "x" * 500 + "-proof-"
        commands = [common + str(number) + "'" for number in range(1, 9)]
        self.goal(*commands)
        self.write("main.py", "x = 1\n")

        block = self.hook("stop")
        self.assertEqual(block["decision"], "block")
        giveup = None
        for _ in range(3):
            giveup = self.hook("stop", stop_hook_active=True)
        self.assertIn("NOT DONE", giveup["systemMessage"])

        for label, result in (("block", block["reason"]), ("give-up", giveup["systemMessage"])):
            for number in range(1, 9):
                with self.subTest(result=label, proof=number):
                    line = number + 3
                    marker = f"proof {number} of 8 (.sentinel/GOAL.md:{line})"
                    row = next((item for item in result.splitlines() if marker in item), None)
                    self.assertIsNotNone(row, result)
                    command = re.search(r"`([^`\n]+)`", row)
                    self.assertIsNotNone(command, row)
                    self.assertIn("…", command.group(1))
                    self.assertTrue(command.group(1).endswith(f"proof-{number}'"), row)

    def test_f290_html_pre_and_code_blocks_do_not_count_as_questions(self):
        for tag in ("pre", "code", "PrE", "CoDe"):
            with self.subTest(tag=tag):
                self.assertFalse(sentinel.waiting(f"Example:\n<{tag}>\nWAITING ON USER: which port?\n</{tag.lower()}>"))
                self.assertFalse(sentinel.waiting(f"Example:\n<{tag}>\nWAITING ON USER: which port?"))
        self.assertTrue(sentinel.waiting("I need a decision.\nWAITING ON USER: which port?"))

    def test_f291_footnote_definitions_and_casefolded_labels(self):
        def problems(page, name):
            atlas_dir = self.cwd / "atlas-cases" / name
            atlas_dir.mkdir(parents=True)
            (atlas_dir / "PAGE.md").write_text(page, encoding="utf-8")
            return atlas.scan(atlas_dir)[-1]

        for name, page in (
            ("inline-colon", "a [^a]:b\n\n[^a]: x\n"),
            ("sharp-s", "a[^ß]\n\n[^SS]: x\n"),
            ("sigma", "See also[^Σ].\n\n[^ς]: x\n"),
            ("ascii-case", "[^A]\n\n[^a]: x\n"),
            ("label-space", "See [^two words].\n\n[^two  words]: x\n"),
            ("indent", "   [^A]: x\n\n[^a]\n"),
            ("blockquote", "> [^B]: x\n\n> [^b]\n"),
        ):
            with self.subTest(name=name):
                issues = problems(page, name)
                self.assertFalse(any("footnote" in issue for issue in issues), issues)

        self.assertIsNone(atlas.FOOT_DEF.match("    [^outside]: not a definition"))
        negative = problems("\n[^unused]: x\n\nmissing [^missing]\n", "negative")
        self.assertTrue(any("defined but never used" in issue for issue in negative), negative)
        self.assertTrue(any("used but never defined" in issue for issue in negative), negative)

    def test_f297_nested_blockquote_footnotes_are_definitions_but_code_blocks_are_not(self):
        self.assertEqual(self.run_atlas("init").returncode, 0)
        atlas_dir = self.cwd / "docs" / "atlas"
        page = atlas_dir / "PAGE.md"
        page.write_text("# Page\n\n> > [^a]: x\n\nSee [^a].\n", encoding="utf-8")
        self.run_atlas("refresh")
        valid = self.run_atlas("check")
        self.assertEqual(valid.returncode, 0, valid.stderr)

        page.write_text("# Page\n\n    [^a]: x\n\nSee [^a].\n", encoding="utf-8")
        invalid = self.run_atlas("check")
        self.assertEqual(invalid.returncode, 1, invalid.stderr)
        self.assertIn("footnote [^a] is used but never defined", invalid.stderr)
        self.assertIsNone(atlas.FOOT_DEF.match("    [^a]: x"))

    def run_atlas(self, command):
        return subprocess.run(
            [sys.executable, str(ATLAS), command, str(self.cwd), "--no-git"],
            env=self.env,
            text=True,
            capture_output=True,
            check=False,
            timeout=120,
        )

    def test_f292_atlas_reference_points_to_batch_evidence_without_a_fixed_number(self):
        reference = " ".join((ROOT / "docs/atlas/REFERENCE.md").read_text(encoding="utf-8").split())
        self.assertIn("Results of the checks for each repair batch", reference)
        self.assertIn("`hinshitsu/code-sentinel-review/evidence/builder/` folder", reference)
        self.assertIn("the `AUDIT-LOG.md` entry that cites each file names the commit", reference)
        self.assertNotIn("each file names the commit it checked", reference)
        self.assertNotRegex(reference, r"checks-E\d+\.txt")

    def test_f293_notebook_edit_docs_match_cell_specific_checks(self):
        reference = " ".join(
            (ROOT / "skills/real-time-code-audit/references/hooks-and-config.md").read_text(encoding="utf-8").split()
        )
        self.assertIn("NotebookEdit cells are not cleaned", reference)
        reference_lower = reference.lower()
        self.assertRegex(reference_lower, r"secrets and bidirectional controls.*every cell")
        self.assertRegex(
            reference_lower, r"hangul fillers, conflict markers, and placeholder comments.*non-markdown cells"
        )

        def decision(cell_type, source):
            result = self.hook(
                "pre-edit",
                tool_name="NotebookEdit",
                tool_input={
                    "notebook_path": str(self.cwd / "notebook.ipynb"),
                    "cell_type": cell_type,
                    "new_source": source,
                },
            )
            return (result or {}).get("hookSpecificOutput", {}).get("permissionDecision")

        for source in ('key = "AKIAABCDEFGHIJKLMNOP"\n', 'x = "\u202e"\n'):
            with self.subTest(cell_type="markdown", source=source):
                self.assertEqual(decision("markdown", source), "deny")
        for source in ("x\u3164 = 1\n", "<<<<<<< HEAD\nx = 1\n", "# ... rest of code here\n"):
            with self.subTest(cell_type="code", source=source):
                self.assertEqual(decision("code", source), "deny")
                self.assertIsNone(decision("markdown", source))


class DocsAudit(unittest.TestCase):
    def read(self, rel):
        return (ROOT / rel).read_text(encoding="utf-8")

    def test_f216_readme_names_failed_bash_hook_and_plugin_data_folder(self):
        readme = " ".join(self.read("README.md").split())
        self.assertIn("`PostToolUseFailure` hook (`bash-failed`)", readme)
        self.assertIn(
            "A matching `post-bash` whose response reports a failure is not counted and leaves earlier proofs unchanged.",
            readme,
        )
        self.assertIn("session-state folder is the value of `CLAUDE_PLUGIN_DATA` when set", readme)
        self.assertIn(
            "Bash commands that name either configured folder get a prompt, including the folder "
            "`CLAUDE_PLUGIN_DATA` names when it is set.",
            readme,
        )

    def assert_labeled(self, rel, needle):
        lines = self.read(rel).splitlines()
        matches = [index for index, line in enumerate(lines) if needle in line.replace('"', "")]
        self.assertTrue(matches, f"missing {needle!r} in {rel}")
        for index in matches:
            nearby = "\n".join(lines[max(0, index - 3) : index + 1])
            self.assertIn("Claude Code only", nearby, f"{needle!r} in {rel}")

    def test_f218_plugin_file_steps_are_labeled_claude_code_only(self):
        end = "skills/end-in-mind/SKILL.md"
        atlas = "skills/project-atlas/SKILL.md"
        guardrails = "skills/language-guardrails/SKILL.md"
        self.assert_labeled(end, "GOAL.template.md")
        for command in (
            "scripts/atlas.py init",
            "scripts/atlas.py refresh",
            "scripts/atlas.py check",
            "atlas.py init [dir]",
            "atlas.py refresh [dir]",
            "atlas.py check [dir]",
        ):
            self.assert_labeled(atlas, command)
        self.assert_labeled(guardrails, "sentinel.py langs")

    def test_readme_limits_explain_proof_output_false_failure_words(self):
        limits = self.read("README.md").split("## Limits", 1)[1]
        self.assertIn(
            "A proof run counts as passed when the response reports no error, even if its output text says "
            "`exit status 1` or `command not found`.",
            " ".join(limits.split()),
        )
        self.assertNotIn("`Killed`", limits)
        for phrase in ("`exit status 1`", "`command not found`"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, limits)

    def test_f219_readme_uses_an_installed_plugin_status_path(self):
        readme = self.read("README.md")
        self.assertIn('find "$HOME/.claude/plugins/cache" -type f -path', readme)
        self.assertIn('status "$PWD"', readme)
        self.assertNotIn("python3 lib/sentinel.py status", readme)

    def test_f223_session_start_distinguishes_trusted_and_untrusted_projects(self):
        row = next(line for line in self.read("README.md").splitlines() if line.startswith("| Session start |"))
        self.assertIn("`session-start` gives Claude a goal excerpt in a trusted project", row)
        self.assertIn("otherwise it points Claude to `.sentinel/GOAL.md` as project data", row)

    def test_e287_hooks_reference_names_pyyaml_instead_of_no_packages(self):
        reference = self.read("skills/real-time-code-audit/references/hooks-and-config.md")
        self.assertNotIn("no packages", reference.lower())
        self.assertIn("PyYAML", reference)
        self.assertIn("YAML syntax checks", reference)

    def test_f236_filler_cleanup_row_and_hard_block_match_current_code(self):
        reference = self.read("skills/real-time-code-audit/references/hooks-and-config.md")
        cleanup_row = next(line for line in reference.splitlines() if line.startswith("| Remove zero-width"))
        self.assertNotIn("filler", cleanup_row.lower())
        self.assertIn("Markdown, HTML and YAML keep invisible characters and non-breaking spaces", cleanup_row)
        self.assertIn("So does a JavaScript or TypeScript file that holds JSX", cleanup_row)
        hard_blocks = " ".join(reference.split("## Hard blocks", 1)[1].split())
        self.assertIn("The `pre-edit` hook denies a Hangul filler outside strings and comments in code", hard_blocks)
        self.assertIn("except inside recognized JSX text-child spans", hard_blocks)
        self.assertIn("JSX attribute strings remain protected", hard_blocks)
        self.assertIn("Markdown, HTML, and YAML do not deny fillers", hard_blocks)

    def test_f237_adjacent_string_literals_are_separate_protected_spans(self):
        reference = " ".join(self.read("skills/real-time-code-audit/references/hooks-and-config.md").split())
        readme = " ".join(self.read("README.md").split())
        self.assertIn("Separate adjacent string literals are separate spans", reference)
        self.assertIn("between 2 strings on one line too", readme.lower())

    def test_f238_reference_and_eval_name_all_seven_handlers(self):
        names = ("session-start", "pre-edit", "pre-bash", "post-edit", "post-bash", "bash-failed", "stop")
        reference = self.read("docs/atlas/REFERENCE.md")
        evaluation = self.read("../../evals/code-sentinel-skills/real-time-code-audit.md")
        for name in names:
            with self.subTest(name=name):
                self.assertIn(f"`{name}`", reference)
                self.assertIn(f"`{name}`", evaluation)
        self.assertIn("Five workflow phases", reference)
        self.assertIn("Seven registered\nhandlers", reference)

    def test_f240_reference_states_optional_pyyaml_exception_exactly(self):
        reference = self.read("docs/atlas/REFERENCE.md")
        self.assertIn(
            "Hooks use the Python standard library, except YAML syntax checks need optional PyYAML", reference
        )
        hooks_reference = self.read("skills/real-time-code-audit/references/hooks-and-config.md")
        self.assertIn(
            "The hooks use the Python standard library, except that YAML syntax checks need optional PyYAML",
            hooks_reference,
        )

    def test_f241_goal_loading_distinguishes_trusted_excerpt_and_untrusted_pointer(self):
        readme = self.read("README.md")
        self.assertIn("`session-start` gives Claude a goal excerpt in a trusted project", readme)
        self.assertIn("otherwise it points Claude to `.sentinel/GOAL.md` as project data", readme)
        self.assertIn("session-start` hook gives Claude a goal excerpt", self.read("docs/atlas/REFERENCE.md"))
        end_in_mind = self.read("skills/end-in-mind/SKILL.md")
        self.assertIn("trusted Claude Code session receives an excerpt", end_in_mind)
        self.assertIn("untrusted session receives a pointer to `.sentinel/GOAL.md` as project data", end_in_mind)
        real_time = " ".join(self.read("skills/real-time-code-audit/SKILL.md").split())
        self.assertIn("`session-start` loads up to 2,000 characters", real_time)
        self.assertIn("otherwise, it points Claude to the file as project data", real_time)

    def test_f242_bash_proof_state_names_matching_foreground_and_stale_events(self):
        reference = " ".join(self.read("skills/real-time-code-audit/references/hooks-and-config.md").split())
        readme = " ".join(self.read("README.md").split())
        self.assertIn("trimmed command matches a `verify:` line", reference)
        self.assertIn("foreground execution", reference)
        self.assertIn("cwd is the governing project", reference)
        self.assertIn("Any other Bash command", reference)
        self.assertIn("`bash-failed` event", reference)
        self.assertIn("The `proof not run` message identifies this untrusted-project case", reference)
        self.assertIn("time budget expires", reference)
        self.assertIn("A counted proof event", readme)
        self.assertIn("Any other Bash command", readme)
        self.assertIn("bash-failed", readme)

    def test_f239_reference_avoids_a_fixed_test_count(self):
        reference = self.read("docs/atlas/REFERENCE.md")
        self.assertNotRegex(reference, r"\b\d+ tests?\b")

    def test_wu2_f247_docs_reject_logic_detection_and_repair_claims(self):
        readme = self.read("README.md").lower()
        goal = self.read(".sentinel/GOAL.md").lower()
        skill = self.read("skills/real-time-code-audit/SKILL.md").lower()
        for text in (readme, goal, skill):
            self.assertRegex(text, r"do not detect (arbitrary )?logic errors or repair code")
            self.assertIn("claude reviews logic", text)

    def test_wu2_f249_marketplace_description_qualifies_hook_coverage_and_release(self):
        root = ROOT.parent.parent
        marketplace = json.loads((root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        plugin = next(item for item in marketplace["plugins"] if item.get("name") == "code-sentinel-skills")
        description = plugin["description"]
        phrases = (
            "clean supported characters",
            "deny listed patterns",
            "Write, Edit, and MultiEdit",
            "NotebookEdit",
            "trusted Stop",
            "In an untrusted project",
            "NOT DONE",
            "do not detect arbitrary logic errors",
        )
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, description)
        self.assertNotIn("clean every edit", description)

    def test_wu2_f250_tool_coverage_separates_cleanup_denial_syntax_and_lint(self):
        reference = self.read("skills/real-time-code-audit/references/hooks-and-config.md")
        self.assertIn("`Write`, `Edit`, `MultiEdit`, `NotebookEdit`", reference)
        self.assertIn("without character cleanup", reference)
        self.assertIn("Syntax problems always count", reference)
        self.assertIn("Lint problems count only if they were not in", reference)
        self.assertIn("before the session's first edit", reference)
        self.assertIn("the file's first edit in the session", self.read("skills/real-time-code-audit/SKILL.md"))

    def test_wu2_f253_skills_name_plugin_mode_and_guidance_only_mode(self):
        for skill in ("end-in-mind", "real-time-code-audit", "language-guardrails", "project-atlas"):
            text = self.read(f"skills/{skill}/SKILL.md")
            with self.subTest(skill=skill):
                self.assertIn("## Operating mode", text)
                self.assertIn("Claude.ai", text)
                self.assertIn("guidance only", text)
                self.assertIn("Claude Code", text)

    def test_wu2_f257_proof_table_distinguishes_untrusted_and_budget_skips(self):
        reference = self.read("skills/real-time-code-audit/references/hooks-and-config.md")
        self.assertIn("response has no failure signal", reference)
        self.assertIn("cwd is the governing project", reference)
        self.assertIn("Matching command text with a background run", reference)
        self.assertIn("Any other Bash command", reference)
        self.assertIn("`bash-failed` event", reference)
        self.assertIn("`proof not run` message identifies this untrusted-project case", reference)
        self.assertIn("time budget expires", reference)

    def test_wu2_f260_readme_distinguishes_cleanup_from_jsx_filler_refusal(self):
        readme = " ".join(self.read("README.md").split())
        self.assertIn("JSX files keep fillers during cleanup", readme)
        self.assertIn("recognized JSX text-child spans", readme)
        self.assertIn("Recognized source names can still be denied", readme)
        self.assertIn("Markdown, HTML and YAML do not deny them", readme)

    def test_wu2_f261_f262_placeholder_table_orders_eligibility_and_limits(self):
        raw_readme = self.read("README.md")
        readme = " ".join(raw_readme.split())
        self.assertIn("Placeholder denial applies only to the comment forms in this table", readme)
        self.assertIn("Each candidate stands alone on its line", readme)
        self.assertIn("A bare ellipsis passes when its own comment has at least two spaces or tabs after", readme)
        self.assertIn("the previous nonblank line must be a comment", readme)
        self.assertIn("or when the previous nonblank line ends in a comma or starts with a `- `", readme)
        self.assertIn("accepted false negatives and false positives listed in the table above", readme)
        self.assertIn("The hook refuses a terminal bare `# ...` comment", readme)
        self.assertIn("unless one of those bare-ellipsis exceptions applies", readme)
        snip_row = next(line for line in raw_readme.splitlines() if "`snip` or `snipped`" in line)
        self.assertIn("shared line-position rule", snip_row)
        self.assertNotIn("alone on its line", snip_row)

    def test_wu2_f273_reference_names_phases_handlers_and_revision_evidence(self):
        reference = " ".join(self.read("docs/atlas/REFERENCE.md").split())
        self.assertIn("Five workflow phases", reference)
        self.assertIn("Seven registered handlers", reference)
        self.assertIn("`pre-bash`", reference)
        self.assertIn("`bash-failed`", reference)
        self.assertIn("Results of the checks for each repair batch", reference)
        self.assertIn("the `AUDIT-LOG.md` entry that cites each file names the commit", reference)
        self.assertNotIn("checks-E298.txt", reference)

    def test_wu2_f274_readme_limits_name_memory_fallback_and_watched_inputs(self):
        readme = " ".join(self.read("README.md").split())
        self.assertIn("parser raises `MemoryError`", readme)
        self.assertIn("ordinary meaning mismatch abandons cleanup", readme)
        self.assertIn("paths recorded through supported edit events", readme)
        self.assertIn("proof inputs changed since the previous Stop", readme)
        self.assertIn("proof inputs named directly by commands", readme)
        self.assertIn("up to 400 files", readme)
        self.assertIn("does not follow files that scripts or imports load", readme)
        self.assertIn("does not audit every Bash mutation", readme)

    def test_banned_words_absent_from_plugin_recipient_text(self):
        root = ROOT.parent.parent
        paths = [
            ROOT / "README.md",
            ROOT / ".sentinel" / "GOAL.md",
            *ROOT.glob("skills/**/*.md"),
            *ROOT.glob("commands/**/*.md"),
            *ROOT.glob("docs/**/*.md"),
            *root.glob("evals/code-sentinel-skills/*.md"),
        ]
        marketplace = json.loads((root / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        plugin = next(item for item in marketplace["plugins"] if item.get("name") == "code-sentinel-skills")
        sources = [(path, path.read_text(encoding="utf-8")) for path in paths]
        sources.append((Path(".claude-plugin/marketplace.json"), plugin["description"]))
        for catalog, marker, next_marker in (
            (root / "docs" / "SKILLS.md", "## `code-sentinel-skills`", "\n## "),
            (root / "docs" / "INDEX.md", "### `code-sentinel-skills`", "\n### "),
        ):
            text = catalog.read_text(encoding="utf-8")
            section = text.split(marker, 1)[1].split(next_marker, 1)[0]
            sources.append((catalog, section))
            sources.extend((catalog, line) for line in text.splitlines() if "code-sentinel-skills" in line)

        banned = (
            r"\bshould\b",
            r"\bshall\b",
            r"\bappropriate(?:ly|ness)?\b",
            r"\breasonable(?:ly|ness)?\b",
            r"\bproper(?:ly|ness)?\b",
            r"\badequate(?:ly|ness)?\b",
            r"\bensure(?:s|d|ing)?\b",
            r"\btry to\b",
            r"\btries to\b",
            r"\bas needed\b",
            r"\bif possible\b",
            r"\bgenerally\b",
            r"\btypically\b",
        )
        failures = []
        eval_root = root / "evals" / "code-sentinel-skills"
        for path, text in sources:
            for line_number, line in enumerate(text.splitlines(), 1):
                quoted_user_prompt = eval_root in path.parents and line.lstrip().startswith(">")
                if quoted_user_prompt:
                    continue
                for pattern in banned:
                    if re.search(pattern, line, re.IGNORECASE):
                        failures.append(f"{path}:{line_number}: {line.strip()}")
        self.assertEqual(failures, [])


class LiveSessionAudit(Project):
    """Defects that a real Claude Code 2.1.347 session showed and no simulated event could."""

    def start(self):
        return self.hook("session-start", source="startup")["hookSpecificOutput"]["additionalContext"]

    def test_untrusted_session_start_tells_claude_to_run_the_proofs_after_its_last_edit(self):
        self.goal("python3 check.py", trust=False)
        out = self.start()
        self.assertIn("code-sentinel does not run the project's proof commands in this session; you run them", out)
        self.assertIn("After your last code edit and before you finish, run each `verify:` command", out)
        self.assertIn("alone, unchanged, and in the foreground", out)
        self.assertIn("ask the user before you run it", out)
        self.assertIn("Only the user can trust the project", out)
        self.assertNotIn("Ship add().", out)  # an untrusted goal's text still stays out of the context
        self.assertNotIn("python3 check.py", out)

    def test_untrusted_session_start_with_no_proof_gives_no_run_instruction(self):
        self.goal(trust=False)
        out = self.start()
        self.assertNotIn("you run them", out)
        self.assertIn(sentinel.TRUST_HINT, out)
        self.assertIn("GOAL.md has no `verify:` line", out)

    def test_trusted_session_start_gives_no_run_instruction(self):
        self.goal("true")
        self.assertNotIn("you run them", self.start())

    def test_untrusted_stop_keeps_its_own_wording(self):
        self.goal("true", trust=False)
        self.write("a.py", "x = 1\n")
        reason = self.hook("stop")["reason"]
        self.assertIn("proof not run: `true`", reason)
        self.assertIn(sentinel.TRUST_HINT, reason)

    def test_language_card_ranks_below_the_user_request_and_the_file_style(self):
        pre, _ = self.write("a.py", "x = 1\n")
        card = pre["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Python guardrails, as advice: the user's request and the file's existing style come first", card)
        skill = (ROOT / "skills" / "language-guardrails" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("the user's request\n   and the file's existing style come first", skill)
        self.assertIn("the user's request and the file's existing style come first", sentinel.langs_markdown())

    def test_trust_commands_preapprove_exactly_the_command_they_run(self):
        for name in ("trust", "untrust"):
            with self.subTest(command=name):
                text = (ROOT / "commands" / f"{name}.md").read_text(encoding="utf-8")
                head, body = text.split("---\n", 2)[1:]
                allowed = re.search(r"^allowed-tools: Bash\((.+)\)$", head, re.MULTILINE)
                self.assertIsNotNone(allowed, "without it the user's command fails: `This command requires approval`")
                self.assertEqual(allowed.group(1), f'python3 "${{CLAUDE_PLUGIN_ROOT}}/lib/sentinel.py" {name}')
                self.assertIn(f"!`{allowed.group(1)}`", body)
                self.assertIn("disable-model-invocation: true", head)


class LanguageGeneratorAudit(unittest.TestCase):
    def test_duplicate_language_headings_get_github_slug_suffixes(self):
        sample = next(lang for lang in sentinel.LANGS.values() if lang["name"] == "C")
        repeated = {"first": sample, "second": sample, "third": sample}
        with mock.patch.object(sentinel, "LANGS", repeated):
            markdown = sentinel.langs_markdown()
        contents = markdown.split("## Contents\n\n", 1)[1].split("\n\n## C", 1)[0]
        destinations = re.findall(r"- \[C\]\(#([^)]+)\)", contents)
        self.assertEqual(destinations, ["c", "c-1", "c-2"])
        self.assertEqual(re.findall(r"(?m)^## C$", markdown), ["## C", "## C", "## C"])


class AtlasGeneratorAudit(unittest.TestCase):
    def test_file_count_labels_use_singular_and_plural(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".sentinel").mkdir()
            (root / ".sentinel" / "GOAL.md").write_text("# Example\n", encoding="utf-8")
            one = atlas.mindmap(root, [Path("config.toml")])
            two = atlas.mindmap(root, [Path("config.toml"), Path("other.toml")])
        self.assertRegex(one, r"(?m)^\s*TOML: 1 file$")
        self.assertRegex(two, r"(?m)^\s*TOML: 2 files$")


class SeventhAuditAtlas(ThirdAuditAtlas):
    def test_distinct_missing_targets_are_fast_and_bounded_for_check_and_refresh(self):
        self.run_atlas("init")
        page = self.cwd / "docs" / "atlas" / "PAGE.md"
        page.write_text("".join(f"[a](m{n}.md) " for n in range(40000)), encoding="utf-8")
        self.run_atlas("refresh")
        for command in ("check", "refresh"):
            began = time.monotonic()
            done = self.run_atlas(command)
            elapsed = time.monotonic() - began
            print(f"F-205 Atlas {command}: {elapsed:.3f}s; stderr lines={len(done.stderr.splitlines())}")
            self.assertLess(elapsed, 4, command)
            self.assertEqual(done.returncode, 1, done.stderr)
            self.assertLessEqual(len(done.stderr.splitlines()), 202, command)
            self.assertIn("and 39800 more problems", done.stderr)

    def test_dotdot_and_existing_symlinks_outside_the_project_still_fail(self):
        self.run_atlas("init")
        outside = self.cwd.parent / "outside"
        outside.mkdir()
        (outside / "target.md").write_text("outside\n", encoding="utf-8")
        (self.cwd / "docs" / "atlas" / "escape").symlink_to(outside, target_is_directory=True)
        page = self.cwd / "docs" / "atlas" / "PAGE.md"
        page.write_text("[symlink](escape/target.md)\n[parent](../../../outside/target.md)\n", encoding="utf-8")
        done = self.run_atlas("refresh")
        self.assertIn("leaves the project -> escape/target.md", done.stderr)
        self.assertIn("leaves the project -> ../../../outside/target.md", done.stderr)

    def mixed_symlink_parent_target(self, exists, twin=True):
        self.run_atlas("init")
        atlas = self.cwd / "docs" / "atlas"
        outside_dir = self.cwd.parent / "outside"
        outside_dir.mkdir()
        (atlas / "link").symlink_to(outside_dir, target_is_directory=True)
        if twin:
            (atlas / "outside.md").write_text("lexical in-project twin\n", encoding="utf-8")
        outside_file = self.cwd.parent / "outside.md"
        if exists:
            outside_file.write_text("resolved outside target\n", encoding="utf-8")
        elif outside_file.exists():
            outside_file.unlink()
        (atlas / "PAGE.md").write_text("[target](link/../outside.md)\n", encoding="utf-8")

        for command in ("check", "refresh"):
            done = self.run_atlas(command)
            self.assertEqual(done.returncode, 1, done.stderr)
            self.assertIn("leaves the project -> link/../outside.md", done.stderr)

    def test_existing_symlink_parent_step_target_leaves_the_project(self):
        self.mixed_symlink_parent_target(True)

    def test_missing_symlink_parent_step_target_leaves_the_project(self):
        self.mixed_symlink_parent_target(False)

    def test_missing_symlink_parent_step_without_a_lexical_twin_leaves_the_project(self):
        self.mixed_symlink_parent_target(False, twin=False)


if __name__ == "__main__":
    unittest.main()
