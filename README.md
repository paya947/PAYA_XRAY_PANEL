# 🚀 PAYA XRAY PANEL

**A modern web-based management panel for Xray-core**

پنل مدیریت مدرن و تحت وب برای مدیریت Xray-core روی سرورهای Ubuntu و Debian.

## ✨ امکانات

- رابط کاربری Ultra Modern
- ورود مدیر با نام کاربری و رمز عبور
- ذخیره رمز عبور به‌صورت Hash
- پشتیبانی از SQLite و MySQL / MariaDB
- ساخت و حذف Inbound
- مدیریت کاربران و کلاینت‌ها
- ساخت لینک اتصال و QR Code
- پروتکل‌های VLESS، VMess، Trojan و Shadowsocks
- پشتیبانی پایه از TCP، WebSocket و gRPC
- مدیریت سرویس Xray

## 🖥️ سیستم‌عامل‌های پشتیبانی‌شده

- Ubuntu
- Debian

## ⚙️ فناوری‌ها

- Python / Flask
- HTML / CSS
- SQLite / MySQL
- Xray-core
- Gunicorn

---

## 📦 نصب روی VPS

### روش اول: نصب با Git

ابتدا وارد سرور Ubuntu یا Debian از طریق SSH شوید.

مخزن را دانلود کنید:

```bash
git clone https://github.com/paya947/PAYA_XRAY_PANEL.git
```

وارد پوشه پروژه شوید:

```bash
cd PAYA_XRAY_PANEL
```

نصب‌کننده را اجرا کنید:

```bash
sudo bash install.sh
```

### روش دوم: دانلود ZIP از GitHub

ابتدا ابزارهای موردنیاز را نصب کنید:

```bash
apt-get update
apt-get install -y curl unzip
```

پوشه نصب را بسازید:

```bash
mkdir -p /root/paya-install
cd /root/paya-install
```

فایل پروژه را دانلود کنید:

```bash
curl -fL -o panel.zip https://github.com/paya947/PAYA_XRAY_PANEL/archive/refs/heads/main.zip
```

فایل ZIP را استخراج کنید:

```bash
unzip -o panel.zip
```

وارد پوشه پروژه شوید:

```bash
cd PAYA_XRAY_PANEL-main
```

فایل‌های پروژه را بررسی کنید:

```bash
ls -la
```

باید فایل `app.py`، فایل `install.sh` و پوشه‌های `templates` و `static` را مشاهده کنید.

سپس نصب را اجرا کنید:

```bash
bash install.sh
```

## 🛠️ تنظیمات هنگام نصب

در مراحل نصب:

1. نوع دیتابیس را انتخاب کنید:
   - 1: SQLite
   - 2: MySQL
2. پورت پنل را مشخص کنید.
3. نام کاربری مدیر را وارد کنید.
4. رمز عبور قوی با حداقل ۱۲ کاراکتر انتخاب کنید.
5. در صورت داشتن دامنه، آن را وارد کنید.

## 🌐 دسترسی به پنل

پورت پیش‌فرض پنل `2053` است.

آدرس نمونه:

```text
http://SERVER-IP:2053
```

اگر پورت دیگری انتخاب کرده‌اید، همان پورت را جایگزین کنید.

**توجه:** دسترسی مستقیم از اینترنت ممکن است به Reverse Proxy و تنظیم HTTPS نیاز داشته باشد؛ آدرس بالا فقط در صورتی کار می‌کند که پنل روی آن پورت قابل دسترسی باشد.

## 🔐 نکات امنیتی

- از رمز عبور قوی استفاده کنید.
- دسترسی پنل را با Firewall محدود کنید.
- برای دسترسی عمومی HTTPS را تنظیم کنید.
- فایل‌های `.env` و رمزهای واقعی را در GitHub عمومی قرار ندهید.
- پیش از استفاده عملیاتی، تنظیمات امنیتی و سرویس‌ها را بررسی کنید.

## ⚠️ محدودیت‌های نسخه فعلی

این نسخه اولیه است و امکانات زیر هنوز به‌طور کامل پیاده‌سازی نشده‌اند:

- TLS و REALITY
- محاسبه و محدودسازی ترافیک مصرفی
- API اشتراک کامل
- مدیریت پیشرفته سهمیه کاربران

این نسخه را بدون تکمیل و بررسی امنیتی، Production-ready در نظر نگیرید.

## 📁 ساختار پروژه

```text
PAYA_XRAY_PANEL/
├── app.py
├── install.sh
├── requirements.txt
├── .env.example
├── README.md
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── inbounds.html
│   ├── clients.html
│   ├── link.html
│   └── settings.html
└── static/
    └── style.css
```

## 👨‍💻 Developer

**PAYA XRAY PANEL**

Created by PAYA

## 📜 License

این پروژه برای استفاده و آزمایش شخصی ارائه شده است. پیش از انتشار عمومی، مجوز مناسب پروژه را مشخص کنید.
