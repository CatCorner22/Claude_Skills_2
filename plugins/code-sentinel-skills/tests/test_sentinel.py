#!/usr/bin/env python3
"""Contract tests: feed each hook the JSON Claude Code sends and check what comes back.

Run: python3 tests/test_sentinel.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SENTINEL = ROOT / "lib" / "sentinel.py"
ATLAS = ROOT / "skills" / "project-atlas" / "scripts" / "atlas.py"
sys.path.insert(0, str(ROOT / "lib"))
import sentinel  # noqa: E402


class Project(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self.tmp.name) / "proj"
        self.cwd.mkdir()
        self.env = {**os.environ, "CLAUDE_PLUGIN_DATA": str(Path(self.tmp.name) / "data"),
                    "CLAUDE_PROJECT_DIR": str(self.cwd)}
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

    def goal(self, *cmds):
        (self.cwd / ".sentinel").mkdir(exist_ok=True)
        (self.cwd / ".sentinel" / "GOAL.md").write_text(
            "# Goal\nShip add().\n## Proof\n" + "".join(f"- verify: `{c}`\n" for c in cmds), encoding="utf-8")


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
        self.hook("post-bash", tool_name="Bash", tool_input={"command": "python3  check.py"})
        (self.cwd / "check.py").write_text("raise SystemExit(1)\n")  # would fail if re-run
        self.assertIsNone(self.hook("stop"))
        self.write("other.py", "x = 1\n")
        self.assertEqual(self.hook("stop")["decision"], "block")

    def test_other_bash_commands_do_not_prove_or_keep_proof(self):
        self.goal("python3 check.py")
        self.write("check.py", "raise SystemExit(1)\n")
        self.hook("post-bash", tool_name="Bash", tool_input={"command": "python3 check.py --list"})
        self.assertEqual(self.hook("stop")["decision"], "block")
        (self.cwd / "check.py").write_text("raise SystemExit(0)\n")
        self.hook("post-bash", tool_name="Bash", tool_input={"command": "python3 check.py"})
        self.hook("post-bash", tool_name="Bash", tool_input={"command": "sed -i s/0/1/ check.py"})
        (self.cwd / "check.py").write_text("raise SystemExit(1)\n")
        self.assertEqual(self.hook("stop")["decision"], "block")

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
    def test_crash_fails_open(self):
        done = subprocess.run([sys.executable, str(SENTINEL), "hook", "stop"], input="not json",
                              env=self.env, text=True, capture_output=True, check=False)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout, "")

    def test_only_new_lint_findings_count(self):
        self.assertEqual(sentinel.normal("a.py:3:1: F401 unused"), sentinel.normal("a.py:9:5: F401 unused"))

    def test_string_data_keeps_its_characters(self):
        text = 'a\u00a0= 1\nb = "x\u00a0y\u200dz"\n'
        self.assertEqual(sentinel.fix_chars(text, str(self.cwd / "a.py"), True)[0], 'a = 1\nb = "x\u00a0y\u200dz"\n')
        self.assertEqual(sentinel.fix_chars(text, str(self.cwd / "a.md"), True)[0], text)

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
