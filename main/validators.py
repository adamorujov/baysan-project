
from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".webm"}


def validate_image_file(file):
    extension = Path(file.name).suffix.lower()

    if extension not in IMAGE_EXTENSIONS:
        raise ValidationError(
            "Yalnız JPG, JPEG, PNG və WEBP şəkilləri qəbul edilir."
        )

    try:
        with Image.open(file) as image:
            image.verify()
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValidationError("Yüklənən fayl düzgün şəkil deyil.")
    finally:
        file.seek(0)


def validate_catalog_file(file):
    extension = Path(file.name).suffix.lower()

    if extension in IMAGE_EXTENSIONS:
        validate_image_file(file)

    elif extension in VIDEO_EXTENSIONS:
        # Video formatının real məzmun yoxlamasını
        # növbəti mərhələdə əlavə edəcəyik.
        pass

    else:
        raise ValidationError(
            "Yalnız JPG, JPEG, PNG, WEBP, MP4 və WEBM faylları qəbul edilir."
        )
