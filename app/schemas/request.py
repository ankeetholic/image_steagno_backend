from pydantic import BaseModel, Field
from typing import Optional


class EncodeBase64Request(BaseModel):
    coverImage: str = Field(..., description="Base64 encoded Cover image string")
    secretImage: str = Field(..., description="Base64 encoded Secret image string")
    resolution: str = Field("128x128", description="Target resolution: 64x64, 128x128, or 256x256")
    coverName: Optional[str] = "cover.png"
    secretName: Optional[str] = "secret.png"
    user_id: Optional[int] = None

class DecodeBase64Request(BaseModel):
    stegoImage: str = Field(..., description="Base64 encoded Stego image string")
    resolution: Optional[str] = Field("128x128", description="Target resolution: 64x64, 128x128, or 256x256")
    stegoName: Optional[str] = "stego.png"
    user_id: Optional[int] = None
    source_encode_id: Optional[str] = None

class HistoryCreate(BaseModel):
    user_id: int
    type: str
    coverName: Optional[str] = None
    secretName: Optional[str] = None
    stegoName: Optional[str] = None
    psnr: Optional[float] = None
    ssim: Optional[float] = None
    coverUrl: Optional[str] = None
    secretUrl: Optional[str] = None
    stegoUrl: Optional[str] = None
    sourceEncodeId: Optional[str] = None
    inferenceTime: Optional[float] = 0.0
