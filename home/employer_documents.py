"""Supporting business documents of an employer (DTI/SEC, Mayor's Permit, BIR, ...).

The employer uploads them; PESO admins see them when reviewing the account.
The files are private, so every request checks who is asking.
"""
from pathlib import Path

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from employer.models import Employer, EmployerDocument

from .document_viewer import IMAGE_TYPES, render_document
from .registration_validation import permit_file_error

MAX_OTHER = 10


class EmployerDocumentForm(forms.ModelForm):
    class Meta:
        model = EmployerDocument
        fields = ["kind", "title", "file"]
        labels = {"kind": "Document", "title": "Document name", "file": "File"}
        widgets = {"title": forms.TextInput(attrs={"placeholder": "e.g. Fire Safety Certificate"}),
                   "file": forms.FileInput(attrs={"accept": ".pdf,.jpg,.jpeg,.png"})}

    def clean_file(self):
        upload = self.cleaned_data["file"]
        error = permit_file_error(upload)
        if error:
            raise forms.ValidationError(error.replace("Business permit", "The file").replace("the permit", "the document").replace("your permit", "your document"))
        return upload

    def clean(self):
        data = super().clean()
        data["title"] = (data.get("title") or "").strip()
        if data.get("kind") == "other" and not data["title"]:
            self.add_error("title", "Enter the name of the document.")
        if data.get("kind") != "other":
            data["title"] = ""
        return data


def document_overview(employer):
    """(uploaded documents, names still missing), business permit first. Used by the employer and the admin pages."""
    documents = []
    missing = []
    permit = employer.business_permit_file
    if permit:
        url = reverse("business-permit", args=[employer.pk])
        documents.append({"name": "Business Permit", "detail": employer.business_permit_no, "url": url,
                          "image": url if Path(permit.name).suffix.lower() in IMAGE_TYPES else "", "permit": True})
    else:
        missing.append("Business Permit")
    uploaded = list(employer.documents.all())
    order = {kind: n for n, (kind, _) in enumerate(EmployerDocument.KIND_CHOICES)}
    for item in sorted(uploaded, key=lambda item: order.get(item.kind, 99)):
        url = reverse("employer-document", args=[item.pk])
        documents.append({"name": item.name, "uploaded_at": item.uploaded_at, "pk": item.pk, "url": url,
                          "image": url + "?image=1" if item.is_image else ""})
    have = {item.kind for item in uploaded}
    missing += [label for kind, label in EmployerDocument.KIND_CHOICES if kind != "other" and kind not in have]
    return documents, missing


@login_required(login_url="login-user")
def employer_documents(request):
    employer = get_object_or_404(Employer, employer=request.user)
    form = EmployerDocumentForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        kind = form.cleaned_data["kind"]
        if kind == "other" and employer.documents.filter(kind="other").count() >= MAX_OTHER:
            form.add_error(None, f"You can add up to {MAX_OTHER} other documents. Delete one first.")
        else:
            replaced = list(employer.documents.filter(kind=kind)) if kind != "other" else []
            document = form.save(commit=False)
            document.employer = employer
            document.save()
            for old in replaced:            # one current file per document type
                old.file.delete(save=False)
                old.delete()
            messages.success(request, f"{document.name} {'replaced' if replaced else 'uploaded'}.")
            return redirect("employer-documents")
    documents, missing = document_overview(employer)
    return render(request, "pages/employer_documents.html",
                  {"employer": employer, "form": form, "documents": documents, "missing": missing})


@login_required(login_url="login-user")
def employer_document(request, pk):
    """Open one document. Allowed: the employer who owns it and PESO admins."""
    document = get_object_or_404(EmployerDocument.objects.select_related("employer"), pk=pk)
    user = request.user
    owner = document.employer.employer_id == user.pk
    if not (owner or user.role == "admin" or user.is_superuser):
        raise Http404()
    if request.GET.get("image") and document.is_image:      # small preview on the admin and employer pages
        try:
            handle = document.file.open("rb")
        except FileNotFoundError:
            raise Http404()
        response = FileResponse(handle, content_type=IMAGE_TYPES[Path(document.file.name).suffix.lower()])
        response["Cache-Control"] = "private, no-store"
        response["X-Content-Type-Options"] = "nosniff"
        return response
    back = reverse("employer-documents") if owner else reverse("employer_detail", args=[document.employer_id])
    return render_document(request, document.file, document.name, document.employer.company_name, back_fallback=back)


@login_required(login_url="login-user")
@require_POST
def delete_employer_document(request, pk):
    document = get_object_or_404(EmployerDocument, pk=pk, employer__employer=request.user)
    name = document.name
    document.file.delete(save=False)
    document.delete()
    messages.success(request, f"{name} deleted.")
    return redirect("employer-documents")
