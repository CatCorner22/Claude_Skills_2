from hx import *
def page(text, name="REFERENCE.md", append=True):
    p = P(); p.atlas("init", "."); f = p.cwd / "docs/atlas" / name
    f.write_text((f.read_text() if append and f.exists() else "") + "\n" + text, encoding="utf-8"); p.atlas("refresh", "."); rc, out, dt = p.atlas("check", "."); shutil.rmtree(p.tmp, ignore_errors=True); return rc, out, dt
def case(text, want, name="REFERENCE.md"):
    rc, out, dt = page(text, name); print(f"{'as expected' if rc == want else 'WRONG'}: exit {rc} (expected {want}) {text[:110]!r} {short(out.strip(), 150)!r}")
print("== F-115 as written")
p = P(); p.atlas("init", "."); A = p.cwd / "docs/atlas"
idx = A / "INDEX.md"; idx.write_bytes(b"my head  \r\n\r\n" + idx.read_bytes()); before = idx.read_bytes()
print("refresh:", p.atlas("refresh", ".")[:2]); after = idx.read_bytes(); print("first 16 bytes before:", before[:16], "after:", after[:16], "| CR count before/after:", before.count(b"\r"), after.count(b"\r"))
print("== F-115 variations")
import re as _re
def outside(b): return _re.sub(rb"<!-- atlas:begin (\w+) -->.*?<!-- atlas:end \1 -->", b"@", b, flags=_re.S)
for label, mut in [("all CRLF, 3 files", lambda b: b.replace(b"\n", b"\r\n")), ("bare CR lines above", lambda b: b"a\rb\r" + b), ("no final newline + trailing spaces", lambda b: b.rstrip(b"\n") + b"  tail  "), ("BOM first", lambda b: b"\xef\xbb\xbf" + b), ("mixed: LF file with 1 CRLF line at end", lambda b: b + b"x\r\ny\n"), ("NEL, LS, FF, VT in text", lambda b: b + "a\u0085b\u2028c\x0cd\x0be\n".encode()), ("tabs and 5 blank lines", lambda b: b + b"\t\n\n\n\n\n\nz\n"), ("invalid UTF-8 byte outside", lambda b: b + b"caf\xe9\n"), ("CRLF inside the blocks only", lambda b: _re.sub(rb"(<!-- atlas:begin (\w+) -->)(.*?)(<!-- atlas:end \2 -->)", lambda m: m.group(1) + m.group(3).replace(b"\n", b"\r\n") + m.group(4), b, flags=_re.S))]:
    p = P(); p.atlas("init", "."); A = p.cwd / "docs/atlas"; (p.cwd / "new.py").write_text("x = 1\n"); res = []
    for n in ("INDEX.md", "MINDMAP.md", "REFERENCE.md"):
        f = A / n; f.write_bytes(mut(f.read_bytes())); b0 = f.read_bytes()
    snap = {n: (A / n).read_bytes() for n in ("INDEX.md", "MINDMAP.md", "REFERENCE.md")}
    rc, out, dt = p.atlas("refresh", ".")
    for n, b0 in snap.items():
        b1 = (A / n).read_bytes(); res.append(f"{n}: {'outside kept' if outside(b0) == outside(b1) else 'OUTSIDE CHANGED'}{'' if b0 != b1 else ' (file not changed)'}")
    rc2, out2, _ = p.atlas("check", "."); print(f"{label}: refresh exit {rc} {short(out.strip(), 90)!r}; {'; '.join(res)}; check exit {rc2} {short(out2.strip(), 120)!r}")
print("== F-124 as written (expected 1)")
for t in ["[![i](assets/none.png)](REFERENCE.md)", '<a href="missing.md">x</a>', "<img src=assets/none.png>", "[a\nb](missing.md)"]: case(t, 1)
print("== F-124 as written (expected 0)")
for t in ["\\[a\\](missing.md)", "<pre>[a](missing.md)</pre>", "<code>[a](missing.md)</code>", "![x](//cdn.example.org/x.png)"]: case(t, 0)
print("== F-124 variations (expected 1)")
for t in ["<A HREF='missing.md'>x</A>", "<a\nhref=\"missing.md\">x</a>", "<img alt='a > b' src='assets/none.png'>", "<a title=\"x\" href = \"missing.md\">x</a>", "[a][r]\n\n[r]: missing.md", "[r]\n\n[r]: missing.md", "<img srcset='assets/none.png 2x'>", "<video src='assets/none.mp4'></video>", "<source src='assets/none.png'>", "[a](missing.md 'title')", "[a](<missing file.md>)", "[a]( missing.md )", "[![i](assets/none.png)](https://example.org)", "[a](REFERENCE.md#no-such-heading)", "[a](#no-such-heading)", "<a href=\"missing.md\">x</a> <pre>ok</pre>", "<pre>x</pre>\n\n[a](missing.md)", "`code` [a](missing.md) `more`", "<!-- c --> [a](missing.md)", "<code>x</code> [a](missing.md)", "<pre>\nx\n\n[a](missing.md)", "> [a](missing.md)", "- [a](missing.md)", "| a | [a](missing.md) |", "[a](./missing.md)", "[a](missing.md?x=1)", "[a](MISSING%2Emd)", "<a href=\"missing.md\"\n>x</a>", "<img src=\"assets/none.png\"/>", "![a][i]\n\n[i]: assets/none.png", "[a](missing.md)<!--", "<link href='missing.css'>", "<a name='x' href='missing.md'>", "<code>a</code><a href='missing.md'>x</a>", "&lt;pre&gt; [a](missing.md)", "<precise> [a](missing.md)", "<pre >x</pre> [a](missing.md)", "<!-- [x](ok) --> [a](missing.md) <!-- y -->", "<img src=assets/none.png alt=x>", "\\\\[a](missing.md)", "<object data='assets/none.svg'></object>", "<script src='missing.js'></script>", "<iframe src='missing.html'></iframe>"]: case(t, 1)
print("== F-124 variations (expected 0)")
for t in ["`[a](missing.md)`", "``[a](missing.md) ` ``", "<!-- [a](missing.md) -->", "<!--\n[a](missing.md)\n-->", "<pre>\n[a](missing.md)\n</pre>", "<pre><code>[a](missing.md)</code></pre>", "<PRE>[a](missing.md)</PRE>", "<code class='x'>[a](missing.md)</code>", "[a](https://example.org/x.md)", "[a](mailto:a@example.org)", "[a](#reference)", "![x](https://example.org/x.png)", "![x](data:image/png;base64,AAAA)", "    [a](missing.md)", "~~~\n[a](missing.md)\n~~~", "```\n<a href='missing.md'>x</a>\n```", "`<img src=assets/none.png>`", "<kbd>[a]</kbd>(missing.md)", "[a] (missing.md)", "\\![x](assets/none.png)", "<a href='https://example.org'>x</a>", "<a href='#top'>x</a>", "<a href=''>x</a>", "<a>x</a>", "<img>", "text `a` and <code>[b](missing.md)</code> and `c`", "<pre>a</pre> ok <pre>[a](missing.md)</pre>", "[a](tel:+1555)", "[a](REFERENCE.md)", "[a](INDEX.md 'title')", "<a href=\"INDEX.md\">x</a>", "<img src=\"//cdn.example.org/x.png\">", "<a href=\"//example.org/x\">x</a>", "<samp>[a](missing.md)</samp> is HTML: not raw, so this one is a link (skip)", "The tag `<pre>` starts raw text. [a](INDEX.md)", "<textarea>[a](missing.md)</textarea>", "<script>var a = '[a](missing.md)';</script>", "<style>a::after{content:'[a](missing.md)'}</style>", "$$ [a](missing.md) $$", "[a]\\(missing.md)", "<a href=\"javascript:void(0)\">x</a>", "<a href=\"ftp://x/y\">x</a>", "x <!-- <a href='missing.md'> --> y", "<p>a &lt;a href=\"missing.md\"&gt;</p>"]: case(t, 0)
