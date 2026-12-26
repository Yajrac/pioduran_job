"""TF-IDF and Cosine Similarity, written out in plain Python.

Used by job_matching.py to measure how close an applicant's profile is to
each job post.

    TF(t, d)   = how many times term t appears in document d
    IDF(t)     = ln((1 + N) / (1 + DF(t))) + 1
                 N = number of documents, DF(t) = documents that contain t
    TF-IDF     = TF x IDF
    cos(A, B)  = (A . B) / (|A| x |B|)        0 = nothing in common, 1 = same

Before counting, the text is cleaned: lower case, no punctuation or numbers,
no stopwords (English and Tagalog), and the skill names and their aliases
from skill_extraction.SKILLS become one term each, so "cashier" and
"point of sale" both count as the term "cashiering".
"""
import math
import re
from collections import Counter

from .skill_extraction import SKILLS

STOPWORDS = set("""
a about above after again against all also am an and any are as at be because been before being below between both but
by can could did do does doing down during each etc few for from further had has have having he her here hers him his
how i if in into is it its itself just me more most must my no nor not now of off on once only or other our ours out
over own per same she should so some such than that the their them then there these they this those through to too
under until up us very was we were what when where which while who whom why will with within without would you your
able apply applicant applicants candidate candidates company job jobs looking must need needed needs position preferred skill skills
required requirement requirements responsible role seeking work working year years experience experienced
ang ng sa mga na at ay si ni kay para may mayroon din rin ito iyan iyon dito doon kung o pero lang po ho ka ko mo
siya kami tayo kayo sila natin namin ninyo nila hindi oo
""".split())

# Longest aliases first, so "customer service" wins over a shorter phrase.
_ALIASES = sorted(((alias.casefold(), label) for label, aliases in SKILLS.items() for alias in aliases),
                  key=lambda pair: -len(pair[0]))
_SKILL_PATTERNS = [(re.compile(r"(?<!\w)" + re.escape(alias) + r"(?!\w)"), "skill_" + re.sub(r"\W+", "_", label.casefold()))
                   for alias, label in _ALIASES]


def tokens(text):
    """Cleaned terms of one document."""
    text = (text or "").casefold()
    terms = []
    for pattern, term in _SKILL_PATTERNS:
        text, found = pattern.subn(" ", text)
        terms += [term] * found
    terms += [word for word in re.findall(r"[a-zñ]+", text) if len(word) > 1 and word not in STOPWORDS]
    return terms


def idf_weights(documents):
    """IDF of every term, from a list of token lists (smoothed, as above)."""
    total = len(documents)
    counts = Counter(term for terms in documents for term in set(terms))
    return {term: math.log((1 + total) / (1 + count)) + 1 for term, count in counts.items()}


def tfidf(terms, idf):
    """TF-IDF vector {term: weight}. A term the corpus has never seen gets the highest IDF."""
    unseen = max(idf.values(), default=1.0)
    return {term: count * idf.get(term, unseen) for term, count in Counter(terms).items()}


def cosine(a, b):
    """Cosine similarity of two sparse vectors, 0..1."""
    if not a or not b:
        return 0.0
    dot = sum(weight * b.get(term, 0.0) for term, weight in a.items())
    norm = math.sqrt(sum(w * w for w in a.values())) * math.sqrt(sum(w * w for w in b.values()))
    return dot / norm if norm else 0.0
