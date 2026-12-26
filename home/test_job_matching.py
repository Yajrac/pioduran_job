from datetime import date

from django.test import TestCase
from django.urls import reverse

from applicant.models import Applicant, WorkExperience
from employer.models import Employer, JobPost
from home.job_matching import MIN_SHOWN, match_jobs, match_score
from home.text_similarity import cosine, idf_weights, tfidf, tokens
from user.models import User


class JobMatchingTests(TestCase):
    def setUp(self):
        owner = User.objects.create_user('store', 's@example.com', 'x', role='employer')
        self.employer = Employer.objects.create(employer=owner, company_name='Store', business_permit_no='BP-1',
                                                contact_no='09170000001', description='d', approval_status='approved')
        self.user = User.objects.create_user('ana', 'a@example.com', 'x', role='applicant')
        self.applicant = Applicant.objects.create(user=self.user, first_name='Ana', last_name='Cruz', middle_name='',
                                                  email='a@example.com', phone_number='09171234567', skills='')

    def job(self, title, category='other', **kwargs):
        return JobPost.objects.create(employer=self.employer, title=title, category=category, status='approved',
                                      deadline=date(2030, 1, 1), **kwargs)

    def ranked(self, skills):
        self.applicant.skills = skills
        self.applicant.save()
        return match_jobs(list(JobPost.objects.public()), self.applicant)

    def test_required_skills_count_and_best_match_is_first(self):
        self.job('Helper', required_skills='Masonry')
        best = self.job('Builder', required_skills='Masonry, Carpentry')
        self.job('Cook', required_skills='Cooking')
        jobs = self.ranked('Masonry, Carpentry')
        self.assertEqual(jobs[0], best)
        self.assertEqual([j.match_kind for j in jobs][:2], ['match', 'match'])
        self.assertNotEqual(jobs[2].match_kind, 'match')
        self.assertGreater(jobs[0].match_score, jobs[1].match_score)
        self.assertEqual(jobs[2].match_score, 0)
        self.assertEqual(jobs[0].match_skills, ['Masonry', 'Carpentry'])
        # 0.60 x S + 0.40 x C with no work history; S = 1 for the best job
        self.assertEqual(jobs[0].match_score, round((0.6 + 0.4 * jobs[0].match_similarity) * 100))

    def test_relevant_experience_adds_twenty_points(self):
        self.job('Cashier', required_skills='Cashiering')
        WorkExperience.objects.create(applicant=self.applicant, job_title='Cashier', company='Mart',
                                      start_date=date(2024, 1, 1), description='Handled payments.')
        job = self.ranked('Cashiering, Driving')[0]
        # 0.50 x S + 0.30 x C + 0.20 x E, with S = 1/2 and E = 1
        self.assertEqual(job.match_score, round((0.25 + 0.3 * job.match_similarity + 0.2) * 100))
        self.assertEqual(job.match_experience, ['Cashier at Mart'])

    def test_no_match_still_gives_suggestions_with_a_reason_and_no_score(self):
        self.job('Driver', category='driving_delivery', experience_required=True)
        self.job('Cook', category='food_service')
        related = self.job('Site Aide', category='construction_trades', experience_required=True)
        jobs = self.ranked('Masonry')
        self.assertEqual(jobs[0], related)
        self.assertEqual([j.match_reason for j in jobs],
                         ['Related to your background', 'Work experience is not required', 'Newly posted'])
        self.assertTrue(all(j.match_kind == 'similar' and j.match_score == 0 for j in jobs))

    def test_suggestions_only_fill_up_a_short_list(self):
        for n in range(MIN_SHOWN + 3):
            self.job(f'Sales {n}', required_skills='Sales')
        self.job('Cook')
        kinds = [j.match_kind for j in self.ranked('Sales')]
        self.assertEqual(kinds.count('match'), MIN_SHOWN + 3)
        self.assertNotIn('similar', kinds)

    def test_closed_jobs_are_last_and_never_suggested(self):
        closed = self.job('Sales Clerk', required_skills='Sales')
        open_job = self.job('Sales Aide', description='Sales', required_skills='Sales')
        other = self.job('Cook')
        JobPost.objects.filter(pk__in=[closed.pk, other.pk]).update(deadline=date(2020, 1, 1))
        jobs = self.ranked('Sales')
        self.assertEqual(jobs[0], open_job)
        self.assertEqual({j.title: j.match_kind for j in jobs}, {'Sales Aide': 'match', 'Sales Clerk': 'match', 'Cook': ''})

    def test_page_never_says_there_is_no_recommendation(self):
        self.job('Cook')
        self.client.force_login(self.user)
        response = self.client.get(reverse('browse-job'))
        self.assertEqual(response.context['matched_count'], 0)
        self.assertEqual(response.context['for_you_count'], 1)
        self.assertContains(response, 'data-tab="foryou"')
        self.assertContains(response, 'data-kind="similar"')
        self.assertNotContains(response, 'No matching jobs')

    def test_visitors_see_the_full_list_without_tabs(self):
        self.job('Cook')
        response = self.client.get(reverse('browse-job'))
        self.assertNotContains(response, 'data-tab="foryou"')
        self.assertContains(response, 'Cook')


class TextSimilarityTests(TestCase):
    def test_tokens_drop_stopwords_and_join_skill_aliases(self):
        self.assertEqual(tokens('We need a Cashier with customer service at ang tindahan'),
                         ['skill_customer_service', 'skill_cashiering', 'tindahan'])

    def test_tfidf_and_cosine_by_hand(self):
        docs = [['sales', 'store'], ['welding']]
        idf = idf_weights(docs)
        self.assertAlmostEqual(idf['sales'], 1.405465, places=5)          # ln(3/2) + 1
        a, b = tfidf(['sales'], idf), tfidf(docs[0], idf)
        self.assertAlmostEqual(cosine(a, b), 2 ** -0.5, places=6)          # same weight on both terms
        self.assertAlmostEqual(cosine(b, b), 1.0)
        self.assertEqual(cosine(a, tfidf(docs[1], idf)), 0.0)
        self.assertEqual(cosine({}, b), 0.0)

    def test_simple_additive_weighting(self):
        self.assertEqual(match_score(2 / 3, 0.68, True, True), 74)          # 0.50(.667) + 0.30(.68) + 0.20(1)
        self.assertEqual(match_score(1, 0.5, False, False), 80)             # 0.60(1) + 0.40(.5)


class SkillTagTests(JobMatchingTests):
    def test_card_shows_have_and_missing_skills(self):
        self.job('Store Clerk', required_skills='Sales, Cashiering, Inventory Management')
        self.applicant.skills = 'Sales, Cashier'
        self.applicant.save()
        self.client.force_login(self.user)
        response = self.client.get(reverse('browse-job'))
        self.assertContains(response, 'class="is-have"', count=2)
        self.assertContains(response, 'Inventory Management<span class="visually-hidden"> (skill to learn)')
        self.assertNotContains(response, 'Your matching skills:')
