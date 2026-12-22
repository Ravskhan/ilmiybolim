import io

from django.contrib.admin.models import ADDITION, DELETION, LogEntry
from django.contrib.auth.models import Group, User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice

from apps.base.models import Department
from apps.library.models import Library
from apps.news.models import News
from .sections import SECTIONS

PASSWORD = "parol-Uzun-2026"


@override_settings(ADMIN_2FA_REQUIRED=False, STORAGES={
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class CabinetTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("setup_roles", stdout=io.StringIO())
        cls.editor = User.objects.create_user("xodim", password=PASSWORD, is_staff=True)
        cls.editor.groups.add(Group.objects.get(name="Kontent muharriri"))
        cls.item = News.objects.create(news_type=1, title="Eski", description="<p>matn</p>")

    def setUp(self):
        cache.clear()

    def urls(self):
        yield reverse("kabinet:home")
        yield reverse("kabinet:password")
        for slug in SECTIONS:
            yield reverse("kabinet:list", args=[slug])
            yield reverse("kabinet:add", args=[slug])
        yield reverse("kabinet:edit", args=["elonlar", self.item.pk])
        yield reverse("kabinet:delete", args=["elonlar", self.item.pk])

    def test_visitors_and_non_staff_are_sent_to_login(self):
        for user in (None, User.objects.create_user("begona", password=PASSWORD)):
            if user:
                self.client.force_login(user)
            for url in self.urls():
                self.assertRedirects(self.client.get(url), f"{reverse('kabinet:login')}?next={url}",
                                     fetch_redirect_response=False)
        self.client.post(reverse("kabinet:delete", args=["elonlar", self.item.pk]))
        self.assertTrue(News.objects.filter(pk=self.item.pk).exists())

    def test_staff_without_role_gets_403(self):
        self.client.force_login(User.objects.create_user("rolsiz", password=PASSWORD, is_staff=True))
        self.assertContains(self.client.get(reverse("kabinet:home")), "biriktirilmagan")
        for name, args in (("list", ["elonlar"]), ("add", ["elonlar"]), ("edit", ["elonlar", self.item.pk]),
                           ("delete", ["elonlar", self.item.pk])):
            self.assertEqual(self.client.post(reverse(f"kabinet:{name}", args=args)).status_code, 403, name)

    def test_editor_sees_every_page(self):
        self.client.force_login(self.editor)
        for url in self.urls():
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertContains(response, 'class="burger"', 1)
            self.assertNotContains(response, "-----")
        self.assertEqual(self.client.get("/kabinet/users/").status_code, 404)

    def test_news_is_cleaned_published_and_logged(self):
        self.client.force_login(self.editor)
        response = self.client.post(reverse("kabinet:add", args=["elonlar"]), {
            "news_type": 4, "title": "Yangi\n e'lon", "description": "<p>ok</p><script>alert(1)</script>",
            "views": 999}, follow=True)
        news = News.objects.get(title="Yangi e'lon")
        self.assertContains(response, "saytga qoʻyildi")
        self.assertEqual((news.description, news.views), ("<p>ok</p>", 1))
        entry = LogEntry.objects.get()
        self.assertEqual((entry.user, entry.action_flag, entry.object_id), (self.editor, ADDITION, str(news.pk)))

    def test_fake_pdf_is_rejected_and_real_one_saved(self):
        self.client.force_login(self.editor)
        data = {"type": 1, "title": "Ish", "full_name": "A", "job_title": 1, "description": "d",
                "department": Department.objects.create(name="K").pk}
        url = reverse("kabinet:add", args=["ilmiy-ishlar"])
        response = self.client.post(url, data | {"pdf": SimpleUploadedFile("a.pdf", b"<script>")})
        self.assertContains(response, "PDF formatiga mos emas")
        self.assertFalse(Library.objects.exists())
        self.client.post(url, data | {"pdf": SimpleUploadedFile("a.pdf", b"%PDF-1.7")})
        self.assertTrue(Library.objects.exists())

    def test_delete_needs_confirmation(self):
        self.client.force_login(self.editor)
        url = reverse("kabinet:delete", args=["elonlar", self.item.pk])
        self.client.get(url)
        self.assertTrue(News.objects.filter(pk=self.item.pk).exists())
        self.client.post(url)
        self.assertFalse(News.objects.filter(pk=self.item.pk).exists())
        self.assertEqual(LogEntry.objects.get().action_flag, DELETION)

    def test_login_ignores_foreign_redirect(self):
        response = self.client.post(reverse("kabinet:login") + "?next=https://evil.example/", {
            "username": "xodim", "password": PASSWORD, "next": "https://evil.example/"})
        self.assertRedirects(response, reverse("kabinet:home"))

    def test_login_is_locked_after_wrong_passwords(self):
        url = reverse("kabinet:login")
        for _ in range(5):
            self.client.post(url, {"username": "xodim", "password": "xato"})
        self.client.post(url, {"username": "xodim", "password": PASSWORD})
        self.assertNotIn("_auth_user_id", self.client.session)

    @override_settings(ADMIN_2FA_REQUIRED=True)
    def test_second_factor_is_required(self):
        url, home = reverse("kabinet:login"), reverse("kabinet:home")
        device = TOTPDevice.objects.create(user=self.editor, name="t")
        self.client.force_login(self.editor)
        self.assertEqual(self.client.get(home).status_code, 302)
        self.client.logout()
        data = {"username": "xodim", "password": PASSWORD}
        self.assertContains(self.client.post(url, data), "kodni kiriting")
        self.assertRedirects(self.client.post(url, data | {"otp_token": f"{totp(device.bin_key):06d}"}), home)

    def test_only_editor_page_relaxes_csp(self):
        self.client.force_login(self.editor)
        header = lambda slug: self.client.get(reverse("kabinet:add", args=[slug])).headers["Content-Security-Policy"]
        self.assertIn("sha256-", header("elonlar"))
        self.assertNotIn("sha256-", header("suratlar"))
        self.assertNotIn("unsafe", header("elonlar"))
