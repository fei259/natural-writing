"""检查技能目录并提取无评审信息的试题。只用 Python 3 标准库。"""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\]\(([^)\s]+)\)")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_links():
    main = ROOT / "SKILL.md"
    body = main.read_text(encoding="utf-8-sig")
    require(len(body.splitlines()) <= 500, "SKILL.md 超过 500 行，请移出场景细节并写明何时读。")
    used = set()
    for path in [main, *sorted((ROOT / "references").glob("*.md"))]:
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            for target in LINK.findall(line):
                if target.startswith(("https://", "http://", "#")):
                    continue
                where = f"{path.name}:{number} {target}"
                require(path == main, f"{where} 是二次引用，请将阅读条件和路径放回 SKILL.md。")
                local = (ROOT / target.partition("#")[0]).resolve()
                require(ROOT in local.parents and local.is_file(), f"{where} 无效，请修正路径或恢复文件。")
                used.add(local)
    for folder in ("references", "scripts", "evals"):
        for path in (ROOT / folder).iterdir():
            if path.is_file() and path.suffix in {".md", ".json", ".py"}:
                require(path in used, f"{path.name} 未从 SKILL.md 直达，请写明何时使用或移出。")


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def read_bank():
    bank = json.loads((ROOT / "evals/cases.json").read_text(encoding="utf-8-sig"))
    require(isinstance(bank, dict) and bank.get("skill_name") == "natural-writing",
            "请核对 cases.json 的 skill_name。")
    cases, triggers = {}, {}
    for category in ("cases", "trigger_cases"):
        require(isinstance(bank.get(category), list) and bank[category], f"{category} 应为非空列表。")
    for i, case in enumerate(bank["cases"], 1):
        require(isinstance(case, dict), f"第 {i} 题应为对象。")
        key = case.get("id")
        require(nonempty(key) and key not in cases, f"第 {i} 题的 id 缺失或重复，请设唯一 id。")
        require(nonempty(case.get("request")) and isinstance(case.get("input"), str),
                f"{key} 需有 request 和字符串 input，没有附加材料时用空字符串。")
        checks = case.get("checks")
        require(isinstance(checks, list) and checks and all(map(nonempty, checks)),
                f"{key} 缺少有效 checks，请写清可观察的评审依据。")
        if "requires_files" in case:
            require(nonempty(case["requires_files"]), f"{key} 需列明实测所需文件。")
        cases[key] = case
    for i, item in enumerate(bank["trigger_cases"], 1):
        require(isinstance(item, dict), f"触发题 {i} 应为对象。")
        query = item.get("query")
        require(nonempty(query) and query.strip() not in triggers, f"触发题 {i} 为空或重复，请核对 query。")
        require(isinstance(item.get("should_trigger"), bool), f"触发题 {i} 应标 true 或 false。")
        triggers[query.strip()] = item["should_trigger"]
    return cases, triggers


def main():
    parser = argparse.ArgumentParser(description="不传参数时检查结构，不执行模型或修改文件。")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--list", action="store_true", help="列出行为题 ID 和实测所需材料")
    group.add_argument("--case", nargs="+", metavar="ID", help="按指定顺序只输出 request 和 input")
    group.add_argument("--triggers", action="store_true", help="只输出触发题原文，隐藏标签")
    args = parser.parse_args()
    check_links()
    cases, triggers = read_bank()
    if args.list:
        for key, case in cases.items():
            print(key, case.get("requires_files", "可直接试写"), sep="\t")
    elif args.case:
        output = []
        for key in args.case:
            require(key in cases, f"没有题目 {key}，用 --list 查看可用 ID。")
            task = cases[key]
            if "requires_files" in task:
                print(f"{key} 需另附 {task['requires_files']}。缺件时只能评审方案。", file=sys.stderr)
            output.append({k: task[k] for k in ("request", "input")})
        print(json.dumps(output, ensure_ascii=False, indent=2))
    elif args.triggers:
        print(json.dumps(list(triggers), ensure_ascii=False, indent=2))
    else:
        n = sum("requires_files" in task for task in cases.values())
        print(f"结构通过。行为题 {len(cases)} 道，其中 {n} 道需另附文件。触发题 {len(triggers)} 道。未运行行为或触发测试。")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"检查未通过，请修复后重跑。{error}")
