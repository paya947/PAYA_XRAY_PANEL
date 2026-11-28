import os, json, uuid, secrets, subprocess, shutil, io, base64, re
from datetime import datetime, timezone
from functools import wraps
from urllib.parse import quote
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file, abort
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import qrcode

load_dotenv("/opt/paya-xray-panel/.env")
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", secrets.token_hex(32))
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:////opt/paya-xray-panel/data/paya.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.getenv("COOKIE_SECURE", "0") == "1"
app.config["WTF_CSRF_TIME_LIMIT"] = 3600
db = SQLAlchemy(app)
csrf = CSRFProtect(app)

XRAY_CONFIG = os.getenv("XRAY_CONFIG", "/usr/local/etc/xray/config.json")
XRAY_BIN = os.getenv("XRAY_BIN", "/usr/local/bin/xray")
XRAY_SERVICE = os.getenv("XRAY_SERVICE", "xray")

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class Inbound(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tag = db.Column(db.String(80), unique=True, nullable=False)
    protocol = db.Column(db.String(24), nullable=False)
    port = db.Column(db.Integer, unique=True, nullable=False)
    network = db.Column(db.String(24), default="tcp")
    security = db.Column(db.String(24), default="none")
    remark = db.Column(db.String(120), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    inbound_id = db.Column(db.Integer, db.ForeignKey("inbound.id"), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    client_id = db.Column(db.String(64), nullable=False)
    flow = db.Column(db.String(80), default="")
    expires_at = db.Column(db.DateTime, nullable=True)
    enabled = db.Column(db.Boolean, default=True)
    inbound = db.relationship("Inbound", backref=db.backref("clients", lazy=True, cascade="all, delete-orphan"))

def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapped

def load_xray_config():
    if os.path.exists(XRAY_CONFIG):
        try:
            with open(XRAY_CONFIG, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception:
            cfg = {}
    else:
        cfg = {}
    cfg.setdefault("log", {"loglevel": "warning"})
    cfg.setdefault("inbounds", [])
    cfg.setdefault("outbounds", [{"protocol": "freedom", "tag": "direct"}, {"protocol": "blackhole", "tag": "blocked"}])
    cfg.setdefault("routing", {"rules": []})
    return cfg

def save_xray_config(cfg):
    os.makedirs(os.path.dirname(XRAY_CONFIG), exist_ok=True)
    tmp = XRAY_CONFIG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    os.chmod(tmp, 0o600)
    os.replace(tmp, XRAY_CONFIG)

def run_systemctl(action):
    if action not in ("restart", "start", "stop", "status"):
        raise ValueError("Invalid service action")
    return subprocess.run(["/usr/bin/systemctl", action, XRAY_SERVICE],
                          capture_output=True, text=True, timeout=20)

def xray_validate():
    if not os.path.isfile(XRAY_BIN):
        return False, "Xray binary not found"
    p = subprocess.run([XRAY_BIN, "run", "-test", "-config", XRAY_CONFIG],
                       capture_output=True, text=True, timeout=20)
    return p.returncode == 0, (p.stdout + p.stderr)[-2000:]

def sync_inbound(inb):
    cfg = load_xray_config()
    cfg["inbounds"] = [x for x in cfg["inbounds"] if x.get("tag") != inb.tag]
    clients = []
    for c in Client.query.filter_by(inbound_id=inb.id, enabled=True).all():
        if c.expires_at and c.expires_at < datetime.utcnow():
            continue
        if inb.protocol in ("vless", "vmess"):
            item = {"id": c.client_id, "email": c.email}
            if c.flow:
                item["flow"] = c.flow
            clients.append(item)
        elif inb.protocol == "trojan":
            clients.append({"password": c.client_id, "email": c.email})
        else:
            clients.append({"password": c.client_id, "email": c.email, "method": "chacha20-poly1305"})
    if inb.protocol == "shadowsocks":
        settings = {"method": "chacha20-poly1305", "clients": clients, "network": "tcp,udp"}
    else:
        settings = {"clients": clients, "decryption": "none"} if inb.protocol == "vless" else {"clients": clients}
    stream = {"network": inb.network, "security": inb.security}
    if inb.security == "reality":
        # REALITY requires key material and server names; configure it in Xray JSON manually
        # or use the advanced configuration editor in a future release.
        raise ValueError("REALITY inbound needs serverNames, privateKey and shortIds. Configure these in the Xray config first.")
    if inb.security == "tls":
        raise ValueError("TLS needs certificate/key paths. Configure TLS through a reverse proxy or edit Xray config.")
    if inb.network == "ws":
        stream["wsSettings"] = {"path": "/"}
    elif inb.network == "grpc":
        stream["grpcSettings"] = {"serviceName": "paya"}
    cfg["inbounds"].append({
        "listen": "0.0.0.0", "port": inb.port, "protocol": inb.protocol,
        "tag": inb.tag, "settings": settings, "streamSettings": stream
    })
    save_xray_config(cfg)

def remove_inbound_config(tag):
    cfg = load_xray_config()
    cfg["inbounds"] = [x for x in cfg["inbounds"] if x.get("tag") != tag]
    save_xray_config(cfg)

def connection_link(inb, client):
    host = os.getenv("PUBLIC_HOST", "").strip()
    if not host:
        host = request.host.split(":")[0]
    label = quote(client.email)
    if inb.protocol == "vless":
        return f"vless://{client.client_id}@{host}:{inb.port}?type={inb.network}&security={inb.security}#{label}"
    if inb.protocol == "vmess":
        obj = {"v":"2","ps":client.email,"add":host,"port":str(inb.port),"id":client.client_id,
               "aid":"0","scy":"auto","net":inb.network,"type":"none","host":"","path":"/" if inb.network=="ws" else "","tls":""}
        return "vmess://" + base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip("=")
    if inb.protocol == "trojan":
        return f"trojan://{client.client_id}@{host}:{inb.port}?type={inb.network}#{label}"
    return f"ss://{base64.urlsafe_b64encode(('chacha20-poly1305:'+client.client_id).encode()).decode().rstrip('=')}@{host}:{inb.port}#{label}"

@app.context_processor
def inject_globals():
    return {"panel_name": "PAYA XRAY PANEL"}

@app.route("/")
def index():
    if not session.get("admin_id"):
        return redirect(url_for("login"))
    return render_template("dashboard.html",
        inbound_count=Inbound.query.count(),
        client_count=Client.query.count(),
        active_count=Client.query.filter_by(enabled=True).count(),
        inbounds=Inbound.query.order_by(Inbound.id.desc()).limit(8).all())

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        admin = Admin.query.filter_by(username=request.form.get("username","").strip()).first()
        if admin and check_password_hash(admin.password_hash, request.form.get("password","")):
            session.clear()
            session["admin_id"] = admin.id
            session["username"] = admin.username
            return redirect(url_for("index"))
        flash("نام کاربری یا رمز عبور اشتباه است.", "error")
    return render_template("login.html")

@app.route("/logout", methods=["POST"])
@admin_required
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/inbounds", methods=["GET", "POST"])
@admin_required
def inbounds():
    if request.method == "POST":
        protocol = request.form.get("protocol", "")
        if protocol not in ("vless", "vmess", "trojan", "shadowsocks"):
            abort(400)
        try:
            port = int(request.form.get("port", ""))
            if not 1024 <= port <= 65535:
                raise ValueError()
            network = request.form.get("network", "tcp")
            if network not in ("tcp", "ws", "grpc"):
                abort(400)
            security = request.form.get("security", "none")
            if security not in ("none", "tls", "reality"):
                abort(400)
            if security in ("tls", "reality"):
                raise ValueError("در این نسخه TLS و REALITY باید با تنظیمات گواهی و کلید تکمیل شوند؛ فعلاً none را انتخاب کنید.")
            tag = "paya-" + uuid.uuid4().hex[:8]
            item = Inbound(tag=tag, protocol=protocol, port=port, network=network,
                           security=security, remark=request.form.get("remark","")[:120])
            db.session.add(item)
            db.session.commit()
            sync_inbound(item)
            ok, msg = xray_validate()
            if not ok:
                remove_inbound_config(tag)
                db.session.delete(item)
                db.session.commit()
                flash("اعتبارسنجی Xray ناموفق بود: " + msg, "error")
            else:
                result = run_systemctl("restart")
                if result.returncode:
                    flash("Inbound ذخیره شد اما راه‌اندازی Xray خطا داد: " + result.stderr[-500:], "error")
                else:
                    flash("Inbound با موفقیت ساخته شد.", "success")
        except Exception as e:
            db.session.rollback()
            flash(str(e), "error")
        return redirect(url_for("inbounds"))
    return render_template("inbounds.html", inbounds=Inbound.query.order_by(Inbound.id.desc()).all())

@app.route("/inbounds/<int:inbound_id>/delete", methods=["POST"])
@admin_required
def delete_inbound(inbound_id):
    item = Inbound.query.get_or_404(inbound_id)
    try:
        remove_inbound_config(item.tag)
        db.session.delete(item)
        db.session.commit()
        run_systemctl("restart")
        flash("Inbound حذف شد.", "success")
    except Exception as e:
        db.session.rollback()
        flash(str(e), "error")
    return redirect(url_for("inbounds"))

@app.route("/clients", methods=["GET", "POST"])
@admin_required
def clients():
    if request.method == "POST":
        try:
            inbound = Inbound.query.get_or_404(int(request.form.get("inbound_id","0")))
            email = request.form.get("email","").strip()[:120]
            if not email:
                raise ValueError("شناسه کاربر الزامی است.")
            ident = str(uuid.uuid4()) if inbound.protocol in ("vless","vmess") else secrets.token_urlsafe(24)
            expiry_raw = request.form.get("expires_at","").strip()
            expiry = datetime.strptime(expiry_raw, "%Y-%m-%d") if expiry_raw else None
            client = Client(inbound_id=inbound.id, email=email, client_id=ident, expires_at=expiry)
            db.session.add(client)
            db.session.commit()
            sync_inbound(inbound)
            ok, msg = xray_validate()
            if not ok:
                db.session.delete(client); db.session.commit()
                flash("Xray config invalid: " + msg, "error")
            else:
                run_systemctl("restart")
                flash("کاربر ساخته شد.", "success")
        except Exception as e:
            db.session.rollback()
            flash(str(e), "error")
        return redirect(url_for("clients"))
    return render_template("clients.html", clients=Client.query.order_by(Client.id.desc()).all(),
                           inbounds=Inbound.query.all())

@app.route("/clients/<int:client_id>/toggle", methods=["POST"])
@admin_required
def toggle_client(client_id):
    c = Client.query.get_or_404(client_id)
    c.enabled = not c.enabled
    db.session.commit()
    try:
        sync_inbound(c.inbound)
        ok, msg = xray_validate()
        if not ok: raise ValueError(msg)
        run_systemctl("restart")
        flash("وضعیت کاربر تغییر کرد.", "success")
    except Exception as e:
        flash("خطا در اعمال تغییر: " + str(e), "error")
    return redirect(url_for("clients"))

@app.route("/clients/<int:client_id>/delete", methods=["POST"])
@admin_required
def delete_client(client_id):
    c = Client.query.get_or_404(client_id)
    inbound = c.inbound
    db.session.delete(c); db.session.commit()
    try:
        sync_inbound(inbound); run_systemctl("restart")
        flash("کاربر حذف شد.", "success")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("clients"))

@app.route("/clients/<int:client_id>/link")
@admin_required
def client_link(client_id):
    c = Client.query.get_or_404(client_id)
    return render_template("link.html", client=c, link=connection_link(c.inbound,c))

@app.route("/clients/<int:client_id>/qr")
@admin_required
def client_qr(client_id):
    c = Client.query.get_or_404(client_id)
    img = qrcode.make(connection_link(c.inbound,c))
    output = io.BytesIO(); img.save(output, format="PNG"); output.seek(0)
    return send_file(output, mimetype="image/png", download_name="paya-vpn-qr.png")

@app.route("/service/<action>", methods=["POST"])
@admin_required
def service(action):
    if action not in ("start","stop","restart"):
        abort(400)
    result = run_systemctl(action)
    flash("دستور ارسال شد." if result.returncode == 0 else result.stderr[-500:], "success" if result.returncode == 0 else "error")
    return redirect(url_for("index"))

@app.route("/settings", methods=["GET","POST"])
@admin_required
def settings():
    if request.method == "POST":
        admin = Admin.query.get(session["admin_id"])
        old = request.form.get("old_password","")
        new = request.form.get("new_password","")
        if not check_password_hash(admin.password_hash, old):
            flash("رمز فعلی اشتباه است.", "error")
        elif len(new) < 12:
            flash("رمز جدید باید حداقل ۱۲ کاراکتر باشد.", "error")
        else:
            admin.password_hash = generate_password_hash(new)
            db.session.commit()
            flash("رمز عبور تغییر کرد.", "success")
        return redirect(url_for("settings"))
    return render_template("settings.html")

@app.errorhandler(400)
def bad_request(e): return "درخواست نامعتبر است.", 400
@app.errorhandler(404)
def not_found(e): return "موردی پیدا نشد.", 404

with app.app_context():
    db.create_all()
    if Admin.query.count() == 0:
        u = os.getenv("PANEL_ADMIN_USER")
        p = os.getenv("PANEL_ADMIN_PASSWORD")
        if u and p:
            db.session.add(Admin(username=u, password_hash=generate_password_hash(p)))
            db.session.commit()

if __name__ == "__main__":
    app.run(host=os.getenv("PANEL_HOST","127.0.0.1"), port=int(os.getenv("PANEL_PORT","2053")))
