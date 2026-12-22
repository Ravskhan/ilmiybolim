from django.contrib import admin

from .editor import EDITOR_LABELS, allow_editor
from .models import News


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ["title", "news_type", "added_date", "views"]
    list_filter = ["news_type"]
    search_fields = ["title"]
    readonly_fields = ["views", "min_desc"]

    class Media:
        js = [EDITOR_LABELS]

    def changeform_view(self, *args, **kwargs):
        return allow_editor(super().changeform_view(*args, **kwargs))
