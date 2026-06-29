import numpy as np
from PIL import Image

def generate_simulated_mri():
    # Create black canvas
    arr = np.zeros((256, 256), dtype=np.uint8)

    # Draw brain tissue (ellipse shape)
    for y in range(256):
        for x in range(256):
            # Brain boundary ellipse
            if ((x - 128)**2 / 80**2 + (y - 128)**2 / 105**2) <= 1.0:
                arr[y, x] = 85 + np.random.randint(-8, 8)
                
                # Darker ventricles in the center
                if ((x - 108)**2 / 12**2 + (y - 115)**2 / 28**2) <= 1.0 or ((x - 148)**2 / 12**2 + (y - 115)**2 / 28**2) <= 1.0:
                    arr[y, x] = 25 + np.random.randint(-5, 5)
                
                # Bright tumor region on one side
                if ((x - 130)**2 + (y - 150)**2) <= 24**2:
                    arr[y, x] = 210 + np.random.randint(-12, 12)

    img = Image.fromarray(arr)
    img.save("scratch/test_scan.png")
    print("Successfully generated scratch/test_scan.png")

if __name__ == "__main__":
    generate_simulated_mri()
