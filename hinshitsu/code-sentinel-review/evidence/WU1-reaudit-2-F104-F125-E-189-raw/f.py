from hx import *
import unicodedata
def show(name, text, disk=None, q=False):
    p = P()
    if disk is not None: (p.cwd / name).write_bytes(disk)
    d, r, new, _ = p.write(name, text, post=False, land=False)
    if not q: print(f"{name} in={text[:140]!a} decision={d} reason={short(r or '',130)!a} updated={(new if new is None else new[:200])!a}")
    shutil.rmtree(p.tmp, ignore_errors=True); return d, new
print("== F-113 as written: a.py = 'x = 1<char>\\ny = 2\\n'")
cps = [0xE0001, 0xE0020, 0x206A, 0x206F, 0xFFF9, 0x1D173, 0x3164, 0x115F, 0x1160, 0xFFA0, *range(0x2000, 0x200B), 0x205F, 0x3000, 0x1680]
res = {}
for cp in cps:
    d, new = show("a.py", f"x = 1{chr(cp)}\ny = 2\n", q=True)
    res[f"U+{cp:04X}"] = "removed" if new == "x = 1\ny = 2\n" else f"decision={d} updated={new!a}"
print(res)
show("a.js", "let a\u200db = 1;\n")
print("== F-113 variation: every Cf and Zs code point (not U+0020), and fillers, at a line end and mid-line in a.py")
stay = []; n = 0
for cp in range(0x110000):
    c = chr(cp); cat = unicodedata.category(c)
    if (cat in ("Cf", "Zs") and cp != 0x20) or cp in (0x3164, 0x115F, 0x1160, 0xFFA0, 0x2800, 0x180B, 0x180C, 0x180D, 0x180F, 0xFE00, 0xFE0F, 0x034F, 0x17B4, 0x17B5, 0x2028, 0x2029, 0x0085, 0x000B, 0x000C, 0x001F, 0x0000, 0x0008, 0x007F, 0x1D159, 0xE0100):
        n += 1
        d, new = show("a.py", f"x = 1{c}\ny{c} = 2\n", q=True)
        if d == "deny": continue
        if new != "x = 1\ny = 2\n": stay.append((f"U+{cp:04X}", cat, d, None if new is None else ascii(new)))
print(f"{n} code points tried; not removed and not refused: {len(stay)}"); print(stay)
print("== F-113 variation: joiners")
for name, text in [("j1.js", "let a\u200cb = 1;\n"), ("j2.py", "x = 1\u200d\n"), ("j3.py", "x\u200d = 1\n"), ("j4.py", "a\u200db = 1\n"), ("j5.js", "let a = 1;\u200d\u200c\n"), ("j6.py", "x = 1 \u200d + 2\n"), ("j7.go", "var a\u200db = 1\n"), ("j8.py", "# family \U0001F468\u200d\U0001F469 emoji\n"), ("j9.py", "a\u200d\u200db = 1\n"), ("j10.py", "a\u200d.b = 1\n"), ("j11.py", "x = a\u200d(1)\n"), ("j12.py", "1\u200d2\n")]:
    show(name, text)
print("== F-49 as written")
show("a.md", "x = 1 \t\nna\u200bme\u00a0= 2\r\n\n\n\n\n\ny = 3\n\n\n"); show("d.html", "<p>a\u200bb\u00a0c</p> ")
print("== F-49 variations")
show("b.md", "# T\n\n```py\nx\u200b = 1\u00a0\n```\n\nword\u200b word\n"); show("e.html", "<script>\nlet a\u200b = 1;\u00a0\n</script>\n<p>x</p>\n"); show("c.md", "a\ufeffb \u2060c\u00ad d\u180e\n"); show("f.md", "\u202eevil\n"); show("g.mdx", "x\u200b = 1\n"); show("h.htm", "<p>a\u200bb</p>\n"); show("i.svg", "<svg>a\u200bb</svg>\n"); show("j.rst", "a\u200bb  \n"); show("k.txt", "a\u200bb  \n")
print("== F-75 as written")
KEY = "-----BEGIN ENCRYPTED PRIVATE " + "KEY-----\nMIIabc\n-----END ENCRYPTED PRIVATE " + "KEY-----\n"
p = P(); (p.cwd / "k.py").write_text("x = 1\n"); (p.cwd / "n.ipynb").write_text("{}")
for tool, ti in [("Write", {"file_path": str(p.cwd / "k.py"), "content": KEY}), ("Edit", {"file_path": str(p.cwd / "k.py"), "old_string": "x = 1", "new_string": KEY}),
                 ("MultiEdit", {"file_path": str(p.cwd / "k.py"), "edits": [{"old_string": "x = 1", "new_string": KEY}]}), ("NotebookEdit", {"notebook_path": str(p.cwd / "n.ipynb"), "new_source": KEY}),
                 ("NotebookEdit", {"notebook_path": str(p.cwd / "n.ipynb"), "new_source": ["a = 1\n", "t = 'ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8" + "'\n"]}), ("Write", {"content": KEY})]:
    o = p.pre(tool, ti); print(tool, list(ti)[:2], "->", (o or {}).get("hookSpecificOutput", {}).get("permissionDecision"), short((o or {}).get("hookSpecificOutput", {}).get("permissionDecisionReason", ""), 110))
for cp in (0x200E, 0x200F, 0x061C):
    for name, text in [("m.py", f"x = 1{chr(cp)}\n"), ("m.py", f"x = 'a{chr(cp)}b'\n"), ("m.py", f"# it's {chr(cp)}\n")]:
        show(name, text)
print("== F-75 variations")
for cp in (0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x2066, 0x2067, 0x2068, 0x2069):
    d1, _ = show("m.py", f"x = 'a{chr(cp)}b'\n", q=True); d2, _ = show("m.md", f"a{chr(cp)}b\n", q=True); d3, _ = show("m.txt", f"a{chr(cp)}b\n", q=True); d4, _ = show("Makefile", f"a:\n\techo {chr(cp)}\n", q=True)
    print(f"U+{cp:04X} in a .py string: {d1}; in .md: {d2}; in .txt: {d3}; in Makefile: {d4}")
for cp in (0x200E, 0x200F, 0x061C):
    p = P(); (p.cwd / "k.py").write_text("x = 'OLD'\ny = 1\n")
    d, r, nn, _ = p.edit("k.py", "OLD", f"a{chr(cp)}b", land=False); d2, r2, nn2, _ = p.edit("k.py", "y = 1", f"y = 1{chr(cp)}", land=False)
    print(f"U+{cp:04X} by Edit inside a string: decision={d} updated={nn!a}; by Edit outside: decision={d2} updated={nn2!a}")
    show("m.md", f"a{chr(cp)}b\n"); show("m.js", f"let s = `a{chr(cp)}`; // c{chr(cp)}\n")
