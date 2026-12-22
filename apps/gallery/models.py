from urllib.parse import parse_qs, urlsplit
import re

from django.core.exceptions import ValidationError
from django.db import models

from apps.base.uploads import UploadTo, validate_photo

# Create your models here.



class Photo(models.Model):
    title = models.CharField("Surat nomi", max_length=1023, blank=True)
    description = models.TextField("Izoh", blank=True)
    photo = models.ImageField("Surat fayli", upload_to=UploadTo('gallery'), validators=[validate_photo])
    views = models.IntegerField("Koʻrishlar", default=1)
    added_date = models.DateTimeField("Qoʻshilgan sana", auto_now_add=True)

    class Meta:
        ordering = ['-added_date']
        verbose_name = "surat"
        verbose_name_plural = "Suratlar"


    def __str__(self):
        return self.title[:50]


class Video(models.Model):
    title = models.CharField("Video nomi", max_length=1023)
    link = models.URLField("YouTube havolasi", max_length=200, blank=True)
    views = models.IntegerField("Koʻrishlar", default=1)
    added_date = models.DateTimeField("Qoʻshilgan sana", auto_now_add=True)

    class Meta:
        ordering = ['-added_date']
        verbose_name = "video"
        verbose_name_plural = "Videolar"


    def __str__(self):
        return self.title[:50]

    def clean(self):
        if self.link and not self.embed_url:
            raise ValidationError({"link": "Faqat YouTube video havolasini kiriting."})

    @property
    def embed_url(self):
        """YouTube havolasidan xavfsiz iframe manzili. Boshqa saytlar iframe'da ochilmaydi."""
        try:
            url = urlsplit(self.link)
            host = (url.hostname or "").removeprefix("www.").removeprefix("m.")
        except ValueError:
            return ""
        parts = url.path.strip("/").split("/")
        video_id = ""
        if host == "youtu.be":
            video_id = parts[0]
        elif host in ("youtube.com", "youtube-nocookie.com"):
            if parts[0] == "watch":
                video_id = parse_qs(url.query).get("v", [""])[0]
            elif parts[0] in ("embed", "shorts", "live") and len(parts) > 1:
                video_id = parts[1]
        if re.fullmatch(r"[\w-]{11}", video_id, re.ASCII):
            return f"https://www.youtube-nocookie.com/embed/{video_id}"
        return ""
