from datetime import date

from django.test import TestCase
from django.urls import reverse

from applicant.models import Applicant
from employer.models import Employer, JobApplication, JobPost
from user.models import User


class BrowseJobsSearchAndProfileTests(TestCase):
    def setUp(self):
        owner = User.objects.create_user('store', 's@example.com', 'x', role='employer')
        employer = Employer.objects.create(employer=owner, company_name='PioMart', business_permit_no='BP-1',
                                           contact_no='09170000001', description='d', approval_status='approved')
        self.job = JobPost.objects.create(employer=employer, title='Store Cashier', category='sales_retail',
                                          required_skills='Cashiering, Inventory', location='Purok 1, Barangay Banawan, Pio Duran',
                                          deadline=date(2030, 1, 1), status='approved')
        self.user = User.objects.create_user('maria', 'm@example.com', 'x', role='applicant')
        self.applicant = Applicant.objects.create(user=self.user, first_name='Maria', last_name='Cruz', middle_name='',
                                                  email='m@example.com', phone_number='09171234567',
                                                  skills='Cashiering, Customer service, Inventory, Sales')
        JobApplication.objects.create(job=self.job, applicant=self.applicant, status='shortlisted')

    def test_cards_carry_the_data_used_for_keyword_suggestions(self):
        response = self.client.get(reverse('browse-job'))
        self.assertContains(response, 'role="combobox"')
        self.assertContains(response, 'id="searchSuggest"')
        self.assertContains(response, 'data-title="Store Cashier"')
        self.assertContains(response, 'data-skills="Cashiering, Inventory"')
        self.assertContains(response, 'data-company-name="PioMart"')

    def test_category_filter_allows_only_one_choice(self):
        response = self.client.get(reverse('browse-job'))
        self.assertContains(response, 'type="radio" name="category" value="" checked')
        self.assertContains(response, 'type="radio" name="category" value="sales_retail"')
        self.assertNotContains(response, 'type="checkbox" name="category"')

    def test_applicant_sees_their_profile_card(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('browse-job'))
        self.assertContains(response, 'class="bj-me"')
        self.assertContains(response, 'Maria Cruz')
        card = response.context['profile_card']
        self.assertEqual(card['stats']['applied'], 1)
        self.assertEqual(card['stats']['shortlisted'], 1)
        self.assertEqual(card['skill_tags'][:3], ['Cashiering', 'Customer service', 'Inventory'])

    def test_visitors_do_not_get_a_profile_card(self):
        response = self.client.get(reverse('browse-job'))
        self.assertNotContains(response, 'class="bj-me"')

    def test_my_profile_still_shows_the_same_completion(self):
        self.client.force_login(self.user)
        browse = self.client.get(reverse('browse-job')).context['profile_card']['profile_completion']
        profile = self.client.get(reverse('applicant-profile')).context['profile_completion']
        self.assertEqual(browse, profile)


class BrowseToolbarTests(TestCase):
    def test_search_and_filters_live_in_one_toolbar(self):
        response = self.client.get(reverse('browse-job'))
        html = response.content.decode()
        toolbar = html[html.index('id="bjToolbar"'):html.index('id="jobList"')]
        for piece in ('id="liveSearch"', 'data-dd="category"', 'data-dd="type"', 'data-dd="employer"', 'id="sortJobs"', 'id="jobsCount"'):
            self.assertIn(piece, toolbar)

    def test_profile_rail_only_for_applicants(self):
        self.assertNotContains(self.client.get(reverse('browse-job')), 'has-side')
