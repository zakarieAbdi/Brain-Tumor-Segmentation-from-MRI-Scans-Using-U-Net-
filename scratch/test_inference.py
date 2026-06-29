import os
import torch
from PIL import Image
import numpy as np

# Set import path
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.prediction import run_inference

def test():
    print("Testing model inference...")
    # Create a dummy grayscale image (256x256)
    img_array = np.random.randint(0, 255, (256, 256), dtype=np.uint8)
    image = Image.fromarray(img_array)

    model_path = os.path.join("models", "best_unet_lgg_100epochs.pth")
    print(f"Model path: {model_path} (exists: {os.path.exists(model_path)})")

    try:
        results = run_inference(image, model_path, threshold=0.5, modality="T2")
        print("Inference completed successfully!")
        print("Detected:", results["is_detected"])
        print("Tumor pixels:", results["tumor_pixels"])
        print("Brain pixels:", results["brain_pixels"])
        print("Tumor percentage:", results["tumor_percentage"])
        print("Tumor severity:", results["tumor_severity"])
        print("Confidence:", results["confidence"])
    except Exception as e:
        print("Inference failed with error:")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test()
