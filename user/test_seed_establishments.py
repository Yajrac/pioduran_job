import shutil
import tempfile
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from employer.models import Employer, JobPost
from user.models import User

MEDIA = tempfile.mkdtemp()


@override_settings(DEBUG=True, MEDIA_ROOT=MEDIA)
class SeedEstablishmentsTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def test_adds_30_public_jobs_and_clear_keeps_other_accounts(self):
        other = User.objects.create_user('realperson', 'real@example.org', 'x', role='employer')
        call_command('seed_establishments', stdout=StringIO())
        self.assertEqual(Employer.objects.count(), 30)
        self.assertEqual(JobPost.objects.public().count(), 30)
        user = User.objects.get(username='kusinanena')
        self.assertTrue(user.check_password('Testing@123'))
        job = JobPost.objects.get(employer__employer=user)
        self.assertEqual(job.category, 'food_service')
        self.assertIn('Education:', job.qualifications)
        self.assertTrue(Employer.objects.get(employer=user).company_logo)
        call_command('seed_establishments', stdout=StringIO())  # rerun is safe
        self.assertEqual(Employer.objects.count(), 30)
        call_command('seed_establishments', '--clear', stdout=StringIO())
        self.assertEqual(list(User.objects.values_list('username', flat=True)), [other.username])

    def test_refuses_to_take_over_a_real_username(self):
        User.objects.create_user('kusinanena', 'owner@realmail.com', 'x', role='employer')
        with self.assertRaises(CommandError):
            call_command('seed_establishments', stdout=StringIO())
