"""S1-DD-020 · 规模与产物测量脚本。

打印分组数、类型数、样例数、Markdown/xlsx 文件字节数与行数，
用于交付正文中的“真实实测值”。
"""
from __future__ import annotations

from pathlib import Path

from dictionary_lib import build_example_rows, load_capabilities, load_dict

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    doc = load_dict()
    cap = load_capabilities()
    rows = build_example_rows(doc, cap)
    print("分组数        : " + str(len(doc["groups"])))
    print("需求类型数    : " + str(len(doc["demand_types"])))
    print("样例行数      : " + str(len(rows)))
    print("")
    targets = [
        "docs/demand-type-dictionary.md",
        "docs/demand-description-examples.md",
        "exports/demand-type-dictionary.xlsx",
        "exports/demand-description-examples.xlsx",
        "exports/demand-description-examples.csv",
        "docs/capability-mapping.md",
        "exports/demand-capability-crosswalk.csv",
    ]
    for rel in targets:
        p = ROOT / rel
        if p.exists():
            data = p.read_bytes()
            line_info = ""
            if p.suffix in (".md", ".csv"):
                line_info = " lines=" + str(len(data.decode("utf-8-sig").splitlines()))
            print(rel + " bytes=" + str(len(data)) + line_info)
        else:
            print(rel + " MISSING")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())