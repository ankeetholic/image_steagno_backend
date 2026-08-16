from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class MetricsSchema(BaseModel):
    psnr: float
    ssim: float
    mse: float
    mae: float


class EncodeResponse(BaseModel):
    success: bool = True
    id: Optional[int] = None
    stegoImage: str
    stego_image_url: Optional[str] = None
    selected_resolution: str
    processing_time: float
    metrics: Optional[MetricsSchema] = None
    status: str = "success"


class DecodeResponse(BaseModel):
    success: bool = True
    id: Optional[int] = None
    recoveredSecret: str
    decoded_image_url: Optional[str] = None
    selected_resolution: str
    processing_time: float
    status: str = "success"


class HistoryItemResponse(BaseModel):
    id: int
    user_id: int
    type: str
    source_encode_id: Optional[str] = None
    
    # Names (We might not have columns for all names, but frontend expects them. Let's just return what we have)
    # Wait, the History table only had image URLs before. Let's make sure the response returns what the frontend needs.
    # We will map the DB columns to the response.
    cover_image: Optional[str] = None
    secret_image: Optional[str] = None
    stego_image: Optional[str] = None
    decoded_image: Optional[str] = None
    
    selected_resolution: str
    processing_time: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class HealthResponse(BaseModel):
    status: str = "ready"
    model_loaded: bool = True
    engine: str = "FastAPI + TensorFlow/Keras Steganography"
