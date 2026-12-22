from django.test import TestCase
from django.urls import reverse

from apps.news.models import News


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
