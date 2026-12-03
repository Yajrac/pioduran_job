from django.test import TestCase
from django.urls import reverse

from user.models import User


class JobSeekerThemeTests(TestCase):
    def test_applicant_and_employer_pages_load_the_theme(self):
        self.assertContains(self.client.get(reverse('home')), 'css/theme.css')
        self.assertContains(self.client.get(reverse('login-user')), 'css/theme.css')

    def test_admin_pages_keep_their_own_colours(self):
        admin = User.objects.create_superuser('pesoadmin', 'a@example.com', 'x')
        self.client.force_login(admin)
        response = self.client.get(reverse('peso-dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'css/theme.css')


class EmployerLayoutTests(TestCase):
    def test_sidebar_has_brand_collapse_button_and_company_card(self):
        from employer.models import Employer
        owner = User.objects.create_user('store', 's@example.com', 'x', role='employer')
        Employer.objects.create(employer=owner, company_name='Sari Store', business_permit_no='BP-9',
                                contact_no='09170000009', description='d', approval_status='approved')
        self.client.force_login(owner)
        response = self.client.get(reverse('employer-dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="esCollapse"')
        self.assertContains(response, 'css/employer-layout.css')
        self.assertContains(response, 'class="es-company"')
        self.assertContains(response, 'Sari Store')
