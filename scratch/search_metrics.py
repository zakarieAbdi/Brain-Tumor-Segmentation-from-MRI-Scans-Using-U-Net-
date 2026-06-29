with open(r"C:\Users\hp\Desktop\NeuroSeg AI\design\stitch_neuroseg_ai_dashboard\neuroseg_ai_command_center\code.html", "r", encoding="utf-8") as f:
    lines = f.readlines()

for idx, line in enumerate(lines):
    if "Total Scans" in line or "Tumors Detected" in line or "Healthy Scans" in line or "dist-total" in line or "1,248" in line:
        print(f"Line {idx+1}: {repr(line)}")
        # Print next 5 lines
        for j in range(1, 6):
            if idx + j < len(lines):
                print(f"  Line {idx+1+j}: {repr(lines[idx+j])}")
