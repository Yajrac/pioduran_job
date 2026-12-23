from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ("admin", "Admin"),
        ("employer", "Employer"),
        ("applicant", "Applicant"),
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="applicant")
    # PESO admins: when this admin last opened the Applicants page (for the "new applicants" badge).
    applicants_seen_at = models.DateTimeField(null=True, blank=True)
