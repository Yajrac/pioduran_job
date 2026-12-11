"""Keyword search inside applicants' resumes (Manage Applicants filter).

Uses the same bounded reader as the upload check: PDF/DOCX text, and photos
(JPG/PNG) through OCR. The text of each file is read once and saved in the
ResumeText table, so searching again does not re-read every resume.
A photo is not saved as "no text" while OCR is unavailable, so it is read
once Tesseract is installed.
"""
from . import ocr
from .resume_validation import extract_resume_text
from .skill_extraction import contains


def resume_file(application):
    """The resume the employer sees: the one sent with the application, else the profile resume."""
    return application.resume or application.applicant.resume


def resume_text(field):
    if not field:
        return ""
    from .models import ResumeText
    try:
        name, size = field.name, field.size
    except (OSError, ValueError):       # file missing from storage
        return ""
    saved = ResumeText.objects.filter(file_name=name[:255], file_size=size).first()
    if saved:
        return saved.text
    if ocr.is_image(name) and not ocr.available():
        return ""                        # try again once OCR is installed
    try:
        with field.open("rb"):
            text = extract_resume_text(field)
    except Exception:  # missing, unreadable or damaged file: treat as no text
        text = ""
    ResumeText.objects.update_or_create(file_name=name[:255], file_size=size, defaults={"text": text})
    return text


def resume_has_keyword(application, keyword):
    """Whole-word, case-insensitive match of the keyword in the applicant's resume."""
    keyword = (keyword or "").strip()
    if not keyword:
        return True
    return contains(resume_text(resume_file(application)), keyword)
