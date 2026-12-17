from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from employer.models import EmployerRegistrationOTP


class RegistrationPageTests(TestCase):
    def test_both_forms_share_the_same_design_and_steps(self):
        for name in ('applicant-registration', 'employee-registration'):
            page = self.client.get(reverse(name))
            self.assertContains(page, 'class="rg-info"')
            self.assertContains(page, 'css/pages/registration.css')
            self.assertContains(page, 'Verify mobile number')
            self.assertContains(page, 'Already have an account?')
            self.assertNotContains(page, 'class="site-header"')

    def test_server_errors_reopen_the_step_that_has_them(self):
        page = self.client.post(reverse('applicant-registration'), {
            'username': 'ana', 'password': 'Testing@123', 'confirm_password': 'Testing@123', 'email': 'ana@example.com'})
        self.assertContains(page, 'data-start-step="2"')
        self.assertContains(page, 'value="ana@example.com"')
        page = self.client.post(reverse('applicant-registration'), {'username': 'ana', 'password': 'short'})
        self.assertContains(page, 'data-start-step="1"')
        self.assertContains(page, 'Password must meet all the listed security rules.')

    def test_employer_sees_an_error_for_a_wrong_sms_code(self):
        registration = EmployerRegistrationOTP.objects.create(
            username='store', email='s@example.com', password='x', company_name='Store', contact_no='09171234567',
            description='d', otp_code='123456', expires_at=timezone.now() + timedelta(minutes=5))
        session = self.client.session
        session['employer_registration_id'] = registration.pk
        session.save()
        page = self.client.post(reverse('verify-employer-registration'), {'otp': '000000'})
        self.assertContains(page, 'Invalid verification code.')
