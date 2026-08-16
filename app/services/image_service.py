import numpy as np
from PIL import Image
from app.utils.image_utils import (
    preprocess_image,
    postprocess_image,
    calculate_psnr,
    calculate_ssim,
    calculate_mse,
    calculate_mae,
    image_to_base64
)


class ImageService:
    @staticmethod
    def process_for_encode(cover_img: Image.Image, secret_img: Image.Image, target_size: tuple[int, int]):
        input_C = preprocess_image(cover_img, target_size=target_size)
        input_S = preprocess_image(secret_img, target_size=target_size)
        return input_C, input_S

    @staticmethod
    def process_for_decode(stego_img: Image.Image, target_size: tuple[int, int]):
        input_stego = preprocess_image(stego_img, target_size=target_size)
        return input_stego

    @staticmethod
    def tensor_to_pil(tensor_arr: np.ndarray) -> tuple[Image.Image, np.ndarray]:
        return postprocess_image(tensor_arr)

    @staticmethod
    def compute_metrics(cover_tensor: np.ndarray, stego_tensor: np.ndarray) -> dict:
        return {
            "psnr": round(calculate_psnr(cover_tensor, stego_tensor), 2),
            "ssim": round(calculate_ssim(cover_tensor, stego_tensor), 4),
            "mse": round(calculate_mse(cover_tensor, stego_tensor), 6),
            "mae": round(calculate_mae(cover_tensor, stego_tensor), 6)
        }

    @staticmethod
    def to_base64(img: Image.Image, img_format: str = "PNG") -> str:
        return image_to_base64(img, img_format)


image_service = ImageService()
