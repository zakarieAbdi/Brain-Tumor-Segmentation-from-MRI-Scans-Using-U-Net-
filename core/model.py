import torch
import torch.nn as nn


class ConvBlock(nn.Module):
    """Two Conv2d layers with BatchNorm + ReLU each, matching the trained model's 'conv' sub-module."""
    def __init__(self, in_channels, out_channels):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1, bias=True),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1, bias=True),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
        )

    def forward(self, x):
        return self.conv(x)


class UNet(nn.Module):
    """
    U-Net architecture whose layer names EXACTLY match best_unet_lgg.pth:
        Encoder : down1, down2, down3, down4
        Bridge  : bridge
        Decoder : up4, conv4, up3, conv3, up2, conv2, up1, conv1
        Output  : final
    """
    def __init__(self, in_channels=3, out_channels=1):
        super().__init__()

        # --- Encoder (no explicit 'inc'; first encoder is down1) ---
        self.down1 = ConvBlock(in_channels, 64)
        self.down2 = ConvBlock(64, 128)
        self.down3 = ConvBlock(128, 256)
        self.down4 = ConvBlock(256, 512)

        self.pool = nn.MaxPool2d(2, 2)

        # --- Bridge ---
        self.bridge = ConvBlock(512, 1024)

        # --- Decoder ---
        self.up4   = nn.ConvTranspose2d(1024, 512, kernel_size=2, stride=2)
        self.conv4 = ConvBlock(1024, 512)   # 512 (up) + 512 (skip) = 1024

        self.up3   = nn.ConvTranspose2d(512, 256, kernel_size=2, stride=2)
        self.conv3 = ConvBlock(512, 256)    # 256 + 256 = 512

        self.up2   = nn.ConvTranspose2d(256, 128, kernel_size=2, stride=2)
        self.conv2 = ConvBlock(256, 128)    # 128 + 128 = 256

        self.up1   = nn.ConvTranspose2d(128, 64, kernel_size=2, stride=2)
        self.conv1 = ConvBlock(128, 64)     # 64  + 64  = 128

        # --- Output ---
        self.final = nn.Conv2d(64, out_channels, kernel_size=1)

    def forward(self, x):
        # Encoder
        e1 = self.down1(x)
        e2 = self.down2(self.pool(e1))
        e3 = self.down3(self.pool(e2))
        e4 = self.down4(self.pool(e3))

        # Bridge
        b = self.bridge(self.pool(e4))

        # Decoder with skip connections
        d4 = self.conv4(torch.cat([self.up4(b),  e4], dim=1))
        d3 = self.conv3(torch.cat([self.up3(d4), e3], dim=1))
        d2 = self.conv2(torch.cat([self.up2(d3), e2], dim=1))
        d1 = self.conv1(torch.cat([self.up1(d2), e1], dim=1))

        return self.final(d1)
