"""S1-DD-020 需求类型标签字典 · 单元测试。

覆盖结构约束、AC1/AC2/AC3 与渲染产物。运行：python -m unittest discover -s tests -v
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from dictionary_lib import (  # noqa: E402
    build_example_rows,
    capability_index,
    group_counts,
    load_capabilities,
    load_dict,
    validate,
)

import appendix_lib  # noqa: E402
import dump_appendix  # noqa: E402


class DictionaryDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = load_dict()
        cls.cap = load_capabilities()
        cls.caps = capability_index(cls.cap)

    def test_validate_has_no_errors(self):
        self.assertEqual(validate(self.doc, self.cap), [])

    def test_ac1_group_count_is_eight(self):
        self.assertEqual(len(self.doc["groups"]), 8)
        self.assertEqual([g["name"] for g in self.doc["groups"]],
                         ["找客户", "找供应商", "找技术方案", "找资金", "找人才", "找合作伙伴", "找场地", "找专业服务"])

    def test_ac1_group_distribution(self):
        counts = group_counts(self.doc)
        self.assertEqual(counts, {"DM-CUST": 8, "DM-SUP": 8, "DM-TECH": 8, "DM-FUND": 6,
                                  "DM-TAL": 6, "DM-PART": 8, "DM-SPACE": 6, "DM-PRO": 7})
        self.assertEqual(sum(counts.values()), 57)

    def test_ac1_type_total_at_least_40(self):
        self.assertGreaterEqual(len(self.doc["demand_types"]), 40)

    def test_ac1_each_group_between_4_and_8(self):
        counts = group_counts(self.doc)
        for code, n in counts.items():
            with self.subTest(group=code):
                self.assertGreaterEqual(n, 4)
                self.assertLessEqual(n, 8)

    def test_ac1_expected_groups_present(self):
        names = {g["name"] for g in self.doc["groups"]}
        for expected in ["找客户", "找供应商", "找技术方案", "找资金", "找人才", "找合作伙伴", "找场地", "找专业服务"]:
            with self.subTest(group=expected):
                self.assertIn(expected, names)

    def test_ac2_every_type_has_example(self):
        for t in self.doc["demand_types"]:
            with self.subTest(code=t["code"]):
                self.assertTrue(str(t.get("example", "")).strip())

    def test_ac3_every_capability_code_exists_in_s1dd019(self):
        for t in self.doc["demand_types"]:
            with self.subTest(code=t["code"]):
                self.assertIn(t["capability_code"], self.caps)

    def test_type_codes_unique(self):
        codes = [t["code"] for t in self.doc["demand_types"]]
        self.assertEqual(len(codes), len(set(codes)))

    def test_definition_length_within_limit(self):
        limit = self.doc["rules"]["max_definition_chars"]
        for t in self.doc["demand_types"]:
            with self.subTest(code=t["code"]):
                self.assertLessEqual(len(t["definition"]), limit)

    def test_match_priority_range(self):
        lo = self.doc["rules"]["match_priority_min"]
        hi = self.doc["rules"]["match_priority_max"]
        for t in self.doc["demand_types"]:
            with self.subTest(code=t["code"]):
                self.assertIsInstance(t["match_priority"], int)
                self.assertTrue(lo <= t["match_priority"] <= hi)


class RenderTest(unittest.TestCase):
    def test_example_rows_match_type_count(self):
        doc = load_dict()
        cap = load_capabilities()
        rows = build_example_rows(doc, cap)
        self.assertEqual(len(rows), len(doc["demand_types"]))

    def test_example_rows_have_capability_name(self):
        doc = load_dict()
        cap = load_capabilities()
        for row in build_example_rows(doc, cap):
            with self.subTest(code=row["类型编码"]):
                self.assertTrue(row["能力供给类型名称"])

    def test_rendered_markdown_exists(self):
        md = ROOT / "docs" / "demand-type-dictionary.md"
        self.assertTrue(md.exists(), "先运行 scripts/render_dictionary.py")
        text = md.read_text(encoding="utf-8")
        self.assertIn("需求类型标签字典", text)

    def test_xlsx_files_exist(self):
        for rel in ["exports/demand-type-dictionary.xlsx", "exports/demand-description-examples.xlsx"]:
            with self.subTest(rel=rel):
                self.assertTrue((ROOT / rel).exists())


class AppendixTest(unittest.TestCase):
    """AC3 核对附录：能力编码清单与类型映射必须与数据逐条一致。"""

    @classmethod
    def setUpClass(cls):
        cls.doc = load_dict()
        cls.cap = load_capabilities()

    def test_appendix_a_lists_all_capability_codes(self):
        rows = appendix_lib.capability_table_rows(self.cap)
        self.assertEqual(len(rows), 72)
        self.assertEqual([r["编码"] for r in rows], [c["code"] for c in self.cap["capability_types"]])

    def test_appendix_b_covers_every_demand_type(self):
        rows = appendix_lib.mapping_table_rows(self.doc, self.cap)
        self.assertEqual(len(rows), len(self.doc["demand_types"]))
        self.assertTrue(all(r["命中S1-DD-019"] == "是" for r in rows))

    def test_compact_lines_cover_all_items(self):
        a = appendix_lib.compact_capability_lines(self.cap)
        b = appendix_lib.compact_mapping_lines(self.doc, self.cap)
        self.assertEqual(len(a), len(appendix_lib.capability_sections(self.cap)))
        self.assertEqual(len(b), len(self.doc["groups"]))
        joined_a = " ".join(a)
        for item in self.cap["capability_types"]:
            self.assertIn(item["code"], joined_a)
        joined_b = " ".join(b)
        for t in self.doc["demand_types"]:
            self.assertIn(t["code"] + " " + t["name"] + "→" + t["capability_code"], joined_b)

    def test_dump_appendix_check_passes(self):
        self.assertEqual(dump_appendix.check(self.doc, self.cap), [])
        self.assertEqual(len(appendix_lib.referenced_capability_codes(self.doc)), 50)

    def test_appendix_b_rows_carry_match_priority(self):
        rows = appendix_lib.mapping_table_rows(self.doc, self.cap)
        for row, t in zip(rows, self.doc["demand_types"]):
            self.assertEqual(row["匹配优先级"], t["match_priority"])
        joined = " ".join(appendix_lib.compact_mapping_lines(self.doc, self.cap))
        for t in self.doc["demand_types"]:
            self.assertIn("｜优先级 " + str(t["match_priority"]), joined)


class InlineAppendixTest(unittest.TestCase):
    """正文内联版（附录 A 压缩区间 + 附录 C 57 行）必须与数据逐条一致。"""

    @classmethod
    def setUpClass(cls):
        cls.doc = load_dict()
        cls.cap = load_capabilities()

    def test_appendix_c_lines_match_data(self):
        lines = appendix_lib.appendix_c_lines(self.doc)
        self.assertEqual(len(lines), len(self.doc["demand_types"]))
        names = {g["code"]: g["name"] for g in self.doc["groups"]}
        for line, t in zip(lines, self.doc["demand_types"]):
            parts = line.split("｜")
            self.assertEqual(len(parts), 6, line)
            self.assertEqual(parts[0], t["code"] + " " + t["name"])
            self.assertEqual(parts[1], t["group"] + " " + names[t["group"]])
            self.assertEqual(parts[2], t["definition"])
            self.assertEqual(parts[3], t["example"])
            self.assertEqual(parts[4], t["capability_code"])
            self.assertEqual(parts[5], "P" + str(t["match_priority"]))

    def test_appendix_a_ranges_cover_all_codes(self):
        lines = appendix_lib.appendix_a_range_lines(self.cap)
        self.assertEqual(len(lines), len(appendix_lib.capability_sections(self.cap)))
        self.assertIn("SUP-TECH-01…06", " ".join(lines))
        expanded: list[str] = []
        for line in lines:
            head, body = line.split("：", 1)
            self.assertRegex(head, r"^[A-Z]{2,} .+ \d+ 个$")
            expanded.extend(appendix_lib.expand_code_ranges(body))
        self.assertEqual(expanded, [c["code"] for c in self.cap["capability_types"]])


class FieldCoverageTest(unittest.TestCase):
    """工单范围要求的 7 个字段必须在全部类型上齐全。"""

    @classmethod
    def setUpClass(cls):
        cls.doc = load_dict()

    def test_all_types_have_seven_fields(self):
        from validate_dictionary import REQUIRED_FIELDS, field_assert
        ok, total = field_assert(self.doc)
        self.assertEqual(ok, total)
        self.assertEqual(total, 57)
        for t in self.doc["demand_types"]:
            for k in REQUIRED_FIELDS:
                self.assertNotIn(t.get(k), (None, ""), t["code"] + " 缺字段 " + k)

    def test_match_priority_distribution(self):
        dist = appendix_lib.priority_distribution(self.doc)
        self.assertEqual(dist, {1: 23, 2: 22, 3: 12})
        self.assertEqual(sum(dist.values()), 57)


class NegativeGuardTest(unittest.TestCase):
    """反向对照：故意改坏数据时校验必须变红。"""

    def setUp(self):
        import copy
        self.doc = copy.deepcopy(load_dict())
        self.cap = load_capabilities()

    def test_bad_capability_code_is_caught(self):
        self.doc["demand_types"][0]["capability_code"] = "SUP-NOPE-99"
        errors = validate(self.doc, self.cap)
        self.assertTrue(any("不存在于 S1-DD-019" in e for e in errors))

    def test_extra_group_is_caught(self):
        self.doc["groups"].append({"order": 9, "code": "DM-EXTRA", "name": "多余分组",
                                   "description": "反向对照用。"})
        errors = validate(self.doc, self.cap)
        self.assertTrue(any("应严格等于工单列出的 8 个方向" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
