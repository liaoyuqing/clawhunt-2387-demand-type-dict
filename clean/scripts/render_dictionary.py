"""S1-DD-020 需求类型标签字典 · 渲染脚本。

从 data/demand_types.json 与 data/capability_ref.json 生成：
  - docs/demand-type-dictionary.md      需求类型字典（Markdown）
  - docs/demand-description-examples.md 典型描述样例表（Markdown）
  - exports/demand-type-dictionary.xlsx  需求类型字典（xlsx）
  - exports/demand-description-examples.xlsx 典型描述样例表（xlsx）
  - exports/demand-description-examples.csv   典型描述样例表（csv，便于核对）
"""
from __future__ import annotations

from pathlib import Path

from dictionary_lib import (
    build_example_rows,
    group_counts,
    iter_types,
    load_capabilities,
    load_dict,
    write_csv,
    write_xlsx,
)

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
EXPORTS = ROOT / "exports"


def _md_table(headers: list[str], rows: list[list[object]]) -> str:
    out = ["| " + " | ".join(headers) + " |"]
    out.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


def render_dictionary_markdown(doc, cap) -> str:
    meta = doc["meta"]
    lines: list[str] = []
    lines.append("# " + meta["name"])
    lines.append("")
    lines.append("> 工单：" + meta["ticket"] + "　版本：" + meta["version"] + "　更新：" + meta["updated"])
    lines.append(">")
    lines.append("> 所属阶段：" + meta["stage"])
    lines.append(">")
    lines.append("> 用途：" + meta["purpose"])
    lines.append("")

    lines.append("## 1. 编码与命名约定")
    lines.append("")
    conv = doc["conventions"]
    for key in ["demand_code", "group_code", "capability_code", "definition_rule", "example_rule", "match_priority_rule"]:
        lines.append("- " + conv[key])
    lines.append("")

    lines.append("## 2. 分组概览")
    lines.append("")
    counts = group_counts(doc)
    rows = []
    for g in doc["groups"]:
        rows.append([g["order"], g["code"], g["name"], g["description"], counts[g["code"]]])
    lines.append(_md_table(["序号", "分组编码", "分组名称", "说明", "类型数"], rows))
    lines.append("")
    lines.append("合计：" + str(len(doc["groups"])) + " 个分组，" + str(len(doc["demand_types"])) + " 个需求类型。")
    lines.append("")

    lines.append("## 3. 需求类型明细")
    lines.append("")
    for g in doc["groups"]:
        lines.append("### " + str(g["order"]) + ". " + g["name"] + "（" + g["code"] + "）")
        lines.append("")
        rows = []
        for t in doc["demand_types"]:
            if t["group"] != g["code"]:
                continue
            rows.append([t["code"], t["name"], t["definition"], t["capability_code"], t["match_priority"]])
        lines.append(_md_table(["编码", "名称", "定义", "对应能力供给编码", "匹配优先级"], rows))
        lines.append("")
    return "\n".join(lines) + "\n"


def render_examples_markdown(doc, cap) -> str:
    rows = build_example_rows(doc, cap)
    meta = doc["meta"]
    lines: list[str] = []
    lines.append("# 需求类型 · 典型描述样例表")
    lines.append("")
    lines.append("> 工单：" + meta["ticket"] + "　版本：" + meta["version"])
    lines.append(">")
    lines.append("> 每条描述样例均为虚构，仅用于说明该需求类型的识别方式，不指向任何真实企业或个人。")
    lines.append("")
    headers = ["类型编码", "类型名称", "典型描述样例", "对应能力供给编码", "匹配优先级"]
    body = [[r["类型编码"], r["类型名称"], r["典型描述样例"], r["能力供给类型编码"], r["匹配优先级"]] for r in rows]
    lines.append(_md_table(headers, body))
    lines.append("")
    lines.append("样例合计：" + str(len(rows)) + " 条，覆盖 " + str(len({r["分组编码"] for r in rows})) + " 个分组。")
    lines.append("")
    return "\n".join(lines) + "\n"


def write_dictionary_xlsx(doc, cap, path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    # Sheet 1: 分组
    ws = wb.active
    ws.title = "分组概览"
    ws.append(["序号", "分组编码", "分组名称", "说明", "类型数"])
    counts = group_counts(doc)
    for g in doc["groups"]:
        ws.append([g["order"], g["code"], g["name"], g["description"], counts[g["code"]]])

    # Sheet 2: 需求类型明细
    ws2 = wb.create_sheet("需求类型明细")
    ws2.append(["分组编码", "分组名称", "类型编码", "类型名称", "定义", "对应能力供给编码", "对应能力供给名称", "匹配优先级"])
    caps = {c["code"]: c["name"] for c in cap["capability_types"]} 
    for group, t in iter_types(doc):
        ws2.append([
            group["code"],
            group["name"],
            t["code"],
            t["name"],
            t["definition"],
            t["capability_code"],
            caps.get(t["capability_code"], ""),
            t["match_priority"],
        ])

    header_fill = PatternFill("solid", fgColor="DCE6F1")
    for sheet in (ws, ws2):
        for cell in sheet[1]:
            cell.font = Font(bold=True)
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
        sheet.freeze_panes = "A2"
    widths1 = [8, 12, 14, 40, 10]
    for idx, w in enumerate(widths1, start=1):
        ws.column_dimensions[ws.cell(row=1, column=idx).column_letter].width = w
    widths2 = [10, 12, 16, 16, 40, 20, 22, 10]
    for idx, w in enumerate(widths2, start=1):
        ws2.column_dimensions[ws2.cell(row=1, column=idx).column_letter].width = w
    wb.save(path)



def build_crosswalk(doc, cap):
    """能力供给编码 -> 使用它的需求类型列表（用于 AC3 对接口径核对）。"""
    caps = {c["code"]: c for c in cap["capability_types"]}
    used: dict[str, list] = {}
    for t in doc["demand_types"]:
        used.setdefault(t["capability_code"], []).append(t)
    rows = []
    for code in sorted(used):
        item = caps.get(code, {})
        names = "、".join(t["name"] + "(" + t["code"] + ")" for t in used[code])
        rows.append({
            "能力供给编码": code,
            "能力供给名称": item.get("name", ""),
            "所属分组": item.get("group", ""),
            "是否存在于S1DD019": "是" if code in caps else "否",
            "关联需求类型": names,
        })
    return rows


def render_crosswalk_markdown(doc, cap) -> str:
    rows = build_crosswalk(doc, cap)
    meta = doc["meta"]
    lines = []
    lines.append("# 需求类型 × 能力供给类型 对接映射")
    lines.append("")
    lines.append("> 工单：" + meta["ticket"] + "　对接口径：S1-DD-019")
    lines.append(">")
    lines.append("> 逐条核对每个被引用的能力供给编码都存在于 S1-DD-019（AC3）。")
    lines.append("")
    headers = ["能力供给编码", "能力供给名称", "所属分组", "存在于S1-DD-019", "关联需求类型"]
    body = [[r["能力供给编码"], r["能力供给名称"], r["所属分组"], r["是否存在于S1DD019"], r["关联需求类型"]] for r in rows]
    lines.append(_md_table(headers, body))
    lines.append("")
    ok = sum(1 for r in rows if r["是否存在于S1DD019"] == "是")
    lines.append("被引用的不同能力供给编码共 " + str(len(rows)) + " 个，其中存在于 S1-DD-019 的 " + str(ok) + " 个。")
    lines.append("")
    return "\n".join(lines) + "\n"


def write_crosswalk_csv(rows, path: Path) -> None:
    import csv
    path.parent.mkdir(parents=True, exist_ok=True)
    headers = ["能力供给编码", "能力供给名称", "所属分组", "是否存在于S1DD019", "关联需求类型"]
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=headers)
        w.writeheader()
        for r in rows:
            w.writerow(r)

def main() -> int:
    doc = load_dict()
    cap = load_capabilities()

    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "demand-type-dictionary.md").write_text(render_dictionary_markdown(doc, cap), encoding="utf-8")
    (DOCS / "demand-description-examples.md").write_text(render_examples_markdown(doc, cap), encoding="utf-8")

    rows = build_example_rows(doc, cap)
    write_xlsx(rows, EXPORTS / "demand-description-examples.xlsx")
    write_csv(rows, EXPORTS / "demand-description-examples.csv")
    write_dictionary_xlsx(doc, cap, EXPORTS / "demand-type-dictionary.xlsx")

    crosswalk_rows = build_crosswalk(doc, cap)
    (DOCS / "capability-mapping.md").write_text(render_crosswalk_markdown(doc, cap), encoding="utf-8")
    write_crosswalk_csv(crosswalk_rows, EXPORTS / "demand-capability-crosswalk.csv")

    print("rendered:")
    print("  docs/demand-type-dictionary.md")
    print("  docs/demand-description-examples.md")
    print("  exports/demand-type-dictionary.xlsx")
    print("  exports/demand-description-examples.xlsx")
    print("  exports/demand-description-examples.csv")
    print("  docs/capability-mapping.md")
    print("  exports/demand-capability-crosswalk.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())