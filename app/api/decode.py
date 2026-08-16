from typing import Optional
from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.request import DecodeBase64Request
from app.schemas.response import DecodeResponse
from app.services.inference_service import inference_service
from app.utils.validators import validate_upload_file, validate_image_bytes, validate_resolution
from app.utils.image_utils import base64_to_image

router = APIRouter(prefix="/decode", tags=["Decoding"])


@router.post("", response_model=DecodeResponse)
async def decode_json(
    req: DecodeBase64Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Decode Secret Image from Stego Image (Base64 JSON Payload).
    Validates resolutions: 64x64, 128x128, 256x256. Rejects unsupported resolutions with HTTP 400.
    """
    res_choice = req.resolution or "128x128"
    validate_resolution(res_choice)

    try:
        stego_pil = base64_to_image(req.stegoImage)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid Base64 stego payload: {str(e)}")

    return inference_service.run_decode_pipeline(
        stego_img=stego_pil,
        resolution_str=res_choice,
        db=db,
        stego_name=req.stegoName or "stego.png",
        user_id=current_user.id,
        source_encode_id=req.source_encode_id
    )


@router.post("/file", response_model=DecodeResponse)
async def decode_file(
    resolution: str = Form("128x128"),
    stego_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Decode Secret Image from Stego Image (Multipart Form File Upload).
    Validates resolutions: 64x64, 128x128, 256x256. Rejects unsupported resolutions with HTTP 400.
    """
    validate_resolution(resolution)

    validate_upload_file(stego_file)
    stego_bytes = await stego_file.read()
    stego_pil = validate_image_bytes(stego_bytes)

    return inference_service.run_decode_pipeline(
        stego_img=stego_pil,
        resolution_str=resolution,
        db=db,
        stego_name=stego_file.filename or "stego.png"
    )
