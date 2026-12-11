"""Read the text in a resume photo with Tesseract OCR.

Tesseract runs on our own server, so resumes are never sent to another
company. If Tesseract is not installed, photos are still accepted; they just
cannot be read (no skill suggestions, no keyword search) until it is.

Laptop (Windows): install Tesseract, or set TESSERACT_CMD in .env to its tesseract.exe.
VPS (Ubuntu):     sudo apt install tesseract-ocr
"""
import os
import shutil
from functools import lru_cache
from pathlib import Path

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_PIXELS = 25_000_000          # refuse huge images (decompression bombs)
TIMEOUT_SECONDS = 25
WINDOWS_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
]


def is_image(name):
    return Path(name or "").suffix.lower() in IMAGE_EXTENSIONS


@lru_cache(maxsize=1)
def tesseract_cmd():
    configured = os.environ.get("TESSERACT_CMD", "").strip()
    if configured and Path(configured).exists():
        return configured
    found = shutil.which("tesseract")
    if found:
        return found
    return next((path for path in WINDOWS_PATHS if Path(path).exists()), "")


def available():
    return bool(tesseract_cmd())


@lru_cache(maxsize=1)
def _languages():
    import pytesseract
    try:
        installed = set(pytesseract.get_languages(config=""))
    except Exception:
        installed = {"eng"}
    langs = [lang for lang in ("eng", "fil") if lang in installed]
    return "+".join(langs) or "eng"


def _prepare(image):
    """Upright, greyscale, higher contrast and large enough for Tesseract."""
    from PIL import ImageOps
    image = ImageOps.exif_transpose(image)          # phone photos taken sideways
    image = ImageOps.grayscale(image)
    image = ImageOps.autocontrast(image, cutoff=1)
    if image.width < 1600:                          # small photos read better when enlarged
        scale = 1600 / max(image.width, 1)
        image = image.resize((1600, int(image.height * scale)))
    return image


def image_text(fileobj):
    """Text found in an uploaded/saved image file, or '' if it cannot be read."""
    if not available():
        return ""
    try:
        import pytesseract
        from PIL import Image
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd()
        fileobj.seek(0)
        with Image.open(fileobj) as image:
            if image.width * image.height > MAX_PIXELS:
                return ""
            image.load()
            prepared = _prepare(image)
        text = pytesseract.image_to_string(prepared, lang=_languages(), timeout=TIMEOUT_SECONDS)
        return text[:200000]
    except Exception:  # not a real image, damaged, timed out, or OCR failed
        return ""
    finally:
        try:
            fileobj.seek(0)
        except Exception:
            pass
