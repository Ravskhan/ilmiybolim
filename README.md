# IIAU Ilmiy bo'limi sayti

O'zbekiston xalqaro islomshunoslik akademiyasi Ilmiy bo'limining veb-sayti (Django 5.2 LTS, PostgreSQL).

## Lokal ishga tushirish (Windows, PowerShell)

```powershell
python -m venv venv
venv\Scripts\pip install -r requirements.txt
copy .env.example .env      # so'ng SECRET_KEY ni to'ldiring va DEBUG=1 qiling
venv\Scripts\python manage.py migrate
venv\Scripts\python manage.py createsuperuser
venv\Scripts\python manage.py runserver
```

Sayt: http://127.0.0.1:8000, xodimlar kabineti: http://127.0.0.1:8000/kabinet/, admin panel: http://127.0.0.1:8000/admin/

PostgreSQL bo'lmasa, `.env` ichida `DB_ENGINE=sqlite` deb yozing. Bu faqat lokal ishlab chiqish uchun.

## Ishchi serverda

`.env` ichida `DEBUG=0`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` va PostgreSQL ma'lumotlarini kiriting, so'ng:

```
python manage.py migrate
python manage.py createcachetable      # so'rovlar cheklovi uchun
python manage.py collectstatic
python manage.py setup_roles           # "Kontent muharriri" va "Administrator" guruhlari
python manage.py createsuperuser
python manage.py setup_2fa <login>     # QR kod va zaxira kodlar; usiz admin panelga kirib bo'lmaydi
python manage.py check --deploy
```

Sayt HTTPS bilan, Nginx kabi proksi ortida ishlashi kerak. Nginx `/static/` va `/media/` ni o'zi tarqatadi,
`X-Forwarded-For` va `X-Forwarded-Proto` ni o'zi yozadi (`BEHIND_PROXY=1`), `/media/` uchun
`X-Content-Type-Options: nosniff` qo'shadi va `client_max_body_size 55m` qo'yadi.

- Yangi xodim: admin panelda foydalanuvchi yarating, "staff" belgisini va guruhni bering, so'ng `setup_2fa`.
- Xodim `/kabinet/` orqali kiradi: e'lon, ilmiy ish, surat va video qo'shadi, tahrirlaydi, o'chiradi. Login, parol,
  2FA va huquqlar admin panel bilan bir xil. Foydalanuvchilar, kafedralar va aloqa xabarlari faqat `/admin/` da.
- Telefon yo'qolsa: `setup_2fa <login> --reset`. Kirish qulflansa: `axes_reset_username <login>`.

PythonAnywhere'ga joylash: [docs/pythonanywhere.md](docs/pythonanywhere.md).

## Testlar

`python manage.py test`. Hujum ssenariylari `apps/base/test_security.py` da, tekshiruv natijalari `docs/xavfsizlik/` da.

## Namuna ma'lumotlar

`venv\Scripts\python manage.py seed_demo` bo'sh bazani "[Namuna]" deb belgilangan yozuvlar bilan
to'ldiradi. O'chirish: `manage.py seed_demo --clear`. Ishchi serverda ishlatilmaydi.

## Tuzilma

| Papka | Vazifasi |
|---|---|
| `apps/base` | Bosh sahifa, faoliyat, aloqa |
| `apps/news` | E'lonlar |
| `apps/library` | Kutubxona: avtoreferat, maqola, to'plam, monografiya |
| `apps/gallery` | Foto va video |
| `config` | Sozlamalar va URL'lar |
