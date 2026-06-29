import os

for root, dirs, files in os.walk("."):
    if ".git" in root or "__pycache__" in root or ".gemini" in root:
        continue
    for f in files:
        if f.endswith(".py") or f.endswith(".js") or f.endswith(".html"):
            path = os.path.join(root, f)
            try:
                with open(path, "r", encoding="utf-8") as file:
                    content = file.read()
                    if ".pth" in content:
                        print(f"Found in {path}:")
                        for line_no, line in enumerate(content.splitlines(), 1):
                            if ".pth" in line:
                                print(f"  Line {line_no}: {line.strip()}")
            except Exception as e:
                pass
