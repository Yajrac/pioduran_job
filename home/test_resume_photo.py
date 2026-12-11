import io
import shutil
import tempfile
from datetime import date
from unittest import mock, skipUnless

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image, ImageDraw

from applicant.models import Applicant
from employer.models import Employer, JobApplication, JobPost
from home import ocr
from home.models import ResumeText
from home.resume_validation import PHOTO_UNCLEAR, inspect_resume
from user.models import User

MEDIA = tempfile.mkdtemp()
RESUME_WORDS = ("Juan Cruz Resume\nSkills: forklift operation, inventory\n"
                "Education: Pio Duran National High School\nWork Experience: warehouse helper 2 years")


def photo_bytes(text="", size=(900, 600)):
    image = Image.new("RGB", size, "white")
    if text:
        draw = ImageDraw.Draw(image)
        for i, line in enumerate(text.split("\n")):
            draw.text((30, 30 + i * 40), line, fill="black")
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    return buffer.getvalue()


def upload(name, data):
    return SimpleUploadedFile(name, data, content_type="image/png")


class PhotoResumeCheckTests(TestCase):
    def test_photo_with_resume_text_is_accepted(self):
        with mock.patch("home.ocr.image_text", return_value=RESUME_WORDS):
            result = inspect_resume(upload("cv.png", photo_bytes()))
        self.assertEqual(result, {"error": "", "warning": ""})

    def test_unreadable_photo_is_accepted_with_a_warning(self):
        with mock.patch("home.ocr.image_text", return_value=""):
            result = inspect_resume(upload("cv.jpg", photo_bytes()))
        self.assertEqual(result["error"], "")
        self.assertEqual(result["warning"], PHOTO_UNCLEAR)

    def test_photo_is_never_rejected_for_misread_content(self):
        with mock.patch("home.ocr.image_text", return_value="lorem ipsum " * 20):
            result = inspect_resume(upload("cv.png", photo_bytes()))
        self.assertEqual(result["error"], "")

    def test_other_files_are_still_refused(self):
        self.assertTrue(inspect_resume(upload("cv.gif", b"GIF89a" + b"x" * 200))["error"])

    def test_without_tesseract_a_photo_reads_as_empty(self):
        with mock.patch("home.ocr.available", return_value=False):
            self.assertEqual(ocr.image_text(io.BytesIO(photo_bytes())), "")


@override_settings(MEDIA_ROOT=MEDIA)
class PhotoResumeSearchTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        owner = User.objects.create_user('store', 's@example.com', 'x', role='employer')
        employer = Employer.objects.create(employer=owner, company_name='Store', business_permit_no='BP-1',
                                           contact_no='09170000001', description='d', approval_status='approved')
        job = JobPost.objects.create(employer=employer, title='Warehouse Helper', deadline=date(2030, 1, 1), status='approved')
        user = User.objects.create_user('juan', 'j@example.com', 'x', role='applicant')
        person = Applicant.objects.create(user=user, first_name='Juan', last_name='Cruz', middle_name='',
                                          email='j@example.com', phone_number='09171234567')
        person.resume.save('juan.png', ContentFile(photo_bytes()))
        JobApplication.objects.create(job=job, applicant=person)
        self.client.force_login(owner)

    def found(self, keyword):
        return self.client.get(reverse('applicants'), {'keyword': keyword}).context['result_count']

    def test_keyword_search_reads_photo_resumes_once(self):
        with mock.patch("home.ocr.available", return_value=True), \
             mock.patch("home.ocr.image_text", return_value=RESUME_WORDS) as read:
            self.assertEqual(self.found('forklift'), 1)
            self.assertEqual(self.found('inventory'), 1)
            self.assertEqual(self.found('welding'), 0)
        self.assertEqual(read.call_count, 1)                 # read once, then taken from the table
        self.assertEqual(ResumeText.objects.count(), 1)

    def test_photo_is_not_marked_empty_while_ocr_is_missing(self):
        with mock.patch("home.ocr.available", return_value=False):
            self.assertEqual(self.found('forklift'), 0)
        self.assertEqual(ResumeText.objects.count(), 0)      # will be read once Tesseract is installed


@skipUnless(ocr.available(), "Tesseract OCR is not installed on this machine")
class RealOcrTests(TestCase):
    def test_reads_printed_text_from_a_photo(self):
        text = ocr.image_text(io.BytesIO(photo_bytes("WAREHOUSE FORKLIFT INVENTORY", size=(1400, 200))))
        self.assertIn("FORKLIFT", text.upper())


class FakePhotoTests(TestCase):
    def test_a_file_renamed_to_png_is_refused(self):
        from home.resume_validation import NOT_AN_IMAGE
        self.assertEqual(inspect_resume(upload("cv.png", b"%PDF-1.4 not really a picture" * 10))["error"], NOT_AN_IMAGE)
