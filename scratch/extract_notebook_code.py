import json

notebook_path = r"c:\Users\hp\Desktop\LGG_Pretrained_Project 3\LGG_Pretrained_Project\notebooks\lgg1_pretrained_unet.ipynb"
with open(notebook_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

# Look for cells containing PyTorch Dataset or transform or preprocess
for idx, cell in enumerate(nb.get("cells", [])):
    if cell.get("cell_type") == "code":
        source = "".join(cell.get("source", []))
        if "Dataset" in source or "transform" in source or "normalize" in source or "class " in source:
            print(f"--- Code Cell {idx} ---")
            print(source[:800])
            print("...\n" if len(source) > 800 else "\n")
