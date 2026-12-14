from hx import *
import hx
def t(name, text, to=60):
    p = P(); rc, out, err, dt = p.raw("pre-edit", tool_name="Write", tool_input={"file_path": str(p.cwd / name), "content": text}, timeout=to)
    print(f"[{hx.PLUG.parts[-3]}] {name} {len(text)} chars: exit={rc} time={dt:.1f}s out={short(out,100)!a} err={err.strip()[-200:]!a}", flush=True); shutil.rmtree(p.tmp, ignore_errors=True)
t("q9.js", "`${" * 600000); t("q9b.js", "`${" * 2000)
for n in (20000, 60000, 230000): t("q10.jsx", "<a>/</a>" * n)
for n in (20000, 60000, 280000): t("q22.py", "# rest " * n)
for n in (5000, 20000): t("q23.py", ("# " + "existing " * n + "\n") * 2)
t("q24.c", "/*" * 990000); t("q24.c", "/*" * 990000)
t("r1.py", "# the rest of the " * 20000 + "\n"); t("r2.js", "// existing code " * 20000 + "\n"); t("r3.py", "x = 1  # " + "previous " * 20000 + "\n")
