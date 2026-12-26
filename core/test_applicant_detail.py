"""Admin view of one applicant account, with activate/deactivate."""
from datetime import date, timedelta
from tempfile import TemporaryDirectory

from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from applicant.models import Applicant, ApplicantCertificate, WorkExperience
from employer.models import Employer, JobApplication, JobPost
from user.models import User

PDF = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"


class ApplicantDetailTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.media = override_settings(MEDIA_ROOT=folder.name)
        self.media.enable()
        self.addCleanup(self.media.disable)
        field = ApplicantCertificate._meta.get_field("file")
        self.addCleanup(setattr, field, "storage", field.storage)
        field.storage = FileSystemStorage(location=folder.name)

        self.admin = User.objects.create_user("pesoadmin", password="x", role="admin")
        self.person = User.objects.create_user("maria", password="Testing@123", role="applicant")
        self.applicant = Applicant.objects.create(user=self.person, first_name="Maria", middle_name="Santos",
                                                  last_name="Cruz", email="maria@example.com", phone_number="09171112222",
                                                  skills="Sales, Cashiering")
        self.applicant.resume.save("cv.pdf", ContentFile(PDF))
        WorkExperience.objects.create(applicant=self.applicant, job_title="Cashier", company="Pio Mart",
                                      start_date=date(2024, 1, 1), is_current=True)
        self.certificate = ApplicantCertificate.objects.create(applicant=self.applicant, title="NC II Cookery",
                                                               file=ContentFile(PDF, name="nc2.pdf"))
        owner = User.objects.create_user("store", password="x", role="employer")
        employer = Employer.objects.create(employer=owner, company_name="Rawis Store", business_permit_no="BP-1",
                                           contact_no="09170000001", description="d")
        job = JobPost.objects.create(employer=employer, title="Sales Clerk", description="d", qualifications="q",
                                     location="Pio Duran", deadline=timezone.localdate() + timedelta(days=9), status="approved")
        JobApplication.objects.create(job=job, applicant=self.applicant, status="hired")
        self.url = reverse("applicant_detail", args=[self.applicant.pk])
        self.client.force_login(self.admin)

    def test_profile_shows_account_documents_and_applications(self):
        response = self.client.get(self.url)
        for text in ("Maria Santos Cruz", "maria@example.com", "09171112222", "Cashiering", "Cashier",
                     "NC II Cookery", "Sales Clerk", "Rawis Store", "Hired", "Deactivate Account"):
            self.assertContains(response, text)
        self.assertEqual(response.context["admin_nav_section"], "applicants")
        self.assertContains(response, reverse("admin-applicant-document", args=[self.applicant.pk, "resume"]))

    def test_admin_can_open_profile_resume_and_certificate(self):
        self.assertEqual(self.client.get(reverse("admin-applicant-document", args=[self.applicant.pk, "resume"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("certificate-file", args=[self.certificate.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin-applicant-document", args=[self.applicant.pk, "photo"])).status_code, 404)

    def test_deactivate_blocks_sign_in_and_activate_restores_it(self):
        self.client.post(reverse("toggle_applicant_active", args=[self.applicant.pk]))
        self.person.refresh_from_db()
        self.assertFalse(self.person.is_active)
        self.assertContains(self.client.get(self.url), "Activate Account")
        self.assertFalse(self.client.login(username="maria", password="Testing@123"))
        self.client.force_login(self.admin)
        self.client.post(reverse("toggle_applicant_active", args=[self.applicant.pk]))
        self.person.refresh_from_db()
        self.assertTrue(self.person.is_active)
        self.assertTrue(JobApplication.objects.filter(applicant=self.applicant).exists())   # nothing deleted

    def test_toggle_needs_post(self):
        self.assertEqual(self.client.get(reverse("toggle_applicant_active", args=[self.applicant.pk])).status_code, 405)

    def test_only_admins_get_in(self):
        self.client.force_login(self.person)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(reverse("toggle_applicant_active", args=[self.applicant.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("admin-applicant-document", args=[self.applicant.pk, "resume"])).status_code, 403)
        stranger = User.objects.create_user("other", password="x", role="applicant")
        self.client.force_login(stranger)
        self.assertEqual(self.client.get(reverse("certificate-file", args=[self.certificate.pk])).status_code, 404)

    def test_list_links_to_the_profile(self):
        response = self.client.get(reverse("applicant-list"))
        self.assertContains(response, f'href="{self.url}"', count=2)
        self.assertContains(response, 'aria-label="View profile of Maria Cruz"')


class DeleteOneApplicantTests(ApplicantDetailTests):
    def test_list_and_profile_offer_delete_with_one_dialog(self):
        for page in (reverse("applicant-list"), self.url):
            response = self.client.get(page)
            self.assertContains(response, f'data-delete-applicant="{self.applicant.pk}"')
            self.assertContains(response, 'id="deleteApplicantDialog"', count=1)

    def test_deleting_one_removes_account_and_names_them(self):
        response = self.client.post(reverse("delete-selected-applicants"), {"applicant_ids": [self.applicant.pk]}, follow=True)
        self.assertContains(response, "Maria Cruz was deleted.")
        self.assertFalse(User.objects.filter(username="maria").exists())
        self.assertFalse(JobApplication.objects.exists())

    def test_others_cannot_delete(self):
        self.client.force_login(self.person)
        self.client.post(reverse("delete-selected-applicants"), {"applicant_ids": [self.applicant.pk]})
        self.assertTrue(User.objects.filter(username="maria").exists())
