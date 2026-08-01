# 🔐 Onyx Freedom

ربات تلگرام توزیع رایگان کانفیگ V2Ray / VLESS — ساخته‌شده با **aiogram 3**, **PostgreSQL**, **SQLAlchemy (async)**, **Alembic**, **Redis**, **APScheduler** و **Docker**، با معماری Clean Architecture.

زبان کامل ربات فارسی (RTL) است.

---

## 📁 ساختار پروژه

```
onyx-freedom/
├── app/
│   ├── main.py                 # نقطه شروع برنامه (polling/webhook)
│   ├── config.py               # تنظیمات (.env)
│   ├── bot/
│   │   ├── handlers/           # هندلرهای کاربر، پرسشنامه، ادمین
│   │   ├── keyboards/          # کیبوردهای اینلاین
│   │   ├── middlewares/        # DB session + Throttling
│   │   ├── states/             # FSM states
│   │   ├── filters/            # فیلتر IsAdmin
│   │   └── texts/              # تمام متون فارسی
│   ├── db/
│   │   ├── models/             # مدل‌های SQLAlchemy
│   │   ├── base.py
│   │   └── session.py
│   ├── repositories/           # Repository Pattern برای هر جدول
│   ├── services/               # منطق تجاری (Use Cases)
│   ├── scheduler/              # وظایف زمان‌بندی‌شده APScheduler
│   └── utils/                  # ابزارهای کمکی (زمان، اعتبارسنجی، لاگ)
├── alembic/                    # مایگریشن‌های دیتابیس
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ پیش‌نیازها

- یک VPS اوبونتو (18.04 به بالا؛ توصیه: 22.04)
- Docker و Docker Compose نصب‌شده
- یک توکن ربات تلگرام از [@BotFather](https://t.me/BotFather)
- شناسه عددی تلگرام ادمین(ها) — از [@userinfobot](https://t.me/userinfobot) بگیرید
- یک کانال تلگرام برای عضویت اجباری

---

## 🚀 نصب سریع روی VPS اوبونتو (با Docker)

### ۱. نصب Docker (در صورت نبود)

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo apt-get install -y docker-compose-plugin
```

### ۲. دریافت پروژه

```bash
# فایل‌های پروژه را روی سرور آپلود یا Clone کنید
cd onyx-freedom
```

### ۳. تنظیم فایل محیطی

```bash
cp .env.example .env
nano .env
```

مقادیر زیر را حتماً تنظیم کنید:

| متغیر | توضیح |
|---|---|
| `BOT_TOKEN` | توکن ربات از BotFather |
| `ADMIN_IDS` | شناسه‌های عددی ادمین، جدا شده با کاما |
| `REQUIRED_CHANNEL` | یوزرنیم کانال اجباری (بدون @) |
| `CHANNEL_LINK` | لینک کامل کانال |
| `SUPPORT_USERNAME` | یوزرنیم پشتیبانی (بدون @) |
| `BOT_USERNAME` | یوزرنیم خود ربات (بدون @) |
| `POSTGRES_PASSWORD` | رمز عبور قوی برای دیتابیس |
| `CLAIM_INTERVAL_DAYS` | فاصله زمانی دریافت کانفیگ (پیش‌فرض ۷ روز) |
| `REFERRALS_FOR_BONUS` | تعداد رفرال لازم برای کانفیگ پاداش |

### ۴. اجرا با Docker Compose

```bash
docker compose up -d --build
```

این دستور به‌صورت خودکار:
1. PostgreSQL و Redis را بالا می‌آورد
2. مایگریشن‌های Alembic را اجرا می‌کند (سرویس `migrate`)
3. ربات را در حالت Long Polling اجرا می‌کند

### ۵. بررسی لاگ‌ها

```bash
docker compose logs -f bot
```

### ۶. آپدیت ربات

```bash
git pull   # یا آپلود نسخه جدید فایل‌ها
docker compose up -d --build
```

---

## 🧩 اجرای بدون Docker (نصب مستقیم روی سرور)

### ۱. نصب پیش‌نیازها

```bash
sudo apt update
sudo apt install -y python3.12 python3.12-venv python3-pip postgresql redis-server
```

### ۲. ساخت دیتابیس PostgreSQL

```bash
sudo -u postgres psql -c "CREATE USER onyx WITH PASSWORD 'change_me_strong_password';"
sudo -u postgres psql -c "CREATE DATABASE onyx_freedom OWNER onyx;"
```

### ۳. محیط مجازی و نصب پکیج‌ها

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### ۴. تنظیم `.env`

```bash
cp .env.example .env
nano .env
# POSTGRES_HOST و REDIS_HOST را روی localhost بگذارید
```

### ۵. اجرای مایگریشن دیتابیس

```bash
alembic upgrade head
```

### ۶. اجرای ربات

```bash
python -m app.main
```

برای اجرای دائمی، از `systemd` یا `supervisor` استفاده کنید. نمونه سرویس systemd:

```ini
# /etc/systemd/system/onyx-freedom.service
[Unit]
Description=Onyx Freedom Telegram Bot
After=network.target postgresql.service redis-server.service

[Service]
Type=simple
User=onyx
WorkingDirectory=/opt/onyx-freedom
ExecStart=/opt/onyx-freedom/.venv/bin/python -m app.main
Restart=always
RestartSec=5
EnvironmentFile=/opt/onyx-freedom/.env

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now onyx-freedom
```

---

## 🌐 حالت Webhook (اختیاری)

به‌طور پیش‌فرض ربات در حالت **Long Polling** اجرا می‌شود که برای اکثر موارد کافی و ساده‌تر است. برای فعال‌سازی Webhook (نیازمند دامنه و گواهی SSL معتبر، معمولاً پشت Nginx):

1. در `.env` مقدار زیر را تغییر دهید:
   ```env
   RUN_MODE=webhook
   WEBHOOK_HOST=https://your-domain.com
   WEBHOOK_PATH=/webhook
   WEBHOOK_SECRET=یک-رشته-تصادفی-امن
   WEBAPP_HOST=0.0.0.0
   WEBAPP_PORT=8080
   ```
2. یک ریورس‌پروکسی Nginx برای مسیر `/webhook` به پورت `8080` تنظیم کنید و SSL (مثلاً با Let's Encrypt/Certbot) فعال کنید.
3. ربات را مجدداً راه‌اندازی کنید. ربات به‌صورت خودکار Webhook را نزد تلگرام ثبت می‌کند.

نمونه بلاک Nginx:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate     /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    location /webhook {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🗄️ مدیریت مایگریشن دیتابیس (Alembic)

ساخت مایگریشن جدید پس از تغییر مدل‌ها:

```bash
alembic revision --autogenerate -m "توضیح تغییر"
alembic upgrade head
```

بازگشت به نسخه قبلی:

```bash
alembic downgrade -1
```

مشاهده تاریخچه:

```bash
alembic history
```

> در حالت Docker، این دستورات را داخل کانتینر اجرا کنید:
> ```bash
> docker compose run --rm migrate alembic revision --autogenerate -m "..."
> ```

---

## 🛠️ استفاده از پنل مدیریت

پس از اجرای ربات، هر ادمین تعریف‌شده در `ADMIN_IDS` می‌تواند با دستور:

```
/panel
```

به پنل مدیریت دسترسی پیدا کند و کارهای زیر را انجام دهد:

- ➕ افزودن کانفیگ جدید (پیست کردن مستقیم لینک vless/vmess/trojan/reality)
- ➖ حذف کانفیگ با شناسه
- 📋 مشاهده لیست کانفیگ‌ها و وضعیت آن‌ها
- ✅ / ❌ فعال یا غیرفعال کردن کانفیگ‌ها
- 👥 مشاهده تعداد کل کاربران
- 📊 مشاهده آمار کلی (کاربران، کانفیگ‌ها، کل ارسال‌ها)
- 📢 ارسال پیام همگانی به همه کاربران (با مدیریت خودکار FloodWait)
- 📤 دریافت خروجی CSV کامل از کاربران

---

## 🔁 منطق سیستم رفرال

هر کاربر یک لینک دعوت اختصاصی دارد:

```
https://t.me/<BOT_USERNAME>?start=<TELEGRAM_ID>
```

به ازای هر `REFERRALS_FOR_BONUS` (پیش‌فرض ۵) دعوت موفق، کاربر بلافاصله یک کانفیگ پاداش دریافت می‌کند — مستقل از تایمر هفتگی.

---

## 🔒 امنیت

- تمام مقادیر حساس در فایل `.env` نگهداری می‌شوند و هرگز داخل کد قرار ندارند.
- ورودی‌های متنی کاربران (مانند نام در پرسشنامه) قبل از نمایش Escape می‌شوند.
- محدودیت نرخ درخواست (Rate Limiting) با Redis برای جلوگیری از اسپم فعال است.
- کانفیگ‌ها فقط با فرمت‌های معتبر (`vless://`, `vmess://`, `trojan://`, `reality://`, `ss://`) پذیرفته می‌شوند.

---

## 📜 لایسنس و مسئولیت

این پروژه صرفاً یک زیرساخت فنی برای توزیع کانفیگ‌های پروکسی است. مسئولیت محتوای کانفیگ‌ها و رعایت قوانین محلی بر عهده مدیر ربات است.
