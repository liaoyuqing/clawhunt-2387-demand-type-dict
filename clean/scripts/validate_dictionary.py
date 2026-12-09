"""S1-DD-020 需求类型标签字典 · 校验脚本。

逐条核对验收标准并打印可机器读取的结论，退出码 0 表示全部通过，
1 表示存在校验错误，2 表示用法错误。

用法：python scripts/validate_dictionary.py [--json <输出路径>]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dictionary_lib import (
    build_example_rows,
    capability_index,
    group_counts,
    load_capabilities,
    load_dict,
    validate,
)


def ac_report(doc, cap) -> dict:
    counts = group_counts(doc)
    caps = capability_index(cap)
    types = doc["demand_types"]
    examples = [t for t in types if str(t.get("example", "")).strip()]
    cap_ok = [t for t in types if t["capability_code"] in caps]
    return {
        "AC1_分组数": len(doc["groups"]),
        "AC1_类型总数": len(types),
        "AC1_分组内类型数": counts,
        "AC2_含样例类型数": len(examples),
        "AC3_能力编码存在数": len(cap_ok),
        "AC3_能力编码总数": len(types),
        "S1DD019_能力编码总量": len(cap["capability_types"]),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="校验需求类型标签字典")
    parser.add_argument("--json", dest="json_out", default=None)
    args = parser.parse_args(argv)

    doc = load_dict()
    cap = load_capabilities()
    errors = validate(doc, cap)
    report = ac_report(doc, cap)

    print("== AC 核对 ==")
    print("AC1 分组数            : " + str(report["AC1_分组数"]) + " (要求 >= 8)")
    print("AC1 类型总数          : " + str(report["AC1_类型总数"]) + " (要求 >= 40)")
    print("AC1 每组类型数        : " + ", ".join(k + "=" + str(v) for k, v in report["AC1_分组内类型数"].items()))
    print("AC2 含样例类型数      : " + str(report["AC2_含样例类型数"]) + " / " + str(len(doc["demand_types"])))
    print("AC3 能力编码存在数    : " + str(report["AC3_能力编码存在数"]) + " / " + str(report["AC3_能力编码总数"]))
    print("S1-DD-019 能力编码量  : " + str(report["S1DD019_能力编码总量"]))
    print("")

    if errors:
        print("== 校验错误 " + str(len(errors)) + " 项 ==")
        for e in errors:
            print(" - " + e)
        print("RESULT: FAIL")
        if args.json_out:
            Path(args.json_out).write_text(json.dumps({"ok": False, "errors": errors, "report": report}, ensure_ascii=False, indent=2), encoding="utf-8")
        return 1

    print("== 校验错误 0 项 ==")
    print("RESULT: PASS")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps({"ok": True, "errors": [], "report": report}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())