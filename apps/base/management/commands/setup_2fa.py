"""Xodim uchun 2FA qurilmasi va zaxira kodlar. Natija maxfiy: ekranni boshqalarga ko'rsatmang."""
import qrcode
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.plugins.otp_totp.models import TOTPDevice


class Command(BaseCommand):
    help = "Foydalanuvchiga 2FA (TOTP) ulaydi va QR kodni terminalda ko'rsatadi"

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument("--reset", action="store_true", help="Eski qurilma va kodlarni bekor qilish")

    @transaction.atomic
    def handle(self, *args, username, reset, **options):
        user = get_user_model().objects.filter(username=username, is_staff=True).first()
        if user is None:
            raise CommandError("Bunday xodim topilmadi.")
        if TOTPDevice.objects.filter(user=user).exists() and not reset:
            raise CommandError("2FA allaqachon ulangan. Qayta ulash uchun --reset bering.")
        TOTPDevice.objects.filter(user=user).delete()
        StaticDevice.objects.filter(user=user).delete()

        device = TOTPDevice.objects.create(user=user, name="Telefon")
        backup = StaticDevice.objects.create(user=user, name="Zaxira kodlar")
        codes = [StaticToken.random_token() for _ in range(6)]
        for code in codes:
            backup.token_set.create(token=code)

        qr = qrcode.QRCode(border=2)
        qr.add_data(device.config_url)
        qr.print_ascii(out=self.stdout._out, invert=True)
        self.stdout.write("QR kodni autentifikator ilovasida (Google Authenticator, Aegis) skanerlang.")
        self.stdout.write("Bir martalik zaxira kodlar (xavfsiz joyda saqlang): " + " ".join(codes))
