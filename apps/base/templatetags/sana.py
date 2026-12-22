from django import template
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.translation import get_language

register = template.Library()


@register.filter
def sana(value):
    """O'zbekcha sana: 2026-yil 22-dekabr. Boshqa tillarda Django formati."""
    if not value:
        return ""
    if timezone.is_aware(value):
        value = timezone.localtime(value)
    if get_language() == "uz":
        return f"{value.year}-yil {value.day}-{date_format(value, 'F').lower()}"
    return date_format(value, "DATE_FORMAT")
