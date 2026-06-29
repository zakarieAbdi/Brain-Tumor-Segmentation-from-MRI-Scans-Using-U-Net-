with open(r"C:\Users\hp\Desktop\NeuroSeg AI\design\stitch_neuroseg_ai_dashboard\neuroseg_ai_command_center\code.html", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx, line in enumerate(lines):
    if "<circle" in line or "Tumor (71" in line or "Healthy (29" in line:
        print(f"Line {idx+1}: {repr(line)}")
        for j in range(1, 4):
            if idx + j < len(lines):
                print(f"  Line {idx+1+j}: {repr(lines[idx+j])}")
