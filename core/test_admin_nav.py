from django.test import TestCase
from django.urls import reverse

from employer.models import Employer
from user.models import User


class AdminNavigationTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user('pesoadmin', first_name='Ana', last_name='Reyes', password='x', role='admin')
        owner = User.objects.create_user('company', password='x', role='employer')
        self.employer = Employer.objects.create(employer=owner, company_name='Acme', business_permit_no='BP-1',
                                                contact_no='09170000001', description='d', approval_status='pending')
        self.client.force_login(self.admin)

    def test_detail_page_keeps_section_active_with_breadcrumb(self):
        response = self.client.get(reverse('employer_detail', args=[self.employer.pk]))
        self.assertEqual(response.context['admin_nav_section'], 'employers')
        self.assertContains(response, '<nav class="admin-breadcrumb" aria-label="Breadcrumb">', html=False)
        self.assertContains(response, f'<a href="{reverse("employer-list")}">Employers</a>', html=True)
        self.assertContains(response, '<span aria-current="page">Employer Profile</span>', html=True)

    def test_pending_count_skip_link_and_signed_in_name(self):
        response = self.client.get(reverse('peso-dashboard'))
        self.assertEqual(response.context['admin_pending_employers'], 1)
        self.assertContains(response, 'class="nav-count"')
        self.assertContains(response, 'href="#main-content"')
        self.assertContains(response, 'Ana Reyes')
        self.assertNotContains(response, 'Admin Portal</strong>')

    def test_report_breadcrumb_names_the_section(self):
        response = self.client.get(reverse('reports'), {'section': 'demand'})
        self.assertEqual(response.context['admin_page_title'], 'Job Demand Ranking')

    def test_public_pages_get_no_admin_nav(self):
        response = self.client.get(reverse('browse-job'))  # Home now sends a signed-in admin to the dashboard
        self.assertNotIn('admin_nav_section', response.context)

    def test_pending_employer_row_offers_review_instead_of_disabled_activate(self):
        response = self.client.get(reverse('employer-list'))
        self.assertContains(response, f'{reverse("employer_detail", args=[self.employer.pk])}#employerReviewForm')
        self.assertContains(response, 'btn-review')
        self.assertNotContains(response, 'approval required')


class NewApplicantBadgeTests(TestCase):
    def setUp(self):
        from datetime import timedelta
        from django.utils import timezone
        from applicant.models import Applicant
        self.admin = User.objects.create_user('pesoadmin', password='x', role='admin')
        self.other_admin = User.objects.create_user('pesoadmin2', password='x', role='admin')
        for n, days in (('fresh', 1), ('old', 30)):
            person = User.objects.create_user(n, password='x', role='applicant')
            User.objects.filter(pk=person.pk).update(date_joined=timezone.now() - timedelta(days=days))
            Applicant.objects.create(user=person, first_name=n.title(), last_name='Cruz', middle_name='',
                                     email=f'{n}@example.com', phone_number='09170000001')
        self.client.force_login(self.admin)

    def test_badge_counts_recent_applicants_before_first_visit(self):
        response = self.client.get(reverse('peso-dashboard'))
        self.assertEqual(response.context['admin_new_applicants'], 1)
        self.assertContains(response, '1 new applicant(s) since your last visit')

    def test_opening_the_list_marks_new_rows_and_clears_the_badge(self):
        response = self.client.get(reverse('applicant-list'))
        self.assertContains(response, 'class="new-pill"', count=1)
        self.assertEqual(response.context['admin_new_applicants'], 0)
        self.assertEqual(self.client.get(reverse('peso-dashboard')).context['admin_new_applicants'], 0)
        # Each admin keeps their own count.
        self.client.force_login(self.other_admin)
        self.assertEqual(self.client.get(reverse('peso-dashboard')).context['admin_new_applicants'], 1)

    def test_someone_registering_after_the_visit_counts_again(self):
        from applicant.models import Applicant
        self.client.get(reverse('applicant-list'))
        person = User.objects.create_user('newest', password='x', role='applicant')
        Applicant.objects.create(user=person, first_name='Newest', last_name='Cruz', middle_name='',
                                 email='newest@example.com', phone_number='09170000002')
        self.assertEqual(self.client.get(reverse('peso-dashboard')).context['admin_new_applicants'], 1)

    def test_pending_job_posts_show_a_badge(self):
        from datetime import timedelta
        from django.utils import timezone
        from employer.models import JobPost
        owner = User.objects.create_user('company', password='x', role='employer')
        employer = Employer.objects.create(employer=owner, company_name='Acme', business_permit_no='BP-1',
                                           contact_no='09170000001', description='d')
        JobPost.objects.create(employer=employer, title='Cook', description='d', qualifications='q', location='Pio Duran',
                               deadline=timezone.localdate() + timedelta(days=9), status='pending')
        self.assertContains(self.client.get(reverse('peso-dashboard')), '1 job post(s) awaiting review')
