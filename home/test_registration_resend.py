"""Resend code on the SMS step of applicant and employer registration."""
from datetime import timedelta
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from applicant.models import ApplicantRegistrationOTP
from employer.models import EmployerRegistrationOTP

from .permit_test_utils import TempPermitStorageMixin, registration_form
from .sms import SMSResult

DEMO = override_settings(DEBUG=True, OTP_DEV_MODE=True)
FAILS = mock.patch("home.registration_codes.send_sms", return_value=SMSResult(False, "semaphore", "down"))


def make_pending(role):
    later = timezone.now() + timedelta(minutes=5)
    if role == "applicant":
        return ApplicantRegistrationOTP.objects.create(
            username="newjobseeker", email="seeker@example.com", phone_number="09171230001",
            first_name="Ana", last_name="Cruz", middle_name="", password="x", otp_code="111111", expires_at=later)
    return EmployerRegistrationOTP.objects.create(
        username="newcompany", email="co@example.com", password="x", company_name="New Co",
        business_permit_no="BP-1", contact_no="09171230001", otp_code="111111", expires_at=later,
        description="General store in Pio Duran.")


@DEMO
class ResendCodeTests(TempPermitStorageMixin, TestCase):
    roles = ("applicant", "employer")

    def start(self, role, seconds_ago=61, sends=0):
        registration = make_pending(role)
        session = self.client.session
        session[f"{role}_registration_id"] = registration.pk
        session[f"{role}_code_sent_at"] = (timezone.now() - timedelta(seconds=seconds_ago)).isoformat()
        session[f"{role}_code_sends"] = sends
        session.save()
        return registration

    def resend(self, role):
        return self.client.post(reverse("resend-registration-code", args=[role]), follow=True)

    def verify_url(self, role):
        return reverse(f"verify-{role}-registration")

    def test_resend_gives_a_new_code_and_the_old_one_stops_working(self):
        for role in self.roles:
            with self.subTest(role=role):
                registration = self.start(role)
                old_expiry = registration.expires_at
                response = self.resend(role)
                registration.refresh_from_db()
                self.assertNotEqual(registration.otp_code, "111111")
                self.assertGreater(registration.expires_at, old_expiry - timedelta(seconds=1))
                self.assertContains(response, "A new code was sent to 0917•••0001")
                self.assertContains(response, f'data-demo-code="{registration.otp_code}"')
                self.client.post(self.verify_url(role), {"otp": "111111"})
                self.assertTrue(type(registration).objects.filter(pk=registration.pk).exists())
                registration.delete()

    def test_new_code_completes_the_registration(self):
        registration = self.start("employer")
        self.resend("employer")
        registration.refresh_from_db()
        response = self.client.post(self.verify_url("employer"), {"otp": registration.otp_code})
        self.assertRedirects(response, reverse("login-user"), fetch_redirect_response=False)
        self.assertFalse(EmployerRegistrationOTP.objects.filter(pk=registration.pk).exists())

    def test_resend_must_wait_sixty_seconds(self):
        for role in self.roles:
            with self.subTest(role=role):
                registration = self.start(role, seconds_ago=10)
                response = self.resend(role)
                registration.refresh_from_db()
                self.assertEqual(registration.otp_code, "111111")
                self.assertContains(response, "Please wait")
                self.assertContains(response, 'disabled>Resend code')
                registration.delete()

    def test_only_three_resends(self):
        for role in self.roles:
            with self.subTest(role=role):
                registration = self.start(role, sends=3)
                response = self.resend(role)
                registration.refresh_from_db()
                self.assertEqual(registration.otp_code, "111111")
                self.assertContains(response, "most codes allowed")
                self.assertContains(response, "No more resends left.")
                registration.delete()

    def test_expired_code_keeps_the_registration(self):
        for role in self.roles:
            with self.subTest(role=role):
                registration = self.start(role)
                type(registration).objects.filter(pk=registration.pk).update(expires_at=timezone.now() - timedelta(minutes=1))
                response = self.client.post(self.verify_url(role), {"otp": "111111"})
                self.assertContains(response, "Your code has expired")
                self.assertTrue(type(registration).objects.filter(pk=registration.pk).exists())
                self.resend(role)
                registration.refresh_from_db()
                self.assertFalse(registration.is_expired())
                registration.delete()

    def test_registration_older_than_thirty_minutes_is_dropped(self):
        for role in self.roles:
            with self.subTest(role=role):
                registration = self.start(role)
                type(registration).objects.filter(pk=registration.pk).update(created_at=timezone.now() - timedelta(minutes=31))
                response = self.client.get(self.verify_url(role))
                self.assertEqual(response.status_code, 302)
                self.assertFalse(type(registration).objects.filter(pk=registration.pk).exists())

    def test_failed_resend_keeps_the_registration(self):
        registration = self.start("applicant")
        with FAILS:
            response = self.resend("applicant")
        self.assertContains(response, "couldn&#x27;t send the code")
        self.assertTrue(ApplicantRegistrationOTP.objects.filter(pk=registration.pk).exists())

    def test_failed_first_send_still_goes_to_the_verify_page(self):
        with FAILS:
            response = self.client.post(reverse("employee-registration"), registration_form())
        self.assertRedirects(response, self.verify_url("employer"), fetch_redirect_response=False)
        self.assertTrue(EmployerRegistrationOTP.objects.filter(username="newcompany").exists())
        page = self.client.get(self.verify_url("employer"))
        self.assertContains(page, "couldn&#x27;t send the code")
        self.assertNotContains(page, "DEMO MODE")

    def test_verify_page_shows_masked_number_and_start_over(self):
        self.start("applicant", seconds_ago=0)
        response = self.client.get(self.verify_url("applicant"))
        self.assertContains(response, "<strong>0917•••0001</strong>")
        self.assertContains(response, 'data-wait="60"')
        self.assertContains(response, reverse("applicant-registration"))

    def test_bad_requests_are_refused(self):
        self.assertEqual(self.client.get(reverse("resend-registration-code", args=["employer"])).status_code, 405)
        self.assertEqual(self.client.post(reverse("resend-registration-code", args=["admin"])).status_code, 404)
        response = self.client.post(reverse("resend-registration-code", args=["employer"]))
        self.assertRedirects(response, reverse("employee-registration"), fetch_redirect_response=False)
