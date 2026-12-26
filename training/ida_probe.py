"""Run inside IDA (idat -A -S...) to export a tiny function inventory as JSON."""

import json
import os
import sys

import ida_funcs
import ida_name
import idc


def main() -> None:
    out_path = os.environ.get("IDA_PROBE_OUT")
    if not out_path:
        print("IDA_PROBE_OUT is not set")
        idc.qexit(2)
        return

    functions = []
    for index in range(ida_funcs.get_func_qty()):
        function = ida_funcs.getn_func(index)
        if function is None:
            continue
        functions.append(
            {
                "name": ida_name.get_name(function.start_ea) or "",
                "start": hex(function.start_ea),
                "end": hex(function.end_ea),
            }
        )

    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump({"functions": functions}, handle, ensure_ascii=False, indent=2)
    print(f"IDA_PROBE_OK functions={len(functions)}")
    idc.qexit(0)


if __name__ == "__main__":
    main()
