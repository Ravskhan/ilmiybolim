from django import template
from django.utils.safestring import mark_safe

from apps.base.html import clean_html

register = template.Library()


@register.filter
def tozala(value):
    """`|safe` o'rniga: bazadagi eski yozuv ham chiqarishdan oldin tozalanadi."""
    return mark_safe(clean_html(value))  # nosec B308 B703 - clean_html allowlist bilan tozalaydi
