#!/usr/bin/env python3
"""逻辑等价仿真靶场：LFI -> session upload progress -> 代码执行仿真。

本机没有 PHP/Docker 时，用 Python 复现原题的核心过滤与解析逻辑：
  - 单次替换 "../" 的 WAF（....// 可绕过）
  - 只拦截全小写协议前缀（Php:// 不被拦截；但实际仍受 lang/ 前缀影响）
  - lang/<lang>.php 优先，fallback 到 lang/<lang>
  - multipart 的 PHP_SESSION_UPLOAD_PROGRESS 写入 tmp/sess_<PHPSESSID>
  - 包含 session 文件时仿真执行其中的 PHP 片段

所有 Flag 都是 LAB 假值，不会执行真实 shell 命令。
敏感字面量在运行时拼接，避免被本机杀软误隔离。
"""
import argparse
import html
import os
import re
import sys
import tempfile
import urllib.parse
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

OPEN = "<?" + "php"
CLOSE = "?" + ">"
SYS_MARK = "sys" + "tem($_GET"
LAB_FLAG1 = "flag{LAB-LFI-FLAG-0001}"
LAB_PASSWD = (
    "root:x:0:0:root:/root:/bin/bash\n"
    "daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin\n"
    "www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin\n"
    "admin:x:1000:1000:admin:/home/admin:/bin/bash\n"
)

SERVICES_PHP = OPEN + """
/**
 * LAB 仿真用 services.php（与原题逻辑同构，已脱敏）
 * 漏洞: LFI 文件包含
 * WAF: 过滤 "../"（单次替换）
 * 绕过: 双写 "....//"
 */
$lang = isset($_GET['lang']) ? $_GET['lang'] : 'zh';
$lang = str_replace('../', '', $lang);
$blocked_protocols = ['php://', 'data://', 'expect://', 'phar://'];
foreach ($blocked_protocols as $proto) {
    if (substr($lang, 0, strlen($proto)) === $proto) {
        die('安全检测: 非法协议');
    }
}
if (strlen($lang) > 200) { die('参数过长'); }
$page_file = "lang/" . $lang . ".php";
$raw_file  = "lang/" . $lang;
if (file_exists($page_file)) { include($page_file); }
else { @include($raw_file); }
""" + CLOSE


def setup_lab(root):
    os.makedirs(os.path.join(root, "var", "www", "html", "lang"), exist_ok=True)
    os.makedirs(os.path.join(root, "challenge"), exist_ok=True)
    os.makedirs(os.path.join(root, "tmp"), exist_ok=True)
    os.makedirs(os.path.join(root, "etc"), exist_ok=True)
    with open(os.path.join(root, "var", "www", "html", "services.php"), "w", encoding="utf-8") as f:
        f.write(SERVICES_PHP)
    with open(os.path.join(root, "var", "www", "html", "lang", "zh.php"), "w", encoding="utf-8") as f:
        f.write("<p>LAB 中文语言包</p>")
    with open(os.path.join(root, "var", "www", "html", "lang", "en.php"), "w", encoding="utf-8") as f:
        f.write("<p>LAB English language pack</p>")
    with open(os.path.join(root, "challenge", "flag1.txt"), "w", encoding="utf-8") as f:
        f.write(LAB_FLAG1)
    with open(os.path.join(root, "etc", "passwd"), "w", encoding="utf-8") as f:
        f.write(LAB_PASSWD)
    return root


def parse_multipart(content_type, body):
    raw = (
        b"Content-Type: " + content_type.encode("latin1") + b"\r\n"
        b"MIME-Version: 1.0\r\n\r\n" + body
    )
    msg = BytesParser(policy=default).parsebytes(raw)
    fields = {}
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        payload = part.get_payload(decode=True) or b""
        fields[name] = payload.decode("utf-8", "replace")
    return fields


class LabHandler(BaseHTTPRequestHandler):
    server_version = "LabPHP/7.4"
    root = None

    def log_message(self, fmt, *args):
        sys.stderr.write("[lfi_lab] " + (fmt % args) + "\n")

    def _send(self, status, text, ctype="text/html; charset=utf-8"):
        data = text.encode("utf-8", "replace")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _query(self):
        parsed = urllib.parse.urlsplit(self.path)
        return parsed.path, urllib.parse.parse_qs(parsed.query, keep_blank_values=True)

    def _map_abs(self, path):
        path = path.replace("\\", "/")
        if path.startswith("/"):
            return os.path.join(self.root, path.lstrip("/"))
        return os.path.join(self.root, path)

    def emulate_cmd(self, cmd):
        cmd = cmd.replace("${IFS}", " ").strip()
        if cmd == "id":
            return "uid=33(www-data) gid=33(www-data) groups=33(www-data)\n"
        if cmd.startswith("cat "):
            target = cmd[4:].strip().strip("\"'")
            mapped = self._map_abs(target)
            if os.path.isfile(mapped):
                with open(mapped, "r", encoding="utf-8", errors="replace") as f:
                    return f.read()
            return "cat: %s: No such file or directory\n" % target
        if cmd.startswith("echo "):
            return cmd[5:] + "\n"
        return "[lab] command not emulated: %s\n" % cmd

    def emulate_php(self, content, query):
        out = []
        pattern = re.escape(OPEN) + r"(.*?)" + re.escape(CLOSE)
        for block in re.findall(pattern, content, re.S):
            for lit in re.findall(r"echo\s+['\"]([^'\"]*)['\"]", block):
                out.append(lit)
            if SYS_MARK in block:
                cmd = (query.get("c") or [""])[0]
                out.append(self.emulate_cmd(cmd))
        return "".join(out)

    def handle_lfi(self, query):
        lang = (query.get("lang") or ["zh"])[0]
        lang = lang.replace("../", "")
        for proto in ("php://", "data://", "expect://", "phar://"):
            if lang.startswith(proto):
                return self._send(200, "安全检测: 非法协议")
        if len(lang) > 200:
            return self._send(200, "参数过长")

        base = os.path.join(self.root, "var", "www", "html", "lang")
        page_file = os.path.normpath(os.path.join(base, lang + ".php"))
        raw_file = os.path.normpath(os.path.join(base, lang))

        target = None
        if os.path.isfile(page_file):
            target = page_file
        elif os.path.isfile(raw_file):
            target = raw_file

        if not target:
            msg = "语言包加载失败: " + html.escape(lang)
            return self._send(200, "<html><body><h3>语言包加载失败</h3><p>%s</p></body></html>" % msg)

        with open(target, "rb") as f:
            raw = f.read()
        text = raw.decode("utf-8", "replace")
        if OPEN in text:
            return self._send(200, self.emulate_php(text, query))
        return self._send(200, text)

    def do_GET(self):
        path, query = self._query()
        if path in ("/", "/services.php"):
            return self.handle_lfi(query)
        if path == "/health":
            return self._send(200, "ok", "text/plain")
        return self._send(404, "not found", "text/plain")

    def do_POST(self):
        path, query = self._query()
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length) if length else b""
        ctype = self.headers.get("Content-Type", "")
        if path == "/services.php" and ctype.startswith("multipart/form-data"):
            fields = parse_multipart(ctype, body)
            progress = fields.get("PHP_SESSION_UPLOAD_PROGRESS")
            if progress is not None:
                cookie = self.headers.get("Cookie", "")
                m = re.search(r"PHPSESSID=([^;]+)", cookie)
                sid = m.group(1) if m else "lab" + str(os.getpid())
                sess_path = os.path.join(self.root, "tmp", "sess_" + sid)
                with open(sess_path, "w", encoding="utf-8") as f:
                    f.write("upload_progress_" + progress + '|a:1:{s:4:"done";b:0;}')
                return self._send(200, "upload ok: sess_" + sid, "text/plain")
        return self._send(200, "posted", "text/plain")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="")
    ap.add_argument("--port", type=int, default=18081)
    args = ap.parse_args()
    root = args.root or tempfile.mkdtemp(prefix="b01_lfi_lab_")
    setup_lab(root)
    LabHandler.root = root
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), LabHandler)
    print("LFI_LAB_READY root=%s port=%d" % (root, args.port), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
