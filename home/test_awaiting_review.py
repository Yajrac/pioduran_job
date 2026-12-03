from datetime import date

from django.test import TestCase
from django.urls import reverse

from applicant.models import Applicant
from employer.models import Employer, JobApplication, JobPost
from user.models import User


class AwaitingReviewLinkTests(TestCase):
    """The dashboard says "N applications waiting for your review" (pending +
    reviewing); "Review now" must open exactly those N applications."""

    def setUp(self):
        owner = User.objects.create_user('store', 's@example.com', 'x', role='employer')
        employer = Employer.objects.create(employer=owner, company_name='Store', business_permit_no='BP-1',
                                           contact_no='09170000001', description='d', approval_status='approved')
        job = JobPost.objects.create(employer=employer, title='Clerk', deadline=date(2030, 1, 1), status='approved')
        for n, status in enumerate(['pending', 'reviewing', 'reviewing', 'shortlisted']):
            user = User.objects.create_user(f'a{n}', f'a{n}@example.com', 'x', role='applicant')
            person = Applicant.objects.create(user=user, first_name=f'Ana{n}', last_name='Cruz', middle_name='',
                                              email=user.email, phone_number=f'0917123450{n}')
            JobApplication.objects.create(job=job, applicant=person, status=status)
        self.client.force_login(owner)

    def test_banner_count_matches_the_page_it_opens(self):
        dashboard = self.client.get(reverse('employer-dashboard'))
        self.assertContains(dashboard, '3 applications</strong> waiting for your review')
        self.assertContains(dashboard, '?status=awaiting')
        page = self.client.get(reverse('applicants') + '?status=awaiting')
        self.assertEqual(page.context['result_count'], 3)
        self.assertContains(page, 'value="awaiting" selected')

    def test_single_status_filter_still_works(self):
        page = self.client.get(reverse('applicants') + '?status=reviewing')
        self.assertEqual(page.context['result_count'], 2)
