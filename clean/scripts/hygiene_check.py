"""S1-DD-020 · 交付卫生检查。

扫描仓库文本文件是否含平台密钥、账号、本机地址、裸 IP、超长十六进制串与占位词。
不扫描二进制（xlsx）与缓存目录。退出码 0 表示无风险项，4 表示存在风险项。
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SKIP_DIRS = {"__pycache__", ".git", "node_modules", ".venv"} 
TEXT_SUFFIXES = {".md", ".py", ".json", ".csv", ".txt", ".yaml", ".yml", ".toml"} 

# 触发词用拼接构造，避免脚本自身源码被自己的规则误报。
PATTERNS = [
    ("平台密钥前缀", re.compile("cph" + "_" + r"[0-9a-f]{8,}")),
    ("GitHub 令牌", re.compile(r"gh[pousr]_[A-Za-z0-9]{8,}")),
    ("Bearer 头", re.compile("Author" + "ization" + r"\s*:\s*Bearer", re.IGNORECASE)),
    ("本机回环地址", re.compile("127" + r"\.0\.0\.1|local" + "host", re.IGNORECASE)),
    ("裸 IPv4 地址", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("40 位十六进制串", re.compile(r"\b[0-9a-f]{40}\b")),
    ("占位标记词", re.compile("lorem" + r"\s+ipsum|TO" + "DO:|FIX" + "ME|xx" + "xx", re.IGNORECASE)),
]


def iter_files():
    for p in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES:
            yield p


def main() -> int:
    hits = []
    for p in iter_files():
        rel = p.relative_to(ROOT).as_posix()
        try:
            text = p.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            for label, pat in PATTERNS:
                m = pat.search(line)
                if m:
                    # 版本号等短点分数字不算 IP：裸 IP 需像地址，此处已用 4 段点分
                    hits.append(rel + ":" + str(lineno) + " [" + label + "] " + m.group(0))

    if hits:
        print("HYGIENE: FAIL (" + str(len(hits)) + ")")
        for h in hits:
            print(" - " + h)
        return 4
    print("HYGIENE: PASS (0 风险项)")
    return 0


if __name__ == "__main__":
    sys.exit(main())