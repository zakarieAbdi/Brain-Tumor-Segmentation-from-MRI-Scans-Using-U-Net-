import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from core.model import UNet

# 1. Custom Dataset simulating multi-modal MRI scans (T1, T2, FLAIR)
class SyntheticMultiModalDataset(Dataset):
    def __init__(self, num_samples=20, img_size=128):
        self.num_samples = num_samples
        self.img_size = img_size

    def __len__(self):
        return self.num_samples

    def __getitem__(self, idx):
        # Generate synthetic MRI modalities
        # Channel 0: T1-weighted scan (mostly gray/white matter structures)
        t1_slice = np.random.normal(loc=0.4, scale=0.1, size=(self.img_size, self.img_size))
        
        # Channel 1: T2-weighted scan (high signal in CSF/fluid)
        t2_slice = np.random.normal(loc=0.6, scale=0.1, size=(self.img_size, self.img_size))
        
        # Channel 2: FLAIR scan (fluid suppressed, hyperintense tumor lesion)
        flair_slice = np.random.normal(loc=0.3, scale=0.1, size=(self.img_size, self.img_size))
        
        # Create a synthetic tumor region in the center
        center_x, center_y = self.img_size // 2, self.img_size // 2
        radius = np.random.randint(10, 25)
        
        y, x = np.ogrid[:self.img_size, :self.img_size]
        dist_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
        tumor_mask = (dist_from_center <= radius).astype(np.float32)
        
        # Add hyperintensity to FLAIR channel where the tumor is
        flair_slice[dist_from_center <= radius] += 0.5
        
        # Stack modalities along the channel dimension -> shape: (3, img_size, img_size)
        stacked_channels = np.stack([t1_slice, t2_slice, flair_slice], axis=0)
        
        # Clip to valid range [0, 1]
        stacked_channels = np.clip(stacked_channels, 0.0, 1.0)
        
        return torch.tensor(stacked_channels, dtype=torch.float32), torch.tensor(tumor_mask, dtype=torch.float32).unsqueeze(0)

def main():
    print("=" * 60)
    print("       NEUROSEG AI - MULTI-MODAL U-NET TRAINING CONSOLE")
    print("=" * 60)
    print("Initializing Multi-Modal Dataset (T1, T2, FLAIR)...")
    
    dataset = SyntheticMultiModalDataset(num_samples=16, img_size=128)
    dataloader = DataLoader(dataset, batch_size=4, shuffle=True)
    
    print(f"Dataset Loaded. Input Batch Shape: (Batch Size, Channels [T1, T2, FLAIR], Height, Width)")
    print(f"Target Mask Shape: (Batch Size, Channels [Mask], Height, Width)")
    
    # 2. Instantiate U-Net with in_channels=3 for multi-modal scans
    print("\nInstantiating U-Net Model (in_channels=3, out_channels=1)...")
    model = UNet(in_channels=3, out_channels=1)
    
    # Loss & Optimizer
    criterion = nn.BCEWithLogitsLoss()
    optimizer = optim.AdamW(model.parameters(), lr=0.001)
    
    print("\nStarting Training Demonstration (5 Epochs)...")
    model.train()
    
    for epoch in range(1, 6):
        epoch_loss = 0.0
        for batch_idx, (inputs, targets) in enumerate(dataloader):
            optimizer.zero_grad()
            
            # Forward pass
            outputs = model(inputs)
            loss = criterion(outputs, targets)
            
            # Backward pass
            loss.backward()
            optimizer.step()
            
            epoch_loss += loss.item()
            
        print(f"Epoch [{epoch}/5] - Loss: {epoch_loss / len(dataloader):.4f}")
        
    print("\nTraining completed successfully!")
    
    # Save simulated multi-modal weights
    weights_dir = "models"
    os.makedirs(weights_dir, exist_ok=True)
    save_path = os.path.join(weights_dir, "best_unet_multimodal_simulation.pth")
    torch.save(model.state_dict(), save_path)
    print(f"Multi-modal weights saved to: {save_path}")
    print("=" * 60)

if __name__ == "__main__":
    main()
