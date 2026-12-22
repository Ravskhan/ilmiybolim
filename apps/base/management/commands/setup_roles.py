"""Rollar. Foydalanuvchi va huquqlarni faqat superuser boshqaradi (huquqni oshirib olishning oldi olinadi)."""
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

CONTENT = {
    ("news", "news"): "add change delete view", ("library", "library"): "add change delete view",
    ("gallery", "photo"): "add change delete view", ("gallery", "video"): "add change delete view",
    ("base", "department"): "view",
}
ROLES = {
    "Kontent muharriri": CONTENT,
    "Administrator": CONTENT | {
        ("base", "department"): "add change delete view",
        ("base", "contactus"): "view delete",
        ("admin", "logentry"): "view",
        ("axes", "accessattempt"): "view delete",
        ("axes", "accesslog"): "view",
    },
}


class Command(BaseCommand):
    help = "Rollarni (guruhlarni) yaratadi yoki huquqlarini yangilaydi"

    def handle(self, *args, **options):
        for name, models in ROLES.items():
            group, _ = Group.objects.get_or_create(name=name)
            group.permissions.set([
                Permission.objects.get(content_type__app_label=app, content_type__model=model,
                                       codename=f"{action}_{model}")
                for (app, model), actions in models.items() for action in actions.split()])
            self.stdout.write(f"{name}: {group.permissions.count()} ta huquq")
