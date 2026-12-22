"""Hujum ssenariylari. Har biri tuzatishdan oldin yiqilgan, keyin o'tgan bo'lishi kerak."""
import io

from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Group, User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django_otp.oath import totp
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.plugins.otp_totp.models import TOTPDevice
from PIL import Image

from apps.base.models import ContactUs, Department
from apps.gallery.models import Photo, Video
from apps.library.models import Library
from apps.news.models import News

XSS = [
    "<script>alert(1)</script>",
    '<img src="x" onerror="alert(1)">',
    '<a href="javascript:alert(1)">bosing</a>',
    '<iframe src="https://evil.example"></iframe>',
    '<svg onload="alert(1)"></svg>',
    '<p style="position:fixed;inset:0">qoplama</p>',
]
BAD = ("alert(1)", "onerror", "onload", "javascript:", "evil.example", "position:fixed")


def png():
    out = io.BytesIO()
    Image.new("RGB", (20, 20)).save(out, "PNG")
    return out.getvalue()


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}, ADMIN_2FA_REQUIRED=False, BEHIND_PROXY=False)
class SecurityTests(TestCase):
    def setUp(self):
        cache.clear()
        self.admin = User.objects.create_superuser("root", "", "parol-Uzun-2026")

    def body(self, news):
        html = self.client.get(reverse("news-detail", args=[news.pk])).content.decode()
        return html.split('<div class="prose">', 1)[1].split("</article>", 1)[0]

    def test_xss_in_new_news(self):
        for payload in XSS:
            with self.subTest(payload):
                body = self.body(News.objects.create(news_type=1, title="t", description=payload))
                self.assertFalse([b for b in BAD if b in body], body)

    def test_xss_already_in_database(self):
        news = News.objects.create(news_type=1, title="t", description="x")
        for payload in XSS:
            with self.subTest(payload):
                News.objects.filter(pk=news.pk).update(description=payload)
                self.assertFalse([b for b in BAD if b in self.body(news)])

    def test_safe_formatting_is_kept(self):
        html = '<h2>Hujjatlar</h2><ul><li><strong>Ariza</strong></li></ul><a href="https://iiau.uz">sayt</a>'
        body = self.body(News.objects.create(news_type=1, title="t", description=html))
        for part in ("<h2>Hujjatlar</h2>", "<strong>Ariza</strong>", 'href="https://iiau.uz"'):
            self.assertIn(part, body)

    def upload(self, name, content):
        self.client.force_login(self.admin)
        dep = Department.objects.create(name="k")
        before = Library.objects.count()
        self.client.post(reverse("admin:library_library_add"), {
            "type": 1, "department": dep.pk, "full_name": "a", "job_title": 1, "title": "t",
            "description": "d", "views": 1, "pdf": SimpleUploadedFile(name, content, "application/pdf")})
        return Library.objects.count() > before

    def test_real_pdf_is_accepted_and_renamed(self):
        self.assertTrue(self.upload("Avtoreferat.pdf", b"%PDF-1.7\nmatn\n%%EOF"))
        self.assertNotIn("Avtoreferat", Library.objects.first().pdf.name)

    def test_html_file_is_rejected(self):
        self.assertFalse(self.upload("hujum.html", b"<script>alert(1)</script>"))

    def test_html_disguised_as_pdf_is_rejected(self):
        self.assertFalse(self.upload("hujum.pdf", b"<script>alert(1)</script>"))

    @override_settings(MAX_PDF_SIZE=100)
    def test_too_large_pdf_is_rejected(self):
        self.assertFalse(self.upload("katta.pdf", b"%PDF-1.7" + b"0" * 200))

    def test_image_with_wrong_extension_is_rejected(self):
        self.client.force_login(self.admin)
        url = reverse("admin:gallery_photo_add")
        for name, ok in (("a.gif", False), ("a.png", True)):
            before = Photo.objects.count()
            self.client.post(url, {"title": "t", "photo": SimpleUploadedFile(name, png(), "image/png"), "views": 1})
            self.assertEqual(Photo.objects.count() > before, ok, name)

    def test_foreign_video_link_is_rejected(self):
        self.client.force_login(self.admin)
        url = reverse("admin:gallery_video_add")
        self.client.post(url, {"title": "t", "link": "https://evil.example/embed/abcdefghijk", "views": 1})
        self.assertFalse(Video.objects.exists())

    message = {"name": "a", "email": "a@example.com", "phone": "1", "description": "x"}

    def test_contact_flood_is_limited(self):
        codes = [self.client.post(reverse("contactus"), self.message).status_code for _ in range(12)]
        self.assertEqual(codes[-1], 429)
        self.assertLessEqual(ContactUs.objects.count(), 5)

    def test_contact_bot_trap(self):
        self.client.post(reverse("contactus"), self.message | {"website": "http://spam"})
        self.assertFalse(ContactUs.objects.exists())

    def test_admin_password_guessing_is_locked(self):
        url = reverse("admin:login")
        for _ in range(5):
            self.client.post(url, {"username": "root", "password": "xato"})
        self.client.post(url, {"username": "root", "password": "parol-Uzun-2026"})
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_security_headers(self):
        response = self.client.get("/")
        policy = response.headers.get("Content-Security-Policy", "")
        self.assertIn("default-src 'self'", policy)
        self.assertNotIn("unsafe-eval", policy)
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")

    def test_spoofed_forwarded_header_does_not_bypass_limit(self):
        codes = [self.client.post(reverse("contactus"), self.message, headers={"x-forwarded-for": f"10.0.0.{i}"})
                 .status_code for i in range(7)]
        self.assertEqual(codes[-1], 429)

    @override_settings(BEHIND_PROXY=True)
    def test_behind_proxy_only_last_address_counts(self):
        codes = [self.client.post(reverse("contactus"), self.message,
                                  headers={"x-forwarded-for": f"10.0.0.{i}, 203.0.113.5"}).status_code
                 for i in range(7)]
        self.assertEqual(codes[-1], 429)

    def test_old_record_can_be_edited_without_new_file(self):
        self.client.force_login(self.admin)
        work = Library.objects.create(type=1, title="eski", description="d", full_name="a", job_title=1,
                                      pdf="documents/eski-fayl.html")
        self.client.post(reverse("admin:library_library_change", args=[work.pk]), {
            "type": 1, "department": Department.objects.create(name="k").pk, "full_name": "a",
            "job_title": 1, "title": "yangi", "description": "d"})
        work.refresh_from_db()
        self.assertEqual(work.title, "yangi")


@override_settings(ADMIN_2FA_REQUIRED=True)
class TwoFactorTests(TestCase):
    password = "parol-Uzun-2026"

    def setUp(self):
        self.user = User.objects.create_superuser("root", "", self.password)

    def login(self, token=""):
        self.client.post(reverse("admin:login"),
                         {"username": "root", "password": self.password, "otp_token": token})
        return self.client.get(reverse("admin:index")).status_code == 200

    def test_password_alone_is_not_enough(self):
        self.assertFalse(self.login())
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)

    def test_valid_code_opens_admin_and_wrong_code_does_not(self):
        call_command("setup_2fa", "root", stdout=io.StringIO())
        self.assertFalse(self.login("000000x"))
        # Xato koddan keyin qurilma qisqa vaqt bloklanadi. Kutmaslik uchun hisoblagich tozalanadi.
        self.assertFalse(StaticDevice.objects.get(user=self.user).verify_is_allowed()[0])
        StaticDevice.objects.get(user=self.user).throttle_reset()
        code = StaticToken.objects.filter(device__user=self.user).first().token
        self.assertTrue(self.login(code))
        self.client.logout()
        self.assertFalse(self.login(code), "zaxira kod faqat bir marta ishlashi kerak")

    def test_password_is_not_echoed_back(self):
        response = self.client.post(reverse("admin:login"),
                                    {"username": "root", "password": self.password, "otp_token": "1"})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.password)

    def test_totp_code(self):
        device = TOTPDevice.objects.create(user=self.user, name="t")
        self.assertTrue(self.login(f"{totp(device.bin_key):06d}"))


@override_settings(ADMIN_2FA_REQUIRED=False)
class RoleTests(TestCase):
    def login_as(self, role):
        call_command("setup_roles", stdout=io.StringIO())
        user = User.objects.create_user("xodim", password="x", is_staff=True)
        user.groups.add(Group.objects.get(name=role))
        self.client.force_login(user)

    def status(self, name, *args):
        return self.client.get(reverse(f"admin:{name}", args=args)).status_code

    def test_editor(self):
        self.login_as("Kontent muharriri")
        self.assertEqual(self.status("news_news_add"), 200)
        for name in ("base_contactus_changelist", "auth_user_changelist", "admin_logentry_changelist"):
            self.assertEqual(self.status(name), 403, name)

    def test_administrator_cannot_raise_own_rights(self):
        self.login_as("Administrator")
        self.assertEqual(self.status("base_contactus_changelist"), 200)
        self.assertEqual(self.status("admin_logentry_changelist"), 200)
        self.assertEqual(self.status("auth_user_changelist"), 403)
        self.assertEqual(self.status("auth_group_changelist"), 403)

    def test_audit_log_cannot_be_deleted_even_by_superuser(self):
        self.client.force_login(User.objects.create_superuser("root", "", "x"))
        self.client.post(reverse("admin:base_department_add"), {"name": "Tarix"})
        entry = LogEntry.objects.get()
        self.assertEqual(self.status("admin_logentry_delete", entry.pk), 403)
