from hx import *
print("== F-104 as written")
for name, text in [("n1.py", 'x\u200b = "a"\n'), ("n2.js", "let y\u00a0= 'b';\n"), ("n4.go", 'x\u200b := "s"\n'), ("n3.py", "x = 1  # don't\u200b\n")]:
    p = P(); d, r, new, _ = p.write(name, text, post=False)
    print(f"{name} in={text!a} decision={d} updated={new!a}")
print("== F-104 variations (odd char outside string, line holds string)")
V = [("v1.py", 'a = "s"\u200b\n'), ("v2.py", 'f("a")\u00a0+ g("b")\n'), ("v3.py", 'f("a")\u200b + g("b")\n'), ("v4.py", "x = 'a'  \u200b# c\n"),
     ("v5.js", 'const a\u200b = `t`;\n'), ("v6.py", 'a = "s"\u00a0# note\n'), ("v7.py", 'print("a",\u00a0x,\u00a0"b")\n'), ("v8.rs", "let c\u200b = 'x';\n"),
     ("v9.py", 'x = 1\u200b  # say "hi"\n'), ("v10.sh", 'echo\u00a0"a" b\n'), ("v11.py", '\u200bx = "a"\n'), ("v12.java", 'String s = "a";\u00a0int y = 1; String t = "b";\n'),
     ("v13.py", 'd = {"a":\u00a01, "b": 2}\n'), ("v14.ts", 'f("a",\u200b 1, "b")\n')]
for name, text in V:
    p = P(); d, r, new, _ = p.write(name, text, post=False)
    print(f"{name} in={text!a} decision={d} updated={new!a}")
print("== strings must stay (odd char INSIDE string)")
S = [("s1.py", 'x = "a\u200bb"\n'), ("s2.py", 'x = "a" + "b\u00a0c"\n'), ("s3.kt", 'val s = "a${"b\u200b"}c"\u200b\n'), ("s4.js", 'let s = `a${"b\u200b"}`;\n'),
     ("s5.py", 'x = f"{d["k\u200b"]}"\n'), ("s6.py", "x = '''a\n\u200bb  \n'''\n"), ("s7.py", 'x = "a\u200b" ; y\u200b = 1\n'), ("s8.py", 'y\u200b = 1; x = "a\u200b"\n'),
     ("s9.sh", "echo 'a\u00a0b' \"c\u200bd\"\n"), ("s10.py", 'x = "a" \u200b "b\u200bc"\n'), ("s11.rb", 'x = %q(a\u200bb) + "c"\n'), ("s12.py", "x = r'\\'\u200b + 'b\u200bc'\n"),
     ("s13.js", "let r = /a\u200b\"b/; let s = \"c\";\n"), ("s14.py", 'x = "a\\"\u200bb" # "\n'), ("s15.cs", 'var s = @"a""\u200bb"; var t = "c";\n'), ("s16.php", "$a = 'it\\'s\u200b'; $b = \"c\";\n"),
     ("s17.py", '# say "hi\u200b" here\n'), ("s18.go", 'x := `a\u200b` + "b"\n'), ("s19.sql", "select 'it''s\u200b' as \"a b\";\n"), ("s20.yaml", "a: 'x\u200by'\nb: \"c\u00a0d\"\n")]
for name, text in S:
    p = P(); d, r, new, _ = p.write(name, text, post=False)
    print(f"{name} in={text!a} decision={d} updated={new!a}")
