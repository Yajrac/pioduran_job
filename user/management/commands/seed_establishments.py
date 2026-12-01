"""The 30 sample Pio Duran establishments (employers + one job post each).

    python manage.py seed_establishments            # add (or refresh) them
    python manage.py seed_establishments --clear    # remove only these 30

Data: data/establishments.json (from "Sample Estab.docx"). Every account uses
the same password, PASSWORD below. Only the accounts listed in the data file
(same username AND email) are ever deleted, so real accounts are safe.
"""
import json
import random
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from employer.models import Employer, JobPost
from user.models import User

from .seed_demo_data import _png

PASSWORD = "Testing@123"
DATA = Path(__file__).with_name("data") / "establishments.json"
COLOURS = ["#1d4ed8", "#0f766e", "#7c3aed", "#b45309", "#be123c", "#334155", "#15803d", "#0369a1"]


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


class Command(BaseCommand):
    help = "Add the 30 sample Pio Duran establishments and their job posts (use --clear to remove them)."

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Remove these establishments and stop.")
        parser.add_argument("--force", action="store_true", help="Allow running when DEBUG is off (e.g. on the VPS).")

    def handle(self, *args, clear=False, force=False, **options):
        if not settings.DEBUG and not force:
            raise CommandError("DEBUG is off. Pass --force to add or remove these establishments on this server.")
        rows = load()
        removed = self.clear(rows)
        if clear:
            self.stdout.write(self.style.SUCCESS(f"Removed {removed} establishment account(s)."))
            return
        self.check_conflicts(rows)
        with transaction.atomic():
            jobs = self.seed(rows, random.Random(2026))
        self.stdout.write(self.style.SUCCESS(f"Added {len(rows)} establishments and {jobs} job posts."))
        self.stdout.write(f"Logins: the usernames in Sample Estab.docx (e.g. {rows[0]['username']}), password for all: {PASSWORD}")
        self.stdout.write("Remove them later with: python manage.py seed_establishments --clear")

    def ours(self, rows):
        query = Q()
        for row in rows:
            query |= Q(username=row["username"], email=row["email"])
        return User.objects.filter(query)

    def clear(self, rows):
        users = self.ours(rows)
        for employer in Employer.objects.filter(employer__in=users):
            if employer.company_logo:
                employer.company_logo.delete(save=False)
        count = users.count()
        users.delete()  # cascades to the employer profile and its job posts
        return count

    def check_conflicts(self, rows):
        problems = []
        for row in rows:
            if User.objects.filter(username__iexact=row["username"]).exists():
                problems.append(f"username {row['username']}")
            if Employer.objects.filter(business_permit_no__iexact=row["business_permit_no"]).exists():
                problems.append(f"permit {row['business_permit_no']}")
            if Employer.objects.filter(contact_no=row["contact_no"]).exists():
                problems.append(f"contact {row['contact_no']}")
        if problems:
            raise CommandError("Already used by other accounts: " + ", ".join(problems))

    def seed(self, rows, rng):
        now = timezone.now()
        today = timezone.localdate()
        jobs = 0
        for row in rows:
            user = User(username=row["username"], email=row["email"], role="employer")
            user.set_password(PASSWORD)
            user.save()
            employer = Employer(
                employer=user, company_name=row["company_name"], business_permit_no=row["business_permit_no"],
                contact_no=row["contact_no"], description=row["description"],
                approval_status="approved", reviewed_at=now)
            words = [w for w in row["company_name"].split() if w[:1].isalpha()]
            initials = "".join(w[0] for w in words if w[0].isupper())[:2] or row["company_name"][:2]
            employer.company_logo.save(f"{row['username']}.png",
                                       ContentFile(_png(initials.upper(), COLOURS[row["no"] % len(COLOURS)])), save=False)
            employer.save()
            job = row["job"]
            JobPost.objects.create(
                employer=employer, title=job["title"], category=job["category"], job_type=job["job_type"],
                vacancies=job["vacancies"], location=job["location"], required_skills=job["required_skills"],
                experience_required=job["experience_required"], description=job["description"],
                responsibilities=job["responsibilities"], qualifications=job["qualifications"],
                deadline=today + timedelta(days=rng.randint(30, 60)), status="approved", approved_at=now)
            jobs += 1
        return jobs
