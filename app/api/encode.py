from typing import Optional
from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.request import EncodeBase64Request
from app.schemas.response import EncodeResponse
from app.services.inference_service import inference_service
from app.utils.validators import validate_upload_file, validate_image_bytes, validate_resolution
from app.utils.image_utils import base64_to_image

router = APIRouter(prefix="/encode", tags=["Encoding"])


@router.post("", response_model=EncodeResponse)
async def encode_json(
    req: EncodeBase64Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Encode Secret Image inside Cover Image (Base64 JSON Payload).
    Validates resolutions: 64x64, 128x128, 256x256. Rejects unsupported resolutions with HTTP 400.
    """
    res_choice = req.resolution or "128x128"
    validate_resolution(res_choice)

    try:
        cover_pil = base64_to_image(req.coverImage)
        secret_pil = base64_to_image(req.secretImage)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid Base64 image payload: {str(e)}")

    return inference_service.run_encode_pipeline(
        cover_img=cover_pil,
        secret_img=secret_pil,
        resolution_str=res_choice,
        db=db,
        cover_name=req.coverName or "cover.png",
        secret_name=req.secretName or "secret.png",
        user_id=current_user.id
    )


@router.post("/file", response_model=EncodeResponse)
async def encode_file(
    resolution: str = Form("128x128"),
    cover_file: UploadFile = File(...),
    secret_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Encode Secret Image inside Cover Image (Multipart Form File Upload).
    Validates resolutions: 64x64, 128x128, 256x256. Rejects unsupported resolutions with HTTP 400.
    """
    validate_resolution(resolution)

    validate_upload_file(cover_file)
    validate_upload_file(secret_file)

    cover_bytes = await cover_file.read()
    secret_bytes = await secret_file.read()

    cover_pil = validate_image_bytes(cover_bytes)
    secret_pil = validate_image_bytes(secret_bytes)

    return inference_service.run_encode_pipeline(
        cover_img=cover_pil,
        secret_img=secret_pil,
        resolution_str=resolution,
        db=db,
        cover_name=cover_file.filename or "cover.png",
        secret_name=secret_file.filename or "secret.png"
    )
