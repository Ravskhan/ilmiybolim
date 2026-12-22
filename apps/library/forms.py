from django import forms
from django.utils.translation import gettext_lazy as _

from apps.base.models import Department
from .models import Library


class LibraryFilterForm(forms.Form):
    q = forms.CharField(label=_("Ish nomi"), required=False, max_length=200)
    author = forms.CharField(label=_("Muallif"), required=False, max_length=200)
    type = forms.TypedChoiceField(label=_("Turi"), required=False, coerce=int, empty_value=None)
    department = forms.ModelChoiceField(
        label=_("Kafedra"), required=False, empty_label=_("Barchasi"),
        queryset=Department.objects.order_by("name"))
    year = forms.TypedChoiceField(label=_("Nashr yili"), required=False, coerce=int, empty_value=None)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, label_suffix="", **kwargs)
        years = (Library.objects.exclude(published_year=None).order_by("-published_year")
                 .values_list("published_year", flat=True).distinct())
        self.fields["type"].choices = [("", _("Barchasi")), *Library.DOCUMENT_TYPE]
        self.fields["year"].choices = [("", _("Barchasi")), *((y, y) for y in years)]

    def apply(self, queryset):
        # Noto'g'ri qiymatli maydon e'tiborsiz qoladi, qolgan filtrlar ishlaydi.
        self.is_valid()
        lookups = {"q": "title__icontains", "author": "full_name__icontains", "type": "type",
                   "department": "department", "year": "published_year"}
        filters = {lookups[k]: v for k, v in self.cleaned_data.items() if v}
        return queryset.filter(**filters)
