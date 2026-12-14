from hx import *
import signal
CLEAN = {"stdout": "", "stderr": "", "interrupted": False, "isImage": False}
def proof(resp, note, **extra):
    p = P(); p.goal("test -f ok.txt"); p.write("a.py", "x = 1\n"); p.bash("test -f ok.txt", resp, **extra); o = p.stop(); print(f"{note}: stop -> {'NOTHING (counted as proof)' if o is None else sdec(o)}")
print("== F-120 as written")
for k, v in [("code", 1), ("status", 1), ("success", False), ("killed", True), ("signal", "SIGKILL"), ("stderr", "boom\nExit code 2")]:
    proof({**CLEAN, k: v}, f"{k}={v!r}")
proof({"stdout": None}, '{"stdout": null}'); proof(CLEAN, "clean response (must count)")
print("== F-120 variations")
for k, v in [("exit", 1), ("rc", 2), ("status", "failed"), ("status", "error"), ("ok", False), ("failed", True), ("exitStatus", 1), ("exit_status", 1), ("timedout", True), ("timeout", True), ("cancelled", True), ("canceled", True), ("aborted", True), ("stderr", "exit code 2"), ("stderr", "Exit status 1"), ("stdout", "Exit code 1"), ("stderr", "Command failed with exit code 1"), ("stderr", "x\n  Exit code 1"), ("stdout", "Command timed out after 2m 0s"), ("stderr", "Error: command not found"), ("is_error", "false"), ("code", "0"), ("exitCode", 0), ("status", "success"), ("stdout", "all tests ran in the background thread\nOK"), ("stdout", "Command running in background with ID: bash_1"), ("stdout", "x\nCommand was moved to the background"), ("noOutputExpected", True), ("stdout", "The command is running in the background")]:
    proof({**CLEAN, k: v}, f"{k}={v!r}")
proof("ok", "response is a string"); proof(["ok"], "response is a list"); proof(None, "response null... (default clean used)"); proof({}, "response {}"); proof({"stdout": "", "error": None}, "error null"); proof(CLEAN, "run_in_background true", run_in_background=True)
proof({"output": "", "exitCode": 1}, "other shape, exitCode 1"); proof({"stdout": "", "tool_use_error": "x"}, "tool_use_error"); proof({"content": [{"type": "text", "text": "Exit code 1"}]}, "content list")
print("== F-121 as written")
p = P(); p.goal("false"); p.write("a.py", "x = 1\n"); print("stop 1:", sdec(p.stop()))
long = str(p.cwd / ("a" * 300 + ".py")); rc, out, err, dt = p.raw("post-edit", tool_name="Write", tool_input={"file_path": long, "content": "x = 1\n"}); print("post-edit, name of 300 letters: exit", rc, short(out, 200), err.strip()[-200:])
for i in (2, 3): rc, out, err, dt = p.raw("stop"); print(f"stop {i}: exit {rc} {short(out, 200)} {err.strip()[-200:]}")
print("== F-121 variations")
for bad in [str(p.cwd / "a\x00b.py"), str(p.cwd / ("d/" * 3000) / "x.py"), "/proc/1/mem.py", str(p.cwd / "a.py" / "b.py"), "\udcff.py", "/dev/null/x.js", str(p.cwd / ("é" * 200 + ".py")), "~nouser/x.py", ""]:
    p = P(); p.goal("false"); p.write("a.py", "x = 1\n")
    r = []
    for name in ("pre-edit", "post-edit"):
        try: rc, out, err, dt = p.raw(name, tool_name="Write", tool_input={"file_path": bad, "content": "x = 1\n"}); r.append(f"{name} exit {rc} {err.strip()[-110:]}")
        except Exception as e: r.append(f"{name}: harness could not send it ({type(e).__name__})")
    rc, out, err, dt = p.raw("stop"); print(ascii(bad[:40]), "|", " | ".join(r), "| stop exit", rc, sdec(json.loads(out)) if out.strip() else "NOTHING", err.strip()[-100:])
print("== F-122 as written")
def sig(s, cmd="sleep 30; touch MARK", hookname="stop", wait=2):
    p = P(); p.goal(cmd, trust=True); p.hook("session-start", source="startup"); p.write("a.py", "x = 1\n")
    h = subprocess.Popen([sys.executable, str(SENT), "hook", hookname], env=p.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    h.stdin.write(json.dumps({"session_id": "s1", "cwd": str(p.cwd)})); h.stdin.close(); time.sleep(wait)
    before = subprocess.run(["pgrep", "-af", str(p.cwd)[:0] + cmd.split(";")[0]], capture_output=True, text=True).stdout.strip()
    try: h.send_signal(s)
    except Exception as e: print(e)
    try: rc = h.wait(10)
    except subprocess.TimeoutExpired: rc = "still running after 10 s"
    time.sleep(0.5); after = subprocess.run(["pgrep", "-af", cmd.split(";")[0]], capture_output=True, text=True).stdout.strip()
    print(f"{signal.Signals(s).name} on `{cmd}`: hook exit {rc}; running before: {before.count(chr(10)) + bool(before)} line(s); after: {after or '(none running)'}")
    subprocess.run(["pkill", "-f", cmd.split(";")[0]])
sig(signal.SIGHUP)
print("== F-122 variations")
for s in (signal.SIGQUIT, signal.SIGTERM, signal.SIGINT, signal.SIGUSR1, signal.SIGUSR2, signal.SIGPIPE, signal.SIGALRM, signal.SIGXCPU, signal.SIGABRT): sig(s, cmd=f"sleep 3{int(s) % 10}; touch MARK")
sig(signal.SIGHUP, cmd="(setsid sleep 41 &) ; sleep 42")
sig(signal.SIGHUP, cmd="trap '' HUP TERM; sleep 43")
print("== F-123 as written")
def yml(name, text, n=2):
    for _ in range(n):
        p = P(); (p.cwd / name).write_text(text); rc, out, err, dt = p.raw("post-edit", tool_name="Write", tool_input={"file_path": str(p.cwd / name), "content": text}); print(f"{name} {len(text.encode())} bytes: exit={rc} {dt:.1f}s out={short(out, 260)} err={err.strip()[-120:]!r}")
yml("u5.yaml", "- a: 1\n" * 284000)
print("== F-123 variations")
yml("v1.yaml", "- a: 1\n" * 71000, 1); yml("v2.yml", "a: [" * 100000 + "\n", 1); yml("v3.yaml", "&a " * 160000 + "\n", 1); yml("v4.yaml", "a: &a [x]\n" + "b: [*a, *a, *a, *a, *a, *a]\n" * 17000, 1); yml("v5.yaml", "- {a: 1, b: [1, 2, 3], c: {d: e}}\n" * 15000, 1); yml("v6.yaml", "? " * 240000 + "\n", 1); yml("v7.yaml", "- " * 249000 + "\n", 1); yml("v8.yaml", "a: 1\n\tb: 2\n" + "c: 3\n" * 120000, 1); yml("v9.json", "[" * 400000, 1); yml("v10.toml", "a = [" * 200000 + "\n", 1); yml("v11.json", '{"a": 1, ' * 10 + '"b": [' + "1, " * 1500000 + "1]}\n", 1); yml("v12.toml", "[a]\nb = 1\n" * 150000, 1); yml("v13.py", "x = [\n" + "    1,\n" * 600000 + "]\n", 1); yml("v14.sh", "echo 1\n" * 600000, 1); yml("v15.js", "let a = 1;\n" * 400000, 1); yml("v16.py", "(" * 100000 + "\n", 1); yml("v17.yaml", "a:\n" + "".join(" " * (i % 500 + 1) + "b:\n" for i in range(60000)), 1)
