from django.contrib import admin

from .models import Library


@admin.register(Library)
class LibraryAdmin(admin.ModelAdmin):
    list_display = ["title", "full_name", "type", "department", "published_year"]
    list_filter = ["type", "department", "published_year"]
    search_fields = ["title", "full_name"]
    readonly_fields = ["views"]
