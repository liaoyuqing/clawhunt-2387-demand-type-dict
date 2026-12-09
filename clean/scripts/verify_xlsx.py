"""S1-DD-020 · xlsx 回读校验：打开两个 xlsx，打印工作表、行数与首行表头。"""
from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent

TARGETS = [
    "exports/demand-type-dictionary.xlsx",
    "exports/demand-description-examples.xlsx",
]


def main() -> int:
    for rel in TARGETS:
        p = ROOT / rel
        assert p.exists(), "missing: " + rel
        wb = load_workbook(p, read_only=True)
        print(rel + " sheets=" + str(wb.sheetnames))
        for name in wb.sheetnames:
            ws = wb[name]
            rows = list(ws.iter_rows(values_only=True))
            header = rows[0] if rows else ()
            print("  sheet=" + name + " rows=" + str(len(rows)) + " (含表头) cols=" + str(len(header)))
            print("  header=" + " | ".join(str(c) for c in header))
        wb.close()
    print("XLSX: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())