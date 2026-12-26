"""PESO admin: one applicant's account, documents and applications."""
from pathlib import Path

from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from applicant.models import Applicant
from employer.models import JobApplication
from home.candidate_ranking import parse_required_skills
from home.document_viewer import render_document

from .views import admin_required

PROFILE_FILES = {"resume": "Resume", "cover_letter": "Cover letter"}
DONE_STATUSES = {"hired": "active", "rejected": "suspended", "declined": "suspended", "withdrawn": "suspended"}


def _name(applicant):
    return " ".join(filter(None, [applicant.first_name, applicant.middle_name, applicant.last_name])) or applicant.user.username


def _file_type(field):
    return Path(field.name).suffix.lstrip(".").upper() or "FILE"


@admin_required
def applicant_detail(request, pk):
    applicant = get_object_or_404(Applicant.objects.select_related("user"), pk=pk)
    documents = [{"name": label, "type": _file_type(getattr(applicant, kind)),
                  "url": reverse("admin-applicant-document", args=[applicant.pk, kind])}
                 for kind, label in PROFILE_FILES.items() if getattr(applicant, kind)]
    documents += [{"name": item.title, "type": _file_type(item.file), "detail": item.uploaded_at,
                   "url": reverse("certificate-file", args=[item.pk])} for item in applicant.certificates.all()]
    applications = list(JobApplication.objects.filter(applicant=applicant)
                        .select_related("job__employer").order_by("-applied_at"))
    for item in applications:
        item.badge = DONE_STATUSES.get(item.status, "review-pending")
    return render(request, "pages/applicant_detail.html", {
        "applicant": applicant,
        "full_name": _name(applicant),
        "skills": parse_required_skills(applicant.skills),
        "experiences": applicant.work_experiences.order_by("-is_current", "-start_date"),
        "documents": documents,
        "applications": applications,
        "summary": {
            "applications": len(applications),
            "active": sum(item.badge == "review-pending" for item in applications),
            "hired": sum(item.status == "hired" for item in applications),
        },
    })


@admin_required
@require_POST
def toggle_applicant_active(request, pk):
    """Deactivate (cannot sign in) or activate again. Nothing is deleted."""
    applicant = get_object_or_404(Applicant.objects.select_related("user"), pk=pk)
    user = applicant.user
    user.is_active = not user.is_active
    user.save(update_fields=["is_active"])
    if user.is_active:
        messages.success(request, f"{_name(applicant)}'s account is active again. They can sign in.")
    else:
        messages.success(request, f"{_name(applicant)}'s account is deactivated. They can no longer sign in.")
    return redirect("applicant_detail", pk=pk)


@admin_required
def applicant_document(request, pk, kind):
    """The resume or cover letter on an applicant's profile, view-only."""
    if kind not in PROFILE_FILES:
        raise Http404()
    applicant = get_object_or_404(Applicant.objects.select_related("user"), pk=pk)
    return render_document(request, getattr(applicant, kind), f"{PROFILE_FILES[kind]} \u00b7 {_name(applicant)}",
                           "Profile document", back_fallback=reverse("applicant_detail", args=[pk]))
