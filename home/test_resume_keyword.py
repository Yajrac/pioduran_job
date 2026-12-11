import shutil
import tempfile
from datetime import date

from django.core.cache import cache
from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from django.urls import reverse

from applicant.models import Applicant
from employer.models import Employer, JobApplication, JobPost
from home.test_document_viewer import make_docx
from user.models import User

MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA)
class ResumeKeywordFilterTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        cache.clear()
        self.owner = User.objects.create_user('store', 's@example.com', 'x', role='employer')
        employer = Employer.objects.create(employer=self.owner, company_name='Store', business_permit_no='BP-1',
                                           contact_no='09170000001', description='d', approval_status='approved')
        self.job = JobPost.objects.create(employer=employer, title='Warehouse Helper', deadline=date(2030, 1, 1), status='approved')
        self.forklift = self.apply('ana', 'Operated a forklift and handled stock in Excel.')
        self.cashier = self.apply('ben', 'Cashier with customer service experience.')
        self.client.force_login(self.owner)

    def apply(self, name, resume_text, on_application=False):
        user = User.objects.create_user(name, f'{name}@example.com', 'x', role='applicant')
        person = Applicant.objects.create(user=user, first_name=name.title(), last_name='Cruz', middle_name='',
                                          email=user.email, phone_number='0917' + str(abs(hash(name)))[:7].ljust(7, '0'))
        application = JobApplication.objects.create(job=self.job, applicant=person)
        target = application if on_application else person
        target.resume.save(f'{name}.docx', ContentFile(make_docx(resume_text)))
        return application

    def names(self, keyword):
        response = self.client.get(reverse('applicants'), {'keyword': keyword})
        self.assertEqual(response.status_code, 200)
        return sorted(a.applicant.first_name for a in response.context['applications'])

    def test_finds_applicants_whose_resume_has_the_word(self):
        self.assertEqual(self.names('forklift'), ['Ana'])
        self.assertEqual(self.names('EXCEL'), ['Ana'])           # case does not matter
        self.assertEqual(self.names('customer service'), ['Ben'])  # phrases work

    def test_matches_whole_words_only(self):
        self.assertEqual(self.names('fork'), [])

    def test_empty_keyword_shows_everyone(self):
        self.assertEqual(self.names(''), ['Ana', 'Ben'])

    def test_uses_the_resume_sent_with_the_application(self):
        self.apply('cara', 'Licensed welder.', on_application=True)
        self.assertEqual(self.names('welder'), ['Cara'])

    def test_keyword_box_is_on_the_page(self):
        response = self.client.get(reverse('applicants'), {'keyword': 'forklift'})
        self.assertContains(response, 'id="candidateKeyword"')
        self.assertContains(response, 'value="forklift"')
