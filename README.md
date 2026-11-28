# PAYA XRAY PANEL

Ultra Modern web manager for Xray Core on Ubuntu/Debian.

## Included
- Interactive installer: SQLite or MariaDB, panel port, admin credentials, public host.
- Xray Core installation and systemd service.
- Admin login with password hashing and CSRF protection.
- Create/delete inbound entries for VLESS, VMess, Trojan and Shadowsocks.
- Create/enable/disable/delete clients, connection links and QR codes.
- TCP, WebSocket and gRPC transport selection.

## Important limitations in this initial release
- TLS and REALITY are deliberately not exposed in the form yet. Correct deployment requires certificate/key or REALITY keypair/server-name/short-ID management; do not treat a plain TCP inbound as encrypted.
- Usage accounting, per-client traffic quotas, subscription endpoint, multi-admin roles, and automatic certificate provisioning are not implemented yet.
- Generated VMess/Shadowsocks links are basic templates and should be tested with the exact client app you use.
- Do not expose the Flask/Gunicorn panel directly to the Internet. Put it behind HTTPS with Nginx/Caddy, restrict access by firewall/VPN, and use a strong unique password.
- The panel service currently runs as root because it invokes systemctl and writes Xray config. For production, split privileged Xray operations into a narrowly scoped root helper and run the web process unprivileged.

## Install
Extract the archive on a fresh supported server, then:

```bash
cd paya-xray-panel
sudo bash install.sh
```

Supported targets: Ubuntu 22.04/24.04 and Debian 12/13, amd64 or arm64.

## Service commands
```bash
systemctl status paya-xray-panel
systemctl status xray
journalctl -u paya-xray-panel -f
journalctl -u xray -f
```

## Security notes
- Back up `/opt/paya-xray-panel/data/` and `/usr/local/etc/xray/config.json`.
- Use HTTPS and a firewall. Do not leave panel port publicly open without TLS and access restrictions.
- Rotate credentials if the server is shared.
