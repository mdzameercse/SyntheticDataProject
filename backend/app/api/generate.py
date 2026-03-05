from typing import Optional, Dict, Any
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
import os
import uuid
import pandas as pd

from app.models.ctgan_model import CTGANModel
from app.models.timegan_model import TimeGANModel
from app.models.text_gpt_lora import TextGPTLoRAModel
from app.models.dcgan_image import DCGANImageModel

from app.utils.file_handler import (
    UPLOAD_DIR,
    load_dataset,
    save_generated_data,
)
from app.utils.config import MODEL_CONFIG


router = APIRouter()


class GenerateRequest(BaseModel):
    file_id: str
    num_samples: int = 1000
    config: Optional[Dict[str, Any]] = None


@router.post("/tabular")
async def generate_tabular(request: GenerateRequest):
    """Generate synthetic tabular data using CTGAN"""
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
    """Generate synthetic time-series data using TimeGAN"""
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
    """Generate synthetic text data using GPT-2 + LoRA"""
    try:
        filepath = os.path.join(UPLOAD_DIR, f"{request.file_id}.txt")
        if not os.path.exists(filepath):
            raise HTTPException(status_code=404, detail="File not found")

        data, metadata = load_dataset(filepath, "text")

        config = request.config or MODEL_CONFIG["gpt2_lora"]

        model = TextGPTLoRAModel(config=config)
        model.train(data, metadata)

        generated_texts = model.generate(
            request.num_samples,
            max_length=100,
        )

        synthetic_data = pd.DataFrame({"text": generated_texts})

        file_id = str(uuid.uuid4())
        save_generated_data(synthetic_data, file_id, "txt")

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
