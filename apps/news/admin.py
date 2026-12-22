import base64
import hashlib
import re

from django.contrib import admin
from django_prose_editor.widgets import importmap

from .models import News

# django-prose-editor 0.32.0 qo'shadigan <style> bloki xeshi. Kutubxona yangilansa, brauzer
# konsolidagi CSP xabaridan yangi xesh olinadi (aks holda faqat muharrir ko'rinishi biroz buziladi).
EDITOR_STYLE = "'sha256-PlumsSlvJ7vvWzjqibGAYKq92O3y/4JTxWWsWJvyUYA='"


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ["title", "news_type", "added_date", "views"]
    list_filter = ["news_type"]
    search_fields = ["title"]
    readonly_fields = ["views", "min_desc"]

    def changeform_view(self, *args, **kwargs):
        """Muharrir bitta inline importmap ishlatadi: CSP'da aynan uning xeshiga ruxsat beriladi."""
        response = super().changeform_view(*args, **kwargs)
        body = re.search(r">(.*)</script>", str(importmap), re.S)[1]
        digest = base64.b64encode(hashlib.sha256(body.encode()).digest()).decode()
        response._csp_update = {"script-src": [f"'sha256-{digest}'"], "style-src": [EDITOR_STYLE]}
        return response
