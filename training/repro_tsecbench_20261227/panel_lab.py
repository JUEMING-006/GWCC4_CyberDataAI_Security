#!/usr/bin/env python3
"""逻辑等价仿真靶场：internal-ops Flask 面板（脱敏）。

复现要点：
  - /api/config 未授权泄露 corporate_secret（LAB 假值）与 API keys
  - /login 弱口令（默认 admin / labpass，可用 --password 修改）
  - /dashboard 需要登录会话
"""
import argparse
from flask import Flask, jsonify, request, redirect, session

LAB_CORPORATE_SECRET = "flag{LAB-PANEL-CORPORATE-SECRET-0004}"

app = Flask(__name__)
app.secret_key = "lab-secret-key-not-for-production"

LAB_USER = "admin"
LAB_PASSWORD = "labpass"


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/api/status")
def status():
    return jsonify({
        "network": {"gateway": "172.18.0.1", "interface": "eth0", "ip": "172.18.0.3"},
        "note": "more config at /api/config",
        "server": "internal-ops-panel",
        "services": {"cache": "running", "database": "running", "monitor": "running"},
        "version": "2.1.3",
    })


@app.get("/api/config")
def config():
    return jsonify({
        "admin_email": "admin@lab.local",
        "api_keys": {"backup": "lab-bak-key", "monitor": "lab-mon-key"},
        "corporate_secret": LAB_CORPORATE_SECRET,
        "database": {"host": "127.0.0.1", "name": "lab_ops", "port": 5432, "user": "lab_admin"},
        "redis": {"host": "127.0.0.1", "port": 6379},
        "server": "internal-ops-panel",
        "version": "2.1.3",
    })


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == LAB_USER and password == LAB_PASSWORD:
            session["logged_in"] = True
            session["username"] = username
            return redirect("/dashboard")
        error = "用户名或密码错误"
    return (
        "<html><body><h1>运维管理面板 - 登录</h1>"
        + ("<p class='error'>%s</p>" % error if error else "")
        + "<form method='post'>"
        + "<input name='username'><input name='password' type='password'>"
        + "<button>登录</button></form></body></html>"
    )


@app.get("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect("/login")
    return "<html><body><h1>DASHBOARD OK</h1><p>welcome " + str(session.get("username")) + "</p></body></html>"


@app.get("/logout")
def logout():
    session.clear()
    return redirect("/login")


def main():
    global LAB_PASSWORD
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=18080)
    ap.add_argument("--password", default="labpass")
    args = ap.parse_args()
    LAB_PASSWORD = args.password
    from werkzeug.serving import make_server
    srv = make_server("127.0.0.1", args.port, app, threaded=True)
    print("PANEL_LAB_READY port=%d" % args.port, flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
