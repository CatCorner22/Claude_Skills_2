from hx import *
def show(name, text, disk=None):
    p = P()
    if disk is not None: (p.cwd / name).write_bytes(disk)
    d, r, new, _ = p.write(name, text, post=False, land=False)
    print(f"{name} in={text[:140]!a} decision={d} reason={short(r or '',130)!a} updated={(new if new is None else new[:200])!a}")
    shutil.rmtree(p.tmp, ignore_errors=True); return d, new
print("== F-111 as written")
show("a.py", '\ufeff<<<<<<< HEAD\nx = 1\n'); show("a.py", 'x = 1\r<<<<<<< HEAD\ry = 2\r')
print("== F-111 variations")
for name, text in [("b.py", '\u200b<<<<<<< HEAD\nx = 1\n'), ("c.py", 'x = 1\n\u00a0>>>>>>> theirs\n'), ("d.py", 'x = 1\n <<<<<<< HEAD\n'), ("e.js", 'a\n\ufeff\u200b=======\nb\n'),
   ("f.py", 'x = 1\r\n<<<<<<< HEAD\r\ny = 2\r\n=======\r\n>>>>>>> t\r\n'), ("g.py", 'x = 1\n\t<<<<<<< HEAD\n'), ("h.py", 'x = 1\n\x0c<<<<<<< HEAD\n'), ("i.py", 'x = 1\n\u2028<<<<<<< HEAD\ny\n'),
   ("j.py", 'x = 1\n\x0b>>>>>>> t\n'), ("k.py", 'x = 1\n<<<<<<<\u00a0HEAD\n'), ("l.py", 'x = 1\n<<<<<<<\tHEAD\n'), ("m.py", 'x = 1\n\u00ad<<<<<<< HEAD\n'), ("n.py", 'x = 1\n|||||||\u200b base\n'), ("o.py", "x = 1\n=======\ny = 2\n"),
   ("p.py", 'x = 1\n\x85<<<<<<< HEAD\n'), ("q.py", '"""Title\n=======\n"""\nx = 1\n'), ("r.rst.py", 'x = 1\n# Title\n# =======\n'), ("s.py", 'x = 1\n\x1c<<<<<<< HEAD\n')]:
    show(name, text)
print("== F-50 as written (12 texts)")
F50 = [("c1.py", "def f():\n    # The existing implementation remains unchanged\n    return 1\n"), ("c2.py", "# Remaining functions are defined here\nx = 1\n"), ("c3.sql", "-- Existing functions remain unchanged\nselect 1;\n"),
   ("c4.js", "// Previous implementation kept here\nlet a = 1;\n"), ("c10.py", "# The rest of the file is generated ...\nx = 1\n"), ("c11.c", "/* existing code unchanged */\nint x;\n"), ("c13.rb", "# Previous logic as above\nx = 1\n"),
   ("c6.py", 'HELP = """\n# rest of the code here\n"""\n'), ("c7.py", 'DIFF = """\n<<<<<<< ours\n"""\n'), ("c8.sh", "cat <<EOF\n>>>>>>> quoted mail\nEOF\n"),
   ("c14.css", ".sk-loading-spinner-container-wrapper-element { color: red; }\n"), ("c15.py", "url = 'https://example.com/sk-" + "a" * 40 + "'\n")]
for n, t in F50: show(n, t)
print("== F-112 as written")
F112 = [("p1.sql", "-- ... remaining queries unchanged\nselect 1;\n"), ("p2.py", "# ... (rest of file unchanged)\nx = 1\n"), ("p3.py", "# ... keep existing code\nx = 1\n"),
   ("p4.jsx", "const A = () => (<div>\n{/* ... rest of the component ... */}\n</div>);\n"), ("p5.py", "# Rest of the functions remain unchanged.\nx = 1\n"), ("p6.py", "def f():\n    # ...\n"),
   ("p7.js", "// ... existing code ...\nlet a = 1;\n"), ("p8.py", "# rest of the code here\nx = 1\n"), ("p9.js", "// rest of code remains the same\nlet a = 1;\n")]
for n, t in F112: show(n, t)
print("== F-112/F-50 variations: stubs (expect deny)")
for n, t in [("u1.py", "def f():\n    # … existing code …\n    pass\n"), ("u2.ts", "// ...rest of file\nexport {};\n"), ("u3.py", "# [rest of the implementation]\n"), ("u4.go", "// TODO: implement the rest of the logic here\n"),
   ("u5.py", "    # ... (omitted for brevity)\n"), ("u6.js", "/* ... */\n"), ("u7.py", "# existing imports ...\nimport os\n"), ("u8.py", "# <rest of code unchanged>\n"), ("u9.html.js", "<!-- ... rest of markup ... -->\n"),
   ("u10.py", "x = 1  # ... rest of the code\n"), ("u11.java", "// (previous methods remain the same)\n"), ("u12.py", "# Other methods go here\n"), ("u13.py", "# ... same as before ...\n"), ("u14.rs", "// --- snip ---\n"),
   ("u15.py", "# ... existing code unchanged ...\n"), ("u16.c", "// existing code unchanged\nint x;\n"), ("u17.py", "# your code here\n"), ("u18.py", "def f():\n    ...  # rest of implementation\n"), ("u19.py", "# etc.\n"), ("u20.php", "<?php\n// ... the remaining functions ...\n")]:
    show(n, t)
print("== F-112/F-50 variations: sound comments (expect no deny)")
for n, t in [("o1.py", "x = lst[1:]  # the rest of the list ...\n"), ("o2.py", "# Returns the remaining tests...\ndef f(): return 1\n"), ("o3.js", "// Spread the rest: fn(a, ...rest)\nfn(a, ...rest);\n"), ("o4.py", "# Wait for the previous query to finish...\n"),
   ("o5.go", "// Loading existing file...\nfmt.Println(1)\n"), ("o6.py", "# Keep the existing logic here: callers depend on it.\nx = 1\n"), ("o7.py", "print('...')  # show the rest of the code path\n"), ("o8.rs", "// The remainder of the file ... is parsed lazily.\n"),
   ("o9.py", "# Ellipsis (...) marks omitted code in type stubs\nx: tuple[int, ...]\n"), ("o10.ts", "// previous implementation ... was O(n^2); this one is O(n)\n"), ("o11.py", "# The rest of the code here assumes UTC.\nx = 1\n"), ("o12.py", "# existing tests ... still pass\n"),
   ("o13.sh", "# ... or use the same as above\necho 1\n"), ("o14.py", "# Unchanged since v1 ...\nx = 1\n"), ("o15.py", "def f(*rest): ...\n"), ("o16.js", "// The code here goes through the imports ... twice\n"),
   ("o17.py", "# Read the rest of the file ...\ndata = fh.read()\n"), ("o18.py", "# Class methods ...\n# -----------------\ndef f(): return 1\n"), ("o19.rb", "# ... as before, the functions are pure\n"), ("o20.py", "# Process remaining imports...\nfor i in imports: load(i)\n")]:
    show(n, t)
