import json, os, subprocess, sys, tempfile, time, shutil
from pathlib import Path
PLUG = Path(os.environ.get("PLUG", "/home/ubuntu/repos/cs-audit/scratch/rev/plugins/code-sentinel-skills"))
SENT = PLUG / "lib" / "sentinel.py"
ATLAS = PLUG / "skills" / "project-atlas" / "scripts" / "atlas.py"

class P:
    def __init__(self, session="s1"):
        self.tmp = Path(tempfile.mkdtemp(prefix="cs_"))
        self.cwd = self.tmp / "proj"; self.cwd.mkdir()
        self.home = self.tmp / "home"; self.home.mkdir()
        self.session = session
        self.env = {**os.environ, "CLAUDE_PLUGIN_DATA": str(self.tmp / "data"),
                    "CLAUDE_PROJECT_DIR": str(self.cwd), "HOME": str(self.home)}
        self.env.pop("SENTINEL_OFF", None)
    def raw(self, name, timeout=120, cwd=None, **event):
        t = time.time()
        ev = {"session_id": self.session, "cwd": str(cwd or self.cwd), **event}
        try:
            d = subprocess.run([sys.executable, str(SENT), "hook", name], env=self.env, text=True,
                               input=json.dumps(ev), capture_output=True, timeout=timeout)
            return d.returncode, d.stdout, d.stderr, time.time() - t
        except subprocess.TimeoutExpired:
            return "TIMEOUT", "", "", time.time() - t
    def hook(self, name, **event):
        rc, out, err, dt = self.raw(name, **event)
        self.last = (rc, err, dt)
        try:
            return json.loads(out) if out.strip() else None
        except ValueError:
            return {"_bad": out}
    def pre(self, tool, ti):
        return self.hook("pre-edit", tool_name=tool, tool_input=ti)
    def write(self, rel, content, land=True, post=True):
        """returns (decision, reason, new_content or None, post_output)"""
        path = rel if os.path.isabs(str(rel)) else str(self.cwd / rel)
        ti = {"file_path": path, "content": content}
        pre = self.pre("Write", ti)
        spec = (pre or {}).get("hookSpecificOutput", {})
        dec = spec.get("permissionDecision")
        new = spec.get("updatedInput", {}).get("content") if "updatedInput" in spec else None
        po = None
        if dec != "deny" and land:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_text(new if new is not None else content, encoding="utf-8", newline="")
            if post:
                po = self.hook("post-edit", tool_name="Write", tool_input=spec.get("updatedInput", ti))
        return dec, spec.get("permissionDecisionReason"), new, po
    def edit(self, rel, old, new, land=True, post=True):
        path = str(self.cwd / rel)
        ti = {"file_path": path, "old_string": old, "new_string": new}
        pre = self.pre("Edit", ti)
        spec = (pre or {}).get("hookSpecificOutput", {})
        dec = spec.get("permissionDecision")
        ui = spec.get("updatedInput", ti)
        po = None
        if dec != "deny" and land:
            t = Path(path).read_text(encoding="utf-8")
            Path(path).write_text(t.replace(ui["old_string"], ui["new_string"], 1), encoding="utf-8", newline="")
            if post:
                po = self.hook("post-edit", tool_name="Edit", tool_input=ui)
        return dec, spec.get("permissionDecisionReason"), (ui["new_string"] if "updatedInput" in spec else None), po
    def goal(self, *cmds, trust=False, text=None):
        (self.cwd / ".sentinel").mkdir(exist_ok=True)
        (self.cwd / ".sentinel" / "GOAL.md").write_text(text if text is not None else "# Goal\nShip.\n## Proof\n" + "".join(f"- verify: `{c}`\n" for c in cmds), encoding="utf-8")
        if trust: return self.cli("trust", str(self.cwd))
    def cli(self, *args, cwd=None):
        d = subprocess.run([sys.executable, str(SENT), *args], env=self.env, text=True, capture_output=True, cwd=cwd or self.cwd)
        return f"exit={d.returncode} out={d.stdout!r} err={d.stderr[-300:]!r}"
    def bash(self, command, response=None, **extra):
        r = {"stdout": "", "stderr": "", "interrupted": False, "isImage": False} if response is None else response
        return self.hook("post-bash", tool_name="Bash", tool_input={"command": command, **extra}, tool_response=r)
    def prebash(self, command):
        o = self.hook("pre-bash", tool_name="Bash", tool_input={"command": command})
        return ((o or {}).get("hookSpecificOutput", {}).get("permissionDecision"), o)
    def stop(self, **ev):
        return self.hook("stop", **ev)
    def atlas(self, *args, timeout=90, cwd=None):
        t = time.time()
        try:
            d = subprocess.run([sys.executable, str(ATLAS), *args], env=self.env, text=True, capture_output=True, cwd=cwd or self.cwd, timeout=timeout)
            return d.returncode, (d.stdout + d.stderr), time.time() - t
        except subprocess.TimeoutExpired:
            return "TIMEOUT", "", time.time() - t

def short(o, n=400):
    s = json.dumps(o, ensure_ascii=True) if not isinstance(o, str) else o
    return s if len(s) <= n else s[:n] + f"…(+{len(s)-n})"
def sdec(o):
    if o is None: return "NOTHING"
    if "decision" in o: return "BLOCK" if o["decision"] == "block" else o["decision"]
    if "systemMessage" in o: return "SYSMSG"
    return "OTHER"
