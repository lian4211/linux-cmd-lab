---
name: linux-cmd-lab
description: 按《Linux 基本命令》课件口径（CentOS 7，PPT 第2章）执行 Linux 基础命令实操题并产出执行报告，或查询命令的语法、选项、示例与对应 PPT 页码。当用户要求做/批改 Linux 基本命令练习题（目录文件操作 mkdir/cp/mv/rm、权限 chmod/chown/chgrp/umask、文本 cat/head/tail/grep/sort/uniq/tr/paste、打包 tar/zip/gzip/bzip2、磁盘 df/du/fdisk、查找 find/which/whereis/ln、系统信息 hostname/uname/date/who/id/top/history 等）、在 CentOS 7 远程机上跑实验并写执行报告、或问"这个命令课件里怎么讲/有哪些选项/在第几页"时使用。口径以手册为准，不引入手册之外的写法。
agent_created: true
---

# Linux 基本命令实验台（课件口径）

## 用途

两条线，共用同一份权威手册（《02Linux基本命令.pptx》第2章，张家口学院 邢彪，176 页）：

1. **查询 / 作答**：给命令写法、选项含义、典型示例、依据页码；按课件口径答练习题。
2. **远程实操**：在 CentOS 7 目标机上真跑一套命令实操题，按固定格式产出执行报告。

## 硬规则（不可违反）

1. **先查手册再输出**：拿到问题先检索手册定位条目，再对照语法/选项/参数组织答案，不得凭记忆写。
2. **口径锁定**：命令拼写、选项字母、选项含义、参数顺序照抄手册（= PPT 口径）；手册没写的写法不引入、不替换成"更常见"的网络写法。
3. **答案可直接复制**：每条命令单独成行放进代码块，按执行顺序编号；多题按题号分段。
4. **标注依据**：每条答案后附 `依据：PPT第X页`（页码取手册条目标题括号内的页码范围）。
5. **查不到就明说**：手册未收录的写"PPT 未涉及"，不编造命令或选项。
6. **大小写敏感**：Linux 命令与选项区分大小写；手册里选项均为小写，除非条目内明确大写（如 `-R`、`-S`、`-L`）。
7. **路径按题替换**：手册示例中的 `/home`、`file1`、`folder1` 是教学固定写法，作答时替换成题目给的路径，结构保持一致。
8. **最小信息记录**：报告只保留 Linux 命令与验证结果；不写入公网 IP/端口、中转链路、口令、私钥、令牌、私人主机名、本机用户路径或精确执行时间；系统级变更先备份，破坏性命令限定在实验目录。

## 资源

| 文件 | 用途 |
|---|---|
| `references/linux_commands_agent.md` | 手册全文：55 个命令条目 + 53 行场景速查 + 页码对照。一切口径以它为准 |
| `scripts/linux_lookup.py` | 检索手册：`list` / `find <词>` / `pages <范围>` / `build`（索引 `scripts/linux_commands_index.json`） |
| `references/centos7_runbook.md` | 远程实操 runbook：yum 修复、装包、非交互替代表、题目→验证点清单 |
| `references/execution_report_sample.md` | 报告范本（CentOS 7 实跑 20 题的完整执行报告） |

## 工作流 A：命令查询 / 练习题作答

1. 取题干关键词（场景词或命令名），在技能目录执行：
   `python scripts/linux_lookup.py find <关键词>`（加 `--json` 取结构化结果）。
2. 命中"场景速查"行 → 用命令名再 `find` 精确条目；未命中场景但命中命令同样处理。
3. 直接读 `references/linux_commands_agent.md` 对应段落核对：功能、语法、选项表、参数、PPT 示例。
4. 输出答案：编号步骤 + 代码块 + `依据：PPT第X页`；涉及注意事项（如删除目录需 `-r`、rmdir 只能删空目录）一并点出。
5. 无命中 → 输出"PPT 未涉及"，不得补写手册外内容。

## 工作流 B：CentOS 7 远程实操并出报告

1. **确认临时连接方式**：运行时向用户获取本次实验所需的临时连接信息（优先复用已建立的安全会话；不要把口令、私钥或完整连接串写入报告或落盘脚本）。只记录发行版与用户身份。
2. **环境预检**（先看 `references/centos7_runbook.md` 第 1-2 节）：
   - `cat /etc/centos-release; hostname; whoami; uname -r`；CentOS 7 已 EOL，`yum` 默认源大概率 404，先按 runbook 切阿里云 vault 源并备份 `/etc/yum.repos.d`。
   - 预装清单：`tree zip unzip bzip2 finger redhat-lsb-core`（只装 core，`redhat-lsb` 是巨型元包）。
3. **非交互替代**：交互式命令一律换非交互外壳，题目要求的命令本体不变（见 runbook 第 3 节表）。替代项写进报告"环境说明"。
4. **逐题执行**：
   - 先建题意数据；文档未给样例数据的自拟，并在报告中标注"自拟"。
   - 执行后立刻回读验证（`ls -l`、`cat -n`、`tar -tf`、`tree`、`stat` 看 inode/链接数、`wc -l`、`find | wc -l`），把关键数值记下来。
   - 破坏性/系统态操作：`hostname` 改完必须改回原名；`history -c` 前先落盘存证；`rm -rf` 只指向题目建的目录。
5. **收尾核对**：逐题确认产物存在 → 全部通过写 ✅；有任何偏离如实在题后注明。不虚构没跑过的输出。
6. **写报告**：照下面的结构落盘为 md（文件命名 `<章节名>_实操执行报告.md`），交付给用户。

### 执行报告结构（与范本一致）

```markdown
# 第N章 <章名> · 实操练习执行报告（CentOS 7）

- 执行环境：<发行版全称>，<用户>，隔离实验虚拟机
- 原始文档：`<题目文档名>`

## 环境说明（做题前必要的处理）

1. **<处理项>**：原因 + 做了什么 + 备份位置。
2. ...

## 各题结果

### 第1题 <题干简述> ✅

- 关键命令：`...`；关键输出：`...`。
- 验证：<回读方式与看到的事实>。

（逐题一节，命令用反引号内联，不贴大段原始输出）

## 结论

<N 行>：题数、全部执行状态、替代项清单与一致性说明。
```

## 反直觉坑位（实测结论，遇到别当成失败）

- `which cd` **无输出且返回 1**：`cd` 是 shell 内置命令，属正常现象。
- `rmdir` 非空目录**报错是预期**，用来与 `rm -rf` 对比。
- `more` / `less` / `top` 在非交互终端（无 TTY）下行为不同：`more`/`less` 直接整篇输出需接 `| head -N`；`top` 必须 `top -b -n 1`。
- `vi` 在无 TTY 的 Agent 通道里不可用：用 `printf '%s\n' ... > file` / `base64 -d` 写入，`sed -i` 删改行，报告里注明"vi 交互用 printf 等效"。
- `tail -f` 永不退出：用 `timeout -s INT 3 tail -f <file>` 模拟 Ctrl+C。
- `grep -v '#'` 在纯注释的 `/etc/sysctl.conf` 上结果可以是 **0 行**，如实写 0，不造数据。
- `hostname` 修改是临时的且影响全局：验证后改回原主机名。
- CentOS 7 yum 报 `Cannot find a valid baseurl for repo: base/7/x86_64` = EOL 源失效，不是网络问题；切 vault 源并按 runbook 禁用 `fastestmirror` 插件（否则卡死）。
- `more -5`、`head -c 50`、`tail -c -50` 这类写法是手册/PPT 原样，照抄不改成 `-n`/`-c`。
