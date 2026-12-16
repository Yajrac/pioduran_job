import io
import shutil
import tempfile
from pathlib import Path
from unittest import mock

from django.core.files.storage import FileSystemStorage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from employer.models import Employer, EmployerDocument
from user.models import User


def png():
    out = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(out, "PNG")
    return out.getvalue()


@override_settings(DEBUG=True)
class EmployerDocumentTests(TestCase):
    def setUp(self):
        # private_uploads is a fixed folder, so point the fields at a temporary one
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        storage = FileSystemStorage(location=self.folder, base_url=None)
        for model, name in ((EmployerDocument, "file"), (Employer, "business_permit_file")):
            patcher = mock.patch.object(model._meta.get_field(name), "storage", storage)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.storage = storage
        self.owner, self.employer = self.make("store", "09170000001")
        self.client.force_login(self.owner)

    def make(self, name, phone, **kwargs):
        user = User.objects.create_user(name, kwargs.pop("email", f"{name}@example.com"), "x", role="employer")
        return user, Employer.objects.create(employer=user, company_name=name.title(), contact_no=phone, description="d",
                                             **{"approval_status": "approved", **kwargs})

    def upload(self, kind="bir", title="", name="bir.png", data=None):
        return self.client.post(reverse("employer-documents"),
                                {"kind": kind, "title": title, "file": SimpleUploadedFile(name, png() if data is None else data)})

    def files(self):
        return [p for p in Path(self.folder).rglob("*") if p.is_file()]

    def test_upload_then_replace_keeps_one_file_per_type(self):
        self.assertRedirects(self.upload(), reverse("employer-documents"))
        self.upload()
        self.assertEqual(self.employer.documents.count(), 1)
        self.assertEqual(len(self.files()), 1)

    def test_fake_files_and_unnamed_other_are_refused(self):
        self.assertContains(self.upload(data=b"not an image"), "could not be read")
        self.assertContains(self.upload(name="x.exe"), "PDF, JPG or PNG file")
        self.assertContains(self.upload(kind="other"), "Enter the name of the document.")
        self.assertEqual(EmployerDocument.objects.count(), 0)
        self.upload(kind="other", title="Fire Safety")
        self.assertEqual(EmployerDocument.objects.get().name, "Fire Safety")

    def test_only_the_owner_and_peso_admin_can_open_it(self):
        self.upload()
        document = EmployerDocument.objects.get()
        url = reverse("employer-document", args=[document.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.get(url + "?image=1")["Content-Type"], "image/png")
        rival, _ = self.make("rival", "09170000002")
        applicant = User.objects.create_user("ana", "ana@example.com", "x", role="applicant")
        for user in (rival, applicant):
            self.client.force_login(user)
            self.assertEqual(self.client.get(url).status_code, 404)
            self.assertEqual(self.client.get(url + "?image=1").status_code, 404)
        self.assertEqual(self.client.post(reverse("delete-employer-document", args=[document.pk])).status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(User.objects.create_superuser("boss", "b@example.com", "x"))
        self.assertEqual(self.client.get(url).status_code, 200)

    def test_owner_can_delete(self):
        self.upload()
        self.client.post(reverse("delete-employer-document", args=[EmployerDocument.objects.get().pk]))
        self.assertEqual(EmployerDocument.objects.count(), 0)
        self.assertEqual(self.files(), [])

    def test_admin_profile_shows_documents_and_what_is_missing(self):
        self.upload()
        _, waiting = self.make("waiting", "09170000003", approval_status="pending")
        self.client.force_login(User.objects.create_superuser("boss", "b@example.com", "x"))
        page = self.client.get(reverse("employer_detail", args=[self.employer.pk]))
        self.assertContains(page, "BIR Certificate of Registration (2303)")
        self.assertIn("Business Permit", page.context["missing_documents"])
        self.assertContains(page, "Hiring summary")
        self.assertNotContains(page, "No business permit file.")
        self.assertContains(self.client.get(reverse("employer_detail", args=[waiting.pk])), "No business permit file.")

    def test_public_company_page_does_not_link_the_documents(self):
        self.upload()
        self.client.logout()
        page = self.client.get(reverse("company_profile", args=[self.employer.pk]))
        self.assertNotContains(page, "employer/documents/")

    def test_sample_command_only_touches_demo_accounts(self):
        _, demo = self.make("demo", "09170000004", email="demo@pioduran-demo.test")
        self.upload()
        with mock.patch("user.management.commands.seed_documents.permit_storage", return_value=self.storage):
            call_command("seed_documents", stdout=io.StringIO())
            count = demo.documents.count()
            self.assertGreaterEqual(count, 2)
            call_command("seed_documents", stdout=io.StringIO())
            self.assertEqual(demo.documents.count(), count)
            demo.refresh_from_db()
            self.employer.refresh_from_db()
            self.assertTrue(demo.business_permit_file)
            self.assertFalse(self.employer.business_permit_file)
            call_command("seed_documents", "--clear", stdout=io.StringIO())
        demo.refresh_from_db()
        self.assertEqual((demo.documents.count(), bool(demo.business_permit_file)), (0, False))
        self.assertEqual(self.employer.documents.count(), 1)
