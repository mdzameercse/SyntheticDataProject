# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles
# from fastapi.responses import FileResponse
# import os

# from app.api import upload, generate, privacy, evaluate
# from app.utils.file_handler import get_file_path

# app = FastAPI(title="Privacy-Preserving Synthetic Data Generator")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# os.makedirs("uploads", exist_ok=True)
# os.makedirs("downloads", exist_ok=True)
# os.makedirs("generated", exist_ok=True)

# app.mount("/downloads", StaticFiles(directory="downloads"), name="downloads")

# app.include_router(upload.router, prefix="/upload", tags=["upload"])
# app.include_router(generate.router, prefix="/generate", tags=["generate"])
# app.include_router(privacy.router, prefix="/privacy", tags=["privacy"])
# app.include_router(evaluate.router, prefix="/evaluation", tags=["evaluation"])


# @app.get("/")
# def root():
#     return {"message": "Privacy-Preserving Synthetic Data Generator API"}


# @app.get("/health")
# def health():
#     return {"status": "healthy"}


# @app.get("/download/{file_id}")
# async def download_file(file_id: str):
#     filepath = get_file_path(file_id)
#     if not filepath or not os.path.exists(filepath):
#         raise HTTPException(status_code=404, detail="File not found")

#     return FileResponse(
#         filepath,
#         media_type="application/octet-stream",
#         filename=os.path.basename(filepath),
#     )
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.api import upload, generate, privacy, evaluate
from app.utils.file_handler import get_file_path

app = FastAPI(title="Privacy-Preserving Synthetic Data Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)
os.makedirs("downloads", exist_ok=True)

app.mount("/downloads", StaticFiles(directory="downloads"), name="downloads")

app.include_router(upload.router, prefix="/upload")
app.include_router(generate.router, prefix="/generate")
app.include_router(privacy.router, prefix="/privacy")
app.include_router(evaluate.router, prefix="/evaluation")

@app.get("/")
def root():
    return {"message": "API running"}

@app.get("/download/{file_id}")
def download(file_id: str):
    path = get_file_path(file_id)
    if not path:
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path)
