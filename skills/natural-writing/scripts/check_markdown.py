"""只润色 Markdown 正文时，对比两份文件中受保护的对象。只读，不替换原文。"""
import argparse
from collections import Counter
from pathlib import Path
import sys

try:
    from markdown_it import MarkdownIt
except ImportError:
    sys.exit("缺少 markdown-it-py。可用已有 Markdown 解析器核对，或手工逐处比较，不可将跳过当成通过。")


def inventory(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
    objects = Counter()
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                objects["文档头", "".join(lines[:i + 1]).rstrip("\n")] += 1
                lines = lines[i + 1:]
                break
    for token in MarkdownIt("commonmark").enable("table").parse("".join(lines)):
        if token.type in ("fence", "code_block"):
            objects["代码块", (token.info.strip(), token.content)] += 1
        for t in token.children or []:
            if t.type == "code_inline":
                objects["行内代码", t.content] += 1
            elif t.type in ("link_open", "image"):
                name, key = ("链接", "href") if t.type == "link_open" else ("图片", "src")
                objects[name, t.attrGet(key)] += 1
    return objects


def main():
    parser = argparse.ArgumentParser(description="比较 Markdown 文档头、行内代码、代码块和链接目标的内容与数量。")
    parser.add_argument("before", type=Path, help="原稿")
    parser.add_argument("after", type=Path, help="改稿")
    args = parser.parse_args()
    if args.before.resolve() == args.after.resolve():
        parser.error("请分别提供原稿和改稿，不能与自身比较。")
    before, after = inventory(args.before), inventory(args.after)
    if before == after:
        print("已核对 Markdown 文档头、代码和链接目标的内容与数量。仍需检查位置、标题锚点与语义。")
        return
    for action, changes in (("减少", before - after), ("增加", after - before)):
        for (kind, value), count in changes.items():
            print(f"{kind}{action} {count} 处，{repr(value)[:85]}", file=sys.stderr)
    sys.exit("请对照原稿恢复超出委托的改动，再次比较。用户要求的变更按实际范围核实。")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, UnicodeError) as error:
        sys.exit(f"请核对两份文件的路径和 UTF-8 编码。{error}")
