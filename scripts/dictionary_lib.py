"""S1-DD-020 需求类型标签字典 · 共享库。

提供数据载入、结构校验、与 S1-DD-019 能力供给编码的交叉校验，
以及典型描述样例表的构造与 xlsx/csv 导出。校验部分零第三方依赖；
导出 xlsx 需要 openpyxl。
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DEMAND_FILE = DATA_DIR / "demand_types.json"
CAPABILITY_FILE = DATA_DIR / "capability_ref.json"

CODE_RE = re.compile(r"^DEM-[A-Z0-9]+(?:-[A-Z0-9]+)*$")
GROUP_RE = re.compile(r"^DM-[A-Z0-9]+$")
CAP_RE = re.compile(r"^SUP-[A-Z0-9]+-[0-9]{2}$")


def load_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_dict(path: Path | None = None) -> dict[str, Any]:
    return load_json(Path(path) if path else DEMAND_FILE)


def load_capabilities(path: Path | None = None) -> dict[str, Any]:
    return load_json(Path(path) if path else CAPABILITY_FILE)


def capability_index(cap: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {item["code"]: item for item in cap["capability_types"]}


def char_len(text: str) -> int:
    return len(text)


def iter_types(doc: dict[str, Any]) -> Iterator[tuple[dict[str, Any], dict[str, Any]]]:
    by_group: dict[str, list[dict[str, Any]]] = {}
    for t in doc["demand_types"]:
        by_group.setdefault(t["group"], []).append(t)
    order = {g["code"]: g["order"] for g in doc["groups"]}
    for t in doc["demand_types"]:
        yield doc["groups"][order[t["group"]] - 1], t


def group_counts(doc: dict[str, Any]) -> dict[str, int]:
    counts: dict[str, int] = {g["code"]: 0 for g in doc["groups"]}
    for t in doc["demand_types"]:
        counts[t["group"]] = counts.get(t["group"], 0) + 1
    return counts


def validate(doc: dict[str, Any], cap: dict[str, Any]) -> list[str]:
    """返回错误信息列表；空列表表示全部通过。"""
    errors: list[str] = []
    rules = doc["rules"]
    groups = doc["groups"]
    types = doc["demand_types"]
    caps = capability_index(cap)

    # AC1: 分组数必须严格等于工单列出的 8 个方向、类型总数不少于 40
    want_groups = rules.get("group_count", 8)
    if len(groups) != want_groups:
        errors.append("分组数 " + str(len(groups)) + " 应严格等于工单列出的 "
                      + str(want_groups) + " 个方向（找客户、找供应商、找技术方案、找资金、"
                      + "找人才、找合作伙伴、找场地、找专业服务）")
    if len(types) < rules["min_types_total"]:
        errors.append("类型总数 " + str(len(types)) + " 少于要求 " + str(rules["min_types_total"]))

    # 分组编码唯一且格式正确
    group_codes = [g["code"] for g in groups]
    if len(set(group_codes)) != len(group_codes):
        errors.append("分组编码存在重复")
    for g in groups:
        if not GROUP_RE.match(g["code"]):
            errors.append("分组编码格式非法: " + g["code"])

    # 每组类型数量在 4-8 之间
    counts = group_counts(doc)
    for code, n in counts.items():
        if n < rules["min_types_per_group"] or n > rules["max_types_per_group"]:
            errors.append("分组 " + code + " 类型数 " + str(n) + " 不在 " + str(rules["min_types_per_group"]) + "-" + str(rules["max_types_per_group"]) + " 区间")

    # 类型编码唯一且格式正确
    type_codes = [t["code"] for t in types]
    if len(set(type_codes)) != len(type_codes):
        errors.append("类型编码存在重复")
    for t in types:
        if not CODE_RE.match(t["code"]):
            errors.append("类型编码格式非法: " + t["code"])
        if t["group"] not in set(group_codes):
            errors.append("类型 " + t["code"] + " 引用了不存在的分组 " + t["group"])

    # 每个类型的字段完整性与长度约束
    for t in types:
        # AC2: 每个类型附 1 条虚构描述样例
        if not t.get("example") or not str(t["example"]).strip():
            errors.append("类型 " + t["code"] + " 缺少典型描述样例")
        if char_len(t["definition"]) > rules["max_definition_chars"]:
            errors.append("类型 " + t["code"] + " 定义超过 " + str(rules["max_definition_chars"]) + " 字")
        if char_len(t["example"]) > rules["max_example_chars"]:
            errors.append("类型 " + t["code"] + " 样例超过 " + str(rules["max_example_chars"]) + " 字")
        if char_len(t["name"]) > rules["max_name_chars"]:
            errors.append("类型 " + t["code"] + " 名称超过 " + str(rules["max_name_chars"]) + " 字")
        # AC3: 对应的能力供给类型编码在 S1-DD-019 中都存在
        cap_code = t.get("capability_code", "")
        if not CAP_RE.match(cap_code):
            errors.append("类型 " + t["code"] + " 能力编码格式非法: " + str(cap_code))
        elif cap_code not in caps:
            errors.append("类型 " + t["code"] + " 的能力编码 " + cap_code + " 不存在于 S1-DD-019")
        # 匹配优先级范围
        p = t.get("match_priority")
        if not isinstance(p, int) or p < rules["match_priority_min"] or p > rules["match_priority_max"]:
            errors.append("类型 " + t["code"] + " 匹配优先级非法: " + str(p))

    return errors


def build_example_rows(doc: dict[str, Any], cap: dict[str, Any]) -> list[dict[str, Any]]:
    """构造“典型描述样例表”的行：每个需求类型一行，并带出配对能力名称。"""
    caps = capability_index(cap)
    rows: list[dict[str, Any]] = []
    for group, t in iter_types(doc):
        cap_item = caps.get(t["capability_code"], {})
        rows.append({
            "分组编码": group["code"],
            "分组名称": group["name"],
            "类型编码": t["code"],
            "类型名称": t["name"],
            "定义": t["definition"],
            "典型描述样例": t["example"],
            "能力供给类型编码": t["capability_code"],
            "能力供给类型名称": cap_item.get("name", ""),
            "匹配优先级": t["match_priority"],
        })
    return rows


EXAMPLE_HEADERS = [
    "分组编码",
    "分组名称",
    "类型编码",
    "类型名称",
    "定义",
    "典型描述样例",
    "能力供给类型编码",
    "能力供给类型名称",
    "匹配优先级",
]


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=EXAMPLE_HEADERS)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_xlsx(rows: list[dict[str, Any]], path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "典型描述样例表"
    ws.append(EXAMPLE_HEADERS)
    header_fill = PatternFill("solid", fgColor="DCE6F1")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row in rows:
        ws.append([row[h] for h in EXAMPLE_HEADERS])
    widths = [12, 12, 16, 16, 40, 42, 20, 20, 10]
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[ws.cell(row=1, column=idx).column_letter].width = width
    ws.freeze_panes = "A2"
    wb.save(path)
