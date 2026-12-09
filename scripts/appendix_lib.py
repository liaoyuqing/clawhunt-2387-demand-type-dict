"""S1-DD-020 · 附录生成模块（AC3 可核对证据）。

从 data/capability_ref.json（S1-DD-019 能力编码参照快照）与
data/demand_types.json 现算两份附录，避免手抄错漏：

  附录 A  S1-DD-019 能力编码清单（72 个：编码 / 名称 / 分组）
  附录 B  57 个需求类型 → 能力编码映射

提供紧凑行（写进交付正文，体积小）与 Markdown 表格（写进 docs/）两种形态。
"""
from __future__ import annotations

from typing import Any

from dictionary_lib import capability_index, iter_types


def capability_sections(cap: dict[str, Any]) -> list[dict[str, Any]]:
    """按 S1-DD-019 的能力分组顺序汇总能力类型。"""
    order = [g["code"] for g in cap.get("groups", [])]
    names = {g["code"]: g["name"] for g in cap.get("groups", [])}
    buckets: dict[str, list[dict[str, Any]]] = {c: [] for c in order}
    for item in cap["capability_types"]:
        buckets.setdefault(item["group"], []).append(item)
    sections: list[dict[str, Any]] = []
    for code in order:
        items = buckets.get(code) or []
        if items:
            sections.append({"code": code, "name": names.get(code, ""), "items": items})
    for code, items in buckets.items():
        if code not in order and items:
            sections.append({"code": code, "name": names.get(code, code), "items": items})
    return sections


def compact_capability_lines(cap: dict[str, Any]) -> list[str]:
    """附录 A 紧凑版：每个能力分组一行。"""
    out: list[str] = []
    for sec in capability_sections(cap):
        parts = "、".join(i["code"] + " " + i["name"] for i in sec["items"])
        out.append(sec["code"] + " " + sec["name"] + "（" + str(len(sec["items"])) + "）：" + parts)
    return out


def capability_table_rows(cap: dict[str, Any]) -> list[dict[str, str]]:
    """附录 A 表格版：编码 / 名称 / 分组编码 / 分组名称。"""
    rows: list[dict[str, str]] = []
    for sec in capability_sections(cap):
        for item in sec["items"]:
            rows.append({
                "编码": item["code"],
                "名称": item["name"],
                "分组编码": sec["code"],
                "分组名称": sec["name"],
            })
    return rows


def compact_mapping_lines(doc: dict[str, Any], cap: dict[str, Any]) -> list[str]:
    """附录 B 紧凑版：每个需求分组一行，形如 类型编码 类型名→能力编码｜优先级 N。"""
    by_group: dict[str, list[dict[str, Any]]] = {}
    for t in doc["demand_types"]:
        by_group.setdefault(t["group"], []).append(t)
    out: list[str] = []
    for g in sorted(doc["groups"], key=lambda x: x["order"]):
        items = by_group.get(g["code"], [])
        parts = [t["code"] + " " + t["name"] + "→" + t["capability_code"]
                 + "｜优先级 " + str(t["match_priority"]) for t in items]
        out.append(g["code"] + " " + g["name"] + "（" + str(len(items)) + "）：" + "、".join(parts))
    return out


def mapping_table_rows(doc: dict[str, Any], cap: dict[str, Any]) -> list[dict[str, Any]]:
    """附录 B 表格版：类型编码 / 类型名称 / 分组 / 能力编码 / 能力名称 / 是否命中 / 匹配优先级。"""
    caps = capability_index(cap)
    rows: list[dict[str, Any]] = []
    for group, t in iter_types(doc):
        code = t["capability_code"]
        rows.append({
            "类型编码": t["code"],
            "类型名称": t["name"],
            "所属分组": group["code"] + " " + group["name"],
            "能力编码": code,
            "能力名称": caps.get(code, {}).get("name", ""),
            "命中S1-DD-019": "是" if code in caps else "否",
            "匹配优先级": t["match_priority"],
        })
    return rows


def priority_distribution(doc: dict[str, Any]) -> dict[int, int]:
    """按 match_priority 统计类型数，返回 {优先级: 类型数}（升序）。"""
    counts: dict[int, int] = {}
    for t in doc["demand_types"]:
        counts[t["match_priority"]] = counts.get(t["match_priority"], 0) + 1
    return dict(sorted(counts.items()))


def referenced_capability_codes(doc: dict[str, Any]) -> list[str]:
    """被 57 个需求类型引用到的不同能力编码（去重排序）。"""
    return sorted({t["capability_code"] for t in doc["demand_types"]})


def _code_ranges(codes: list[str]) -> list[str]:
    """把同一分组内的编码压成区间：SUP-TECH-01/02/03 → SUP-TECH-01…03。"""
    out: list[str] = []
    run_start: str | None = None
    prev_num = None
    prefix = ""
    for code in codes:
        num = int(code.rsplit("-", 1)[1])
        head = code.rsplit("-", 1)[0]
        if run_start is not None and head == prefix and num == prev_num + 1:
            prev_num = num
            continue
        if run_start is not None:
            out.append(run_start + "…" + str(prev_num).zfill(2) if prev_num != int(run_start.rsplit("-", 1)[1]) else run_start)
        run_start = code
        prefix = head
        prev_num = num
    if run_start is not None:
        if prev_num != int(run_start.rsplit("-", 1)[1]):
            out.append(run_start + "…" + str(prev_num).zfill(2))
        else:
            out.append(run_start)
    return out


def expand_code_ranges(body: str) -> list[str]:
    """把 "SUP-TECH-01…06、SUP-MKT-09" 展开成完整编码列表（供测试与核对使用）。"""
    out: list[str] = []
    for part in body.split("、"):
        part = part.strip()
        if not part:
            continue
        if "…" in part:
            head, tail = part.split("…")
            base = head.rsplit("-", 1)[0]
            start = int(head.rsplit("-", 1)[1])
            end = int(tail)
            out.extend(base + "-" + str(i).zfill(2) for i in range(start, end + 1))
        else:
            out.append(part)
    return out


def appendix_a_range_lines(cap: dict[str, Any]) -> list[str]:
    """附录 A 压缩版：每个能力分组一行，只给分组名、条数与编码区间，合计 14 组 72 个。"""
    out: list[str] = []
    for sec in capability_sections(cap):
        codes = [i["code"] for i in sec["items"]]
        out.append(sec["code"] + " " + sec["name"] + " " + str(len(codes)) + " 个：" + "、".join(_code_ranges(codes)))
    return out


def appendix_c_lines(doc: dict[str, Any]) -> list[str]:
    """附录 C：57 个需求类型全量清单，一行一个类型，字段顺序固定。

    形如 DEM-LEAD 客户线索获取｜DM-CUST 找客户｜定义｜虚构样例｜SUP-MKT-02｜P2。
    """
    names = {g["code"]: g["name"] for g in doc["groups"]}
    out: list[str] = []
    for t in doc["demand_types"]:
        group = t["group"] + " " + names.get(t["group"], "")
        out.append("｜".join([
            t["code"] + " " + t["name"],
            group,
            t["definition"],
            t["example"],
            t["capability_code"],
            "P" + str(t["match_priority"]),
        ]))
    return out


def appendix_c_markdown(doc: dict[str, Any]) -> str:
    """附录 C 的 Markdown 文件版：表格形态，便于在仓库内浏览。"""
    names = {g["code"]: g["name"] for g in doc["groups"]}
    rows = [{
        "类型编码": t["code"],
        "类型名称": t["name"],
        "所属分组": t["group"] + " " + names.get(t["group"], ""),
        "定义": t["definition"],
        "典型描述样例": t["example"],
        "能力编码": t["capability_code"],
        "优先级": "P" + str(t["match_priority"]),
    } for t in doc["demand_types"]]
    lines = [
        "# 附录 C · 57 个需求类型全量清单",
        "",
        "本附录由 scripts/dump_appendix.py 从 data/demand_types.json 现算生成（--emit-inline 同源）。",
        "共 " + str(len(rows)) + " 个类型、" + str(len(doc["groups"])) + " 个分组；本表即字典正文，可直接逐条核对 AC1/AC2 与匹配优先级。",
        "",
        md_table(["类型编码", "类型名称", "所属分组", "定义", "典型描述样例", "能力编码", "优先级"], rows),
        "",
    ]
    return "\n".join(lines)


def md_table(headers: list[str], rows: list[dict[str, Any]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        out.append("| " + " | ".join(str(row.get(h, "")) for h in headers) + " |")
    return "\n".join(out)


def appendix_a_markdown(cap: dict[str, Any]) -> str:
    """附录 A 完整 Markdown（72 行表格 + 分组汇总）。"""
    rows = capability_table_rows(cap)
    lines = [
        "# 附录 A · S1-DD-019 能力编码清单（" + str(len(rows)) + " 个）",
        "",
        "本附录由 scripts/dump_appendix.py 从 data/capability_ref.json 直接生成，是 AC3 的核对依据。",
        "分组顺序与 S1-DD-019 一致，编码格式 SUP-<分组>-<两位序号>。",
        "",
        md_table(["编码", "名称", "分组编码", "分组名称"], rows),
        "",
    ]
    return "\n".join(lines)


def appendix_b_markdown(doc: dict[str, Any], cap: dict[str, Any]) -> str:
    """附录 B 完整 Markdown（57 行映射表 + 引用到的能力编码去重清单）。"""
    rows = mapping_table_rows(doc, cap)
    caps = capability_index(cap)
    used = referenced_capability_codes(doc)
    lines = [
        "# 附录 B · 需求类型 → 能力编码映射",
        "",
        "本附录由 scripts/dump_appendix.py 从 data/demand_types.json 与 data/capability_ref.json 生成。",
        "共 " + str(len(rows)) + " 个需求类型，引用 " + str(len(used)) + " 个不同能力编码，全部可在附录 A 中查到。",
        "匹配优先级取自每个类型的 match_priority 字段：1 为最高，数值越大匹配越靠后。",
        "",
        md_table(["类型编码", "类型名称", "所属分组", "能力编码", "能力名称", "命中S1-DD-019", "匹配优先级"], rows),
        "",
        "## 被引用的能力编码去重清单（" + str(len(used)) + " 个）",
        "",
    ]
    for code in used:
        lines.append("- " + code + " " + caps.get(code, {}).get("name", "") + "（" + caps.get(code, {}).get("group", "") + "）")
    lines.append("")
    return "\n".join(lines)