import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from torchvision.utils import save_image
import numpy as np
from typing import Dict, Any, Optional
import os


class Generator(nn.Module):
    """DCGAN Generator"""

    def __init__(self, nz: int, ngf: int, nc: int = 1):
        super(Generator, self).__init__()
        self.nz = nz
        self.ngf = ngf
        self.nc = nc

        self.main = nn.Sequential(
            # Input is Z, going into a convolution
            nn.ConvTranspose2d(nz, ngf * 4, 4, 1, 0, bias=False),
            nn.BatchNorm2d(ngf * 4),
            nn.ReLU(True),

            # State size: (ngf*4) x 4 x 4
            nn.ConvTranspose2d(ngf * 4, ngf * 2, 4, 2, 1, bias=False),
            nn.BatchNorm2d(ngf * 2),
            nn.ReLU(True),

            # State size: (ngf*2) x 8 x 8
            nn.ConvTranspose2d(ngf * 2, ngf, 4, 2, 1, bias=False),
            nn.BatchNorm2d(ngf),
            nn.ReLU(True),

            # State size: (ngf) x 16 x 16
            nn.ConvTranspose2d(ngf, nc, 4, 2, 1, bias=False),
            nn.Tanh()
            # State size: (nc) x 32 x 32
        )

    def forward(self, input):
        return self.main(input)


class Discriminator(nn.Module):
    """DCGAN Discriminator"""

    def __init__(self, nc: int = 1, ndf: int = 64):
        super(Discriminator, self).__init__()
        self.nc = nc
        self.ndf = ndf

        self.main = nn.Sequential(
            # Input is (nc) x 32 x 32
            nn.Conv2d(nc, ndf, 4, 2, 1, bias=False),
            nn.LeakyReLU(0.2, inplace=True),

            # State size: (ndf) x 16 x 16
            nn.Conv2d(ndf, ndf * 2, 4, 2, 1, bias=False),
            nn.BatchNorm2d(ndf * 2),
            nn.LeakyReLU(0.2, inplace=True),

            # State size: (ndf*2) x 8 x 8
            nn.Conv2d(ndf * 2, ndf * 4, 4, 2, 1, bias=False),
            nn.BatchNorm2d(ndf * 4),
            nn.LeakyReLU(0.2, inplace=True),

            # State size: (ndf*4) x 4 x 4
            nn.Conv2d(ndf * 4, 1, 4, 1, 0, bias=False),
            nn.Sigmoid()
        )

    def forward(self, input):
        return self.main(input).view(-1, 1).squeeze(1)


class DCGANImageModel:
    """DCGAN for MNIST image generation"""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {
            "epochs": 50,
            "batch_size": 64,
            "learning_rate": 0.0002,
            "beta1": 0.5,
            "nz": 100,
            "ngf": 64,
            "ndf": 64,
        }
        self.device = torch.device("cpu")
        self.netG = None
        self.netD = None
        self.optimizerG = None
        self.optimizerD = None
        self.criterion = nn.BCELoss()
        self.dataloader = None

    def _download_mnist(self):
        """Download and prepare MNIST dataset"""
        transform = transforms.Compose([
            transforms.Resize(32),
            transforms.ToTensor(),
            transforms.Normalize((0.5,), (0.5,))
        ])

        dataset = datasets.MNIST(
            root="./data",
            train=True,
            download=True,
            transform=transform
        )

        self.dataloader = DataLoader(
            dataset,
            batch_size=self.config["batch_size"],
            shuffle=True,
            num_workers=0  # CPU only
        )

    def train(self, data=None, metadata: Optional[Dict] = None):
        """Train DCGAN on MNIST"""

        # Download MNIST if not already done
        if self.dataloader is None:
            self._download_mnist()

        # Initialize models
        self.netG = Generator(
            nz=self.config["nz"],
            ngf=self.config["ngf"],
            nc=1
        ).to(self.device)

        self.netD = Discriminator(
            nc=1,
            ndf=self.config["ndf"]
        ).to(self.device)

        # Initialize optimizers
        self.optimizerG = optim.Adam(
            self.netG.parameters(),
            lr=self.config["learning_rate"],
            betas=(self.config["beta1"], 0.999)
        )

        self.optimizerD = optim.Adam(
            self.netD.parameters(),
            lr=self.config["learning_rate"],
            betas=(self.config["beta1"], 0.999)
        )

        # Fixed noise for visualization
        fixed_noise = torch.randn(
            64, self.config["nz"], 1, 1, device=self.device
        )

        # Training loop
        for epoch in range(self.config["epochs"]):
            for i, (real_images, _) in enumerate(self.dataloader):
                batch_size = real_images.size(0)
                real_images = real_images.to(self.device)

                # Labels
                real_label = torch.ones(batch_size, device=self.device)
                fake_label = torch.zeros(batch_size, device=self.device)

                # Train Discriminator
                self.netD.zero_grad()

                output = self.netD(real_images)
                errD_real = self.criterion(output, real_label)
                errD_real.backward()
                D_x = output.mean().item()

                noise = torch.randn(
                    batch_size, self.config["nz"], 1, 1, device=self.device
                )
                fake_images = self.netG(noise)
                output = self.netD(fake_images.detach())
                errD_fake = self.criterion(output, fake_label)
                errD_fake.backward()
                D_G_z1 = output.mean().item()

                errD = errD_real + errD_fake
                self.optimizerD.step()

                # Train Generator
                self.netG.zero_grad()
                output = self.netD(fake_images)
                errG = self.criterion(output, real_label)
                errG.backward()
                D_G_z2 = output.mean().item()
                self.optimizerG.step()

                if i % 100 == 0:
                    print(
                        f"Epoch [{epoch+1}/{self.config['epochs']}] "
                        f"Batch [{i}/{len(self.dataloader)}] "
                        f"Loss_D: {errD.item():.4f} "
                        f"Loss_G: {errG.item():.4f} "
                        f"D(x): {D_x:.4f} "
                        f"D(G(z)): {D_G_z1:.4f}/{D_G_z2:.4f}"
                    )

            # Save sample images
            if (epoch + 1) % 10 == 0:
                with torch.no_grad():
                    fake = self.netG(fixed_noise)
                    os.makedirs("generated", exist_ok=True)
                    save_image(
                        fake,
                        f"generated/epoch_{epoch+1}.png",
                        nrow=8,
                        normalize=True
                    )

        return self

    def generate(self, num_samples: int, save_path: Optional[str] = None) -> str:
        """Generate synthetic images"""

        if self.netG is None:
            raise ValueError("Model not trained. Call train() first.")

        self.netG.eval()

        with torch.no_grad():
            noise = torch.randn(
                num_samples, self.config["nz"], 1, 1, device=self.device
            )
            fake_images = self.netG(noise)

        if save_path is None:
            save_path = "generated/synthetic_images.png"

        os.makedirs(
            os.path.dirname(save_path) if os.path.dirname(save_path) else ".",
            exist_ok=True
        )

        nrow = int(np.sqrt(num_samples))
        save_image(fake_images, save_path, nrow=nrow, normalize=True)

        return save_path

    def save(self, filepath: str):
        """Save trained model"""

        if self.netG is None or self.netD is None:
            raise ValueError("No model to save")

        os.makedirs(
            os.path.dirname(filepath) if os.path.dirname(filepath) else ".",
            exist_ok=True
        )

        torch.save(
            {
                "generator": self.netG.state_dict(),
                "discriminator": self.netD.state_dict(),
                "config": self.config,
            },
            filepath,
        )

    def load(self, filepath: str):
        """Load trained model"""

        checkpoint = torch.load(filepath, map_location=self.device)
        self.config = checkpoint["config"]

        self.netG = Generator(
            nz=self.config["nz"],
            ngf=self.config["ngf"],
            nc=1
        ).to(self.device)

        self.netD = Discriminator(
            nc=1,
            ndf=self.config["ndf"]
        ).to(self.device)

        self.netG.load_state_dict(checkpoint["generator"])
        self.netD.load_state_dict(checkpoint["discriminator"])


if __name__ == "__main__":
    model = DCGANImageModel({
        "epochs": 10,  # start small
        "batch_size": 64,
        "learning_rate": 0.0002,
        "beta1": 0.5,
        "nz": 100,
        "ngf": 64,
        "ndf": 64,
    })

    model.train()
    model.generate(64, "generated/final.png")
