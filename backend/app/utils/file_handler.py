# import os
# import pandas as pd
# from typing import Optional, Tuple
# import uuid

# UPLOAD_DIR = "uploads"
# DOWNLOAD_DIR = "downloads"
# GENERATED_DIR = "generated"

# def save_uploaded_file(file_content: bytes, filename: str, file_type: str) -> str:
#     """Save uploaded file and return file path"""
#     file_id = str(uuid.uuid4())
#     ext = os.path.splitext(filename)[1]
#     filepath = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")
    
#     os.makedirs(UPLOAD_DIR, exist_ok=True)
#     with open(filepath, "wb") as f:
#         f.write(file_content)
    
#     return filepath

# def load_dataset(filepath: str, data_type: str) -> Tuple[pd.DataFrame, Optional[dict]]:
#     """Load dataset based on type"""
#     if data_type in ["tabular", "time-series"]:
#         df = pd.read_csv(filepath)
#         metadata = {
#             "columns": [str(col) for col in df.columns.tolist()],
#             "shape": list(df.shape),
#             "dtypes": {str(k): str(v) for k, v in df.dtypes.to_dict().items()}
#         }
#         return df, metadata
#     elif data_type == "text":
#         with open(filepath, "r", encoding="utf-8") as f:
#             text = f.read()
#         # Convert to DataFrame with single column
#         df = pd.DataFrame({"text": text.split("\n")})
#         metadata = {"type": "text", "lines": len(df)}
#         return df, metadata
#     else:
#         raise ValueError(f"Unknown data type: {data_type}")

# def save_generated_data(data: pd.DataFrame, file_id: str, format: str = "csv") -> str:
#     """Save generated synthetic data"""
#     os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    
#     if format == "csv":
#         filepath = os.path.join(DOWNLOAD_DIR, f"{file_id}.csv")
#         data.to_csv(filepath, index=False)
#     elif format == "txt":
#         filepath = os.path.join(DOWNLOAD_DIR, f"{file_id}.txt")
#         if "text" in data.columns:
#             data["text"].to_csv(filepath, index=False, header=False)
#         else:
#             data.to_csv(filepath, index=False, header=False)
#     else:
#         raise ValueError(f"Unknown format: {format}")
    
#     return filepath

# def get_file_path(file_id: str) -> Optional[str]:
#     """Get file path by ID"""
#     filepath = os.path.join(DOWNLOAD_DIR, f"{file_id}.csv")
#     if os.path.exists(filepath):
#         return filepath
    
#     filepath = os.path.join(DOWNLOAD_DIR, f"{file_id}.txt")
#     if os.path.exists(filepath):
#         return filepath
    
#     filepath = os.path.join(DOWNLOAD_DIR, f"{file_id}.png")
#     if os.path.exists(filepath):
#         return filepath
    
#     return None


import os
import uuid
from typing import Optional, Tuple

import pandas as pd

UPLOAD_DIR = "uploads"
DOWNLOAD_DIR = "downloads"
GENERATED_DIR = "generated"


def save_uploaded_file(file_content: bytes, filename: str, file_type: str) -> str:
    """Save uploaded file and return file path."""
    file_id = str(uuid.uuid4())
    ext = os.path.splitext(filename)[1]
    filepath = os.path.join(UPLOAD_DIR, f"{file_id}{ext}")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    with open(filepath, "wb") as f:
        f.write(file_content)

    return filepath


def load_dataset(filepath: str, data_type: str) -> Tuple[pd.DataFrame, Optional[dict]]:
    """Load dataset based on type.

    Supported types:
    - tabular (CSV)
    - time-series (CSV)
    - image (CSV of flattened pixels)
    - text (TXT, one sample per line)
    """
    if data_type in ["tabular", "time-series", "image"]:
        df = pd.read_csv(filepath)
        metadata = {
            "columns": [str(col) for col in df.columns.tolist()],
            "shape": list(df.shape),
            "dtypes": {str(k): str(v) for k, v in df.dtypes.to_dict().items()},
        }
        return df, metadata

    if data_type == "text":
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
        df = pd.DataFrame({"text": lines})
        metadata = {"type": "text", "lines": len(lines)}
        return df, metadata

    raise ValueError(
        f"Unsupported data type: {data_type}. "
        "Supported types: 'tabular', 'time-series', 'image', 'text'."
    )


def save_generated_data(
    data: pd.DataFrame, file_id: str, format: str = "csv"
) -> str:
    """Save generated synthetic data (CSV only)."""
    if format != "csv":
        raise ValueError("Only CSV format is supported for saving data.")

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    filepath = os.path.join(DOWNLOAD_DIR, f"{file_id}.csv")
    data.to_csv(filepath, index=False)
    return filepath


def get_file_path(file_id: str) -> Optional[str]:
    """Get file path by ID (CSV only)."""
    filepath = os.path.join(DOWNLOAD_DIR, f"{file_id}.csv")
    if os.path.exists(filepath):
        return filepath
    return None
