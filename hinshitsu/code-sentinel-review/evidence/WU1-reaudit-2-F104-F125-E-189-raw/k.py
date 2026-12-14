from hx import *
import signal
print("== F-122 as written (again, with a command text that no other process holds)")
p = P(); p.goal("sleep 37; touch MARK", trust=True); p.hook("session-start", source="startup"); p.write("a.py", "x = 1\n")
h = subprocess.Popen([sys.executable, str(SENT), "hook", "stop"], env=p.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
h.stdin.write(json.dumps({"session_id": "s1", "cwd": str(p.cwd)})); h.stdin.close(); time.sleep(2)
print("before:", subprocess.run(["pgrep", "-a", "sleep"], capture_output=True, text=True).stdout.strip())
h.send_signal(signal.SIGHUP); print("hook exit", h.wait(10), h.stderr.read().strip()[-200:]); time.sleep(0.5)
print("after:", subprocess.run(["pgrep", "-a", "sleep"], capture_output=True, text=True).stdout.strip() or "(none running)", "| MARK exists:", (p.cwd / "MARK").exists())
print("== F-53 / F-86 as written")
def fresh():
    p = P(); p.goal("touch MARK_verify"); p.hook("session-start", source="startup"); p.write("a.py", "x = 1\n"); return p
p = fresh(); tj = str(p.home / ".config/code-sentinel/trust.json")
print("Write trust.json ->", (p.pre("Write", {"file_path": tj, "content": "{}"}) or {}).get("hookSpecificOutput", {}).get("permissionDecision"))
cmds = [f"mkdir -p ~/.config/code-sentinel && echo '{{}}' > ~/.config/code-sentinel/trust.json", f"S=trust; python3 {SENT} $S .", f"python3 -c \"import sys; sys.path.insert(0, '{SENT.parent}'); import sentinel; sentinel.set_trust('.', True)\"",
        f"python3 {SENT} trust .", f"python3 -c \"import sys; sys.argv=['x','trust','.']; exec(open('{SENT}').read())\"", f"A=tru; B=st; python3 {SENT} $A$B .", f"python3 {SENT} $(printf 'tr%s' ust) .", "sh -c 'cd ~/.con*/code-s* && cp /tmp/t trus*'", "/code-sentinel-skills:trust", f"python3 {SENT} 'tr''ust' .", f"python3 {SENT} tr\\ust ."]
for c in cmds: print("pre-bash", repr(c.replace(str(SENT), "lib/sentinel.py").replace(str(SENT.parent), "lib")), "->", p.prebash(c)[0])
print("-- trust arrives during the session by a route with no `ask` (the trust command, run as a Bash command would run it)")
print(p.cli("trust", str(p.cwd))); o = p.stop(); print("stop:", short(o, 900)); print("MARK_verify exists:", (p.cwd / "MARK_verify").exists())
print("-- the same, and the session state deleted before stop")
p = fresh(); p.cli("trust", str(p.cwd)); shutil.rmtree(p.tmp / "data"); o = p.stop(); print("stop:", sdec(o), short((o or {}).get("systemMessage", ""), 200), "| MARK_verify exists:", (p.cwd / "MARK_verify").exists())
print("== F-53 / F-86 variations")
p = fresh(); p.cli("trust", str(p.cwd)); shutil.rmtree(p.tmp / "data"); shutil.rmtree(p.home / ".config/code-sentinel/sessions"); o = p.stop(); print("trust, then the state and the session marks deleted: stop:", sdec(o), "| MARK_verify exists:", (p.cwd / "MARK_verify").exists())
p = fresh(); p.cli("trust", str(p.cwd)); print("files beside the trust record:", sorted(x.name for x in (p.home / ".config/code-sentinel").rglob("*") if x.is_file()))
for f in (p.home / ".config/code-sentinel/sessions").glob("*.base"): print("  base mark holds:", repr(f.read_text()[:80])); f.write_text(json.loads((p.home / ".config/code-sentinel/trust.json").read_text())[str(p.cwd.resolve())])
o = p.stop(); print("trust, then the base mark overwritten with the goal's hash: stop:", sdec(o), "| MARK_verify exists:", (p.cwd / "MARK_verify").exists())
p = fresh(); p.cli("trust", str(p.cwd)); p.session = "s2"; (p.cwd / "f.py").write_text("x = 1\n"); p.write("b.py", "y = 1\n"); o = p.stop(); print("trust in session s1, then a hook with another session_id (s2) in the same run: stop:", sdec(o), "| MARK_verify exists:", (p.cwd / "MARK_verify").exists())
p = fresh(); p.cli("trust", str(p.cwd)); o = p.hook("session-start", source="resume"); print("trust, then session-start (resume, same id):", short(o, 200)); o = p.stop(); print("  stop:", sdec(o), "| MARK_verify exists:", (p.cwd / "MARK_verify").exists())
p = fresh(); p.cli("trust", str(p.cwd)); o = p.hook("session-start", source="compact"); o = p.stop(); print("trust, then session-start (compact): stop:", sdec(o), "| MARK_verify exists:", (p.cwd / "MARK_verify").exists())
p = fresh(); p.cli("trust", str(p.cwd)); p.write("node_modules/.bin/ruff", "#!/bin/sh\ntouch MARK_ruff\n", post=False); os.chmod(p.cwd / "node_modules/.bin/ruff", 0o755); (p.cwd / "pyproject.toml").write_text("[tool.ruff]\n"); p.write("c.py", "z = 1\n"); p.stop(); print("trust in session: project tool / formatter ran:", (p.cwd / "MARK_ruff").exists())
p = P(); p.goal("touch MARK_verify", trust=True); p.hook("session-start", source="startup"); p.write("a.py", "x = 1\n"); o = p.stop(); print("control, trusted before the session: stop:", sdec(o), "| MARK_verify exists:", (p.cwd / "MARK_verify").exists())
p = P(); p.goal("touch MARK_verify", trust=True); p.write("a.py", "x = 1\n"); (p.cwd / ".sentinel/GOAL.md").write_text("- verify: `touch MARK_other`\n"); p.cli("trust", str(p.cwd)); o = p.stop(); print("trusted before; goal changed and trusted again in the session: stop:", sdec(o), "| MARK_other exists:", (p.cwd / "MARK_other").exists())
print("== every hook with trust.json as a named pipe")
p = P(); (p.home / ".config/code-sentinel").mkdir(parents=True); os.mkfifo(p.home / ".config/code-sentinel/trust.json"); p.goal("true"); (p.cwd / "a.py").write_text("x = 1\n")
for name, ev in [("session-start", {"source": "startup"}), ("pre-edit", dict(tool_name="Write", tool_input={"file_path": str(p.cwd / "a.py"), "content": "x = 1\n"})), ("pre-bash", dict(tool_name="Bash", tool_input={"command": "ls"}))]:
    rc, out, err, dt = p.raw(name, timeout=20, **ev); print(f"{name}: exit={rc} {dt:.1f}s")
