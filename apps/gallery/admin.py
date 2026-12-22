from django.contrib import admin

from .models import Photo, Video


@admin.register(Photo, Video)
class MediaAdmin(admin.ModelAdmin):
    list_display = ["title", "added_date", "views"]
    search_fields = ["title"]
    readonly_fields = ["views"]
