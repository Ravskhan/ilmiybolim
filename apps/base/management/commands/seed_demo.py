"""Lokal ko'rish uchun "[Namuna]" deb belgilangan ma'lumotlar. Haqiqiy ma'lumot emas."""
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.base.models import Department
from apps.gallery.models import Photo, Video
from apps.library.models import Library
from apps.news.models import News

TAG = "[Namuna]"

NEWS = [
    (4, "Falsafa doktori (PhD) dissertatsiyasi himoyasi to'g'risida"),
    (2, "Tayanch doktoranturaga hujjatlar qabuli haqida"),
    (6, "Xalqaro ilmiy-amaliy konferensiyaga maqolalar qabuli"),
    (3, "Mutaxassislik fanlaridan malakaviy imtihon jadvali"),
    (5, "Doktorantlarning navbatdagi ilmiy seminari"),
    (1, "Doktorantlar uchun stipendiya tanlovi"),
]
WORKS = [
    (1, "Movarounnahr hadis maktabining shakllanish bosqichlari", "Islom tarixi"),
    (2, "Qo'lyozma manbalarni raqamlashtirishda axborot xavfsizligi", "Axborot texnologiyalari"),
    (5, "Moturidiya ta'limotining ilmiy merosi", "Islom tarixi"),
    (3, "Islom sivilizatsiyasi: o'tmish va hozirgi zamon", "Dinshunoslik"),
    (4, "Yosh tadqiqotchilar ilmiy ishlari to'plami", "Dinshunoslik"),
    (2, "Qiyosiy dinshunoslikda manba tahlili usullari", "Dinshunoslik"),
]
# Repozitoriydagi akademiyaga tegishli suratlar.
PHOTOS = [
    ("gallery/defalut.jpg", "Akademiya binosi"),
    ("gallery/photo_2024-06-20_18-49-36.jpg", "Yig'ilish"),
    ("gallery/65385266_2363005463934658_8230072274544230400_n.jpg", "Talabalar majlislar zalida"),
    ("gallery/1698813052385.png", "Hamkorlik uchrashuvi"),
]
PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
       b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
       b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]>>endobj\n"
       b"trailer<</Root 1 0 R>>\n%%EOF\n")


class Command(BaseCommand):
    help = "Lokal bazani namuna ma'lumotlar bilan to'ldiradi"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Faqat namuna yozuvlarni o'chirish")

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo faqat DEBUG rejimida ishlaydi.")
        if options["clear"]:
            for work in Library.objects.filter(title__startswith=TAG):
                work.pdf.delete(save=False)
            # Rasm fayllari repozitoriyga tegishli, shuning uchun faqat yozuvlar o'chadi.
            for model in (Library, News, Photo, Video):
                model.objects.filter(title__startswith=TAG).delete()
            Department.objects.filter(name__startswith=TAG).delete()
            self.stdout.write("Namuna yozuvlar o'chirildi.")
            return
        if News.objects.exists() or Library.objects.exists():
            raise CommandError("Baza bo'sh emas, namuna qo'shilmadi.")

        for kind, title in reversed(NEWS * 2):  # sahifalashni ko'rish uchun
            News.objects.create(
                news_type=kind, title=f"{TAG} {title}",
                description="<p>Bu sahifa ko'rinishini tekshirish uchun yozilgan namuna matn. "
                            "Haqiqiy e'lon admin panel orqali kiritiladi.</p>"
                            "<h2>Kerakli hujjatlar</h2><ul><li>Namuna hujjat</li>"
                            "<li>Yana bir namuna hujjat</li></ul>")
        for kind, title, dep in reversed(WORKS):
            department, _ = Department.objects.get_or_create(name=f"{TAG} {dep}")
            work = Library(
                type=kind, title=f"{TAG} {title}", department=department,
                full_name="Namuna Muallif", job_title=2, published_year=2025,
                description="Namuna annotatsiya. Haqiqiy ish emas.")
            work.pdf.save("namuna.pdf", ContentFile(PDF), save=True)
        for name, caption in PHOTOS:
            Photo.objects.create(title=f"{TAG} {caption}", photo=name)
        self.stdout.write(self.style.SUCCESS("Namuna ma'lumotlar qo'shildi."))
