import os
import io
from fastapi import HTTPException, UploadFile
from PIL import Image
from app.core.config import settings
from app.core.logger import logger


def validate_resolution(res_str: str) -> tuple[int, int]:
    """Validates requested resolution string and returns (width, height) tuple."""
    normalized = str(res_str).strip().lower().replace("×", "x").replace(" ", "")
    
    if normalized in settings.SUPPORTED_RESOLUTIONS:
        return settings.SUPPORTED_RESOLUTIONS[normalized]
        
    logger.warning(f"Rejected unsupported resolution: '{res_str}'")
    raise HTTPException(
        status_code=400,
        detail=f"Unsupported resolution '{res_str}'. Supported resolutions are: 64x64, 128x128, 256x256."
    )


def validate_upload_file(file: UploadFile) -> None:
    """Validates uploaded file format, extension, size, and corruption."""
    filename = file.filename or ""
    ext = os.path.splitext(filename)[1].lower()

    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"File extension '{ext}' is not allowed. Supported formats: PNG, JPG, JPEG."
        )

    if file.content_type and file.content_type.lower() not in settings.ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"MIME type '{file.content_type}' is not allowed. Supported: image/png, image/jpeg."
        )


def validate_image_bytes(content: bytes) -> Image.Image:
    """Validates raw image bytes and checks for file corruption."""
    if len(content) > settings.MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum allowed limit of {settings.MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB."
        )

    try:
        img = Image.open(io.BytesIO(content))
        img.verify()
        # Re-open after verify
        img = Image.open(io.BytesIO(content))
        return img.convert("RGB")
    except Exception as e:
        logger.error(f"Image integrity verification failed: {e}")
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is corrupted or not a valid image."
        )
