"""SMS codes for applicant and employer registration: send, resend and limits.

A registration waits in ApplicantRegistrationOTP / EmployerRegistrationOTP
until its mobile number is confirmed. Each code is valid for CODE_MINUTES.
The person can ask for a new code after RESEND_SECONDS, at most MAX_RESENDS
times, and the whole registration is dropped after REGISTRATION_MINUTES.
The send time and count live in the session, so no new database fields.
"""
import re
from datetime import datetime, timedelta

from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from applicant.models import ApplicantRegistrationOTP
from employer.models import EmployerRegistrationOTP

from .sms import SMS_BRAND, format_ph_mobile, send_sms

CODE_MINUTES = 5
RESEND_SECONDS = 60
MAX_RESENDS = 3
REGISTRATION_MINUTES = 30

ROLES = {
    "applicant": {
        "model": ApplicantRegistrationOTP, "session": "applicant_registration_id", "attempts": "applicant_otp_attempts",
        "phone": "phone_number", "form": "applicant-registration", "verify": "verify-applicant-registration",
        "message": "{brand}: Your verification code is {code}. This code will expire in 5 minutes.",
    },
    "employer": {
        "model": EmployerRegistrationOTP, "session": "employer_registration_id", "attempts": "employer_otp_attempts",
        "phone": "contact_no", "form": "employee-registration", "verify": "verify-employer-registration",
        "message": "{brand}: Your employer registration verification code is {code}. This code will expire in 5 minutes.",
    },
}

SEND_FAILED = "We couldn't send the code. Tap Resend code in a minute."
CODE_EXPIRED = "Your code has expired. Tap Resend code to get a new one."
REGISTRATION_EXPIRED = "Your registration has expired. Please register again."


def _key(role, name):
    return f"{role}_code_{name}"


def mask_phone(phone):
    digits = re.sub(r"\D", "", phone or "")
    local = "0" + digits[2:] if digits.startswith("63") else digits
    return local[:4] + "•••" + local[-4:] if len(local) >= 8 else local


def is_too_old(registration):
    return timezone.now() > registration.created_at + timedelta(minutes=REGISTRATION_MINUTES)


def current_registration(request, role):
    """The registration waiting in this session, or None."""
    config = ROLES[role]
    pk = request.session.get(config["session"])
    return config["model"].objects.filter(pk=pk).first() if pk else None


def forget(request, role):
    config = ROLES[role]
    for key in (config["session"], config["attempts"], _key(role, "sent_at"), _key(role, "sends"), "demo_sms"):
        request.session.pop(key, None)


def send_registration_code(request, role, registration, first=False):
    """Give the registration a new code and text it. Returns True if the SMS went out."""
    from .views import generate_otp, remember_demo_sms
    config = ROLES[role]
    code = generate_otp()
    registration.otp_code = code
    registration.expires_at = timezone.now() + timedelta(minutes=CODE_MINUTES)
    registration.save(update_fields=["otp_code", "expires_at"])

    phone = getattr(registration, config["phone"])
    message = config["message"].format(brand=SMS_BRAND, code=code)
    try:
        sent = send_sms(format_ph_mobile(phone), message).ok
    except Exception:            # the SMS service could not be reached; details are logged by send_sms
        sent = False

    request.session[config["session"]] = registration.pk
    request.session[config["attempts"]] = 0          # a new code gets a fresh set of tries
    request.session[_key(role, "sent_at")] = timezone.now().isoformat()
    request.session[_key(role, "sends")] = 0 if first else request.session.get(_key(role, "sends"), 0) + 1
    if sent:
        remember_demo_sms(request, phone, message, code)
    else:
        request.session.pop("demo_sms", None)
    return sent


def wait_seconds(request, role):
    """Seconds left before another code may be requested."""
    sent_at = request.session.get(_key(role, "sent_at"))
    if not sent_at:
        return 0
    passed = (timezone.now() - datetime.fromisoformat(sent_at)).total_seconds()
    return max(0, int(RESEND_SECONDS - passed + 0.999))


def resends_left(request, role):
    return max(0, MAX_RESENDS - request.session.get(_key(role, "sends"), 0))


def code_status(request, role):
    """What the verify page shows under the code boxes."""
    registration = current_registration(request, role)
    return {
        "role": role,
        "phone": mask_phone(getattr(registration, ROLES[role]["phone"], "")) if registration else "",
        "wait": wait_seconds(request, role),
        "left": resends_left(request, role),
        "start_over": ROLES[role]["form"],
    }


@require_POST
def resend_code(request, role):
    if role not in ROLES:
        raise Http404()
    config = ROLES[role]
    registration = current_registration(request, role)
    if not registration or getattr(registration, "is_verified", False):
        forget(request, role)
        messages.error(request, "Registration session expired. Please register again.", extra_tags="registration")
        return redirect(config["form"])
    if is_too_old(registration):
        registration.delete()
        forget(request, role)
        messages.error(request, REGISTRATION_EXPIRED, extra_tags="registration")
        return redirect(config["form"])
    if not resends_left(request, role):
        messages.error(request, "You have asked for the most codes allowed. Please register again if you still did not get it.",
                       extra_tags="registration")
        return redirect(config["verify"])
    wait = wait_seconds(request, role)
    if wait:
        messages.warning(request, f"Please wait {wait} seconds before asking for a new code.", extra_tags="registration")
        return redirect(config["verify"])
    if send_registration_code(request, role, registration):
        messages.success(request, f"A new code was sent to {mask_phone(getattr(registration, config['phone']))}.",
                         extra_tags="registration")
    else:
        messages.error(request, SEND_FAILED, extra_tags="registration")
    return redirect(config["verify"])
