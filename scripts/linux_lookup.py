#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检索《Linux 基本命令 Agent 执行手册》（PPT 第2章口径）。

用法（在技能目录内运行，index.json 与本脚本同目录）：
    python scripts/linux_lookup.py list                   # 列出手册收录的全部命令及页码
    python scripts/linux_lookup.py find rm                # 查命令条目（输出原始 markdown，含选项表/示例）
    python scripts/linux_lookup.py find 权限              # 按关键词查场景/标题/说明
    python scripts/linux_lookup.py find unzip --json      # 以 JSON 输出
    python scripts/linux_lookup.py pages 60-62            # 反查某页涉及的命令
    python scripts/linux_lookup.py build                  # 从 references/linux_commands_agent.md 重建 json 索引
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF_MD = HERE.parent / "references" / "linux_commands_agent.md"
INDEX_JSON = HERE / "linux_commands_index.json"

HEAD_RE = re.compile(r"^(#{2,4})\s+(\d+(?:\.\d+)*)\s+(.+?)\s*$")
SCENARIO_ROW_RE = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(P[\d,\-]+)\s*\|$")


def _split_heading(body: str):
    """'mkdir —— 创建目录（P8-9）' -> (['mkdir'], '创建目录', 'P8-9')"""
    m = re.search(r"[（(](P[^）)]*)[）)]\s*$", body)
    page = m.group(1) if m else ""
    if m:
        body = body[: m.start()].strip()
    if "——" in body:
        names, title = body.split("——", 1)
        names = [n.strip() for n in names.replace("/", " ").split() if n.strip()]
        title = title.strip()
    else:
        names, title = [], body.strip()
    return names, title, page


def parse_markdown(text: str):
    lines = text.splitlines()
    commands = {}
    scenarios = []
    in_scenario = False
    chapters = {}
    cur = None
    buf = []
    cur_chapter = ""

    def flush():
        nonlocal cur, buf
        if cur is not None:
            cur["raw"] = "\n".join(buf).strip("\n")
            commands[cur["key"]] = cur
        cur, buf = None, []

    for line in lines:
        if line.startswith("# 第"):
            cur_chapter = line.lstrip("# ").strip()
        if "| 任务场景 | 命令 | PPT页 |" in line:
            in_scenario = True
            continue
        if in_scenario:
            if line.startswith("|"):
                if not set(line) <= set("|-: "):
                    sm = SCENARIO_ROW_RE.match(line)
                    if sm:
                        scenarios.append({
                            "task": sm.group(1),
                            "commands": sm.group(2).replace("`", ""),
                            "pages": sm.group(3),
                        })
            else:
                in_scenario = False

        hm = HEAD_RE.match(line)
        if hm:
            flush()
            names, title, page = _split_heading(hm.group(3))
            if names:
                syntax = ""
                func = ""
                cur = {
                    "key": names[0],
                    "names": names,
                    "title": title,
                    "pages": page,
                    "chapter": cur_chapter,
                    "function": "",
                    "syntax": "",
                }
                buf = [line]
            continue
        if cur is not None:
            buf.append(line)
    flush()

    # 二次抽取 功能 / 语法
    for key, c in commands.items():
        raw = c["raw"]
        fm = re.search(r"\*\*功能\*\*[:：]\s*(.+)", raw)
        sm = re.search(r"\*\*语法\*\*[:：]\s*(.+)", raw)
        c["function"] = fm.group(1).strip() if fm else ""
        c["syntax"] = sm.group(1).strip().strip("`") if sm else ""

    return {"commands": commands, "scenarios": scenarios}


def build():
    data = parse_markdown(REF_MD.read_text(encoding="utf-8"))
    data["source"] = "references/linux_commands_agent.md"
    INDEX_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"indexed {len(data['commands'])} commands, {len(data['scenarios'])} scenarios -> {INDEX_JSON.name}")
    return data


def load():
    if not INDEX_JSON.exists():
        return build()
    return json.loads(INDEX_JSON.read_text(encoding="utf-8"))


def find(kw: str, as_json: bool = False):
    data = load()
    hits = []
    k = kw.lower()
    sc_hits = [s for s in data["scenarios"] if k in s["task"].lower() or k in s["commands"].lower()]
    sc_names = set()
    for s in sc_hits:
        sc_names.update(re.findall(r"[a-z][\w.-]*", s["commands"].lower()))

    def rank(c):
        names = [n.lower() for n in c["names"]]
        if k in names:
            return 0
        if sc_names & set(names):
            return 1
        if k in (c["title"] + " " + c["function"] + " " + c["syntax"]).lower():
            return 2
        return 3

    for c in data["commands"].values():
        blob = " ".join([c["key"], " ".join(c["names"]), c["title"], c["function"], c["syntax"]]).lower()
        if any(n.lower() == k for n in c["names"]) or k in blob or k in c["raw"].lower():
            hits.append(c)
    # 精确名字 > 场景命中 > 标题/说明命中 > 仅正文命中；同级按页码先后
    hits.sort(key=lambda c: (rank(c), c["key"]))
    if as_json:
        print(json.dumps({"commands": hits[:1] if (len(hits) == 1 or rank(hits[0]) == 0) else hits[:3],
                          "scenarios": sc_hits}, ensure_ascii=False, indent=1))
        return
    if sc_hits:
        print("== 场景速查命中的行 ==")
        for s in sc_hits:
            print(f"- {s['task']} -> {s['commands']} ({s['pages']})")
        print()
    if not hits:
        print(f"手册中未收录与「{kw}」匹配的条目。按规则应回答：PPT 未涉及，不得编造。")
        return
    shown = hits[:1] if rank(hits[0]) == 0 else [h for h in hits if rank(h) < 3][:3] or hits[:1]
    for c in shown:
        print(c["raw"].strip().rstrip("-").rstrip())
        print("\n---\n")


def cmd_list():
    data = load()
    for c in data["commands"].values():
        alias = (" / ".join(c["names"])) if len(c["names"]) > 1 else c["key"]
        print(f"{alias:<22} {c['pages']:<10} {c['title']}")


def cmd_pages(spec: str):
    data = load()
    m = re.match(r"^P?(\d+)(?:\s*-\s*P?(\d+))?$", spec.strip())
    if not m:
        print("页码格式示例：60 或 60-62")
        return
    lo = int(m.group(1))
    hi = int(m.group(2) or lo)
    for c in data["commands"].values():
        pm = re.search(r"P(\d+)(?:-(\d+))?", c["pages"])
        if not pm:
            continue
        a, b = int(pm.group(1)), int(pm.group(2) or pm.group(1))
        if lo <= b and a <= hi:
            print(f"{c['pages']:<10} {' / '.join(c['names']):<20} {c['title']}")


def main():
    args = [a for a in sys.argv[1:]]
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    op = args[0]
    if op == "build":
        build()
    elif op == "list":
        cmd_list()
    elif op == "find" and len(args) > 1:
        find(" ".join(args[1:]), as_json)
    elif op == "pages" and len(args) > 1:
        cmd_pages(args[1])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
