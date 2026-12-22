"""Matn muharriri ochiladigan sahifalar uchun CSP ruxsati."""
import base64
import hashlib
import re

from django_prose_editor.widgets import importmap

# django-prose-editor 0.32.0 qo'shadigan <style> bloki xeshi. Kutubxona yangilansa, brauzer
# konsolidagi CSP xabaridan yangi xesh olinadi (aks holda faqat muharrir ko'rinishi biroz buziladi).
EDITOR_STYLE = "'sha256-PlumsSlvJ7vvWzjqibGAYKq92O3y/4JTxWWsWJvyUYA='"
# Muharrir tugmalarining o'zbekcha nomlari (kutubxonada o'zbekcha tarjima yo'q).
EDITOR_LABELS = "js/muharrir-uz.js"


def allow_editor(response):
    """Muharrir bitta inline importmap ishlatadi: aynan uning xeshiga, faqat shu sahifada ruxsat beriladi."""
    body = re.search(r">(.*)</script>", str(importmap), re.S)[1]
    digest = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
    response._csp_update = {"script-src": [f"'sha256-{digest}'"], "style-src": [EDITOR_STYLE]}
    return response
