from django import template

from home.registration_codes import code_status

register = template.Library()


@register.simple_tag(takes_context=True)
def registration_code(context, role):
    """Masked number, seconds to wait and resends left for the SMS code page."""
    return code_status(context["request"], role)
