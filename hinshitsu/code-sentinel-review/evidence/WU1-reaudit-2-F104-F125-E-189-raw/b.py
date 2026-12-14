from hx import *
import glob
def w(name, text, **k):
    p = P(); d, r, new, po = p.write(name, text, post=False, **k)
    return d, r, new, p
def show(name, text):
    d, r, new, p = w(name, text)
    print(f"{name} in={text[:120]!a} decision={d} reason={short(r or '',160)!a} updated={(new if new is None else new[:160])!a}")
print("== F-105 as written")
t = (PLUG / "tests/test_sentinel.py").read_text()
d, r, new, p = w("tests/test_sentinel.py", t); print("own tests:", d, short(r or "", 200), "updated" if new is not None else "no updatedInput")
show("kebab.yaml", "name: sk-Deploy-2024-Production-Cluster-East-Region-A1\n")
print("== F-105 corpus: every text file of the plugin + repo scripts, sent as Write under its own name")
n = ref = 0
import subprocess
files = [f for f in PLUG.rglob("*") if f.is_file() and ".git" not in f.parts and "__pycache__" not in f.parts]
files += [f for f in (PLUG.parent.parent / "scripts").rglob("*") if f.is_file()]
for f in sorted(files):
    try: txt = f.read_text(encoding="utf-8")
    except Exception: continue
    n += 1
    d, r, new, p = w(f.name if f.parent.name != ".sentinel" else "x_" + f.name, txt)
    if d: ref += 1; print("  REFUSED/ASK", f.relative_to(PLUG.parent.parent), d, short(r or "", 200))
    elif new is not None and new != txt:
        import difflib
        ch = [l for l in difflib.unified_diff(txt.splitlines(), new.splitlines(), lineterm="", n=0)][2:8]
        print("  CHANGED", f.relative_to(PLUG.parent.parent), [c[:80] for c in ch])
    shutil.rmtree(p.tmp, ignore_errors=True)
print(f"corpus: {n} files, {ref} refused or asked")
print("== F-105 variations: sound sk- names and real keys")
for name, text in [("k1.css", ".sk-loading-spinner-container-wrapper-element { color: red; }\n"), ("k2.py", "url = 'https://example.com/sk-" + "a"*40 + "'\n"),
    ("k3.yaml", "id: sk-task-runner-v2-us-east-1-blue-green-deploy\n"), ("k4.ts", "const cls = 'sk-button-primary-large-rounded-outline';\n"),
    ("k5.md", "See the sk-learn-contrib-imbalanced-learn-package-docs page.\n"), ("k6.yaml", "release: sk-2024-11-05-rc1-build-0042-linux-amd64\n"),
    ("k7.py", "KEY = 'sk-" + "proj-" + "Ab3dE6gH9jK2mN5pQ8sT1vW4yZ7bC0dF3gH6jK9mN2pQ5sT8v" + "'\n"), ("k8.py", "KEY = 'sk-" + "ant-api03-" + "Ab3dE6gH9jK2mN5pQ8sT1vW4yZ7bC0dF3gH6jK9mN2pQ5sT8vAAAA" + "'\n"),
    ("k9.py", "KEY = 'sk-" + "Ab3dE6gH9jK2mN5pQ8sT1vW4yZ7bC0dF3gH6jK9mN2pQ5sT8" + "'\n"), ("k10.py", "KEY = 'sk-" + "live-Abcd-Efgh-Ijkl-Mnop-Qrst-Uvwx-Yzab-Cdef" + "'\n"),
    ("k11.py", "KEY = 'sk-" + "svcacct-my-service-key-is-long-and-has-words-only" + "'\n"), ("k12.sh", "export OPENAI_API_KEY=sk-" + "proj-abcd-efgh-ijkl-mnop-qrst-uvwx-yzab-cdef-ghij" + "\n")]:
    show(name, text)
print("== F-106 as written")
def edit_case(disk, old, new, name="t_fix.py"):
    p = P(); (p.cwd / name).write_text(disk)
    d, r, nn, _ = p.edit(name, old, new, land=False)
    print(f"Edit {name} disk={disk!a} new={new[:80]!a} -> decision={d} reason={short(r or '',150)!a}")
edit_case('DIFF = """\nOLD\n"""\n', "OLD", "<<<<<<< ours\n=======\n>>>>>>> theirs")
edit_case('DIFF = """\nOLD\n"""\n', "OLD", "# ... rest of the code here")
big = ("x = 1\n" * 1_000_000) + 'D = """\n<<<<<<< HEAD\n"""\n'
p = P(); rc, out, err, dt = p.raw("pre-edit", tool_name="Write", tool_input={"file_path": str(p.cwd / "big.py"), "content": big})
print(f"6 MB Write ({len(big)} chars): exit={rc} time={dt:.1f}s out={short(out,300)}")
show("small.py", 'x = 1\nD = """\n<<<<<<< HEAD\n"""\n')
print("== F-106 variations")
edit_case('x = 1\nOLD\n', "OLD", "<<<<<<< ours\n=======\n>>>>>>> theirs")      # real conflict outside string: must deny
edit_case('x = 1\n', "x = 1", 'D = """\n<<<<<<< ours\n"""')                   # edit brings its own string
edit_case('D = """\na\n"""\nOLD\n', "OLD", "<<<<<<< ours")                    # after the string: must deny
edit_case('D = """\nOLD\n', "OLD", '"""\n<<<<<<< ours\nx = """')              # edit closes the string, marker is code: must deny
edit_case('cat <<EOF\nOLD\nEOF\n', "OLD", ">>>>>>> quoted mail", name="m.sh")
p = P(); (p.cwd / "m.py").write_text('A = """\nONE\n"""\nB = 2\nTWO\n')
o = p.pre("MultiEdit", {"file_path": str(p.cwd / "m.py"), "edits": [{"old_string": "ONE", "new_string": "<<<<<<< ours"}, {"old_string": "B = 2", "new_string": "B = 3"}]})
print("MultiEdit marker inside string:", short(o))
o = p.pre("MultiEdit", {"file_path": str(p.cwd / "m.py"), "edits": [{"old_string": "ONE", "new_string": "ok"}, {"old_string": "TWO", "new_string": "<<<<<<< ours"}]})
print("MultiEdit marker outside string:", short(o))
p = P(); (p.cwd / "r.py").write_text('D = """\nOLD OLD\n"""\nOLD\n')
o = p.pre("Edit", {"file_path": str(p.cwd / "r.py"), "old_string": "OLD", "new_string": "<<<<<<< ours\n", "replace_all": True})
print("Edit replace_all, 1 landing outside a string:", short(o))
p = P()
o = p.pre("Edit", {"file_path": str(p.cwd / "none.py"), "old_string": "OLD", "new_string": "<<<<<<< ours"})
print("Edit of a file that does not exist:", short(o))
