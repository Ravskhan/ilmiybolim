"""Admin panel: ikki bosqichli tasdiqlash (2FA) majburiy qilinishi mumkin."""
from django import forms
from django.conf import settings
from django.contrib.admin import AdminSite
from django.contrib.admin.forms import AdminAuthenticationForm
from django_otp.admin import OTPAdminAuthenticationForm
from django_otp.plugins.otp_static.models import StaticDevice
from django_otp.plugins.otp_totp.models import TOTPDevice


class TwoFactorForm(OTPAdminAuthenticationForm):
    otp_token = forms.CharField(
        required=False, label="Bir martalik kod",
        widget=forms.TextInput(attrs={"autocomplete": "one-time-code"}))
    otp_error_messages = OTPAdminAuthenticationForm.otp_error_messages | {
        "token_required": "Autentifikator ilovasidagi kodni kiriting.",  # nosec B105 - xabar matni
        "invalid_token": "Kod noto'g'ri yoki muddati o'tgan.",  # nosec B105
        "device_required": "Kod noto'g'ri yoki sizga 2FA ulanmagan. Administratorga murojaat qiling.",
    }

    def _chosen_device(self, user):
        """6 xonali son telefon ilovasidagi kod, qolgani zaxira kod. Faqat shu xodimning qurilmasi olinadi."""
        token = self.cleaned_data.get("otp_token") or ""
        model = TOTPDevice if len(token) == 6 and token.isdigit() else StaticDevice
        return model.objects.filter(user=user, confirmed=True).first()

    def _update_form(self, user):
        """Asl metod xato kodda parolni HTML'ga qaytarib yozadi, bu yerda bunga yo'l qo'yilmaydi."""


class IlmiyAdminSite(AdminSite):
    site_header = site_title = "IIAU Ilmiy bo'limi"
    index_title = "Boshqaruv"
    login_template = "admin/login_2fa.html"

    @property
    def login_form(self):
        return TwoFactorForm if settings.ADMIN_2FA_REQUIRED else AdminAuthenticationForm

    def has_permission(self, request):
        allowed = super().has_permission(request)
        return allowed and (not settings.ADMIN_2FA_REQUIRED or request.user.is_verified())
