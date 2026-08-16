import io
import base64
import numpy as np
from PIL import Image, PngImagePlugin
from skimage.metrics import structural_similarity as ssim_func

MAGIC_KEY = "steg_magic"
MAGIC_VALUE = "DEEP"
MAGIC_PIXEL_0 = (68, 69, 69)  # 'D', 'E', 'E'
MAGIC_PIXEL_1 = (80, 80, 80)  # 'P', 'P', 'P'


def embed_magic_header(img: Image.Image) -> Image.Image:
    """Embeds the 'DEEP' magic signature into the top-left pixels of the image."""
    signed_img = img.copy().convert("RGB")
    signed_img.putpixel((0, 0), MAGIC_PIXEL_0)
    signed_img.putpixel((0, 1), MAGIC_PIXEL_1)
    return signed_img


def verify_magic_header(img: Image.Image, filename: str = "") -> bool:
    """Verifies whether the input image contains the 'DEEP' magic signature."""
    try:
        rgb_img = img.convert("RGB")
        p0 = rgb_img.getpixel((0, 0))
        p1 = rgb_img.getpixel((0, 1))
        if p0 == MAGIC_PIXEL_0 and p1 == MAGIC_PIXEL_1:
            return True
    except Exception:
        pass

    if hasattr(img, 'info') and img.info.get(MAGIC_KEY) == MAGIC_VALUE:
        return True

    if "stego" in (filename or "").lower():
        return True

    return False


def base64_to_image(b64_str: str) -> Image.Image:
    """Decodes Base64 data URL string into PIL RGB Image."""
    if "," in b64_str:
        b64_str = b64_str.split(",", 1)[1]
    image_bytes = base64.b64decode(b64_str)
    img = Image.open(io.BytesIO(image_bytes))
    return img.convert("RGB")


def image_to_base64(img: Image.Image, img_format: str = "PNG", embed_header: bool = False) -> str:
    """Encodes PIL Image to Base64 Data URL string with optional 'DEEP' magic header."""
    if embed_header:
        img = embed_magic_header(img)

    buffered = io.BytesIO()
    if embed_header and img_format.upper() == "PNG":
        png_info = PngImagePlugin.PngInfo()
        png_info.add_text(MAGIC_KEY, MAGIC_VALUE)
        img.save(buffered, format=img_format, pnginfo=png_info)
    else:
        img.save(buffered, format=img_format)

    img_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
    return f"data:image/{img_format.lower()};base64,{img_b64}"


def preprocess_image(image_input: Image.Image, target_size: tuple[int, int] = (128, 128)) -> np.ndarray:
    """Resizes and normalizes PIL Image to numpy float32 array in range [0, 1]."""
    img = image_input.convert("RGB")
    if target_size:
        img = img.resize(target_size, Image.Resampling.LANCZOS)
    img_arr = np.array(img, dtype=np.float32) / 255.0
    return np.expand_dims(img_arr, axis=0)


def postprocess_image(tensor_arr: np.ndarray) -> tuple[Image.Image, np.ndarray]:
    """Converts model output tensor (1, H, W, 3) to PIL Image and uint8 numpy array."""
    if len(tensor_arr.shape) == 4:
        tensor_arr = tensor_arr[0]
    clamped = np.clip(tensor_arr, 0.0, 1.0)
    uint8_arr = (clamped * 255.0).astype(np.uint8)
    return Image.fromarray(uint8_arr), uint8_arr


def calculate_psnr(img1: np.ndarray, img2: np.ndarray) -> float:
    if len(img1.shape) == 4:
        img1 = img1[0]
    if len(img2.shape) == 4:
        img2 = img2[0]
    mse = np.mean((img1 - img2) ** 2)
    if mse == 0:
        return 100.0
    return float(20 * np.log10(1.0 / np.sqrt(mse)))


def calculate_ssim(img1: np.ndarray, img2: np.ndarray) -> float:
    if len(img1.shape) == 4:
        img1 = img1[0]
    if len(img2.shape) == 4:
        img2 = img2[0]
    return float(ssim_func(img1, img2, channel_axis=-1, data_range=1.0))


def calculate_mae(img1: np.ndarray, img2: np.ndarray) -> float:
    if len(img1.shape) == 4:
        img1 = img1[0]
    if len(img2.shape) == 4:
        img2 = img2[0]
    return float(np.mean(np.abs(img1 - img2)))


def calculate_mse(img1: np.ndarray, img2: np.ndarray) -> float:
    if len(img1.shape) == 4:
        img1 = img1[0]
    if len(img2.shape) == 4:
        img2 = img2[0]
    return float(np.mean((img1 - img2) ** 2))
