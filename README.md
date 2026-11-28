# 🚀 PAYA XRAY PANEL

**A self-hosted web management panel for Xray services.**

PAYA XRAY PANEL is a web-based management project built with Python, Flask, and SQLAlchemy. It provides a web interface for managing the panel and its administrative account.

<p align="center">
  <strong>Simple · Self-Hosted · Open Source</strong>
</p>

---

## ✨ Overview

PAYA XRAY PANEL aims to make server management easier through a clean web interface and a lightweight backend.

### Main Technologies

- **Python** — Backend programming language
- **Flask** — Web application framework
- **SQLAlchemy** — Database management
- **SQLite** — Default database
- **Gunicorn** — Production WSGI server
- **HTML / CSS / JavaScript** — Web interface
- **Xray-core** — Intended VPN/proxy service integration

## 📸 Project Features

The project includes or is designed around the following capabilities:

- Web-based administration interface
- Administrator authentication
- Password hashing
- Database-backed application
- Linux server installation script
- Gunicorn application server
- Systemd service integration
- Localhost-only panel access by default

> Feature availability depends on the current implementation in the repository. Check the source code before relying on any feature in production.

---

## 🖥️ Requirements

Recommended environment:

- Ubuntu Linux
- Python 3
- Git
- Internet connection
- Root or sudo access for server installation

---

## 📦 Installation

### 1. Clone the repository

```bash
git clone https://github.com/paya947/PAYA_XRAY_PANEL.git
```

### 2. Enter the project directory

```bash
cd PAYA_XRAY_PANEL
```

### 3. Review the installer

```bash
nano install.sh
```

Review the script before executing it.

### 4. Run the installer

```bash
sudo bash install.sh
```

Follow the instructions displayed by the installer.

---

## 🌐 Access the Panel Securely

The panel is intended to listen on localhost:

```text
127.0.0.1:2053
```

You can access it from your Windows computer through an SSH tunnel.

Open PowerShell:

```powershell
ssh -N -L 2053:127.0.0.1:2053 root@YOUR_SERVER_IP
```

Keep the PowerShell window open.

Then visit:

```text
http://127.0.0.1:2053
```

Replace `YOUR_SERVER_IP` with your server's IP address.

**Security note:** Do not expose the panel port directly to the public internet without implementing appropriate HTTPS, authentication, firewall, and security protections.

---

## 🔐 Administrator Password Reset

The repository includes:

```text
reset_admin.py
```

To reset the administrator password, place the script beside `app.py` on your server and execute:

```bash
cd /opt/paya-xray-panel
./venv/bin/python reset_admin.py
```

The script asks for a new password and confirmation.

Use a strong password with at least 12 characters.

---

## ⚙️ Service Management

If the installer has configured the systemd service, you can use:

**Check service status**

```bash
sudo systemctl status paya-xray-panel
```

**Restart the panel**

```bash
sudo systemctl restart paya-xray-panel
```

**Stop the panel**

```bash
sudo systemctl stop paya-xray-panel
```

**View application logs**

```bash
sudo journalctl -u paya-xray-panel -n 100 --no-pager
```

**Follow live logs**

```bash
sudo journalctl -u paya-xray-panel -f
```

---

## 📁 Project Structure

```text
PAYA_XRAY_PANEL/
│
├── app.py
├── install.sh
├── reset_admin.py
├── requirements.txt
├── .env.example
│
├── assets/
│
├── static/
│
├── templates/
│
└── README.md
```

---

## 🛡️ Security Recommendations

Before using this project on a production server:

- Use a strong administrator password.
- Never publish your `.env` file.
- Never commit passwords, private keys, tokens, or database files.
- Keep Ubuntu and Python dependencies updated.
- Restrict access to the management interface.
- Use HTTPS when configuring public web access.
- Back up your database regularly.
- Review installation scripts before running them.
- Use a dedicated, minimally privileged service account where possible.

---

## 🗺️ Roadmap

Potential future improvements:

- [ ] Improved dashboard and statistics
- [ ] Advanced user and client management
- [ ] Xray configuration validation
- [ ] Automatic configuration backups
- [ ] Traffic monitoring
- [ ] Usage limits and quotas
- [ ] Subscription management
- [ ] QR code generation
- [ ] Audit logs
- [ ] Multi-administrator support
- [ ] Improved mobile interface
- [ ] Automated testing

Roadmap items are planned improvements, not necessarily implemented features.

---

## 🤝 Contributing

Contributions, suggestions, and bug reports are welcome.

1. Fork this repository.
2. Create a new branch.
3. Make your changes.
4. Test your changes.
5. Submit a Pull Request.

---

## ⚠️ Disclaimer

This project is provided for educational and administrative purposes.

The project is provided as-is, without any guarantee of security, availability, or fitness for a particular purpose. Review and test the code before deploying it on a production server.

Users are responsible for complying with applicable laws and service-provider policies.

---

## 📄 License

Choose and add an appropriate open-source license before redistributing this project.

---

<p align="center">
  <strong>PAYA XRAY PANEL</strong><br>
  Made with ❤️ by PAYA
  <br><br>
  🌐 **Official Website:**  
  <a href="https://paya947.github.io/xxxxxxxx1111111/">
    https://paya947.github.io/xxxxxxxx1111111/
  </a>
</p>

