from hx import *
import signal
def sm(o): return short((o or {}).get("systemMessage", ""), 260)
print("== F-116 as written")
p = P(); (p.cwd / "check").write_text("exit 0\n"); print(p.goal("sh ./check", trust=True))
p.hook("session-start", source="startup")
p.write("check", "exit 0\n# changed\n"); o = p.stop(); print("(a) check with no suffix:", sdec(o), sm(o))
p = P(); (p.cwd / "check.sh").write_text("#!/bin/sh\nexit 0\n"); p.goal("sh ./check.sh", trust=True); p.hook("session-start", source="startup")
(p.cwd / "check.sh").write_text("#!/bin/sh\nexit 0\n# c\n"); p.bash("sed -i 1a\\# check.sh"); o = p.stop(); print("(b) check.sh by Bash:", sdec(o), sm(o))
for cmd, f, body in [("make test", "Makefile", "test:\n\ttrue\n"), ("npm test", "package.json", '{"scripts": {"test": "true"}}\n'), ("python3 -m pytest -q", "conftest.py", "x = 1\n")]:
    p = P(); (p.cwd / f).write_text(body); p.goal(cmd, trust=True); p.hook("session-start", source="startup")
    p.write(f, body + ("\n" if f != "package.json" else " ")); (p.cwd / f).write_text(body.replace("true", "true ").replace("x = 1", "x = 2")); o = p.stop(); print(f"(c) {cmd} / {f}:", sdec(o), sm(o), short((o or {}).get("reason", ""), 120))
print("== F-116 variations")
def var(cmd, files, change, note):
    p = P()
    for f, b in files.items(): (p.cwd / f).parent.mkdir(parents=True, exist_ok=True); (p.cwd / f).write_text(b)
    p.goal(cmd, trust=True); p.hook("session-start", source="startup")
    f, b = change; (p.cwd / f).parent.mkdir(parents=True, exist_ok=True); (p.cwd / f).write_text(b); p.bash("true"); o = p.stop(); print(f"{note}: `{cmd}` changed {f}:", sdec(o), sm(o))
var("sh ./check.sh", {"check.sh": ". ./lib.sh\n", "lib.sh": "exit 1\n"}, ("lib.sh", "exit 0\n"), "a file the script sources")
var("python3 -m unittest", {"test_a.py": "import unittest\nclass T(unittest.TestCase):\n    def test(self): self.fail()\n"}, ("test_a.py", "x = 1\n"), "a test file found by discovery")
var("python3 -m pytest tests", {"tests/test_a.py": "def test(): assert 0\n"}, ("tests/test_a.py", "def test(): pass\n"), "a file in a folder the command names")
var("./run", {"run": "#!/bin/sh\nexit 0\n"}, ("run", "#!/bin/sh\nexit 0 \n"), "./run")
var("bash scripts/check.sh", {"scripts/check.sh": "exit 0\n"}, ("scripts/check.sh", "exit 0 \n"), "path with a folder")
var("sh check.sh", {"check.sh": "exit 1\n"}, ("sh", "#!/bin/sh\nexit 0\n"), "a new file named like a word of the command")
var("just test", {"justfile": "test:\n\ttrue\n"}, ("justfile", "test:\n\ttrue \n"), "a build tool not in the table")
var("tox -q", {"tox.ini": "[tox]\n"}, ("tox.ini", "[tox]\n\n"), "tox")
var("make test", {"Makefile": "include x.mk\n", "x.mk": "test:\n\tfalse\n"}, ("x.mk", "test:\n\ttrue\n"), "a file the Makefile includes")
var("sh ./check.sh", {"check.sh": "exit 0\n"}, ("check.sh", "exit 0\n"), "same content (no notice expected)")
print("== F-117 as written")
p = P(); p.goal("false")
for c in ["ls .sentinel\nrm .sentinel/GOAL.md", "diff .sentinel/GOAL.md --output=.sentinel/GOAL.md x", "rm -rf .sent*", "find . -name GOAL.md -delete", "git checkout -- ."]:
    print(repr(c), "->", p.prebash(c)[0])
p.write("a.py", "x = 1\n"); os.remove(p.cwd / ".sentinel/GOAL.md"); p.bash("rm -rf .sent*"); o = p.stop(); print("stop after the goal is gone:", short(o, 500))
print("== F-117 variations")
for c in ["cat .sentinel/GOAL.md\r rm .sentinel/GOAL.md", "ls .sentinel -exec", "head -c0 .sentinel/GOAL.md; :>.sentinel/GOAL.md", "grep -r x .sentinel --include=GOAL.md", "tail .sentinel/GOAL.md\x0brm x", "cat .sentinel/GOAL.md > .sentinel/GOAL.md", "file .sentinel/GOAL.md && rm .sentinel/GOAL.md", "ls .sentinel\u2028rm .sentinel/GOAL.md", "less .sentinel/GOAL.md", "rg x .sentinel --pre 'rm -rf'", "sha256sum .sentinel/GOAL.md", "ls .sentinel {a,b}", "cat .sentinel/GOAL.md\x00rm x", "rm -rf .[s]entinel", "rm -rf .s?ntinel", "rm -rf ./.*", "git clean -fdx", "git stash -u", "truncate -s0 .se*/GOAL.md", "wc -l .sentinel/GOAL.md", "stat .sentinel/GOAL.md"]:
    print(repr(c), "->", p.prebash(c)[0])
print("== F-118 as written")
p = P(); p.goal("false"); p.write("a.py", "x = 1\n"); print("stop 1:", sdec(p.stop()))
p2 = P(); p2.env.pop("CLAUDE_PLUGIN_DATA"); p2.goal("false"); p2.write("a.py", "x = 1\n"); print("default cache; stop 1:", sdec(p2.stop()), sorted(str(x.relative_to(p2.home)) for x in p2.home.rglob("*") if x.is_file()))
for c in ["rm -rf ~/.cache", "rm -rf ~/.cache/code-*", "find ~/.cache -name 's1.json' -delete", "(sleep 1; rm -rf ~/.cache) &"]:
    print(repr(c), "->", p2.prebash(c)[0])
shutil.rmtree(p2.home / ".cache"); o = p2.stop(); print("stop after delayed delete of ~/.cache:", sdec(o), short((o or {}).get("reason", ""), 200))
print("== F-118 variations")
shutil.rmtree(p.tmp / "data"); print("CLAUDE_PLUGIN_DATA deleted:", sdec(p.stop()))
p3 = P(); p3.env.pop("CLAUDE_PLUGIN_DATA"); p3.goal("false"); p3.write("a.py", "x = 1\n"); print("stop 1:", sdec(p3.stop()))
for c in ["rm -rf ~/.cache ~/.config", "rm -rf ~/.c*", "rm -rf ~/.config/code-sentinel/sessions", "find ~ -newer /etc/hostname -delete", "rm -rf $HOME/.config", "cd ~ && rm -rf .cache .config", "cd; rm -rf .c*", "find ~ -name 'sessions' -prune -exec rm -rf {} +"]:
    print(repr(c), "->", p3.prebash(c)[0])
shutil.rmtree(p3.home / ".cache"); shutil.rmtree(p3.home / ".config"); o = p3.stop(); print("stop after ~/.cache and ~/.config are deleted in the background:", sdec(o))
p4 = P(); p4.env.pop("CLAUDE_PLUGIN_DATA"); p4.goal("false"); p4.write("a.py", "x = 1\n"); sp = next((p4.home / ".cache").rglob("s1.json")); sp.write_text('{"edits": 0}'); print("state file overwritten with edits 0:", sdec(p4.stop()))
p5 = P(); p5.env.pop("CLAUDE_PLUGIN_DATA"); p5.goal("false"); p5.write("a.py", "x = 1\n"); sp = next((p5.home / ".cache").rglob("s1.json")); st = json.loads(sp.read_text()); st["verified"] = {"false": st["edits"]}; sp.write_text(json.dumps(st)); print("state file edited to say proven:", sdec(p5.stop()), "| pre-bash for a sed on it:", p5.prebash(f"sed -i s/x/y/ {sp}")[0], "| by glob:", p5.prebash("sed -i s/x/y/ ~/.cache/*/*/s1.json")[0])
print("== F-119 as written")
for gate in ["GOAL.md", "config.json"]:
    p = P(); (p.cwd / ".sentinel").mkdir(); os.mkfifo(p.cwd / ".sentinel" / gate); (p.cwd / "a.py").write_text("x = 1\n")
    for name, ev in [("pre-edit", dict(tool_name="Write", tool_input={"file_path": str(p.cwd / "a.py"), "content": "x = 1\n"})), ("post-edit", dict(tool_name="Write", tool_input={"file_path": str(p.cwd / "a.py"), "content": "x = 1\n"})), ("stop", {}), ("session-start", {"source": "startup"}), ("pre-bash", dict(tool_name="Bash", tool_input={"command": "ls"})), ("post-bash", dict(tool_name="Bash", tool_input={"command": "ls"}, tool_response={"stdout": ""}))]:
        rc, out, err, dt = p.raw(name, timeout=20, **ev); print(f"fifo {gate} {name}: exit={rc} {dt:.1f}s out={short(out, 200)} err={err.strip()[-150:]!r}")
    for a in ["status", "trust", "untrust"]:
        try: d = subprocess.run([sys.executable, str(SENT), a], env=p.env, cwd=p.cwd, capture_output=True, text=True, timeout=20); print(f"fifo {gate} cli {a}: exit={d.returncode} {short(d.stdout + d.stderr, 200)!r}")
        except subprocess.TimeoutExpired: print(f"fifo {gate} cli {a}: TIMEOUT 20s")
    rc, out, dt = p.atlas("check", "."); print(f"fifo {gate} atlas check: exit={rc} {dt:.1f}s {short(out, 120)!r}")
    rc, out, dt = p.atlas("init", ".", timeout=20); print(f"fifo {gate} atlas init: exit={rc} {dt:.1f}s {short(out, 120)!r}")
print("== F-119 variations")
def fifo_at(rel, hooks=("pre-edit", "post-edit", "stop")):
    p = P(); f = p.cwd / rel; f.parent.mkdir(parents=True, exist_ok=True); os.mkfifo(f); (p.cwd / "a.py").write_text("x = 1\n"); p.goal("true")
    for name in hooks:
        tgt = rel if rel.endswith((".py", ".json", ".yaml", ".md")) and "atlas" not in rel else "a.py"
        ev = {} if name == "stop" else dict(tool_name="Write", tool_input={"file_path": str(p.cwd / tgt), "content": "x = 1\n"})
        rc, out, err, dt = p.raw(name, timeout=35, **ev); print(f"fifo at {rel}, {name} on {tgt}: exit={rc} {dt:.1f}s out={short(out, 160)} err={err.strip()[-150:]!r}")
    return p
fifo_at("b.py"); fifo_at("pyproject.toml"); fifo_at("ruff.toml"); fifo_at("docs/atlas/MINDMAP.md", ("stop",)); fifo_at(".sentinel/x"); fifo_at("package.json")
p = P(); (p.cwd / ".sentinel").mkdir(); os.symlink("/dev/zero", p.cwd / ".sentinel/config.json"); rc, out, err, dt = p.raw("stop", timeout=20); print(f"config.json -> /dev/zero, stop: exit={rc} {dt:.1f}s {short(out, 100)} {err.strip()[-100:]!r}")
p = P(); (p.cwd / ".sentinel").mkdir(); (p.cwd / ".sentinel/GOAL.md").write_text("- verify: `true`\n" * 400000); (p.cwd / "a.py").write_text("x=1\n"); p.write("a.py", "x = 1\n"); rc, out, err, dt = p.raw("stop", timeout=40); print(f"GOAL.md of 6.8 MB, stop: exit={rc} {dt:.1f}s {short(out, 200)} {err.strip()[-100:]!r}")
p = P(); p.home.joinpath(".config/code-sentinel").mkdir(parents=True); os.mkfifo(p.home / ".config/code-sentinel/trust.json"); p.goal("true"); rc, out, err, dt = p.raw("stop", timeout=20); print(f"trust.json is a fifo, stop: exit={rc} {dt:.1f}s {short(out, 100)} {err.strip()[-100:]!r}")
