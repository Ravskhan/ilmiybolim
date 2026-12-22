from django.contrib import admin
from django.contrib.admin.models import LogEntry

from .models import ContactUs, Department

admin.site.register(Department)


class ReadOnlyAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(ContactUs)
class ContactUsAdmin(ReadOnlyAdmin):
    list_display = ["name", "email", "phone"]
    search_fields = ["name", "email"]


@admin.register(LogEntry)
class AuditLogAdmin(ReadOnlyAdmin):
    """Admin paneldagi barcha amallar jurnali: hech kim o'zgartira yoki o'chira olmaydi."""

    list_display = ["action_time", "user", "content_type", "object_repr", "action_flag"]
    list_filter = ["action_flag", "content_type"]
    search_fields = ["object_repr", "user__username"]
    date_hierarchy = "action_time"

    def has_delete_permission(self, request, obj=None):
        return False
