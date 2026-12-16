"""Sample business documents for the demo employers (pictures clearly marked SAMPLE).

    python manage.py seed_documents            # add what is missing
    python manage.py seed_documents --clear    # remove only the sample files

Only the sample accounts from seed_demo_data and seed_establishments get files.
Real employers, and files an employer uploaded, are never touched.
"""
import io
import random
from uuid import uuid4

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

from employer.models import Employer, EmployerDocument
from employer.permit_storage import permit_storage

from .seed_demo_data import DOMAIN
from .seed_establishments import load

PREFIX = "sample-"


def sample_employers():
    accounts = Q(employer__email__endswith="@" + DOMAIN)
    for row in load():
        accounts |= Q(employer__username=row["username"], employer__email=row["email"])
    return Employer.objects.filter(accounts).select_related("employer").order_by("pk")


def picture(title, company, number):
    """A plain page with the document name. It copies no real government form."""
    from PIL import Image, ImageDraw, ImageFont
    image = Image.new("RGB", (900, 1200), "#fffdf7")
    draw = ImageDraw.Draw(image)
    font = lambda size: ImageFont.load_default(size=size)

    def centre(y, text, size, colour="#1f2937"):
        draw.text(((900 - draw.textlength(text, font=font(size))) / 2, y), text, fill=colour, font=font(size))

    stamp = Image.new("L", (900, 260), 0)
    ImageDraw.Draw(stamp).text((90, 20), "SAMPLE", fill=70, font=font(190))
    stamp = stamp.rotate(28, expand=True)
    image.paste(Image.new("RGB", stamp.size, "#dc2626"), ((900 - stamp.width) // 2, 420), stamp)
    draw.rectangle((36, 36, 864, 1164), outline="#1e3a8a", width=6)
    centre(110, "SAMPLE DOCUMENT", 34, "#b91c1c")
    centre(165, "For system demonstration only. Not valid.", 24, "#b91c1c")
    size = 46
    while draw.textlength(title, font=font(size)) > 780:
        size -= 2
    centre(290, title, size, "#1e3a8a")
    centre(390, "Issued to", 26, "#6b7280")
    size = 40
    while draw.textlength(company, font=font(size)) > 780:
        size -= 2
    centre(430, company, size)
    centre(960, f"Reference no. {number}", 28)
    centre(1010, "Pio Duran, Albay", 26, "#6b7280")
    out = io.BytesIO()
    image.save(out, "PNG", optimize=True)
    return ContentFile(out.getvalue())


class Command(BaseCommand):
    help = "Add sample business documents to the demo employers (use --clear to remove them)."

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Remove the sample files and stop.")
        parser.add_argument("--force", action="store_true", help="Allow running when DEBUG is off (e.g. on the VPS).")

    def handle(self, *args, clear=False, force=False, **options):
        if not settings.DEBUG and not force:
            raise CommandError("DEBUG is off. Pass --force to add or remove sample documents on this server.")
        if clear:
            self.stdout.write(self.style.SUCCESS(f"Removed {self.clear()} sample files."))
            return
        storage = permit_storage()
        names = dict(EmployerDocument.KIND_CHOICES)
        permits = documents = 0
        for employer in sample_employers():
            rng = random.Random(employer.employer.username)     # the same choice every run
            if not employer.business_permit_file:
                number = employer.business_permit_no or f"SAMPLE-{employer.pk:04d}"
                employer.business_permit_file.name = storage.save(
                    f"business_permits/{PREFIX}{uuid4().hex}.png", picture("Business Permit", employer.company_name, number))
                employer.save(update_fields=["business_permit_file"])
                permits += 1
            kinds = ["registration", "mayors_permit"] + rng.sample(["bir", "barangay", "sanitary"], rng.randint(0, 3))
            have = set(employer.documents.values_list("kind", flat=True))
            for kind in kinds:
                if kind in have:
                    continue
                path = storage.save(f"employer_documents/{PREFIX}{uuid4().hex}.png",
                                    picture(names[kind], employer.company_name, f"SAMPLE-{rng.randint(10000, 99999)}"))
                EmployerDocument.objects.create(employer=employer, kind=kind, file=path)
                documents += 1
        self.stdout.write(self.style.SUCCESS(f"Added {permits} sample permits and {documents} other sample documents."))
        self.stdout.write("Remove them later with: python manage.py seed_documents --clear")

    def clear(self):
        count = 0
        for document in EmployerDocument.objects.filter(file__startswith=f"employer_documents/{PREFIX}"):
            document.file.delete(save=False)
            document.delete()
            count += 1
        for employer in Employer.objects.filter(business_permit_file__startswith=f"business_permits/{PREFIX}"):
            employer.business_permit_file.delete(save=False)
            employer.save(update_fields=["business_permit_file"])
            count += 1
        return count
