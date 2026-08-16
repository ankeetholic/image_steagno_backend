import os
import uuid
from PIL import Image, PngImagePlugin
from app.core.config import settings
from app.core.logger import logger
from app.utils.image_utils import embed_magic_header, MAGIC_KEY, MAGIC_VALUE


class StorageService:
    @staticmethod
    def save_image_bytes(content: bytes, folder_path: str, ext: str = ".png") -> str:
        filename = f"{uuid.uuid4().hex}{ext}"
        file_path = os.path.join(folder_path, filename)
        with open(file_path, "wb") as f:
            f.write(content)
        logger.info(f"Saved uploaded image to '{file_path}'")
        return filename

    @staticmethod
    def save_pil_image(
        img: Image.Image,
        folder_path: str,
        prefix: str = "img",
        ext: str = ".png",
        embed_header: bool = False
    ) -> tuple[str, str]:
        filename = f"{prefix}_{uuid.uuid4().hex}{ext}"
        file_path = os.path.join(folder_path, filename)
        
        if embed_header:
            img = embed_magic_header(img)
            png_info = PngImagePlugin.PngInfo()
            png_info.add_text(MAGIC_KEY, MAGIC_VALUE)
            img.save(file_path, format="PNG", pnginfo=png_info)
        else:
            img.save(file_path, format="PNG")

        logger.info(f"Saved image (magic_header={embed_header}) to '{file_path}'")
        return filename, file_path


storage_service = StorageService()
