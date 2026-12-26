#!/usr/bin/env bash
# Read-only Kali inventory. Run inside Kali (or via tools/kali_exec.ps1 with an authorized key).
set -u
echo "== SYSTEM =="
uname -a
. /etc/os-release 2>/dev/null || true
echo "distro=${PRETTY_NAME:-unknown}"
echo "cpus=$(nproc 2>/dev/null || echo '?')"
free -h 2>/dev/null || true
echo
echo "== SECURITY TOOLS (which) =="
for t in nmap masscan netcat nc ncat socat curl wget tcpdump tshark wireshark tshark \
  sqlmap ffuf gobuster feroxbuster dirb nikto whatweb nuclei httpx subfinder \
  burpsuite zaproxy zap-cli \
  python3 python pip pip3 uv sage gp \
  gdb lldb objdump readelf strings nm strace ltrace patchelf checksec ropper ROPgadget one_gadget \
  r2 radare2 rizin rz-bin cutter ghidra ida ida64 idat64 \
  pwndbg gef peda pwn checksec \
  openssl gpg hashcat john hydra medusa \
  binwalk foremost exiftool steghide zsteg outguess \
  volatility3 vol.py autopsy sleuthkit fls icat \
  adb frida frida-server objection apktool jadx aapt \
  docker podman git jq yq 7z unzip xz; do
  p="$(command -v "$t" 2>/dev/null || true)"
  [ -n "$p" ] && printf '%-20s %s\n' "$t" "$p"
done
echo
echo "== PYTHON PACKAGES =="
python3 - <<'PY' 2>/dev/null || true
import importlib.util
mods = ["pwn","pwnlib","Crypto","cryptography","sympy","gmpy2","z3","numpy","pandas","scipy","sklearn","torch","onnxruntime","capstone","unicorn","keystone","frida","r2pipe","lief","pefile","elftools","requests","httpx","flask","fastapi","PIL","cv2","joblib","matplotlib","seaborn","statsmodels"]
for m in mods:
    print(f"{m:16} {'YES' if importlib.util.find_spec(m) else '-'}")
PY
echo
echo "== NETWORK =="
ip -brief addr 2>/dev/null || ifconfig 2>/dev/null || true
ip route 2>/dev/null || route -n 2>/dev/null || true
echo "KALI_INVENTORY_DONE"
