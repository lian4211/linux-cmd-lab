# linux-cmd-lab

按《Linux 基本命令》课程课件口径（**CentOS 7，PPT 第 2 章，共 176 页**）执行基础命令实操、生成执行报告，或检索命令语法、选项、示例与对应页码的 Agent Skill。

适配 **WorkBuddy / Claude Code / 其他兼容 `SKILL.md` 的 Agent**。两条工作流共用同一份手册：

1. **命令查询与练习题作答**：先检索手册再作答，按课件口径给出可直接复制的命令，标注 `依据：PPT第X页`；手册未收录时明确回答「PPT 未涉及」，不编造写法。
2. **CentOS 7 远程实操并出报告**：环境预检 → EOL yum 源修复 → 非交互命令替代 → 逐题执行与回读核对 → 按固定模板输出 Markdown 执行报告。

## 目录结构

```text
linux-cmd-lab/
├── SKILL.md                                # 技能入口：硬规则、工作流 A/B、报告模板、坑位清单
├── references/
│   ├── linux_commands_agent.md             # 权威手册：55 个命令条目 + 53 行场景速查 + 页码对照
│   ├── centos7_runbook.md                  # 远程实操 Runbook：yum 修复、装包、非交互替代表、验证清单
│   └── execution_report_sample.md          # 报告范本：CentOS 7 实跑 20 题的完整执行报告（已脱敏）
├── scripts/
│   ├── linux_lookup.py                     # 零依赖检索脚本：list / find / pages / build
│   └── linux_commands_index.json           # 与手册对应的结构化索引
└── tests/test_skill.py                     # 索引一致性、CLI 与脱敏测试
```

## 安装

仓库根目录就是技能目录（`SKILL.md` 位于根部）。若目标路径已有同名技能，先备份旧目录再替换。

### WorkBuddy

Windows PowerShell（用户级）：

```powershell
git clone https://github.com/lian4211/linux-cmd-lab.git "$HOME\.workbuddy\skills\linux-cmd-lab"
```

Linux / macOS：

```bash
git clone https://github.com/lian4211/linux-cmd-lab.git ~/.workbuddy/skills/linux-cmd-lab
```

### Claude Code

```bash
git clone https://github.com/lian4211/linux-cmd-lab.git ~/.claude/skills/linux-cmd-lab
```

## 直接调用检索脚本

脚本只使用 Python 标准库（Python 3.8+）：

```bash
# 列出全部 55 个命令条目及页码
python scripts/linux_lookup.py list

# 按命令名或中文场景检索；加 --json 返回结构化 JSON
python scripts/linux_lookup.py find rm
python scripts/linux_lookup.py find 权限 --json
python scripts/linux_lookup.py find unzip --json

# 反查某页或页码区间涉及的命令
python scripts/linux_lookup.py pages 60-62

# 修改手册后重建索引
python scripts/linux_lookup.py build
```

也可以直接在对话中让 Agent 使用：

- 「按《Linux 基本命令》PPT 口径回答 `grep` 选项，标上页码。」
- 「在 CentOS 7 实验 VM 上跑这 20 道命令实操题，交互命令做非交互处理，最后按范本出报告。」
- 「PPT 第 60 到 62 页讲了哪些命令？」

## 实测覆盖的坑位

- CentOS 7 EOL 导致默认 yum 源失效：切 vault 归档源、禁用 `fastestmirror`，只装 `redhat-lsb-core`。
- 无 TTY 远程通道：`vi` → `printf/base64`/`sed -i`，`tail -f` → `timeout -s INT 3 tail -f`，`more/less` 接 `| head`，`top` → `top -b -n 1`。
- 反直觉结果属正常：`which cd` 无输出且返回 1、`rmdir` 非空目录报错、纯注释配置 `grep -v '#'` 为 0 行。
- 系统态操作收尾：`hostname` 验证后改回原值，`history -c` 前先落盘存证，`rm -rf` 只指向题目创建的目录。

## 开发与验证

修改 `references/linux_commands_agent.md` 后执行 `python scripts/linux_lookup.py build` 更新索引，再运行测试：

```bash
python -m unittest discover -s tests -v
```

测试会核对 JSON 索引与手册内容一致、检索/页码反查 CLI 输出正确、报告已脱敏且不含旧版路径。GitHub Actions 在每次 push / PR 上自动执行。

## 脱敏与版权说明

- 范本报告与 Runbook 只保留 Linux 命令、输出摘要与验证结论；公网 IP、端口、中转链路、私人主机名与精确执行时间均已移除，不残留真实环境标识。
- 手册整理自《02Linux基本命令.pptx》（张家口学院 邢彪，第2章，共 176 页）。本仓库**不分发 PPT 原文件**。
- MIT License 适用于本仓库的原创脚本、测试与技能工作流编排；原课程课件的权利归原权利人所有。CentOS 7 已 EOL，相关换源步骤仅供隔离实验机使用。

## License

MIT（及上述第三方内容声明），详见 [LICENSE](LICENSE) 与 [NOTICE.md](NOTICE.md)。
