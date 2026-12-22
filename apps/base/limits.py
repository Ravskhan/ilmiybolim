from django.conf import settings
from django.core.cache import cache


def client_ip(request):
    """Mijoz IP manzili.

    X-Forwarded-For sarlavhasini mijoz soxtalashtirishi mumkin, shuning uchun u faqat
    BEHIND_PROXY=1 bo'lganda va faqat oxirgi (proksi qo'shgan) qiymati bo'yicha o'qiladi.
    """
    if settings.BEHIND_PROXY:
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[-1].strip()
        if forwarded:
            return forwarded
    return request.META.get("REMOTE_ADDR", "")


def too_many_requests(request, scope, limit, seconds):
    key = f"limit:{scope}:{client_ip(request)}"
    if cache.add(key, 1, seconds):
        return False
    try:
        return cache.incr(key) > limit
    except ValueError:  # muddat aynan shu orada tugagan
        return False
