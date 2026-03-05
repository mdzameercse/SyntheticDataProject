import logging
import time
from typing import Optional, Dict, Any
import os
import uuid

import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.models.ctgan_model import CTGANModel
from app.models.timegan_model import TimeGANModel
from app.models.dcgan_image import DCGANImageModel
from app.utils.config import MODEL_CONFIG
from app.utils.file_handler import UPLOAD_DIR, load_dataset, save_generated_data


router = APIRouter()
logger = logging.getLogger(__name__)


class GenerateRequest(BaseModel):
    file_id: str
    num_samples: int = 1000
    config: Optional[Dict[str, Any]] = None


@router.post("/tabular")
async def generate_tabular(request: GenerateRequest):
    """Generate synthetic tabular data using CTGAN."""
    try:
        filepath = os.path.join(UPLOAD_DIR, f"{request.file_id}.csv")
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="File not found")

        data, metadata = load_dataset(filepath, "tabular")

        config = request.config or MODEL_CONFIG["ctgan"]

        model = CTGANModel(config=config)
        model.train(data, metadata)

        synthetic_data = model.generate(request.num_samples)

        file_id = str(uuid.uuid4())
        save_generated_data(synthetic_data, file_id, "csv")

        return {
            "file_id": file_id,
            "num_samples": len(synthetic_data),
            "columns": [str(col) for col in synthetic_data.columns.tolist()],
            "message": "Synthetic tabular data generated successfully",
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating tabular data: {str(e)}",
        )


@router.post("/time-series")
async def generate_time_series(request: GenerateRequest):
    """Generate synthetic time-series data using TimeGAN."""
    try:
        filepath = os.path.join(UPLOAD_DIR, f"{request.file_id}.csv")
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="File not found")

        data, metadata = load_dataset(filepath, "time-series")

        config = request.config or MODEL_CONFIG["timegan"]

        model = TimeGANModel(config=config)
        model.train(data, metadata)

        synthetic_data = model.generate(request.num_samples)

        file_id = str(uuid.uuid4())
        save_generated_data(synthetic_data, file_id, "csv")

        return {
            "file_id": file_id,
            "num_samples": len(synthetic_data),
            "columns": [str(col) for col in synthetic_data.columns.tolist()],
            "message": "Synthetic time-series data generated successfully",
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating time-series data: {str(e)}",
        )


@router.post("/text")
async def generate_text(request: GenerateRequest):
    """Generate synthetic text data using GPT-2 + LoRA."""
    try:
        # Lazy import so backend can run without text dependencies installed
        from app.models.text_gpt_lora import TextGPTLoRAModel

        filepath = os.path.join(UPLOAD_DIR, f"{request.file_id}.txt")
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="File not found")

        # Text datasets are loaded separately inside the text model; here we just read raw text
        data, metadata = load_dataset(filepath, "text")  # type: ignore[arg-type]

        config = request.config or MODEL_CONFIG["gpt2_lora"]

        model = TextGPTLoRAModel(config=config)
        model.train(data, metadata)

        generated_texts = model.generate(
            request.num_samples,
            max_length=100,
        )

        synthetic_data = pd.DataFrame({"text": generated_texts})

        file_id = str(uuid.uuid4())
        save_generated_data(synthetic_data, file_id, "csv")

        return {
            "file_id": file_id,
            "num_samples": len(generated_texts),
            "message": "Synthetic text data generated successfully",
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating text data: {str(e)}",
        )


@router.post("/image")
async def generate_image(request: GenerateRequest):
    """Generate synthetic image data using DCGAN from a CSV of flattened pixels."""
    try:
        start_time = time.time()
        logger.info(
            "Image generation request received | file_id=%s | num_samples=%d",
            request.file_id,
            request.num_samples,
        )

        filepath = os.path.join(UPLOAD_DIR, f"{request.file_id}.csv")
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="File not found")

        # Optionally load metadata (not strictly required for training)
        _, metadata = load_dataset(filepath, "image")

        config = request.config or MODEL_CONFIG["dcgan"]

        model = DCGANImageModel(config=config)
        model.train(csv_path=filepath, metadata=metadata)

        synthetic_data = model.generate(request.num_samples)
        logger.info(
            "Synthetic dataset generation completed | generated samples: %d",
            len(synthetic_data),
        )

        file_id = str(uuid.uuid4())
        output_path = save_generated_data(synthetic_data, file_id, "csv")
        elapsed = time.time() - start_time
        logger.info("Generated dataset shape: %s", synthetic_data.shape)
        logger.info("Output saved to: %s", output_path)
        logger.info("Total generation time: %.1f seconds", elapsed)
        logger.info("Image dataset generation completed successfully.")

        return {
            "file_id": file_id,
            "num_samples": len(synthetic_data),
            "columns": [str(col) for col in synthetic_data.columns.tolist()],
            "message": "Synthetic image data generated successfully",
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating image data: {str(e)}",
        )
