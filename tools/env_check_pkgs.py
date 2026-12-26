import importlib

MODS = [
    "numpy", "pandas", "scipy", "sklearn", "torch", "onnxruntime", "cv2",
    "sympy", "cryptography", "Crypto", "requests", "httpx", "flask", "fastapi",
    "matplotlib", "seaborn", "joblib", "transformers", "openai", "PIL", "z3", "pwn",
]

for name in MODS:
    try:
        importlib.import_module(name)
        print("PKG|" + name + "|ok")
    except Exception:
        print("PKG|" + name + "|missing")
