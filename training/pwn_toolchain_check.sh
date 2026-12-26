#!/usr/bin/env bash
# Local-only Pwn toolchain verification. Run inside Kali.
set -euo pipefail
export TERM=xterm
VENV=/opt/gwcc-pwn-venv/bin
BIN=/opt/gwcc-pwn-smoke/pwn_smoke
echo "== native tools =="
gdb --version | head -1
patchelf --version
ropper --version | head -1
one_gadget --version
echo "== checksec =="
checksec --file="$BIN" 2>&1 | sed -n '1,10p'
echo "== ROPgadget =="
ROPgadget --binary "$BIN" --only "pop|ret" 2>/dev/null | grep -E "pop rbp ; ret| : ret$|Unique gadgets" | head -4
echo "== ropper =="
ropper --file "$BIN" --search "ret" --nocolor 2>&1 | tr '\r' '\n' | grep -E "^0x[0-9a-f]+: ret" | head -3
echo "== one_gadget (glibc) =="
one_gadget /lib/x86_64-linux-gnu/libc.so.6 2>/dev/null | grep -E "^0x[0-9a-f]+ execve" | head -3
echo "== gdb + GEF =="
gdb -q -batch -ex "file $BIN" -ex "checksec" 2>&1 | sed -r 's/\x1B\[[0-9;]*[mK]//g' | grep -E "GEF for linux|Canary|NX|PIE|RELRO" | head -8
echo "== Python stack =="
"$VENV/python" - <<'PY'
import sys
import importlib.metadata as md
import capstone, gmpy2, keystone, pwn, ropgadget, unicorn, z3
from elftools.elf.elffile import ELFFile
print("python", sys.version.split()[0])
print("pwntools", md.version("pwntools"))
print("z3", z3.get_version_string())
print("gmpy2", gmpy2.version())
print("capstone", capstone.__version__)
print("unicorn", unicorn.__version__)
print("keystone", keystone.__version__)
print("pyelftools", md.version("pyelftools"))
# z3 solve
x = z3.Int("x"); s = z3.Solver(); s.add(x * x == 49, x > 0); assert s.check() == z3.sat and s.model()[x].as_long() == 7
# gmpy2 arithmetic
assert int(gmpy2.invert(3, 11)) == 4 and int(gmpy2.powmod(2, 10, 1000)) == 24
# keystone assemble -> capstone disassemble -> unicorn execute
encoded, _ = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_64).asm("mov eax, 0x1337; ret", 0x1000)
code = bytes(encoded)
insns = list(capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64).disasm(code, 0x1000))
assert insns[0].mnemonic == "mov" and "0x1337" in insns[0].op_str
mu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_64)
mu.mem_map(0x1000, 0x1000)
mu.mem_write(0x1000, code)
mu.emu_start(0x1000, 0x1000 + insns[0].size)  # stop before `ret`; no stack mapping needed
assert mu.reg_read(unicorn.x86_const.UC_X86_REG_RAX) == 0x1337
# pyelftools parse
with open("/opt/gwcc-pwn-smoke/pwn_smoke", "rb") as f:
    elf = ELFFile(f)
    assert elf.header["e_machine"] == "EM_X86_64"
    symtab = elf.get_section_by_name(".symtab")
    assert symtab is not None and any(s.name == "win" for s in symtab.iter_symbols())
print("Z3_GMPY2_UNICORN_KEYSTONE_CAPSTONE_OK")
PY
echo "PWN_TOOLCHAIN_CHECK_DONE"
