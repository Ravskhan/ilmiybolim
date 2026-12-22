from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from apps.base.models import Department
from apps.base.uploads import UploadTo, validate_pdf
# Create your models here.



class Library(models.Model):
    JOB_TITLE = (
        (1, 'Talaba'),
        (2, 'Professor'),
    )

    DOCUMENT_TYPE = (
        (1, 'Avtoreferat'),
        (2, 'Maqola'),
        (3, "Konferensiya toʻplamlari"),
        (4, "Talabalar toʻplamlari"),
        (5, "Monografiya"),
    )

    type = models.IntegerField("Ish turi", choices=DOCUMENT_TYPE)
    department = models.ForeignKey(Department, verbose_name="Kafedra", on_delete=models.SET_NULL, null=True)

    full_name = models.CharField("Muallif", max_length=255)
    job_title = models.IntegerField("Muallif kim", choices=JOB_TITLE)

    title = models.CharField("Ish nomi", max_length=1023)
    description = models.TextField("Annotatsiya")
    published_year = models.PositiveSmallIntegerField(
        "Nashr yili", null=True, blank=True,
        validators=[MinValueValidator(1900), MaxValueValidator(2100)],
    )
    pdf = models.FileField("PDF fayl", upload_to=UploadTo('documents'), validators=[validate_pdf])

    views = models.IntegerField("Koʻrishlar", default=1)
    added_date = models.DateTimeField("Qoʻshilgan sana", auto_now_add=True)

    class Meta:
        ordering = ['-added_date']
        verbose_name = "ilmiy ish"
        verbose_name_plural = "Ilmiy ishlar (kutubxona)"


    def __str__(self):
        return self.title[:50]

    @property
    def citation(self):
        """Faqat bazadagi ma'lumotlardan tuzilgan iqtibos (nashr joyi modelda yo'q)."""
        text = f"{self.full_name.rstrip('.')}. {self.title.rstrip('.')}. {self.get_type_display()}"
        return f"{text}, {self.published_year}." if self.published_year else f"{text}."
