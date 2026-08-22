from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.analysis.image_analyzer import analyze_image
from app.config import MODEL_DIR


app = FastAPI(
    title="TruthLens AI API",
    description="AI-powered Deepfake Detection & Document Forensics",
    version="1.0.0",
)


@app.get("/")
def root():
    return {
        "name": "TruthLens AI",
        "status": "online",
        "message": "TruthLens AI API is running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
    }


@app.post("/analyze/image")
async def analyze_uploaded_image(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No filename provided.",
        )

    suffix = Path(file.filename).suffix.lower()

    if not suffix:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file must have an image extension.",
        )

    temp_path = None

    try:
        with NamedTemporaryFile(
            delete=False,
            suffix=suffix,
        ) as temp_file:
            temp_file.write(await file.read())
            temp_path = Path(temp_file.name)

        result = analyze_image(
            temp_path,
            MODEL_DIR,
        )

        return result.to_dict()

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Image analysis failed: {error}",
        ) from error

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()