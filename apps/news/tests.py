from django.test import TestCase
from django.urls import reverse

from .models import News


class NewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for i in range(12):
            News.objects.create(news_type=4, title=f"Himoya {i}", description="<p>matn</p>")
        cls.other = News.objects.create(news_type=6, title="Konferensiya", description="<p>matn</p>")

    def test_topic_is_paginated_and_filtered(self):
        response = self.client.get(reverse("news_topic", args=[4]), {"page": 2})
        self.assertEqual(len(response.context["news_objects"]), 2)
        self.assertEqual(self.client.get(reverse("news_topic", args=[99])).status_code, 404)

    def test_search_is_kept_across_pages(self):
        response = self.client.get(reverse("news_list"), {"q": "himoya"})
        self.assertContains(response, "?q=himoya&amp;page=2")
        self.assertNotContains(response, "Konferensiya</a></h2>")

    def test_search_text_is_escaped(self):
        response = self.client.get(reverse("news_list"), {"q": '"><script>x</script>'})
        self.assertNotContains(response, "<script>x</script>")

    def test_detail_counts_views(self):
        self.client.get(reverse("news-detail", args=[self.other.pk]))
        self.other.refresh_from_db()
        self.assertEqual(self.other.views, 2)
