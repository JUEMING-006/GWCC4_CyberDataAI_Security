import json
import os

import ida_funcs
import ida_name
import idautils
import idc


def main() -> None:
    out_path = os.environ.get("IDA_PROBE_OUT")
    if not out_path:
        print("IDA_PROBE_OUT is not set")
        idc.qexit(2)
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
        lines = []
        for address in idautils.FuncItems(function.start_ea):
            line = idc.generate_disasm_line(address, 0) or ""
            lines.append(f"{address:016X}  {line}")
        results[name] = lines

    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2)
    print(f"IDA_DUMP_OK functions={len(results)}")
    idc.qexit(0)


if __name__ == "__main__":
    main()
