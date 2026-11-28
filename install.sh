#!/usr/bin/env bash
set -Eeuo pipefail

APP_DIR="/opt/paya-xray-panel"
XRAY_DIR="/usr/local/bin"
SERVICE_FILE="/etc/systemd/system/paya-xray-panel.service"

if [[ $EUID -ne 0 ]]; then echo "Run as root: sudo bash install.sh"; exit 1; fi
if ! grep -qiE 'ubuntu|debian' /etc/os-release; then echo "Supported OS: Ubuntu/Debian"; exit 1; fi

echo "========================================="
echo "       PAYA XRAY PANEL INSTALLER"
echo "========================================="
read -rp "Database [1 SQLite / 2 MySQL] (default 1): " DB_CHOICE
DB_CHOICE=${DB_CHOICE:-1}
read -rp "Panel port [2053]: " PANEL_PORT
PANEL_PORT=${PANEL_PORT:-2053}
[[ "$PANEL_PORT" =~ ^[0-9]+$ ]] && (( PANEL_PORT >= 1024 && PANEL_PORT <= 65535 )) || { echo "Invalid port"; exit 1; }
read -rp "Admin username: " ADMIN_USER
[[ -n "$ADMIN_USER" ]] || { echo "Username required"; exit 1; }
read -rsp "Admin password (min 12 chars): " ADMIN_PASS; echo
(( ${#ADMIN_PASS} >= 12 )) || { echo "Password too short"; exit 1; }
read -rp "Public IP or domain for client links (optional): " PUBLIC_HOST

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y python3 python3-venv python3-pip curl ca-certificates unzip openssl jq

if [[ "$DB_CHOICE" == "2" ]]; then
  apt-get install -y mariadb-server
  systemctl enable --now mariadb
  read -rp "MySQL database name [paya_xray]: " DB_NAME; DB_NAME=${DB_NAME:-paya_xray}
  read -rp "MySQL username [paya_panel]: " DB_USER; DB_USER=${DB_USER:-paya_panel}
  read -rsp "MySQL password: " DB_PASS; echo
  [[ -n "$DB_PASS" ]] || { echo "Database password required"; exit 1; }
  mysql -e "CREATE DATABASE IF NOT EXISTS \`${DB_NAME}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
  mysql -e "CREATE USER IF NOT EXISTS '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASS}';"
  mysql -e "ALTER USER '${DB_USER}'@'localhost' IDENTIFIED BY '${DB_PASS}';"
  mysql -e "GRANT ALL PRIVILEGES ON \`${DB_NAME}\`.* TO '${DB_USER}'@'localhost'; FLUSH PRIVILEGES;"
  DB_URL="mysql+pymysql://${DB_USER}:$(DB_PASS="$DB_PASS" python3 -c 'import urllib.parse,os;print(urllib.parse.quote(os.environ["DB_PASS"],safe=""))')@127.0.0.1/${DB_NAME}?charset=utf8mb4"
else
  mkdir -p "$APP_DIR/data"
  DB_URL="sqlite:////opt/paya-xray-panel/data/paya.db"
fi

mkdir -p "$APP_DIR" "$APP_DIR/data"
if [[ -f "./app.py" ]]; then cp -a . "$APP_DIR/"
else echo "Run this installer from the extracted PAYA XRAY PANEL project folder."; exit 1; fi
python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/pip" install --upgrade pip
"$APP_DIR/venv/bin/pip" install -r "$APP_DIR/requirements.txt"

# Install official Xray release archive from GitHub.
ARCH="$(dpkg --print-architecture)"
case "$ARCH" in amd64) XRAY_ARCH="64" ;; arm64) XRAY_ARCH="arm64-v8a" ;; *) echo "Unsupported CPU architecture: $ARCH"; exit 1 ;; esac
TMP="$(mktemp -d)"
curl -fL "https://github.com/XTLS/Xray-core/releases/latest/download/Xray-linux-${XRAY_ARCH}.zip" -o "$TMP/xray.zip"
unzip -o "$TMP/xray.zip" -d "$TMP/xray"
install -m 0755 "$TMP/xray/xray" "$XRAY_DIR/xray"
mkdir -p /usr/local/etc/xray
[[ -f /usr/local/etc/xray/config.json ]] || cat > /usr/local/etc/xray/config.json <<'JSON'
{"log":{"loglevel":"warning"},"inbounds":[],"outbounds":[{"protocol":"freedom","tag":"direct"},{"protocol":"blackhole","tag":"blocked"}],"routing":{"rules":[]}}
JSON
chmod 600 /usr/local/etc/xray/config.json

if ! id xray >/dev/null 2>&1; then useradd --system --no-create-home --shell /usr/sbin/nologin xray; fi
chown -R xray:xray /usr/local/etc/xray
cat > /etc/systemd/system/xray.service <<'UNIT'
[Unit]
Description=Xray Service
After=network-online.target
Wants=network-online.target
[Service]
User=xray
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=CAP_NET_BIND_SERVICE
NoNewPrivileges=true
ExecStart=/usr/local/bin/xray run -config /usr/local/etc/xray/config.json
Restart=on-failure
RestartSec=3
LimitNOFILE=1048576
[Install]
WantedBy=multi-user.target
UNIT

SECRET="$(openssl rand -hex 32)"
cat > "$APP_DIR/.env" <<ENV
SECRET_KEY=$SECRET
DATABASE_URL=$DB_URL
XRAY_CONFIG=/usr/local/etc/xray/config.json
XRAY_BIN=/usr/local/bin/xray
XRAY_SERVICE=xray
PANEL_HOST=127.0.0.1
PANEL_PORT=$PANEL_PORT
PANEL_ADMIN_USER=$ADMIN_USER
PANEL_ADMIN_PASSWORD=$ADMIN_PASS
PUBLIC_HOST=$PUBLIC_HOST
ENV
chmod 600 "$APP_DIR/.env"
chown -R root:root "$APP_DIR"
chmod 700 "$APP_DIR/data"

cat > "$SERVICE_FILE" <<UNIT
[Unit]
Description=PAYA XRAY PANEL
After=network.target xray.service
[Service]
Type=simple
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:$PANEL_PORT app:app
Restart=always
RestartSec=4
User=root
NoNewPrivileges=true
PrivateTmp=true
[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable --now xray
systemctl enable --now paya-xray-panel
if command -v ufw >/dev/null 2>&1 && ufw status | grep -q "Status: active"; then
  ufw allow "$PANEL_PORT/tcp"
fi

echo
echo "Installation completed."
echo "Panel (local): http://127.0.0.1:$PANEL_PORT"
echo "Panel port: $PANEL_PORT"
echo "Admin username: $ADMIN_USER"
echo "Admin password: [the password you entered]"
echo "IMPORTANT: Put the panel behind HTTPS reverse proxy before exposing it publicly."
echo "URL prefix input is reserved for a future reverse-proxy base-path feature; current app uses /."
