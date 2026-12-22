# Saytni PythonAnywhere'ga joylash

Natijada sayt `https://LOGIN.pythonanywhere.com` manzilida ochiladi. `LOGIN` o'rniga har joyda o'z loginingizni yozing.
Bu variant namoyish (diplom himoyasi) uchun: baza SQLite, joy 512 MB, bepul sayt muddati 1 oy.

## 1. Akkaunt

1. https://www.pythonanywhere.com saytida bepul (Beginner) akkaunt oching. Login sayt manziliga aylanadi, shuning uchun qisqa va jiddiy nom tanlang.
2. Emailingizni tasdiqlang va **Account** bo'limida ikki bosqichli kirishni yoqing.

## 2. Kodni yuklab olish

**Consoles → Bash** ni oching va buyruqlarni navbat bilan nusxalang:

```bash
git clone -b yangilash https://github.com/Ravskhan/ilmiybolim.git
cd ilmiybolim
mkvirtualenv --python=/usr/bin/python3.13 ilmiy
pip install -r requirements.txt
```

`python3.13` topilmasa, `python3.12` yozing va 4-qadamda ham shu versiyani tanlang.
Repozitoriy yopiq (private) bo'lsa, `git clone` login va GitHub tokenini so'raydi. Oddiy GitHub paroli ishlamaydi.

## 3. Sozlamalar va baza

Quyidagi blokni to'liq nusxalang. U maxfiy kalitni o'zi yaratadi va ekranga chiqarmaydi:

```bash
cat > .env <<EOF
SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(50))")
DEBUG=0
ALLOWED_HOSTS=${USER,,}.pythonanywhere.com
CSRF_TRUSTED_ORIGINS=https://${USER,,}.pythonanywhere.com
BEHIND_PROXY=1
HSTS_SECONDS=3600
DB_ENGINE=sqlite
EOF
chmod 600 .env
```

Akkauntingiz EU serverida bo'lsa (`eu.pythonanywhere.com`), `.env` ichidagi manzilni ham shunga moslang.

```bash
python manage.py migrate
python manage.py createcachetable
python manage.py collectstatic --noinput
python manage.py setup_roles
python manage.py check --deploy
```

Oxirgi buyruqda W005 va W021 (HSTS subdomen va preload) ogohlantirishlari chiqishi mumkin. Bu to'g'ri:
`pythonanywhere.com` domeni sizniki emas, uning uchun bu sozlamalar yoqilmaydi.

Administrator yarating. Parol kamida 12 belgi bo'lsin:

```bash
python manage.py createsuperuser
python manage.py setup_2fa ADMIN_LOGINI
```

Chiqqan QR kodni telefondagi autentifikator ilovasi (Google Authenticator, Aegis) bilan skanerlang, zaxira kodlarni
qog'ozga yozing, so'ng `clear` buyrug'i bilan ekranni tozalang. Bularsiz admin panelga kirib bo'lmaydi.

## 4. Saytni yoqish

**Web → Add a new web app → Manual configuration → Python 3.13**. "Django" bandini tanlamang, u yangi loyihalar uchun.

Ochilgan sahifada:

| Maydon | Qiymat |
|---|---|
| Source code | `/home/LOGIN/ilmiybolim` |
| Working directory | `/home/LOGIN/ilmiybolim` |
| Virtualenv | `ilmiy` |

**WSGI configuration file** havolasini oching, ichidagi hamma narsani o'chirib, shuni yozing va saqlang:

```python
import os
import sys

path = '/home/LOGIN/ilmiybolim'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

**Static files** bo'limiga ikki qator qo'shing:

| URL | Directory |
|---|---|
| `/static/` | `/home/LOGIN/ilmiybolim/staticfiles` |
| `/media/` | `/home/LOGIN/ilmiybolim/media` |

**Force HTTPS** ni yoqing va yuqoridagi yashil **Reload** tugmasini bosing.

## 5. Tekshirish

- [ ] `https://LOGIN.pythonanywhere.com` ochiladi, ranglar va rasmlar joyida.
- [ ] `http://` bilan yozilganda ham `https://` ga o'tadi.
- [ ] `/yoq/` manzilida o'zimizning "Sahifa topilmadi" sahifasi chiqadi, texnik xato matni emas.
- [ ] `/admin/` ga parol va telefondagi kod bilan kiriladi, kodsiz kirilmaydi.
- [ ] `/kabinet/` da sinov e'loni va PDF yuklanadi, saytda ochiladi, so'ng o'chiriladi.
- [ ] Aloqa formasidan yuborilgan xabar admin panelda ko'rinadi.

## 6. Xato chiqsa

Avval **Web** sahifasidagi **Error log** oxirini o'qing.

| Belgi | Yechim |
|---|---|
| "Bad Request (400)" | `.env` dagi `ALLOWED_HOSTS` manzilga mos emas |
| "Too many redirects" | `.env` ga `SSL_REDIRECT=0` qo'shing. HTTPS'ni "Force HTTPS" ta'minlaydi |
| Sahifa bezaksiz | `collectstatic` ni qayta bajaring, `/static/` yo'lini tekshiring |
| "ModuleNotFoundError" | Virtualenv nomi yoki Python versiyasi mos emas |
| "Kirish vaqtincha yopildi" | 30 daqiqa kuting yoki `python manage.py axes_reset_username LOGIN` |
| Telefon yo'qoldi | `python manage.py setup_2fa ADMIN_LOGINI --reset` |

`.env` o'zgargach, har safar **Reload** bosing.

## 7. Xodim qo'shish

1. `/admin/` → **Foydalanuvchilar → Qo'shish**: login va vaqtinchalik parol bering.
2. Ochilgan sahifada **xodimlik holati** belgisini qo'ying va **Kontent muharriri** guruhini tanlang. Superfoydalanuvchi belgisini qo'ymang.
3. Konsolda `python manage.py setup_2fa XODIM_LOGINI` ni ishga tushiring, QR kodni xodim o'z telefoni bilan skanerlasin.
4. Xodim `/kabinet/` ga kiradi va o'ng yuqoridagi menyudan parolini o'zgartiradi.

## 8. Saytni yangilash

Konsolda (bazaning nusxasi avval olinadi, `.env`, `db.sqlite3` va `media/` ga tegilmaydi):

```bash
workon ilmiy
cd ~/ilmiybolim
cp db.sqlite3 ~/zaxira-$(date +%F-%H%M).sqlite3
git fetch origin
git reset --hard origin/yangilash
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_roles
python manage.py collectstatic --noinput
```

So'ng **Web → Reload**. `git reset --hard` serverda kodga qo'lda kiritilgan o'zgarishlarni o'chiradi, shuning uchun kodni faqat o'z kompyuteringizda o'zgartiring.

## 7. Yangilash

```bash
cd ~/ilmiybolim && workon ilmiy
git pull
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

So'ng **Reload**.

## 8. Himoyadan oldin

- Bepul sayt muddati 1 oy. **Web** sahifasida muddat sanasini ko'ring va himoya kunigacha yetishini tekshiring.
- `db.sqlite3` faylini va `media` papkasini **Files** bo'limidan kompyuteringizga yuklab, zaxira nusxa oling. Ularni GitHub'ga qo'ymang.
- Internet uzilib qolishiga qarshi saytni noutbukda ham lokal ishga tushirib qo'ying.
- Aloqa formasiga haqiqiy odamlarning ma'lumotini kiritmang: server chet elda.
