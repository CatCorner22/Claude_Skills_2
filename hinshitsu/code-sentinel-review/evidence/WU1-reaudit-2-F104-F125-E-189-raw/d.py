from hx import *
def show(name, text, disk=None):
    p = P()
    if disk is not None: (p.cwd / name).write_bytes(disk)
    d, r, new, _ = p.write(name, text, post=False, land=False)
    print(f"{name} in={text[:140]!a} decision={d} reason={short(r or '',130)!a} updated={(new if new is None else new[:200])!a}")
    shutil.rmtree(p.tmp, ignore_errors=True); return d, new
print("== F-108 as written")
show("b2.rb", 'a = [<<~ONE, <<~TWO]  \n  one  \nONE\n  two  \nTWO\n')
show("b2.sh", 'cat <<\'A\' <<"B"\na  \nA\nb  \nB\necho  \n')
show("b.swift", 'let s = #"""\n  a  \n  """  \n  """#  \n')
print("== F-108 variations: trailing spaces / odd chars inside multi-line strings must stay; outside must go")
for name, text in [
 ("h1.sh", "cat <<A <<B <<C\na  \nA\nb  \nB\nc  \nC\necho  \n"), ("h2.sh", "cat <<-A <<'B'\n\ta  \n\tA\nb  \nB\necho  \n"),
 ("h3.rb", "f(<<~A, <<-B, <<C)\n a  \n A\n b  \n B\nc  \nC\nx = 1  \n"), ("h4.sh", "cat <<A; cat <<B\na  \nA\nb  \nB\necho  \n"),
 ("h5.sh", "cat <<A | tee x  \na  \nA\necho  \n"), ("h6.php", "<?php\n$a = [<<<A, <<<'B'];\n a  \n A\n b  \n B;\n$x = 1;  \n"),
 ("h7.swift", 'let s = ##"""\n a  \n """#  \n """##  \nlet y = 1  \n'), ("h8.rs", 'let s = r##"\n a  \n "#  \n "##;  \nlet y = 1;  \n'),
 ("h9.rs", 'let s = br#"\n a  \n "#;  \nlet y = 1;  \n'), ("h10.py", 'x = """a  \n""" + \'\'\'b  \n\'\'\'  \ny = 1  \n'),
 ("h11.js", "let a = `x  \n${ `y  \n` }  \n`;  \nlet b = 1;  \n"), ("h12.kt", 'val s = """\n a  \n ${"b  "}  \n"""  \nval y = 1  \n'),
 ("h13.cs", 'var s = """\n a  \n """;  \nvar t = @"b  \n";  \n'), ("h14.go", 'x := `a  \nb  \n`  \ny := 1  \n'),
 ("h15.yaml", "a: |\n  x  \n  y  \nb: 1  \nc: >-\n  z  \n"), ("h16.toml", 'a = """\nx  \n"""  \nb = \'\'\'\ny  \n\'\'\'  \n'),
 ("h17.sh", "x=$(cat <<A\na  \nA\n)  \necho \"b  \nc\"  \n"), ("h18.rb", "a = <<~ONE + <<~TWO  \n  one  \nONE\n  two  \nTWO\nb = %q(\n c  \n)  \n"),
 ("h19.pl", "print <<A . <<B;\na  \nA\nb  \nB\n"), ("h20.lua", "s = [[\n a  \n]]  \nt = [==[\n b  \n]]  \n]==]  \n"),
 ("h21.ex", 'a = """\n x  \n """  \nb = ~s"""\n y  \n """  \n'), ("h22.scala", 'val s = """a  \n|b  \n""".stripMargin  \n'),
 ("h23.java", 'String s = """\n  a  \n  """;  \nint y = 1;  \n'), ("h24.sql", "select 'a  \nb  ' as x,  \n$$ c  \n d $$;  \n"),
 ("h25.dart", "var s = '''a  \n''';  \nvar t = r\"\"\"b  \n\"\"\";  \n"), ("h26.ps1", "$a = @\"\n x  \n\"@  \n$b = @'\n y  \n'@  \n"),
 ("h27.sh", "cat << A\na  \nA\ncat <<\\B\nb  \nB\necho  \n"), ("h28.rb", "x = <<~'A'\n  a#{1}  \nA\ny = <<~\"B\"\n  b  \nB\nz = 1  \n"),
 ("h29.tf", "a = <<EOT\n x  \nEOT\nb = <<-EOT\n y  \n EOT\nc = 1  \n"), ("h30.Dockerfile", "RUN <<EOF\n a  \nEOF\nRUN echo  \n"),
 ("h31.jl", 'a = """\n x  \n"""  \n'), ("h32.r", 'x <- r"(a  \nb)"  \ny <- "c  \nd"  \n'), ("h33.mjs", "const r = String.raw`a  \n`;  \n"),
 ("h34.sh", "a='x  \ny'  \nb=$'p  \nq'  \n"), ("h35.zig", 'const s =\n    \\\\a  \n    \\\\b  \n;  \n'), ("h36.c", 'char *s = "a  \\\n b  ";  \nchar *t = R"x(c  \n)x";  \n'),
 ("h37.cpp", 'auto t = R"x(c  \n)" d  \n)x";  \nint y;  \n'), ("h38.nim", 'let s = """a  \n"""  \n'), ("h39.hs", 's = "a  \\\n  \\b"  \n'), ("h40.ml", 's = {|a  \n|}  \nt = {id|b  \n|id}  \n')]:
    show(name, text)
