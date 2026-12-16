import re
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.test import SimpleTestCase

TEMPLATES = [p for app in ("home", "core") for p in (Path(settings.BASE_DIR) / app / "templates").rglob("*.html")]


class TemplateStructureTests(SimpleTestCase):
    """CSS and JS live in static/css and static/js, not inside the HTML files."""

    def test_no_style_or_script_code_inside_templates(self):
        for path in TEMPLATES:
            text = path.read_text(encoding="utf-8")
            text = re.sub(r'srcdoc="[^"]*"', "", text)     # the sandboxed Word preview carries its own style
            with self.subTest(path.name):
                self.assertNotRegex(text, r"<style[\s>]")
                self.assertNotRegex(text, r"<script>")

    def test_every_linked_css_and_js_file_exists(self):
        for path in TEMPLATES:
            for name in re.findall(r"{%\s*static\s+['\"]([^'\"]+\.(?:css|js))['\"]", path.read_text(encoding="utf-8")):
                with self.subTest(f"{path.name}: {name}"):
                    self.assertIsNotNone(finders.find(name))
