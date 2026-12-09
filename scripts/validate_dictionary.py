"""S1-DD-020 需求类型标签字典 · 校验脚本。

逐条核对验收标准并打印可机器读取的结论，退出码 0 表示全部通过，
1 表示存在校验错误，2 表示用法错误。

用法：python scripts/validate_dictionary.py [--json <输出路径>] [--dump-codes]

--dump-codes 会先打印两份 AC3 核对清单（S1-DD-019 的 72 个能力编码、
57 个需求类型到能力编码的映射），再照常做 AC 校验，便于只读仓库时一次跑出证据。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from appendix_lib import (
    capability_sections,
    compact_capability_lines,
    compact_mapping_lines,
    priority_distribution,
    referenced_capability_codes,
)
from dictionary_lib import (
    build_example_rows,
    capability_index,
    group_counts,
    load_capabilities,
    load_dict,
    validate,
)

def dump_codes(doc, cap) -> None:
    """打印 AC3 核对清单：能力编码全量 + 类型到编码的映射。"""
    print("== AC3 核对清单 A：S1-DD-019 能力编码（" + str(len(cap["capability_types"]))
          + " 个 / " + str(len(capability_sections(cap))) + " 个分组）==")
    for line in compact_capability_lines(cap):
        print(line)
    print("")
    print("== AC3 核对清单 B：需求类型 → 能力编码（" + str(len(doc["demand_types"]))
          + " 个类型 / 引用 " + str(len(referenced_capability_codes(doc))) + " 个不同编码）==")
    for line in compact_mapping_lines(doc, cap):
        print(line)
    print("")


REQUIRED_FIELDS = ["code", "name", "group", "definition", "example", "capability_code", "match_priority"]


def field_assert(doc) -> tuple[int, int]:
    """逐个类型断言 7 个字段齐全，返回 (齐全数, 总数)。"""
    ok = 0
    for t in doc["demand_types"]:
        if all(k in t and t[k] not in (None, "") for k in REQUIRED_FIELDS):
            ok += 1
    return ok, len(doc["demand_types"])


def ac_report(doc, cap) -> dict:
    counts = group_counts(doc)
    caps = capability_index(cap)
    types = doc["demand_types"]
    examples = [t for t in types if str(t.get("example", "")).strip()]
    cap_ok = [t for t in types if t["capability_code"] in caps]
    return {
        "AC1_分组数": len(doc["groups"]),
        "AC1_要求分组数": doc["rules"].get("group_count", 8),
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
    parser.add_argument("--dump-codes", dest="dump_codes", action="store_true",
                        help="先打印能力编码清单与类型映射，再做 AC 校验")
    args = parser.parse_args(argv)

    doc = load_dict()
    cap = load_capabilities()

    if args.dump_codes:
        dump_codes(doc, cap)

    errors = validate(doc, cap)
    report = ac_report(doc, cap)

    print("== AC 核对 ==")
    print("AC1 分组数            : " + str(report["AC1_分组数"]) + " (要求 = "
          + str(report["AC1_要求分组数"]) + "，即工单列出的 8 个方向)")
    print("AC1 类型总数          : " + str(report["AC1_类型总数"]) + " (要求 >= 40)")
    print("AC1 每组类型数        : " + ", ".join(k + "=" + str(v) for k, v in report["AC1_分组内类型数"].items()))
    _counts = list(report["AC1_分组内类型数"].values())
    print("AC1 每组 4-8 约束     : 最小 " + str(min(_counts)) + "，最大 " + str(max(_counts))
          + "（要求每组 4-8）")
    print("AC2 含样例类型数      : " + str(report["AC2_含样例类型数"]) + " / " + str(len(doc["demand_types"])))
    print("AC3 能力编码存在数    : " + str(report["AC3_能力编码存在数"]) + " / " + str(report["AC3_能力编码总数"]))
    print("S1-DD-019 能力编码量  : " + str(report["S1DD019_能力编码总量"]))
    ok_fields, total_fields = field_assert(doc)
    print("字段齐全（7 字段）    : " + str(ok_fields) + " / " + str(total_fields)
          + "  (" + "/".join(REQUIRED_FIELDS) + ")")
    dist = priority_distribution(doc)
    print("匹配优先级分布        : " + ", ".join(str(k) + "=" + str(v) for k, v in dist.items())
          + "（合计 " + str(sum(dist.values())) + "）")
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
    print("ASSERT fields ok: " + str(field_assert(doc)[0]) + "/" + str(field_assert(doc)[1]))
    print("RESULT: PASS")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps({"ok": True, "errors": [], "report": report}, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
