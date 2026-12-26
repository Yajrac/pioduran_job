"""Order the open jobs for one applicant: best matches first, then close alternatives.

Algorithm: TF-IDF + Cosine Similarity, combined by Simple Additive Weighting (SAW).

    S = skill match       = applicant skills found in the job post / all applicant skills
    C = cosine similarity = cos(TF-IDF of the applicant profile, TF-IDF of the job post)
    E = experience        = 1 if a past job is related to this job, else 0

    with work history:     Match % = (0.50 S + 0.30 C + 0.20 E) x 100
    without work history:  Match % = (0.60 S + 0.40 C) x 100

The profile is the applicant's skills (also filled from the resume) and past
jobs. IDF is computed over the jobs being listed (text_similarity.py).
A job counts as a match from MATCH_MIN percent. When fewer than MIN_SHOWN jobs
match, the list is filled with suggestions so an applicant never sees an empty
page. Suggestions carry a reason, never a score. Jobs past their deadline are
listed last and are never suggested.
"""
import re

from django.utils import timezone

from .candidate_ranking import parse_required_skills
from .skill_extraction import experience_matches, skill_in_text
from .text_similarity import cosine, idf_weights, tfidf, tokens

MIN_SHOWN = 6
MATCH_MIN = 15          # percent
WEIGHTS = {"skills": 0.50, "similarity": 0.30, "experience": 0.20}
WEIGHTS_NO_HISTORY = {"skills": 0.60, "similarity": 0.40}
TAGS_SHOWN = 3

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


def similarity_text(job):
    """The parts of a job post that describe the work (location is left out)."""
    return " ".join(str(getattr(job, field, "") or "") for field in
                    ("title", "description", "qualifications", "responsibilities", "required_skills"))


def profile_text(skills, experiences):
    return " ".join(skills + [f"{item.job_title} {item.description}" for item in experiences])


def match_score(skill_fraction, similarity, has_history, has_related_job):
    """Simple Additive Weighting of the three criteria, as a whole percent."""
    if has_history:
        value = (WEIGHTS["skills"] * skill_fraction + WEIGHTS["similarity"] * similarity
                 + WEIGHTS["experience"] * (1 if has_related_job else 0))
    else:
        value = WEIGHTS_NO_HISTORY["skills"] * skill_fraction + WEIGHTS_NO_HISTORY["similarity"] * similarity
    return round(value * 100)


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
    jobs = list(jobs)
    job_terms = [tokens(similarity_text(job)) for job in jobs]
    idf = idf_weights(job_terms)
    profile = tfidf(tokens(profile_text(skills, experiences)), idf)
    matched = []
    others = []
    for job, terms in zip(jobs, job_terms):
        job.match_kind, job.match_score, job.match_skills, job.match_experience, job.match_reason = "", 0, [], [], ""
        job.match_missing, job.match_tags, job.match_similarity = [], [], 0.0
        fraction, job.match_skills = skill_match(job, skills)
        job.match_similarity = round(cosine(profile, tfidf(terms, idf)), 2)
        job.match_experience = experience_matches(job, experiences) if experiences else []
        score = match_score(fraction / 100, job.match_similarity, bool(experiences), bool(job.match_experience))
        job.match_score = score
        if score >= MATCH_MIN:
            job.match_kind = "match"
            job.match_missing = [skill for skill in parse_required_skills(job.required_skills)
                                 if not any(skill_in_text(skill, mine) or skill_in_text(mine, skill) for mine in skills)]
            job.match_tags = job.match_skills[:TAGS_SHOWN]
            job.match_missing = job.match_missing[:max(0, TAGS_SHOWN - len(job.match_tags))]
            matched.append(job)
        else:
            job.match_score = 0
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


def top_skills(skills, jobs, shown=3):
    """The applicant's skills that most open jobs ask for, first.

    Returns (top, hidden): top is up to `shown` dicts {name, jobs}, where jobs is
    the number of open job posts that mention the skill; hidden is how many more
    skills the applicant has. Ties keep the order the applicant typed.
    """
    open_text = [job_text(job) for job in jobs if not _closed(job)]
    counted = [{"name": skill, "jobs": sum(skill_in_text(skill, text) for text in open_text)} for skill in skills]
    ranked = sorted(counted, key=lambda item: -item["jobs"])
    return ranked[:shown], max(0, len(skills) - shown)
