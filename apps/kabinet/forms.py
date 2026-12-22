from django import forms

from apps.gallery.models import Photo, Video
from apps.library.models import Library
from apps.news.models import News

PHOTO = forms.FileInput(attrs={"accept": ".jpg,.jpeg,.png,.webp", "data-max-mb": 10})
PHOTO_HELP = "JPG, PNG yoki WebP. Eng koʻpi 10 MB."


class CabinetForm(forms.ModelForm):
    """Maydon nomlari modeldan olinadi, bu yerda faqat xodim uchun izohlar qo'shiladi."""

    optional = ()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, label_suffix="", **kwargs)
        for name in self.optional:
            self.fields[name].label = f"{self.fields[name].label} (ixtiyoriy)"
        for field in self.fields.values():
            if isinstance(field, forms.ModelChoiceField):
                field.empty_label = "Tanlang"
            elif isinstance(field, forms.ChoiceField):
                field.choices = [(value, name if value else "Tanlang") for value, name in field.choices]

    def clean_title(self):
        # Word'dan nusxalanganda qo'shilib qoladigan qator ko'chirish va ortiqcha bo'shliqlar.
        return " ".join(self.cleaned_data["title"].split())


class NewsForm(CabinetForm):
    optional = ["photo"]

    class Meta:
        model = News
        fields = ["news_type", "title", "description", "photo"]
        widgets = {"photo": PHOTO}
        help_texts = {
            "title": "Qisqa va aniq yozing. Masalan: “Malakaviy imtihon jadvali”.",
            "description": "Wordʼdan nusxalab qoʻyish mumkin. Ortiqcha bezaklar avtomatik olib tashlanadi.",
            "photo": PHOTO_HELP + " Surat boʻlmasa, boʻsh qoldiring.",
        }


class LibraryForm(CabinetForm):
    optional = ["published_year"]

    class Meta:
        model = Library
        fields = ["type", "title", "full_name", "job_title", "department", "published_year", "description", "pdf"]
        widgets = {
            "pdf": forms.FileInput(attrs={"accept": ".pdf", "data-max-mb": 50}),
            "title": forms.Textarea(attrs={"rows": 2}),
            "description": forms.Textarea(attrs={"rows": 7}),
            "published_year": forms.NumberInput(attrs={"min": 1900, "max": 2100}),
        }
        help_texts = {
            "title": "Ishning toʻliq nomi, muqovadagidek.",
            "full_name": "Familiya, ism va otasining ismi. Bir necha muallif boʻlsa, vergul bilan ajrating.",
            "department": "Kerakli kafedra roʻyxatda boʻlmasa, administratorga ayting.",
            "description": "Ish haqida qisqacha: maqsadi va asosiy natijasi.",
            "pdf": "Faqat PDF. Eng koʻpi 50 MB. Fayl saytda hammaga ochiq boʻladi.",
        }


class PhotoForm(CabinetForm):
    optional = ["description"]

    class Meta:
        model = Photo
        fields = ["photo", "title", "description"]
        widgets = {"photo": PHOTO, "title": forms.TextInput(), "description": forms.Textarea(attrs={"rows": 3})}
        help_texts = {"photo": PHOTO_HELP, "title": "Suratda nima tasvirlangani. Masalan: “Ilmiy seminar”."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Nomsiz surat ekran o'quvchi dasturlarga tushunarsiz, shuning uchun kabinetda majburiy.
        self.fields["title"].required = True


class VideoForm(CabinetForm):
    class Meta:
        model = Video
        fields = ["title", "link"]
        widgets = {"title": forms.TextInput()}
        help_texts = {"link": "YouTubeʼda videoni oching va brauzer manzilini nusxalab, shu yerga qoʻying."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["link"].required = True
