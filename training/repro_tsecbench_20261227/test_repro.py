#!/usr/bin/env python3
"""启动本地仿真靶场并自动验证完整复现链。"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import exploit_chain  # noqa: E402


def wait_ready(port, path="/", timeout=15):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            r = requests.get("http://127.0.0.1:%d%s" % (port, path), timeout=2)
            if r.status_code < 500:
                return True
        except requests.RequestException:
            pass
        time.sleep(0.2)
    return False


def main():
    root = tempfile.mkdtemp(prefix="b01_lfi_lab_")
    lfi_proc = subprocess.Popen(
        [sys.executable, os.path.join(HERE, "lfi_lab.py"), "--root", root, "--port", "18081"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    panel_proc = subprocess.Popen(
        [sys.executable, os.path.join(HERE, "panel_lab.py"), "--port", "18080"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    try:
        if not wait_ready(18081, "/") or not wait_ready(18080, "/api/health"):
            raise RuntimeError("lab servers did not start")
        print("[+] labs started (lfi=18081 panel=18080)")
        print("[+] passwd:", exploit_chain.step1_lfi_passwd("http://127.0.0.1:18081")[:40])
        flag = exploit_chain.step2_session_rce("http://127.0.0.1:18081")
        print("[+] session RCE ->", flag)
        cfg = exploit_chain.step3_panel_config("http://127.0.0.1:18080")
        print("[+] panel /api/config ->", cfg["corporate_secret"])
        print("[+] panel login ->", exploit_chain.step4_panel_login("http://127.0.0.1:18080"))
        print("REPRO_PASS")
    finally:
        for p in (lfi_proc, panel_proc):
            p.terminate()
            try:
                p.wait(timeout=5)
            except Exception:
                p.kill()
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
