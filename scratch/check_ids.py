with open(r"C:\Users\hp\Desktop\NeuroSeg AI\design\stitch_neuroseg_ai_dashboard\neuroseg_ai_command_center\code.html", "r", encoding="utf-8") as f:
    content = f.read()

import re
matches = re.findall(r'id="[^"]+"', content)
print("Found IDs in code.html:")
for m in matches:
    print(m)
