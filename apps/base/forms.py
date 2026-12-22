from django import forms
from django.utils.translation import gettext_lazy as _

from .models import ContactUs


class ContactUsForm(forms.ModelForm):
    email = forms.EmailField(label=_("Email manzil"), widget=forms.EmailInput(attrs={"autocomplete": "email"}))

    class Meta:
        model = ContactUs
        fields = ["name", "email", "phone", "description"]
        labels = {
            "name": _("Ism"),
            "phone": _("Telefon raqam"),
            "description": _("Xabar matni"),
        }
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
            "description": forms.Textarea(attrs={"rows": 6}),
        }
