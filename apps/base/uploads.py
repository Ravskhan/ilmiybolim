"""Yuklanadigan fayllar uchun tekshiruvlar va nomlash."""
import uuid
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.deconstruct import deconstructible
from django.utils.translation import gettext as _
from PIL import Image

IMAGE_FORMATS = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}


@deconstructible
class UploadTo:
    """Foydalanuvchi bergan nom ishlatilmaydi: tasodifiy nom va kichik harfli kengaytma."""

    def __init__(self, folder):
        self.folder = folder

    def __call__(self, instance, filename):
        return f"{self.folder}/{uuid.uuid4().hex}{Path(filename).suffix.lower()}"

    def __eq__(self, other):
        return isinstance(other, UploadTo) and self.folder == other.folder


def _is_new(file):
    # Avval saqlangan fayl qayta tekshirilmaydi, aks holda eski yozuvni tahrirlab bo'lmaydi.
    return not getattr(file, "_committed", True)


def _check_size(file, limit):
    if file.size > limit:
        raise ValidationError(_("Fayl juda katta. Eng koʻpi %(mb)s MB."), params={"mb": limit // 1024 ** 2})


def validate_pdf(file):
    if not _is_new(file):
        return
    if Path(file.name).suffix.lower() != ".pdf":
        raise ValidationError(_("Faqat PDF fayl yuklash mumkin."))
    _check_size(file, settings.MAX_PDF_SIZE)
    file.seek(0)
    head = file.read(5)
    file.seek(0)
    if head != b"%PDF-":
        raise ValidationError(_("Fayl ichi PDF formatiga mos emas."))


def validate_photo(file):
    if not _is_new(file):
        return
    expected = IMAGE_FORMATS.get(Path(file.name).suffix.lower())
    if expected is None:
        raise ValidationError(_("Faqat JPG, PNG yoki WebP rasm yuklash mumkin."))
    _check_size(file, settings.MAX_IMAGE_SIZE)
    file.seek(0)
    try:
        with Image.open(file, formats=("JPEG", "PNG", "WEBP")) as image:
            actual, (width, height) = image.format, image.size
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        raise ValidationError(_("Rasm faylini oʻqib boʻlmadi.")) from error
    finally:
        file.seek(0)
    if actual != expected:
        raise ValidationError(_("Rasm kengaytmasi uning haqiqiy turiga mos emas."))
    if width * height > settings.MAX_IMAGE_PIXELS:
        raise ValidationError(_("Rasm oʻlchami juda katta."))
