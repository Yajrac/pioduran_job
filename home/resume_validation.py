"""Conservative text screening; unreadable/scanned documents remain unclassified."""
import re
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree

NOT_RESUME = "This file does not appear to be a resume."
RESUME_EXTENSIONS = {".pdf", ".docx", ".jpg", ".jpeg", ".png"}   # photos are read with OCR
NOT_AN_IMAGE = "This photo could not be opened. Upload a JPG or PNG image, a PDF or a Word file."
PHOTO_UNCLEAR = ("Your photo was uploaded, but its text could not be read clearly. "
                 "Upload a clearer photo or a PDF if you can, and check your skills below.")


def extract_resume_text(upload):
    """Read bounded PDF/DOCX text (or photo text via OCR) without changing the file position."""
    try:
        upload.seek(0)
        extension = Path(upload.name).suffix.lower()
        if upload.size > 5 * 1024 * 1024:
            return ""
        if extension == ".pdf":
            from pypdf import PdfReader
            reader = PdfReader(upload)
            return "\n".join(page.extract_text() or "" for page in reader.pages[:15])[:200000]
        if extension == ".docx":
            with ZipFile(upload) as archive:
                info = archive.getinfo("word/document.xml")
                if info.file_size > 5 * 1024 * 1024:
                    return ""
                root = ElementTree.fromstring(archive.read(info))
                return " ".join(root.itertext())[:200000]
        if extension in {".jpg", ".jpeg", ".png"}:
            from .ocr import image_text
            return image_text(upload)
        return ""
    finally:
        upload.seek(0)


def _is_real_image(upload):
    """True only for a JPG/PNG that Pillow can actually open (not a renamed file)."""
    from PIL import Image
    try:
        upload.seek(0)
        with Image.open(upload) as image:
            image.verify()
            return image.format in {"JPEG", "PNG"}
    except Exception:
        return False
    finally:
        upload.seek(0)


def inspect_resume(upload):
    if not upload:
        return {"error": "", "warning": ""}
    if upload.size > 5 * 1024 * 1024:
        return {"error": "The file must not exceed 5 MB.", "warning": ""}
    extension = Path(upload.name).suffix.lower()
    if extension not in RESUME_EXTENSIONS:
        return {"error": NOT_RESUME, "warning": ""}
    photo = extension in {".jpg", ".jpeg", ".png"}
    if photo and not _is_real_image(upload):
        return {"error": NOT_AN_IMAGE, "warning": ""}
    warning = PHOTO_UNCLEAR if photo else "The file could not be read clearly. Its resume content could not be verified."
    try:
        upload.seek(0)
        text = extract_resume_text(upload)
        if len(text.strip()) < 80:
            return {"error": "", "warning": warning}
        text = text.casefold()
        groups = [r"\b(resume|résumé|curriculum vitae|biodata)\b", r"\b(education|educational background|school|university|college)\b", r"\b(skills|competencies|qualifications)\b", r"\b(work experience|employment history|professional experience|internship)\b", r"\b(career objective|professional summary|personal information|references|certifications)\b"]
        matches = sum(bool(re.search(pattern, text)) for pattern in groups)
        if matches < 2:
            # OCR can misread words, so a photo is never rejected on its content alone.
            return {"error": "", "warning": warning} if photo else {"error": NOT_RESUME, "warning": ""}
        return {"error": "", "warning": ""}
    except Exception:
        return {"error": "", "warning": warning}
    finally:
        upload.seek(0)
