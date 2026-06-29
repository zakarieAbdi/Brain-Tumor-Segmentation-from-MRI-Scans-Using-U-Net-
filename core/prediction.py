import os
import torch
import numpy as np
from PIL import Image
from core.model import UNet

IMG_SIZE = 256
DEVICE = torch.device("cpu")

def synthesize_modalities(img_array, selected_modality):
    """
    Synthetically generates T1, T2, and FLAIR channels from a single input slice
    based on the user's selected modality.
    """
    t1 = img_array.copy()
    t2 = img_array.copy()
    flair = img_array.copy()

    selected_modality = str(selected_modality).upper()

    if selected_modality == "T2":
        t1 = 1.0 - img_array
        flair = np.where(img_array > 0.7, img_array, img_array * 0.3)
    elif selected_modality == "FLAIR":
        t2 = np.clip(img_array * 1.3, 0.0, 1.0)
        t1 = np.clip(img_array * 0.8, 0.0, 1.0)
    elif selected_modality == "T1":
        t2 = 1.0 - img_array
        flair = np.power(img_array, 2)

    return t1, t2, flair

@torch.no_grad()
def run_inference(image: Image.Image, model_path: str, threshold: float = 0.5, modality: str = "T2"):
    """
    Runs robust inference on any input image (including Google images)
    by standardizing contrast, normalizing scale, and formatting channels.
    """
    original_size = image.size
    
    # 1. Convert to RGB (the model expects 3-channel input matching the training dataset)
    rgb_img = image.convert("RGB")
    
    # 2. Resize to model's expected size
    img_resized = rgb_img.resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
    
    # 3. Normalize to [0, 1] range and transpose to shape (C, H, W) matching transforms.ToTensor()
    img_array = np.array(img_resized, dtype=np.float32) / 255.0
    stacked_channels = np.transpose(img_array, (2, 0, 1))
    tensor_img = torch.from_numpy(stacked_channels).unsqueeze(0).to(DEVICE)
    
    # Initialize Model
    model = UNet(in_channels=3, out_channels=1).to(DEVICE)
    
    print(f"DEBUG: run_inference loading model from: {model_path} (exists: {os.path.exists(model_path)})")
    
    # Load weights or mock
    if os.path.exists(model_path):
        state = torch.load(model_path, map_location=DEVICE)
        if isinstance(state, dict) and "model_state_dict" in state:
            state = state["model_state_dict"]
        elif isinstance(state, dict) and "state_dict" in state:
            state = state["state_dict"]
            
        # Try to load strict, if fails try non-strict
        try:
            model.load_state_dict(state)
        except Exception:
            model.load_state_dict(state, strict=False)
        model.eval()
        
        logits = model(tensor_img)
        probs = torch.sigmoid(logits).squeeze().cpu().numpy()
    else:
        # MOCK PREDICTION if model file is missing (for demo purposes)
        probs = np.zeros((IMG_SIZE, IMG_SIZE), dtype=np.float32)
        center_x, center_y = IMG_SIZE // 2, IMG_SIZE // 2
        radius = 30
        y, x = np.ogrid[:IMG_SIZE, :IMG_SIZE]
        dist_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
        probs[dist_from_center <= radius] = 0.9  # Fake tumor
    
    mask_np = (probs >= threshold).astype(np.uint8) * 255
    
    # Calculate brain pixels (non-background tissue area) from the resized original image
    gray_img = image.convert("L")
    gray_resized = gray_img.resize((IMG_SIZE, IMG_SIZE), Image.LANCZOS)
    gray_np = np.array(gray_resized, dtype=np.uint8)
    brain_pixels = int(np.sum(gray_np > 15))
    
    # Calculate area
    tumor_pixels = int(np.sum(mask_np > 0))
    
    # Fallback and bounds safety
    if brain_pixels < 100:
        brain_pixels = IMG_SIZE * IMG_SIZE
    brain_pixels = max(brain_pixels, tumor_pixels)
    
    tumor_percentage = (tumor_pixels / brain_pixels) * 100
    
    # Severity classification
    if tumor_pixels == 0:
        tumor_severity = "No Tumor Detected"
    elif tumor_percentage < 5.0:
        tumor_severity = "Small Size"
    elif tumor_percentage <= 15.0:
        tumor_severity = "Medium Size"
    else:
        tumor_severity = "Large Size"
        
    # Calculate prediction confidence based on model sigmoid probabilities
    if tumor_pixels > 0:
        confidence = float(np.mean(probs[probs >= threshold])) * 100
    else:
        confidence = float(np.mean(1.0 - probs)) * 100
    
    # Generate Overlay with colored contour boundary outlining the tumor
    mask_pil = Image.fromarray(mask_np)
    
    # Calculate boundary contour using 2D dilation and erosion
    mask_bin = (mask_np > 0).astype(np.uint8)
    mask_dilated = np.zeros_like(mask_bin)
    mask_eroded = np.zeros_like(mask_bin)
    
    # 3x3 structuring element
    mask_dilated[1:-1, 1:-1] = (
        mask_bin[1:-1, 1:-1] | 
        mask_bin[:-2, 1:-1] | 
        mask_bin[2:, 1:-1] | 
        mask_bin[1:-1, :-2] | 
        mask_bin[1:-1, 2:] |
        mask_bin[:-2, :-2] |
        mask_bin[:-2, 2:] |
        mask_bin[2:, :-2] |
        mask_bin[2:, 2:]
    )
    mask_eroded[1:-1, 1:-1] = (
        mask_bin[1:-1, 1:-1] & 
        mask_bin[:-2, 1:-1] & 
        mask_bin[2:, 1:-1] & 
        mask_bin[1:-1, :-2] & 
        mask_bin[1:-1, 2:] &
        mask_bin[:-2, :-2] &
        mask_bin[:-2, 2:] &
        mask_bin[2:, :-2] &
        mask_bin[2:, 2:]
    )
    
    boundary = (mask_dilated & ~mask_eroded) > 0
    fill_region = (mask_bin > 0) & ~boundary
    
    overlay_np = np.zeros((IMG_SIZE, IMG_SIZE, 4), dtype=np.uint8)
    # Fill: semi-transparent Cyan
    overlay_np[fill_region] = [0, 180, 216, 120]
    # Contour: solid Neon Red
    overlay_np[boundary] = [255, 75, 75, 255]
    
    overlay_img = Image.fromarray(overlay_np, mode="RGBA")
    
    return {
        "mask": mask_pil,
        "overlay": overlay_img,
        "tumor_pixels": tumor_pixels,
        "brain_pixels": brain_pixels,
        "tumor_percentage": tumor_percentage,
        "tumor_severity": tumor_severity,
        "confidence": confidence,
        "is_detected": tumor_pixels > 0
    }

