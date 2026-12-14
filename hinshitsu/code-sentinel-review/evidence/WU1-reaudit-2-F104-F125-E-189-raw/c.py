from hx import *
def t(name, text, n=2, hook="pre-edit"):
    for i in range(n):
        p = P(); rc, out, err, dt = p.raw(hook, tool_name="Write", tool_input={"file_path": str(p.cwd / name), "content": text}, timeout=100)
        print(f"{name} {len(text)} chars: exit={rc} time={dt:.1f}s out={short(out,110)!a}"); shutil.rmtree(p.tmp, ignore_errors=True)
print("== F-107 as written"); t("u11.js", "/ " * 950000); t("u11.ts", "/ " * 400000)
print("== F-107 variations (all below 2,000,000 chars)")
t("q1.js", "a / b / " * 240000, 1); t("q2.js", "/a/ " * 490000, 1); t("q3.js", "x = `${a}` / 2;\n" * 120000, 1); t("q4.js", "(" * 1_900_000, 1)
t("q5.py", "'" * 1_900_000, 1); t("q6.py", '"""' * 600000, 1); t("q7.rb", "<<~A\n" * 380000, 1); t("q8.sh", "cat <<A <<B <<C <<D\n" * 95000, 1)
t("q9.js", "`${" * 600000, 1); t("q10.jsx", "<a>/</a>" * 230000, 1); t("q11.py", "x\u200b = 'a'\n" * 190000, 1); t("q12.kt", '"${"' * 450000, 1)
t("q13.rs", 'r#"' * 600000, 1); t("q14.swift", '#"""\n' * 380000, 1); t("q15.yaml", "a: |\n" * 380000, 1); t("q16.php", "<<<A\n" * 380000, 1)
t("q17.js", "/ " * 999000, 1); t("q18.py", "#\u200b\n" * 600000, 1); t("q19.md", "\u200b \n" * 600000, 1); t("q20.js", "//\n/" * 475000, 1)
t("q21.py", "# ... \n" * 280000, 1); t("q22.py", "# rest " * 280000, 1); t("q23.py", ("# " + "existing " * 100000 + "\n") * 2, 1); t("q24.c", "/*" * 990000, 1)
t("q25.py", "sk-" * 660000, 1); t("q26.py", "<<<<<<<" * 280000, 1); t("q27.html", "<!--" * 490000, 1); t("q28.py", "\u200b" * 1_990_000, 1)
