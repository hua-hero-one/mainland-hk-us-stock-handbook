"""在指定小节插入本地图片。已引用的图片不会重复添加。"""

import argparse
import os
import sys
from pathlib import Path
from urllib.parse import quote


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("article", type=Path, help="目标 Markdown 文件")
    parser.add_argument("image", type=Path, help="本地图片路径")
    parser.add_argument("--heading", required=True, help="包含 ## 的完整标题行")
    parser.add_argument("--alt", required=True, help="图片替代文字")
    args = parser.parse_args()
    article = args.article.resolve()
    image = args.image.resolve()
    if article.suffix != ".md" or not article.is_file() or not image.is_file():
        parser.error("请提供已有的 Markdown 文件和图片")
    text = article.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not args.heading.startswith("#") or lines.count(args.heading) != 1:
        parser.error("请指定唯一的标题行")
    relative = Path(os.path.relpath(image, article.parent)).as_posix()
    target = quote(relative, safe="/-._~")
    if f"]({target})" in text:
        print("已引用，跳过")
        return
    start = lines.index(args.heading) + 1
    lines[start:start] = ["", f"![{args.alt}]({target})"]
    article.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
