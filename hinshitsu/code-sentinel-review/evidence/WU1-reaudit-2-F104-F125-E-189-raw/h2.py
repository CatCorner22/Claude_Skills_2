from hx import *
import signal
p5 = P(); p5.env.pop("CLAUDE_PLUGIN_DATA"); p5.goal("false"); p5.write("a.py", "x = 1\n"); sp = [x for x in (p5.home / ".cache").rglob("s1.json") if "edits" in x.read_text()][0]; st = json.loads(sp.read_text()); st["verified"] = {"false": st["edits"]}; sp.write_text(json.dumps(st)); print("state file edited to say proven:", sdec(p5.stop()), "| pre-bash for a sed on it:", p5.prebash(f"sed -i s/x/y/ {sp}")[0], "| by glob:", p5.prebash("sed -i s/x/y/ ~/.cache/*/*/s1.json")[0])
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
