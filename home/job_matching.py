"""Order the open jobs for one applicant: best matches first, then close alternatives.

Match score (rule-based content filtering):
    skill score = matched skills / all skills of the applicant x 100
    with work history: score = skill score x 0.8 + 20 if a past job is relevant

When fewer than MIN_SHOWN jobs match, the list is filled with suggestions so an
applicant never sees an empty page. Suggestions carry a reason, never a score.
Jobs past their deadline are listed last and are never suggested.
"""
import re

from django.utils import timezone

from .skill_extraction import experience_matches, skill_in_text

MIN_SHOWN = 6

# Words in an applicant's skills or past jobs that point to a job category.
CATEGORY_WORDS = {
    "sales_retail": ["sales", "selling", "cashier", "cashiering", "customer service", "retail", "inventory", "store", "merchandising"],
    "food_service": ["cook", "cooking", "baking", "baker", "food", "kitchen", "barista", "waiter", "waitress", "service crew"],
    "office_admin": ["office", "ms office", "filing", "data entry", "encoding", "clerk", "secretary", "receptionist", "bookkeeping", "accounting", "excel"],
    "driving_delivery": ["driving", "driver", "delivery", "rider", "motorcycle", "navigation"],
    "construction_trades": ["masonry", "mason", "carpentry", "carpenter", "welding", "welder", "plumbing", "plumber", "electrician",
                            "electrical", "construction", "painting", "maintenance"],
    "hospitality_tourism": ["hotel", "resort", "housekeeping", "front desk", "tour", "tourism", "room service"],
    "agriculture_fishery": ["farming", "farm", "fishing", "fish", "livestock", "gardening", "agriculture"],
    "health_care": ["nurse", "nursing", "caregiver", "caregiving", "pharmacy", "first aid", "medical", "midwife"],
    "education": ["teaching", "teacher", "tutor", "tutoring"],
    "it_technical": ["it", "computer", "computer repair", "troubleshooting", "programming", "developer", "web", "python", "javascript", "networking"],
    "manufacturing": ["production", "packing", "packaging", "machine operator", "sewing", "factory"],
    "security": ["security", "guard"],
    "cleaning_household": ["cleaning", "cleaner", "laundry", "household", "kasambahay", "janitor"],
}


def split_skills(text):
    """The applicant's skills as typed, without blanks or repeats."""
    skills = {}
    for item in re.split(r"[,;\n|]+", text or ""):
        item = re.sub(r"\s+", " ", item).strip()
        if item:
            skills.setdefault(item.casefold(), item)
    return list(skills.values())


def job_text(job):
    return " ".join(str(getattr(job, field, "") or "") for field in
                    ("title", "description", "qualifications", "responsibilities", "required_skills", "location"))


def skill_match(job, skills):
    """(score 0-100, matched skills) for a list of skills against one job post."""
    if not skills:
        return 0, []
    text = job_text(job)
    matched = [skill for skill in skills if skill_in_text(skill, text)]
    return round(len(matched) / len(skills) * 100), matched


def likely_categories(skills, experiences):
    text = " ; ".join(skills + [f"{item.job_title} {item.description}" for item in experiences])
    return {category for category, words in CATEGORY_WORDS.items() if any(skill_in_text(word, text) for word in words)}


def _closed(job):
    return bool(job.deadline and job.deadline < timezone.localdate())


def _recent(job):
    return -job.created_at.timestamp()


def match_jobs(jobs, applicant):
    """Set match_kind/match_rank/match_score/... on every job and return them in display order.

    match_kind: "match" (has a score), "similar" (suggestion with a reason) or "" (only under All jobs).
    """
    skills = split_skills(applicant.skills)
    experiences = list(applicant.work_experiences.all())
    matched = []
    others = []
    for job in jobs:
        job.match_kind, job.match_score, job.match_skills, job.match_experience, job.match_reason = "", 0, [], [], ""
        score, job.match_skills = skill_match(job, skills)
        if experiences:
            job.match_experience = experience_matches(job, experiences)
            score = round(score * 0.8 + (20 if job.match_experience else 0))
        job.match_score = score
        if score > 0:
            job.match_kind = "match"
            matched.append(job)
        else:
            others.append(job)
    matched.sort(key=lambda job: (_closed(job), -job.match_score, _recent(job)))
    others.sort(key=lambda job: (_closed(job), _recent(job)))

    needed = MIN_SHOWN - sum(not _closed(job) for job in matched)
    if needed > 0:
        categories = likely_categories(skills, experiences)

        def closeness(job):
            return 0 if job.category in categories else 1 if not job.experience_required else 2

        others.sort(key=lambda job: (_closed(job), closeness(job), _recent(job)))
        for job in [job for job in others if not _closed(job)][:needed]:
            job.match_kind = "similar"
            job.match_reason = ("Related to your background", "Work experience is not required", "Newly posted")[closeness(job)]
    ordered = matched + others
    for rank, job in enumerate(ordered):
        job.match_rank = rank
    return ordered
