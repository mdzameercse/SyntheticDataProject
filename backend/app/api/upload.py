# from fastapi import APIRouter, UploadFile, File, HTTPException
# from typing import Optional
# import os
# from app.utils.file_handler import save_uploaded_file, load_dataset

# router = APIRouter()

# @router.post("/")
# async def upload_file(
#     file: UploadFile = File(...),
#     data_type: str = "tabular"
# ):
#     """
#     Upload dataset file (CSV for tabular/time-series, TXT for text)
#     """
#     if data_type not in ["tabular", "time-series", "text"]:
#         raise HTTPException(status_code=400, detail="Invalid data_type. Must be: tabular, time-series, or text")
    
#     # Validate file extension
#     filename = file.filename
#     if not filename:
#         raise HTTPException(status_code=400, detail="Filename is required")
    
#     ext = os.path.splitext(filename)[1].lower()
#     if data_type in ["tabular", "time-series"] and ext != ".csv":
#         raise HTTPException(status_code=400, detail="Tabular and time-series data must be CSV files")
#     if data_type == "text" and ext != ".txt":
#         raise HTTPException(status_code=400, detail="Text data must be TXT files")
    
#     try:
#         # Read file content
#         content = await file.read()
        
#         # Save file
#         filepath = save_uploaded_file(content, filename, data_type)
        
#         # Load and validate dataset
#         df, metadata = load_dataset(filepath, data_type)
        
#         return {
#             "file_id": os.path.splitext(os.path.basename(filepath))[0],
#             "filepath": filepath,
#             "metadata": metadata,
#             "message": "File uploaded successfully"
#         }
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
from fastapi import APIRouter, UploadFile, File, HTTPException
import os
from app.utils.file_handler import save_uploaded_file, load_dataset

router = APIRouter()

@router.post("/")
async def upload_file(
    file: UploadFile = File(...),
    data_type: str = "tabular"
):
    """
    Upload dataset file:
    - tabular → CSV
    - time-series → CSV
    - text → TXT
    """

    if data_type not in ["tabular", "time-series", "text"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid data_type. Must be tabular, time-series, or text"
        )

    filename = file.filename
    if not filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    ext = os.path.splitext(filename)[1].lower()

    if data_type in ["tabular", "time-series"] and ext != ".csv":
        raise HTTPException(status_code=400, detail="CSV file required")

    if data_type == "text" and ext != ".txt":
        raise HTTPException(status_code=400, detail="TXT file required")

    try:
        content = await file.read()
        filepath = save_uploaded_file(content, filename, data_type)
        df, metadata = load_dataset(filepath, data_type)

        return {
            "file_id": os.path.splitext(os.path.basename(filepath))[0],
            "filepath": filepath,
            "metadata": metadata,
            "message": "File uploaded successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
