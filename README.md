# 🚀 PAYA XRAY PANEL

**A modern web-based management panel for Xray-core**

پنل مدیریت مدرن و تحت وب برای مدیریت سرویس Xray-core روی سرورهای Ubuntu و Debian.

---

## ✨ امکانات

- رابط کاربری مدرن و واکنش‌گرا (Ultra Modern UI)
- ورود مدیر با نام کاربری و رمز عبور
- ذخیره امن رمز عبور به‌صورت Hash
- پشتیبانی از SQLite
- پشتیبانی از MySQL / MariaDB
- ساخت و حذف Inbound
- مدیریت کاربران و کلاینت‌ها
- ساخت لینک اتصال و QR Code
- پشتیبانی از پروتکل‌های:
  - VLESS
  - VMess
  - Trojan
  - Shadowsocks
- پشتیبانی پایه از Transportهای TCP، WebSocket و gRPC
- مدیریت سرویس Xray از پنل

## 🖥️ سیستم‌عامل‌های پشتیبانی‌شده

- Ubuntu
- Debian

## ⚙️ فناوری‌ها

| بخش | فناوری |
|---|---|
| Backend | Python / Flask |
| Frontend | HTML / CSS |
| Database | SQLite / MySQL |
| VPN Core | Xray-core |
| Web Server | Gunicorn |

## 📦 نصب

ابتدا مخزن را دریافت کنید:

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

در مراحل نصب:
1. نوع دیتابیس را انتخاب کنید.
2. پورت پنل را مشخص کنید.
3. نام کاربری مدیر را وارد کنید.
4. یک رمز عبور قوی انتخاب کنید.
5. در صورت داشتن دامنه، آن را وارد کنید.

## 🌐 دسترسی به پنل

پس از نصب، از این آدرس استفاده کنید:

```text
http://SERVER-IP:2053
```

اگر پورت دیگری هنگام نصب انتخاب کرده‌اید، همان پورت را جایگزین کنید.

## 🔐 نکات امنیتی

- برای پنل از رمز عبور قوی استفاده کنید.
- دسترسی پورت پنل را با Firewall محدود کنید.
- برای استفاده عمومی، HTTPS را با Reverse Proxy تنظیم کنید.
- رمزها و فایل‌های `.env` را در GitHub عمومی منتشر نکنید.
- قبل از استفاده عملیاتی، تنظیمات Firewall و سرویس Xray را بررسی کنید.

## ⚠️ محدودیت‌های نسخه فعلی

این نسخه اولیه است و هنوز امکانات زیر را به‌طور کامل پیاده‌سازی نکرده است:

- TLS و REALITY
- محاسبه و محدودسازی ترافیک مصرفی
- API اشتراک کامل
- مدیریت پیشرفته کاربران و سهمیه‌ها

بنابراین این نسخه را قبل از تکمیل و بررسی امنیتی، یک پنل Production-ready در نظر نگیرید.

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
