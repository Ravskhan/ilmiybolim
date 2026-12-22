from django.db.models import F


class CountViewsMixin:
    """Ko'rishlar sonini bazaning o'zida oshiradi: parallel so'rovlarda ham to'g'ri sanaydi."""

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        type(obj).objects.filter(pk=obj.pk).update(views=F("views") + 1)
        obj.views += 1
        return obj
