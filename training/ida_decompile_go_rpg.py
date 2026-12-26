import json
import os

import ida_funcs
import ida_hexrays
import ida_name
import idc


def main() -> None:
    out_path = os.environ.get("IDA_DECOMP_OUT") or os.environ.get("IDA_PROBE_OUT")
    if not out_path:
        print("IDA_DECOMP_OUT is not set")
        idc.qexit(2)
        return
    if not ida_hexrays.init_hexrays_plugin():
        print("Hex-Rays unavailable")
        idc.qexit(3)
        return

    wanted = {
        "main.decrypt",
        "main.win",
        "main.checkMove",
        "main.move",
        "main.main",
    }
    results = {}
    for index in range(ida_funcs.get_func_qty()):
        function = ida_funcs.getn_func(index)
        if function is None:
            continue
        name = ida_name.get_name(function.start_ea) or ""
        if name not in wanted:
            continue
        try:
            results[name] = str(ida_hexrays.decompile(function.start_ea))
        except Exception as exc:
            results[name] = f"DECOMPILE_ERROR: {type(exc).__name__}: {exc}"

    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2)
    print(f"IDA_DECOMP_OK functions={len(results)}")
    idc.qexit(0)


if __name__ == "__main__":
    main()
