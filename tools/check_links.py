#!/usr/bin/env python3
"""校验 Markdown 内链、图片、锚点、表格与首页可达性。

用法：
    python tools/check_links.py

退出码：0 = 全部通过，1 = 存在失效链接。
"""

import os
import re
import sys
import unicodedata
import urllib.parse
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# 显式 HTML 锚点
EXPLICIT = re.compile(r'<a id="([^"]+)"></a>')
# 标题派生的兜底 slug（近似 GitHub 规则）
HEADING = re.compile(r"^#{1,6}\s+(.*)$", re.M)
LINK = re.compile(r'\[[^\]]*\]\(([^)\s]+)\)|<(?:img|source)\b[^>]*?\bsrc(?:set)?="([^"]+)"')
FENCE = re.compile(r"^```[^\n]*\n.*?^```\s*$", re.M | re.S)


def slug(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[`*_]", "", text)
    # GitHub 会保留 ⚠️ 中的变体选择符等组合标记。
    text = "".join(c for c in text if c.isalnum() or c in "- " or unicodedata.category(c).startswith("M"))
    return text.replace(" ", "-")


def ids_of(path: str, cache: dict) -> set:
    if path not in cache:
        with open(path, encoding="utf-8") as file:
            text = FENCE.sub("", file.read())
        found = set(EXPLICIT.findall(text))
        found |= {slug(m) for m in HEADING.findall(text)}
        cache[path] = found
    return cache[path]


def check_tables(text, name, problems):
    """本手册的表格统一使用首尾竖线；逐行检查列数。"""
    columns = None
    for number, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|"):
            columns = None
            continue
        fields = re.split(r"(?<!\\)\|", line.strip())[1:-1]
        if columns is None:
            columns = len(fields)
        if not line.rstrip().endswith("|") or len(fields) != columns:
            problems.append((name, f"第 {number} 行", "表格列数与首行不一致"))


def main() -> int:
    cache: dict = {}
    problems: list = []
    checked = 0
    pages = set()
    links = defaultdict(set)

    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", ".venv", "venv", "zhimg"}]
        for name in filenames:
            if not name.endswith(".md"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as file:
                text = FENCE.sub("", file.read())
            # 旧书签提示页只供外部链接访问，不应出现在新版目录。
            if "已迁移" not in text.split("\n", 1)[0]:
                pages.add(path)
            check_tables(text, os.path.relpath(path, ROOT), problems)
            for m in LINK.finditer(text):
                link = m.group(1) or m.group(2)
                if link.startswith(("http://", "https://", "mailto:")):
                    continue
                checked += 1
                target, _, fragment = link.partition("#")
                if target:
                    resolved = os.path.normpath(
                        os.path.join(dirpath, urllib.parse.unquote(target))
                    )
                    if not os.path.exists(resolved):
                        problems.append(
                            (os.path.relpath(path, ROOT), link, "文件不存在")
                        )
                        continue
                else:
                    resolved = path
                if resolved.endswith(".md"):
                    links[path].add(resolved)
                if fragment:
                    if urllib.parse.unquote(fragment) not in ids_of(resolved, cache):
                        problems.append(
                            (os.path.relpath(path, ROOT), link, "锚点不存在")
                        )

    reachable = set()
    pending = [os.path.join(ROOT, "README.md")]
    while pending:
        current = pending.pop()
        if current not in reachable:
            reachable.add(current)
            pending.extend(links[current] - reachable)
    for path in sorted(pages - reachable):
        problems.append((os.path.relpath(path, ROOT), "README.md", "首页无法到达"))
    print("内链与图片：%d 条；正文与导航：%d 页" % (checked, len(pages)))
    if problems:
        print("发现问题：%d 条" % len(problems))
        for where, link, reason in problems:
            print("  %s | %s | %s" % (where, link, reason))
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
