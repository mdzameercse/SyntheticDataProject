import os
import time
from typing import Tuple

import numpy as np
import pandas as pd
import requests


API_BASE = "http://localhost:8000"


def wait_for_api(timeout_s: int = 30) -> None:
    start = time.time()
    while time.time() - start < timeout_s:
        try:
            r = requests.get(f"{API_BASE}/")
            if r.status_code == 200:
                return
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError("Backend API did not start in time.")


def write_image_csv(
    path: str,
    rows: int,
    image_size: int,
    include_label_col: bool = False,
) -> Tuple[int, int]:
    pixels = image_size * image_size
    rng = np.random.default_rng(123)
    data = rng.integers(0, 256, size=(rows, pixels), dtype=np.int32)
    df = pd.DataFrame(data)
    if include_label_col:
        labels = rng.integers(0, 10, size=(rows, 1), dtype=np.int32)
        df = pd.concat([pd.DataFrame(labels), df], axis=1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    return rows, df.shape[1]


def upload(csv_path: str) -> str:
    with open(csv_path, "rb") as f:
        files = {"file": (os.path.basename(csv_path), f, "text/csv")}
        data = {"data_type": "image"}
        r = requests.post(f"{API_BASE}/upload/", files=files, data=data, timeout=300)
        r.raise_for_status()
        return r.json()["file_id"]


def generate(file_id: str, num_samples: int) -> str:
    payload = {
        "file_id": file_id,
        "num_samples": num_samples,
        "config": {"epochs": 1, "batch_size": 32},
    }
    r = requests.post(f"{API_BASE}/generate/image", json=payload, timeout=300)
    r.raise_for_status()
    return r.json()["file_id"]


def download_df(file_id: str) -> pd.DataFrame:
    r = requests.get(f"{API_BASE}/download/{file_id}", timeout=300)
    r.raise_for_status()
    from io import StringIO

    return pd.read_csv(StringIO(r.text))


def assert_shape(df: pd.DataFrame, expected_rows: int, expected_cols: int) -> None:
    if df.shape[0] != expected_rows:
        raise AssertionError(f"Expected {expected_rows} rows, got {df.shape[0]}")
    if df.shape[1] != expected_cols:
        raise AssertionError(f"Expected {expected_cols} cols, got {df.shape[1]}")


def main() -> None:
    wait_for_api()

    base_dir = os.path.join(os.path.dirname(__file__), "_tmp_image_tests")

    tests = [
        {
            "name": "single_row_with_label_785cols",
            "rows": 1,
            "image_size": 28,
            "include_label": True,
            "expected_cols": 28 * 28,
            "num_samples": 7,
        },
        {
            "name": "small_25_rows_28x28",
            "rows": 25,
            "image_size": 28,
            "include_label": False,
            "expected_cols": 28 * 28,
            "num_samples": 11,
        },
        {
            "name": "large_1200_rows_32x32",
            "rows": 1200,
            "image_size": 32,
            "include_label": False,
            "expected_cols": 32 * 32,
            "num_samples": 13,
        },
    ]

    for run in range(2):
        print(f"\n=== E2E run {run + 1}/2 ===")
        for t in tests:
            csv_path = os.path.join(base_dir, f"{t['name']}.csv")
            _, cols_written = write_image_csv(
                csv_path,
                rows=t["rows"],
                image_size=t["image_size"],
                include_label_col=t["include_label"],
            )
            print(f"\n[{t['name']}] wrote CSV with rows={t['rows']} cols={cols_written}")

            uploaded_id = upload(csv_path)
            print(f"[{t['name']}] uploaded file_id={uploaded_id}")

            out_id = generate(uploaded_id, num_samples=t["num_samples"])
            print(f"[{t['name']}] generated file_id={out_id}")

            out_df = download_df(out_id)
            assert_shape(out_df, expected_rows=t["num_samples"], expected_cols=t["expected_cols"])
            print(f"[{t['name']}] OK output shape={out_df.shape}")

    print("\nAll image pipeline tests passed.")


if __name__ == "__main__":
    main()

