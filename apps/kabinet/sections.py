"""Kabinet bo'limlari. Yangi bo'lim qo'shish uchun shu ro'yxatga bitta yozuv kifoya."""
from dataclasses import dataclass

from apps.gallery.models import Photo, Video
from apps.library.models import Library
from apps.news.models import News

from .forms import LibraryForm, NewsForm, PhotoForm, VideoForm


@dataclass(frozen=True)
class Section:
    slug: str
    model: type
    form: type
    plural: str
    one: str       # "Eʼlon"
    hint: str
    detail: str    # ochiq saytdagi sahifa nomi

    def codename(self, action):
        return f"{self.model._meta.app_label}.{action}_{self.model._meta.model_name}"

    def allowed(self, user, action):
        return user.has_perm(self.codename(action))


SECTIONS = {s.slug: s for s in (
    Section("elonlar", News, NewsForm, "Eʼlonlar", "Eʼlon",
            "Himoya, qabul, imtihon, seminar va konferensiyalar haqida xabar", "news-detail"),
    Section("ilmiy-ishlar", Library, LibraryForm, "Ilmiy ishlar", "Ilmiy ish",
            "Avtoreferat, maqola, toʻplam yoki monografiyaning PDF fayli", "library_deatil"),
    Section("suratlar", Photo, PhotoForm, "Suratlar", "Surat",
            "Fotogalereya uchun tadbir suratlari", "photo_deatil"),
    Section("videolar", Video, VideoForm, "Videolar", "Video",
            "YouTubeʼdagi video havolasi", "video_deatil"),
)}
