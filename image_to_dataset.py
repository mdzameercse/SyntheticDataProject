import os
import pandas as pd
from PIL import Image
import numpy as np

INPUT_DIR = "image_experiment/input_images"
OUTPUT_CSV = "image_experiment/output_dataset/image_dataset.csv"

rows = []

for filename in os.listdir(INPUT_DIR):
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        path = os.path.join(INPUT_DIR, filename)

        img = Image.open(path).convert("L")  # grayscale
        img = img.resize((28, 28))           # fixed size (MNIST-like)

        arr = np.array(img).flatten()        # 28*28 = 784 values
        rows.append(arr)

df = pd.DataFrame(rows)
df.to_csv(OUTPUT_CSV, index=False)

print("✅ Image dataset saved as:", OUTPUT_CSV)
print("Shape:", df.shape)

