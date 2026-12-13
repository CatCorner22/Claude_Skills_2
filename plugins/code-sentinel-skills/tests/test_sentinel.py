#!/usr/bin/env python3
"""Contract tests: feed each hook the JSON Claude Code sends and check what comes back.

Run: python3 tests/test_sentinel.py
"""
import importlib.util
import json
import os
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
HOOKS_JSON = json.loads((ROOT / "hooks" / "hooks.json").read_text())


class Project(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self.tmp.name) / "proj"
        self.cwd.mkdir()
        self.env = {**os.environ, "CLAUDE_PLUGIN_DATA": str(Path(self.tmp.name) / "data"),
                    "CLAUDE_PROJECT_DIR": str(self.cwd), "HOME": str(Path(self.tmp.name) / "home")}
        self.env.pop("SENTINEL_OFF", None)

    def tearDown(self):
        self.tmp.cleanup()

    def hook(self, name, **event):
        done = subprocess.run([sys.executable, str(SENTINEL), "hook", name], env=self.env, text=True,
                              input=json.dumps({"session_id": "s1", "cwd": str(self.cwd), **event}),
                              capture_output=True, check=False)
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

    def goal(self, *cmds, trust=True):
        """Write the goal file. By default also do what the user's trust command does."""
        (self.cwd / ".sentinel").mkdir(exist_ok=True)
        (self.cwd / ".sentinel" / "GOAL.md").write_text(
            "# Goal\nShip add().\n## Proof\n" + "".join(f"- verify: `{c}`\n" for c in cmds), encoding="utf-8")
        if trust:
            self.cli("trust", str(self.cwd))

    def cli(self, *args):
        done = subprocess.run([sys.executable, str(SENTINEL), *args], env=self.env, text=True,
                              capture_output=True, check=True)
        return done.stdout

    def bash(self, command, **response):
        """Simulate the event Claude Code sends after a Bash command that exited 0."""
        return self.hook("post-bash", tool_name="Bash", tool_input={"command": command}, tool_response={
            "stdout": "", "stderr": "", "interrupted": False, "isImage": False, **response})

    def raw(self, name, stdin):
        return subprocess.run([sys.executable, str(SENTINEL), "hook", name], env=self.env, text=True,
                              input=stdin, capture_output=True, check=False)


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
        for bad in ("k = 'AKIA" + "ABCDEFGHIJKLMNOP'\n", "def f():\n    # ... rest of the code here\n",
                    "<<<<<<< HEAD\nx = 1\n", "x = '\u202e'\n", "// existing code unchanged\n",
                    "x = 1\n# ... existing imports ...\n", "/* remaining methods omitted */\n"):
            with self.subTest(bad=bad):
                pre, _ = self.write("b.py", bad, expect_deny=True)
                self.assertIn("Blocked before write", pre["hookSpecificOutput"]["permissionDecisionReason"])
        self.assertFalse((self.cwd / "b.py").exists())

    def test_honest_comments_pass(self):
        self.write("c.py", "# The rest of this module handles retries.\nx = [...]\n"
                           "# Existing code paths stay unchanged when the flag is off.\n"
                           "# The remaining logic here runs once per file, then exits.\n"
                           "KEY = 'AKIAIOSFODNN7EXAMPLE'\n")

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
            "rust": "fn f<'a>(x: &'a str) {\n    let s = \"it's  \n  more\";\n    let r = r#\"a \"b  \n\"#;\n}\n",
            "cpp": "auto s = R\"x(a \"  \n)x\";\n",
            "sql": "CREATE FUNCTION f() AS $$\n  x  \n$$;\n",
            "powershell": "$a = @\"\n say \"hi\"  \n\"@\n",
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
        self.assertEqual(whole('na\u200bme = "x\u200by"  \n', "python"), 'name = "x\u200by"\n')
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
        self.hook("post-bash", tool_name="Bash", tool_input={"command": "python3 check.py", "run_in_background": True},
                  tool_response={"stdout": "", "interrupted": False})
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
        self.assertIsNone(self.hook("pre-bash", tool_name="Bash", tool_input={"command": "ls"}))

    def test_config_cannot_switch_the_gate_off(self):
        self.goal("false")
        (self.cwd / ".sentinel" / "config.json").write_text(
            '{"max_blocks": 0, "verify_timeout": "x", "autoformat": 1, "fix_chars": null}')
        self.write("a.py", "x = 1  \n")
        self.assertEqual((self.cwd / "a.py").read_text(), "x = 1\n")
        self.assertEqual(self.hook("stop", stop_hook_active=True)["decision"], "block")
        (self.cwd / ".sentinel" / "config.json").write_text("[1]")
        self.assertEqual(self.hook("stop")["decision"], "block")


class PostEdit(Project):
    def test_blocks_on_syntax_error_then_clears(self):
        for name, bad, good in (("a.py", "def f(:\n", "def f():\n    return 1\n"), ("a.json", "{,}\n", "{}\n"),
                                ("a.toml", "a = \n", "a = 1\n"), ("a.sh", "if true; then\n", "true\n")):
            with self.subTest(name=name):
                _, post = self.write(name, bad)
                self.assertEqual(post["decision"], "block")
                self.assertIn(name, post["reason"])
                _, post = self.write(name, good)
                self.assertIsNone(post)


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
        self.write("check.py", "raise SystemExit(0)\n")
        self.assertIsNone(self.hook("stop"))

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
        with mock.patch.dict(os.environ, {"HOME": self.env["HOME"]}), \
                mock.patch.object(sentinel, "deadline", began + 7):
            out = sentinel.stop({}, str(self.cwd), state, dict(sentinel.DEFAULTS))
        self.assertLess(time.monotonic() - began, 12)
        self.assertEqual(out["decision"], "block")
        self.assertIn("timed out", out["reason"])
        self.assertIn("ran out of time before it could run: `sleep 31`", out["reason"])
        for name, seconds in sentinel.BUDGET.items():  # each budget is below its timeout in hooks.json
            limit = [h["timeout"] for groups in HOOKS_JSON["hooks"].values() for group in groups
                     for h in group["hooks"] if h["command"].endswith(f"hook {name}")]
            self.assertTrue(limit and all(seconds < t for t in limit), name)
        self.assertLessEqual(sentinel.BUDGET["stop"], limit[0] - 30)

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
        subprocess.run([sys.executable, str(ATLAS), "init", str(self.cwd)], check=True, capture_output=True)
        self.write("a.py", "x = 1\n")
        self.assertIsNone(self.hook("stop"))
        self.assertIn("Python: 1 files", (self.cwd / "docs/atlas/MINDMAP.md").read_text())
        with open(self.cwd / "docs/atlas/REFERENCE.md", "a") as ref:
            ref.write("[gone](missing.md)\n")
        self.assertIn("broken link", self.hook("stop")["reason"])


class SessionStart(Project):
    def test_reinjects_goal_and_open_findings(self):
        out = self.hook("session-start", source="startup")["hookSpecificOutput"]["additionalContext"]
        self.assertIn("No .sentinel/GOAL.md", out)
        self.goal("true")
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
        event = {"session_id": "s1", "cwd": str(self.cwd), "tool_name": "Write"}
        procs = [subprocess.Popen([sys.executable, str(SENTINEL), "hook", "post-edit"], env=self.env, text=True,
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                 for _ in range(40)]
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
        done = subprocess.run([sys.executable, str(SENTINEL), "hook", "stop"], input="not json",
                              env=self.env, text=True, capture_output=True, check=False)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout, "")

    def test_only_new_lint_findings_count(self):
        self.assertEqual(sentinel.normal("a.py:3:1: F401 unused"), sentinel.normal("a.py:9:5: F401 unused"))

    def test_string_data_keeps_its_characters(self):
        text = 'a\u00a0= 1\nb = "x\u00a0y\u200dz"\n'
        self.assertEqual(whole(text, "python"), 'a = 1\nb = "x\u00a0y\u200dz"\n')
        self.assertEqual(whole(text, "markdown"), text)

    def test_baseline_excuses_one_copy_and_never_hides_new_findings(self):
        real = sentinel.check_file
        old = [f"a.py:{n}:1: E{n} old" for n in range(20)]
        try:
            lint = [*old, "a.py:30:1: E0 old", "a.py:31:1: N1 new"]
            sentinel.check_file = lambda *a, **k: {"syntax": [], "lint": lint}
            found = sentinel.new_findings("a.py", ".", [sentinel.normal(ln) for ln in old])
        finally:
            sentinel.check_file = real
        self.assertEqual(found, ["a.py:30:1: E0 old", "a.py:31:1: N1 new"])

    def test_bom_is_valid_and_tool_footers_are_not_findings(self):
        (self.cwd / "b.py").write_bytes(b'\xef\xbb\xbf"""Doc."""\n')
        self.assertEqual(sentinel.check_file(str(self.cwd / "b.py"), str(self.cwd))["syntax"], [])
        (self.cwd / "b.json").write_bytes(b'\xef\xbb\xbf{}\n')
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
        self.assertTrue(all(c.get("when") for lang in sentinel.LANGS.values() for c in lang["checks"]
                            if c.get("cmd", [""])[0] in ("eslint", "stylelint", "yamllint", "sqlfluff")))
        (self.cwd / "a.jsx").write_text("const a = <b/>;\n")
        self.assertEqual(sentinel.check_file(str(self.cwd / "a.jsx"), str(self.cwd)), {"syntax": [], "lint": []})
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
        names = [h["command"].split()[-1] for groups in hooks.values() for g in groups for h in g["hooks"]]
        self.assertEqual(sorted(names), sorted(sentinel.HOOKS))


class Atlas(Project):
    def run_atlas(self, cmd):
        return subprocess.run([sys.executable, str(ATLAS), cmd, str(self.cwd)], capture_output=True, text=True,
                              check=False)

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
            ref.write("![Home page](assets/home.png)\nSee https://example.com/a.[^src]\n\n"
                      "[^src]: Example, https://example.com/a\n```\n[fake](nope.md) [^nope]\n```\n")
        self.assertEqual(self.run_atlas("refresh").returncode, 0)
        index = (atlas / "INDEX.md").read_text()
        for want in ("Home page", "unused | not referenced yet", "<https://example.com/a>", "`[^src]`",
                     "Screenshots and images (2)"):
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

    def test_check_flags_stale_and_undefined(self):
        self.run_atlas("init")
        with open(self.cwd / "docs/atlas/REFERENCE.md", "a") as ref:
            ref.write("Claim.[^missing]\n")
        done = self.run_atlas("check")
        self.assertEqual(done.returncode, 1)
        self.assertIn("[^missing] is used but never defined", done.stderr)
        self.assertIn("stale", done.stderr)


if __name__ == "__main__":
    unittest.main()
