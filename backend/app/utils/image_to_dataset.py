import os
import numpy as np
import pandas as pd
from PIL import Image

def images_to_csv(image_dir: str, csv_path: str, size=(28, 28)):
    rows = []

    for fname in os.listdir(image_dir):
        if not fname.lower().endswith((".png", ".jpg", ".jpeg")):
            continue

        img_path = os.path.join(image_dir, fname)
        img = Image.open(img_path).convert("L")  # grayscale
        img = img.resize(size)

        arr = np.array(img).astype("float32") / 255.0
        rows.append(arr.flatten())   # 🔥 ONE IMAGE = ONE ROW

    if len(rows) < 2:
        raise ValueError("At least 2 images are required for CTGAN")

    df = pd.DataFrame(rows)
    df.to_csv(csv_path, index=False)
