"""Applicants who registered since an admin last opened the Applicants page.

Each admin has their own count. Before an admin's first visit, only the last
FIRST_VISIT_DAYS count as new, so the sample accounts are not all "new".
"""
from datetime import timedelta

from django.utils import timezone

FIRST_VISIT_DAYS = 7


def new_applicants(admin):
    from applicant.models import Applicant
    since = admin.applicants_seen_at or timezone.now() - timedelta(days=FIRST_VISIT_DAYS)
    return Applicant.objects.filter(user__date_joined__gt=since)


def mark_seen(admin):
    admin.applicants_seen_at = timezone.now()
    admin.save(update_fields=["applicants_seen_at"])
