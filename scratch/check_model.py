import torch
import os

model_dir = "models"
for fn in os.listdir(model_dir):
    if fn.endswith(".pth"):
        path = os.path.join(model_dir, fn)
        print(f"File: {fn}")
        try:
            sd = torch.load(path, map_location="cpu")
            if "model_state_dict" in sd:
                sd = sd["model_state_dict"]
            elif "state_dict" in sd:
                sd = sd["state_dict"]
            
            # Print down1.conv.0.weight shape to check input channels
            if "down1.conv.0.weight" in sd:
                print(f"  down1.conv.0.weight shape: {sd['down1.conv.0.weight'].shape}")
            else:
                # print first few keys
                print(f"  Keys: {list(sd.keys())[:5]}")
                for k, v in sd.items():
                    if "weight" in k:
                        print(f"  First weight layer shape ({k}): {v.shape}")
                        break
        except Exception as e:
            print(f"  Error: {e}")
