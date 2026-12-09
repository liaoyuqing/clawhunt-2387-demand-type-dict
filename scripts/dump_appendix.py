"""S1-DD-020 · 一键生成 AC3 核对附录。

生成两份文档与一份终端清单，全部由数据现算：

  docs/appendix-a-capability-codes.md   S1-DD-019 能力编码清单（72 行表格）
  docs/appendix-b-capability-mapping.md 57 个需求类型 → 能力编码映射（57 行表格）

用法：
  python scripts/dump_appendix.py            写入上面两个文件并打印摘要
  python scripts/dump_appendix.py --print    只打印终端清单（不写文件）
  python scripts/dump_appendix.py --check    只核对，不写文件；不通过退出码 1
  python scripts/dump_appendix.py --emit-inline  打印交付正文用的压缩附录 A（14 行区间）与附录 C（57 行全量清单）

退出码：0 成功；1 核对不通过；2 用法错误。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from appendix_lib import (
    appendix_a_markdown,
    appendix_a_range_lines,
    appendix_b_markdown,
    appendix_c_lines,
    appendix_c_markdown,
    capability_index,
    capability_sections,
    compact_capability_lines,
    compact_mapping_lines,
    priority_distribution,
    referenced_capability_codes,
)
from dictionary_lib import ROOT, load_capabilities, load_dict

DOCS = ROOT / "docs"


def emit_plain(doc, cap) -> None:
    print("== 附录 A：S1-DD-019 能力编码清单（" + str(len(cap["capability_types"])) + " 个，"
          + str(len(capability_sections(cap))) + " 个分组）==")
    for line in compact_capability_lines(cap):
        print(line)
    print("")
    print("== 附录 B：需求类型 → 能力编码映射（" + str(len(doc["demand_types"])) + " 个类型，引用 "
          + str(len(referenced_capability_codes(doc))) + " 个不同编码）==")
    for line in compact_mapping_lines(doc, cap):
        print(line)
    print("")


def emit_inline(doc, cap) -> None:
    """打印交付正文内联版：附录 A 压缩成 14 行区间，附录 C 为 57 行全量清单。"""
    rows_a = appendix_a_range_lines(cap)
    rows_c = appendix_c_lines(doc)
    total = len(cap["capability_types"])
    print("== 附录 A（压缩）：S1-DD-019 能力编码 " + str(len(rows_a)) + " 组 " + str(total) + " 个 ==")
    for line in rows_a:
        print(line)
    print("")
    print("== 附录 C：需求类型全量清单（" + str(len(rows_c)) + " 个类型）==")
    for line in rows_c:
        print(line)
    print("")


def check(doc, cap) -> list[str]:
    errors: list[str] = []
    caps = capability_index(cap)
    total = len(cap["capability_types"])
    if total != 72:
        errors.append("附录 A 能力编码应为 72 个，实际 " + str(total))
    for t in doc["demand_types"]:
        if t["capability_code"] not in caps:
            errors.append("类型 " + t["code"] + " 的能力编码 " + t["capability_code"] + " 不在附录 A 中")
        if not isinstance(t.get("match_priority"), int):
            errors.append("类型 " + t["code"] + " 缺少匹配优先级 match_priority")
    rows_c = appendix_c_lines(doc)
    if len(rows_c) != len(doc["demand_types"]):
        errors.append("附录 C 行数 " + str(len(rows_c)) + " 与类型数 " + str(len(doc["demand_types"])) + " 不一致")
    for line, t in zip(rows_c, doc["demand_types"]):
        parts = line.split("｜")
        if len(parts) != 6:
            errors.append("附录 C 行字段数应为 6，实际 " + str(len(parts)) + "：" + line[:40])
        elif parts[4] != t["capability_code"] or parts[5] != "P" + str(t["match_priority"]):
            errors.append("附录 C 行与数据不一致：" + t["code"])
    labeled = sum(len(sec["items"]) for sec in capability_sections(cap))
    if labeled != total:
        errors.append("附录 A 分组合计 " + str(labeled) + " 与能力编码总数 " + str(total) + " 不一致")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="生成 AC3 核对附录（能力编码清单与类型映射）")
    parser.add_argument("--print", dest="print_only", action="store_true", help="只打印终端清单，不写文件")
    parser.add_argument("--check", dest="check_only", action="store_true", help="只核对，不写文件")
    parser.add_argument("--emit-inline", dest="emit_inline", action="store_true",
                        help="打印正文内联版（压缩附录 A + 附录 C 57 行）")
    args = parser.parse_args(argv)

    doc = load_dict()
    cap = load_capabilities()
    errors = check(doc, cap)

    if errors:
        for e in errors:
            print(" - " + e)
        print("APPENDIX: FAIL")
        return 1

    if args.check_only:
        print("APPENDIX: OK 能力编码 " + str(len(cap["capability_types"])) + " 个，需求类型 "
              + str(len(doc["demand_types"])) + " 个，引用编码 " + str(len(referenced_capability_codes(doc))) + " 个")
        return 0

    if args.emit_inline:
        emit_inline(doc, cap)
        print("APPENDIX: OK")
        return 0

    if args.print_only:
        emit_plain(doc, cap)
        print("APPENDIX: OK")
        return 0

    DOCS.mkdir(parents=True, exist_ok=True)
    a_path = DOCS / "appendix-a-capability-codes.md"
    b_path = DOCS / "appendix-b-capability-mapping.md"
    c_path = DOCS / "appendix-c-demand-types.md"
    a_path.write_text(appendix_a_markdown(cap), encoding="utf-8")
    b_path.write_text(appendix_b_markdown(doc, cap), encoding="utf-8")
    c_path.write_text(appendix_c_markdown(doc), encoding="utf-8")
    print("written: " + str(a_path.relative_to(ROOT)) + " (" + str(len(cap["capability_types"])) + " 个能力编码)")
    print("written: " + str(b_path.relative_to(ROOT)) + " (" + str(len(doc["demand_types"])) + " 个需求类型)")
    print("written: " + str(c_path.relative_to(ROOT)) + " (" + str(len(doc["demand_types"])) + " 个需求类型全量清单)")
    dist = priority_distribution(doc)
    print("匹配优先级分布: " + "、".join("优先级 " + str(k) + " = " + str(v) + " 个" for k, v in dist.items())
          + "，合计 " + str(sum(dist.values())) + " 个")
    print("APPENDIX: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())