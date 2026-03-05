# import pandas as pd
# import numpy as np
# from PIL import Image
# import os

# INPUT_CSV = "image_experiment/output_dataset/generated_image_dataset.csv"
# OUTPUT_DIR = "image_experiment/output_images"

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# df = pd.read_csv(INPUT_CSV)

# for i, row in df.iterrows():
#     pixels = row.values.astype(np.uint8)
#     img_array = pixels.reshape(28, 28)

#     img = Image.fromarray(img_array, mode="L")
#     img.save(f"{OUTPUT_DIR}/image_{i}.png")

# print("✅ Images reconstructed in:", OUTPUT_DIR)

import pandas as pd
import numpy as np
from PIL import Image
import os

INPUT_CSV = os.path.join("image_experiment", "output_dataset", "generated_image_dataset.csv")
OUTPUT_DIR = os.path.join("image_experiment", "output_images")

os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(INPUT_CSV)

for i, row in df.iterrows():
    pixels = row.values.astype(np.uint8)

    img_array = pixels.reshape(28, 28)

    img = Image.fromarray(img_array, mode="L")

    output_path = os.path.join(OUTPUT_DIR, f"image_{i}.png")
    img.save(output_path)

print("Images reconstructed in:", OUTPUT_DIR)