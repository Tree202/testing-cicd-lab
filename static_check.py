import glob
import sys

FORBIDDEN_WORDS = ["DB_PASSWORD", "API_KEY", "SECRET_KEY"]
errors = []

for path in sorted(glob.glob("*.py")):
    if path == "static_check.py":
        continue
    with open(path, encoding="utf-8") as f:
        code = f.read()

    # 1. 静态语法检查（只解析语法结构，绝不运行里面的任何业务代码）
    try:
        compile(code, path, "exec")
    except SyntaxError as err:
        errors.append(f"[语法错误] {path} 第 {err.lineno} 行：{err.msg}")

    # 2. 静态密钥扫描（逐行当纯文本扫敏感词）
    for lineno, line in enumerate(code.splitlines(), 1):
        for word in FORBIDDEN_WORDS:
            if word in line:
                errors.append(f"[密钥泄露风险] {path} 第 {lineno} 行发现敏感词 {word}")

if errors:
    print("✘ 静态扫描拦截！发现以下问题：")
    for item in errors:
        print("  -", item)
    sys.exit(1)  # 返回退出码 1 → 通知 Git 门禁立刻驳回！

print("✔ 静态扫描通过：无语法错误，无硬编码密钥！")
sys.exit(0)  # 返回退出码 0 → 通知 Git 门禁绿灯放行！
