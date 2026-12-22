from django.db import models
from html import unescape

from django.utils.html import strip_tags
from django_prose_editor.fields import ProseEditorField

from apps.base.html import clean_html
from apps.base.uploads import UploadTo, validate_photo

# Create your models here.


NEWS_TYPE = (
    (1, "Stipendiya e’lonlari"),
    (2, "Oliy ta’limdan keyingi ta’lim qabuli"),
    (3, "Malakaviy imtihon"),
    (4, "Himoya e’lonlari"),
    (5, "Doktorantlarni ilmiy seminar e’lonlari"),
    (6, "Konferensiya e’lonlari")
)


class News(models.Model):
    news_type = models.IntegerField("Eʼlon turi", choices=NEWS_TYPE)
    title = models.CharField("Sarlavha", max_length=1023)
    description = ProseEditorField(
        "Matn",
        extensions={
            "Bold": True, "Italic": True, "Underline": True, "Heading": {"levels": [2, 3, 4]},
            "BulletList": True, "OrderedList": True, "ListItem": True, "Blockquote": True, "HorizontalRule": True,
            "Link": True, "Table": True, "TableRow": True, "TableHeader": True, "TableCell": True,
            "Image": True, "HardBreak": True,
        },
        sanitize=clean_html)
    photo = models.ImageField(
        "Surat", upload_to=UploadTo('news'), default='back1.jpg', validators=[validate_photo])
    min_desc = models.TextField("Qisqa matn", max_length=200, blank=True)
    views = models.IntegerField("Koʻrishlar", default=1)
    added_date = models.DateTimeField("Qoʻshilgan sana", auto_now_add=True)

    class Meta:
        ordering = ['-added_date']
        verbose_name = "eʼlon"
        verbose_name_plural = "Eʼlonlar"


    def save(self, *args, **kwargs):
        self.description = clean_html(self.description)
        self.min_desc = unescape(strip_tags(self.description))[:100]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title[:50]
