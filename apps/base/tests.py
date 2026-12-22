from django.template.loader import get_template
from django.test import TestCase
from django.urls import reverse

from apps.news.models import News

from .models import ContactUs


class HomePageTests(TestCase):
    def test_empty_database(self):
        response = self.client.get(reverse("home_page"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_count_views"], 0)
        self.assertContains(response, "Hozircha eʼlon joylanmagan.")

    def test_language_is_uzbek(self):
        self.assertContains(self.client.get(reverse("home_page")), '<html lang="uz">')

    def test_news_title_is_escaped(self):
        News.objects.create(news_type=4, title="<script>alert(1)</script>", description="matn")
        response = self.client.get(reverse("home_page"))
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "&lt;script&gt;alert(1)")


class ContactTests(TestCase):
    data = {"name": "Ali", "email": "ali@example.com", "phone": "+998", "description": "Savol"}

    def test_valid_message_is_saved(self):
        response = self.client.post(reverse("contactus"), self.data, follow=True)
        self.assertContains(response, "Xabaringiz yuborildi.")
        self.assertEqual(ContactUs.objects.count(), 1)

    def test_invalid_message_shows_errors_and_keeps_input(self):
        response = self.client.post(reverse("contactus"), self.data | {"email": "xato"})
        self.assertContains(response, "Xabar yuborilmadi")
        self.assertContains(response, 'value="Ali"')
        self.assertEqual(ContactUs.objects.count(), 0)


class ErrorPageTests(TestCase):
    def test_404(self):
        self.assertContains(self.client.get("/yoq/"), "Sahifa topilmadi", status_code=404)

    def test_500_and_403_render_without_context(self):
        for name in ("500.html", "403.html", "403_csrf.html"):
            self.assertIn("<h1>", get_template(name).render())

    def test_faoliyat(self):
        self.assertContains(self.client.get(reverse("faoliyat")), "Doktoranturaga qabul")
