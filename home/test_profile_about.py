"""My Profile banner, tabs, About me, home location, and Top skills on Browse Jobs."""
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from applicant.models import Applicant
from employer.models import Employer, JobApplication, JobPost
from home.job_matching import top_skills
from user.models import User


class ProfileAboutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("gemar", "g@example.com", "x", role="applicant")
        self.applicant = Applicant.objects.create(user=self.user, first_name="Gemar", last_name="Nasayao", middle_name="",
                                                  email="g@example.com", phone_number="09171234567",
                                                  skills="Cloud Computing, Cybersecurity, Networking, Customer Service")
        owner = User.objects.create_user("store", "s@example.com", "x", role="employer")
        self.employer = Employer.objects.create(employer=owner, company_name="Sample Store", business_permit_no="BP-1",
                                                contact_no="09170000001", description="d")
        self.job = JobPost.objects.create(employer=self.employer, title="Store Assistant", description="Customer service at the counter.",
                                          qualifications="q", required_skills="Customer Service", location="Pio Duran",
                                          deadline=timezone.localdate() + timedelta(days=9), status="approved")
        self.client.force_login(self.user)

    def form(self, **changes):
        data = {"first_name": "Gemar", "middle_name": "", "last_name": "Nasayao", "email": "g@example.com",
                "phone_number": "09171234567", "skills": self.applicant.skills,
                "location": "Barangay Caratagan, Pio Duran, Albay", "about": "IT graduate looking for office or tech work."}
        data.update(changes)
        return data

    def test_edit_saves_location_and_about(self):
        response = self.client.post(reverse("edit-applicant-profile"), self.form(location="  Barangay   Caratagan, Pio Duran  "))
        self.assertRedirects(response, reverse("applicant-profile"), fetch_redirect_response=False)
        self.applicant.refresh_from_db()
        self.assertEqual(self.applicant.location, "Barangay Caratagan, Pio Duran")
        self.assertEqual(self.applicant.about, "IT graduate looking for office or tech work.")

    def test_about_is_limited(self):
        response = self.client.post(reverse("edit-applicant-profile"), self.form(about="x" * 1001))
        self.assertContains(response, "Keep About me to 1,000 characters or fewer.")

    def test_profile_has_banner_tabs_and_about(self):
        self.applicant.location, self.applicant.about = "Pio Duran, Albay", "Hello, I am Gemar."
        self.applicant.save()
        response = self.client.get(reverse("applicant-profile"))
        for text in ('class="ap-banner"', 'role="tablist"', 'id="ap-panel-documents"', 'id="ap-panel-applications"',
                     "Pio Duran, Albay", "Hello, I am Gemar."):
            self.assertContains(response, text)

    def test_empty_profile_asks_for_location_and_about(self):
        response = self.client.get(reverse("applicant-profile"))
        self.assertContains(response, "Add a home location")
        self.assertContains(response, "+ Add about me")

    def test_employer_and_admin_see_about_and_location(self):
        self.applicant.location, self.applicant.about = "Pio Duran, Albay", "Hello, I am Gemar."
        self.applicant.save()
        application = JobApplication.objects.create(job=self.job, applicant=self.applicant)
        self.client.force_login(self.employer.employer)
        response = self.client.get(reverse("employer-applicant-profile", args=[application.pk]))
        self.assertContains(response, "Hello, I am Gemar.")
        self.assertContains(response, "Pio Duran, Albay")
        admin = User.objects.create_user("pesoadmin", password="x", role="admin")
        self.client.force_login(admin)
        response = self.client.get(reverse("applicant_detail", args=[self.applicant.pk]))
        self.assertContains(response, "Hello, I am Gemar.")
        self.assertContains(response, "Pio Duran, Albay")

    def test_top_skills_put_wanted_skills_first(self):
        top, more = top_skills(["Cloud Computing", "Cybersecurity", "Networking", "Customer Service"], [self.job])
        self.assertEqual(top[0], {"name": "Customer Service", "jobs": 1})
        self.assertEqual([item["name"] for item in top[1:]], ["Cloud Computing", "Cybersecurity"])
        self.assertEqual(more, 1)

    def test_browse_card_shows_the_wanted_skill_and_more_link(self):
        response = self.client.get(reverse("browse-job"))
        self.assertContains(response, 'class="is-wanted"', count=1)
        self.assertContains(response, "+ 1 more")
