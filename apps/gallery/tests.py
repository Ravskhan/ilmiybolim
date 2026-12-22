from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .models import Photo, Video


class GalleryPageTests(TestCase):
    def test_pages(self):
        photo = Photo.objects.create(title="Surat", photo="gallery/a.jpg")
        video = Video.objects.create(title="Video", link="https://youtu.be/abcdefghijk")
        for name, args in (("photo_list", []), ("photo_deatil", [photo.pk]), ("video_list", [])):
            self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200, name)
        self.assertContains(self.client.get(reverse("video_deatil", args=[video.pk])),
                            'src="https://www.youtube-nocookie.com/embed/abcdefghijk"')


class EmbedUrlTests(SimpleTestCase):
    def test_youtube_links(self):
        for link in ("https://www.youtube.com/watch?v=abcdefghijk&t=5", "https://youtu.be/abcdefghijk",
                     "https://www.youtube.com/embed/abcdefghijk", "https://m.youtube.com/shorts/abcdefghijk"):
            self.assertEqual(Video(link=link).embed_url, "https://www.youtube-nocookie.com/embed/abcdefghijk", link)

    def test_other_links_are_not_embedded(self):
        for link in ("", "https://evil.example/embed/abcdefghijk", "https://youtube.com.evil.example/watch?v=abcdefghijk",
                     "https://youtube.com/watch?v=../../x", "https://[bad"):
            self.assertEqual(Video(link=link).embed_url, "", link)
