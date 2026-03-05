import logging
import math
import time
from typing import Dict, Any, Optional

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ImageCSVDataset(Dataset):
    """PyTorch Dataset for image data stored in a CSV file.

    Each row = one image, each column = one pixel value (flattened).
    """

    def __init__(self, csv_path: str, min_rows: int = 1000, max_rows: int = 5000):
        logger.info("Loading image CSV dataset from %s", csv_path)
        df = pd.read_csv(csv_path)
        if df.empty:
            raise ValueError("CSV file is empty.")

        logger.info("Original dataset shape: %s", df.shape)

        # Automatically remove label column if present (e.g. MNIST-style: label + 784 pixels)
        label_removed = False
        if df.shape[1] == 785:
            df = df.drop(columns=df.columns[0])
            label_removed = True
        logger.info("Label column removed: %s", "Yes" if label_removed else "No")

        if df.shape[1] == 0:
            raise ValueError("No pixel columns found after preprocessing.")

        # Expand small datasets to improve GAN training stability
        original_len = len(df)
        if original_len < min_rows:
            repeat_factor = int(np.ceil(min_rows / max(1, original_len)))
            df = pd.concat([df] * repeat_factor, ignore_index=True)
            logger.info(
                "Dataset expansion applied: Yes (from %d to %d rows)",
                original_len,
                len(df),
            )
        else:
            logger.info("Dataset expansion applied: No")

        # Limit very large datasets for faster training
        if len(df) > max_rows:
            before = len(df)
            df = df.sample(n=max_rows, random_state=42).reset_index(drop=True)
            logger.info(
                "Dataset downsampled for training: from %d to %d rows",
                before,
                len(df),
            )

        # Ensure numeric pixel data; non-numeric values become 0
        df = df.apply(pd.to_numeric, errors="coerce").fillna(0)

        self.df = df
        self.data = df.values.astype(np.float32)
        self.num_pixels = self.data.shape[1]

        image_size = int(np.sqrt(self.num_pixels))
        if image_size * image_size != self.num_pixels:
            raise ValueError(
                f"Number of columns ({self.num_pixels}) does not form a square image."
            )

        self.image_size = image_size
        logger.info("Detected image size: %dx%d", self.image_size, self.image_size)

        # Determine if original data is in [0, 255] or already scaled
        max_val = float(np.nanmax(self.data))
        self.scale_to_255 = max_val > 1.0
        logger.info(
            "Final dataset shape for training: %s (scale_to_255=%s)",
            self.data.shape,
            self.scale_to_255,
        )

    def __len__(self) -> int:
        return self.data.shape[0]

    def __getitem__(self, idx: int) -> torch.Tensor:
        row = self.data[idx]
        x = torch.from_numpy(row)

        # Reshape to (1, H, W)
        x = x.view(1, self.image_size, self.image_size)

        # Normalize pixel values to [0, 1] if necessary, then to [-1, 1]
        if self.scale_to_255:
            x = x / 255.0

        x = x * 2.0 - 1.0
        return x


def _nearest_power_of_two(n: int, min_value: int = 8, max_value: int = 64) -> int:
    """Return the nearest power-of-two size within [min_value, max_value]."""
    power = 2 ** round(math.log2(max(n, 1)))
    power = max(min_value, min(max_value, int(power)))
    return power


class Generator(nn.Module):
    """DCGAN Generator that adapts to the target image size."""

    def __init__(self, nz: int, ngf: int, nc: int, image_size: int):
        super(Generator, self).__init__()
        self.nz = nz
        self.ngf = ngf
        self.nc = nc

        self.model_image_size = _nearest_power_of_two(image_size)
        num_upsamples = int(math.log2(self.model_image_size)) - 2  # from 4x4 to target

        layers = []
        in_channels = nz
        out_channels = ngf * (2 ** (num_upsamples - 1)) if num_upsamples > 0 else ngf

        # First layer: from latent vector to 4x4 feature map
        layers.extend(
            [
                nn.ConvTranspose2d(in_channels, out_channels, 4, 1, 0, bias=False),
                nn.BatchNorm2d(out_channels),
                nn.ReLU(True),
            ]
        )

        # Successive upsampling layers doubling spatial dimensions
        for i in range(num_upsamples - 1, 0, -1):
            in_c = out_channels
            out_c = ngf * (2 ** (i - 1)) if i > 0 else ngf
            layers.extend(
                [
                    nn.ConvTranspose2d(in_c, out_c, 4, 2, 1, bias=False),
                    nn.BatchNorm2d(out_c),
                    nn.ReLU(True),
                ]
            )
            out_channels = out_c

        # Final layer to get (nc, H, W)
        layers.extend(
            [
                nn.ConvTranspose2d(out_channels, nc, 4, 2, 1, bias=False),
                nn.Tanh(),
            ]
        )

        self.main = nn.Sequential(*layers)

    def forward(self, input: torch.Tensor) -> torch.Tensor:
        return self.main(input)


class Discriminator(nn.Module):
    """DCGAN Discriminator that adapts to the target image size."""

    def __init__(self, nc: int, ndf: int, image_size: int):
        super(Discriminator, self).__init__()
        self.nc = nc
        self.ndf = ndf

        self.model_image_size = _nearest_power_of_two(image_size)
        num_downsamples = int(math.log2(self.model_image_size)) - 2  # down to 4x4

        layers = []
        in_channels = nc
        out_channels = ndf

        # First layer
        layers.extend(
            [
                nn.Conv2d(in_channels, out_channels, 4, 2, 1, bias=False),
                nn.LeakyReLU(0.2, inplace=True),
            ]
        )

        # Successive downsampling layers halving spatial dimensions
        for i in range(1, num_downsamples):
            in_c = out_channels
            out_c = ndf * (2 ** i)
            layers.extend(
                [
                    nn.Conv2d(in_c, out_c, 4, 2, 1, bias=False),
                    nn.BatchNorm2d(out_c),
                    nn.LeakyReLU(0.2, inplace=True),
                ]
            )
            out_channels = out_c

        # Final layer to get scalar output
        layers.extend(
            [
                nn.Conv2d(out_channels, 1, 4, 1, 0, bias=False),
                nn.Sigmoid(),
            ]
        )

        self.main = nn.Sequential(*layers)

    def forward(self, input: torch.Tensor) -> torch.Tensor:
        return self.main(input).view(-1, 1).squeeze(1)


class DCGANImageModel:
    """DCGAN model for synthetic image generation from CSV-based datasets."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        default_config = {
            "epochs": 20,
            "batch_size": 64,
            "learning_rate": 0.0002,
            "beta1": 0.5,
            "nz": 100,
            "ngf": 64,
            "ndf": 64,
        }
        if config:
            default_config.update(config)
        self.config = default_config

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        logger.info("DCGANImageModel initialized. Training device: %s", self.device)
        self.netG: Optional[Generator] = None
        self.netD: Optional[Discriminator] = None
        self.optimizerG: Optional[optim.Adam] = None
        self.optimizerD: Optional[optim.Adam] = None
        self.criterion = nn.BCELoss()
        self.dataloader: Optional[DataLoader] = None
        self.image_size: Optional[int] = None
        self.model_image_size: Optional[int] = None
        self.scale_to_255: bool = False

    def _prepare_dataloader(self, csv_path: str):
        """Create DataLoader from a CSV file of flattened pixels."""
        dataset = ImageCSVDataset(csv_path)
        self.image_size = dataset.image_size
        self.model_image_size = _nearest_power_of_two(self.image_size)
        self.scale_to_255 = dataset.scale_to_255

        pin_memory = self.device.type == "cuda"
        self.dataloader = DataLoader(
            dataset,
            batch_size=self.config["batch_size"],
            shuffle=True,
            num_workers=2,
            pin_memory=pin_memory,
        )
        logger.info(
            "DataLoader prepared: batch_size=%d, num_workers=%d, pin_memory=%s",
            self.config["batch_size"],
            2,
            pin_memory,
        )

    def train(self, csv_path: str, metadata: Optional[Dict] = None):
        """Train DCGAN on an image dataset provided as a CSV file."""
        logger.info("Starting GAN training for image dataset: %s", csv_path)
        start_time = time.time()
        if self.dataloader is None:
            self._prepare_dataloader(csv_path)

        assert self.image_size is not None
        assert self.model_image_size is not None

        # Initialize models
        self.netG = Generator(
            nz=self.config["nz"],
            ngf=self.config["ngf"],
            nc=1,
            image_size=self.model_image_size,
        ).to(self.device)

        self.netD = Discriminator(
            nc=1,
            ndf=self.config["ndf"],
            image_size=self.model_image_size,
        ).to(self.device)

        # Initialize optimizers
        self.optimizerG = optim.Adam(
            self.netG.parameters(),
            lr=self.config["learning_rate"],
            betas=(self.config["beta1"], 0.999),
        )

        self.optimizerD = optim.Adam(
            self.netD.parameters(),
            lr=self.config["learning_rate"],
            betas=(self.config["beta1"], 0.999),
        )

        logger.info(
            "Training device: %s | epochs=%d",
            self.device,
            self.config["epochs"],
        )

        # Training loop
        for epoch in range(self.config["epochs"]):
            epoch_D_loss = 0.0
            epoch_G_loss = 0.0
            batches = 0

            for i, real_images in enumerate(self.dataloader):
                batch_size = real_images.size(0)
                real_images = real_images.to(self.device)

                # Resize real images to model_image_size if needed
                if self.model_image_size != self.image_size:
                    real_images = F.interpolate(
                        real_images,
                        size=(self.model_image_size, self.model_image_size),
                        mode="bilinear",
                        align_corners=False,
                    )

                # Labels
                real_label = torch.ones(batch_size, device=self.device)
                fake_label = torch.zeros(batch_size, device=self.device)

                # ---------------------
                #  Train Discriminator
                # ---------------------
                assert self.netD is not None
                assert self.netG is not None

                self.netD.zero_grad()

                output = self.netD(real_images)
                errD_real = self.criterion(output, real_label)
                errD_real.backward()

                noise = torch.randn(
                    batch_size,
                    self.config["nz"],
                    1,
                    1,
                    device=self.device,
                )
                fake_images = self.netG(noise)
                output = self.netD(fake_images.detach())
                errD_fake = self.criterion(output, fake_label)
                errD_fake.backward()

                errD = errD_real + errD_fake
                self.optimizerD.step()
                epoch_D_loss += errD.item()

                # -----------------
                #  Train Generator
                # -----------------
                self.netG.zero_grad()
                output = self.netD(fake_images)
                errG = self.criterion(output, real_label)
                errG.backward()
                self.optimizerG.step()
                epoch_G_loss += errG.item()
                batches += 1

            if batches > 0:
                avg_D = epoch_D_loss / batches
                avg_G = epoch_G_loss / batches
            else:
                avg_D = avg_G = 0.0

            logger.info(
                "Epoch %d/%d | Loss_D: %.4f | Loss_G: %.4f",
                epoch + 1,
                self.config["epochs"],
                avg_D,
                avg_G,
            )

        elapsed = time.time() - start_time
        logger.info("GAN training completed in %.1f seconds", elapsed)
        return self

    def generate(self, num_samples: int) -> pd.DataFrame:
        """Generate synthetic images and return them as a flattened pixel CSV (DataFrame)."""
        if self.netG is None:
            raise ValueError("Model not trained. Call train() first.")

        assert self.image_size is not None
        assert self.model_image_size is not None

        logger.info("Starting synthetic image generation: num_samples=%d", num_samples)
        start_time = time.time()

        self.netG.eval()

        batch_size = min(128, max(1, self.config.get("batch_size", 64)))
        images = []

        with torch.no_grad():
            remaining = num_samples
            while remaining > 0:
                cur_bs = min(batch_size, remaining)
                noise = torch.randn(
                    cur_bs,
                    self.config["nz"],
                    1,
                    1,
                    device=self.device,
                )
                fake_batch = self.netG(noise)

                # Resize back to original image size if we used a different internal size
                if self.model_image_size != self.image_size:
                    fake_batch = F.interpolate(
                        fake_batch,
                        size=(self.image_size, self.image_size),
                        mode="bilinear",
                        align_corners=False,
                    )

                images.append(fake_batch)
                remaining -= cur_bs

            fake_images = torch.cat(images, dim=0)

            # Denormalize from [-1, 1] to [0, 1], optionally to [0, 255]
            fake_images = (fake_images + 1.0) / 2.0
            if self.scale_to_255:
                fake_images = fake_images * 255.0

            fake_images = fake_images.clamp(0.0, 255.0)

        # Flatten to rows of pixels
        flat = fake_images.view(num_samples, -1).cpu().numpy()

        columns = [f"pixel_{i}" for i in range(flat.shape[1])]
        synthetic_df = pd.DataFrame(flat, columns=columns)
        elapsed = time.time() - start_time
        logger.info(
            "Synthetic dataset generation completed | shape=%s | time=%.1f seconds",
            synthetic_df.shape,
            elapsed,
        )
        return synthetic_df

    def save(self, filepath: str):
        """Save trained model."""
        if self.netG is None or self.netD is None:
            raise ValueError("No model to save")

        torch.save(
            {
                "generator": self.netG.state_dict(),
                "discriminator": self.netD.state_dict(),
                "config": self.config,
                "image_size": self.image_size,
                "model_image_size": self.model_image_size,
                "scale_to_255": self.scale_to_255,
            },
            filepath,
        )

    def load(self, filepath: str):
        """Load trained model."""
        checkpoint = torch.load(filepath, map_location=self.device)
        self.config = checkpoint["config"]
        self.image_size = checkpoint.get("image_size")
        self.model_image_size = checkpoint.get(
            "model_image_size",
            _nearest_power_of_two(self.image_size or 32),
        )
        self.scale_to_255 = checkpoint.get("scale_to_255", False)

        assert self.image_size is not None
        assert self.model_image_size is not None

        self.netG = Generator(
            nz=self.config["nz"],
            ngf=self.config["ngf"],
            nc=1,
            image_size=self.model_image_size,
        ).to(self.device)

        self.netD = Discriminator(
            nc=1,
            ndf=self.config["ndf"],
            image_size=self.model_image_size,
        ).to(self.device)

        self.netG.load_state_dict(checkpoint["generator"])
        self.netD.load_state_dict(checkpoint["discriminator"])
