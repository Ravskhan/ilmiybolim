import shutil
import tempfile

from django.core.files.base import ContentFile
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.base.models import Department
from .models import Library

MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA)
class LibraryTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        cls.dep = Department.objects.create(name="Tarix")

    def make(self, **kwargs):
        data = {"type": 1, "title": "Hadis ilmi", "full_name": "Aliyev A.", "job_title": 1,
                "description": "matn", "department": self.dep, "published_year": 2024,
                "pdf": ContentFile(b"%PDF-", "a.pdf")} | kwargs
        return Library.objects.create(**data)

    def titles(self, url, **params):
        response = self.client.get(url, params)
        self.assertEqual(response.status_code, 200)
        return [work.title for work in response.context["libraries_objects"]]

    def test_filters(self):
        self.make()
        self.make(title="Fiqh asoslari", full_name="Karimov K.", type=2, published_year=2025, department=None)
        url = reverse("library_list")
        for params in ({"q": "fiqh"}, {"author": "karimov"}, {"type": 2}, {"year": 2025}):
            self.assertEqual(self.titles(url, **params), ["Fiqh asoslari"], params)
        self.assertEqual(self.titles(url, department=self.dep.pk), ["Hadis ilmi"])
        self.assertEqual(self.titles(url, q="fiqh", type=1), [])

    def test_bad_filter_values_do_not_crash(self):
        self.make()
        self.assertEqual(len(self.titles(reverse("library_list"), type="x", department="'--", year="abc")), 1)

    def test_topic_page_filters_and_unknown_topic_is_404(self):
        self.make()
        self.make(title="Boshqa", type=2)
        self.assertEqual(self.titles(reverse("library_topic", args=[2])), ["Boshqa"])
        self.assertEqual(self.client.get(reverse("library_topic", args=[99])).status_code, 404)

    def test_pagination_keeps_filters(self):
        for _ in range(12):
            self.make()
        response = self.client.get(reverse("library_list"), {"q": "hadis"})
        self.assertContains(response, "?q=hadis&amp;page=2")
        self.assertEqual(len(self.titles(reverse("library_topic", args=[1]), page=2)), 2)

    def test_detail_counts_views_and_works_without_department(self):
        work = self.make(department=None, published_year=None)
        self.assertContains(self.client.get(reverse("library_deatil", args=[work.pk])),
                            "Aliyev A. Hadis ilmi. Avtoreferat.")
        work.refresh_from_db()
        self.assertEqual(work.views, 2)
