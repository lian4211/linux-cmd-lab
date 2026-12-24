# CentOS 7 远程实操 Runbook

来源：在 CentOS 7.9.2009（root 用户）隔离实验虚拟机上实跑《02Linux基本命令》20 题的踩坑记录。完整逐题结果见 `execution_report_sample.md`。

## 1. 预检（5 条命令定环境）

```bash
cat /etc/centos-release; hostname; whoami; uname -r; date '+%F %T'
df -hT | head -5; free -m | head -3
ls /etc/yum.repos.d/
```

## 2. yum 修复（CentOS 7 已 EOL，默认源 404）

症状：`Cannot find a valid baseurl for repo: base/7/x86_64`；或 yum 卡死无输出（fastestmirror 插件选源超时）。

处理（全套先备份再动）：

```bash
cp -a /etc/yum.repos.d /etc/yum.repos.d.bak          # 备份
mkdir -p /etc/yum.repos.d/off
mv /etc/yum.repos.d/CentOS-*.repo /etc/yum.repos.d/off/   # 其余 repo 挪走，只留一个源
cat > /etc/yum.repos.d/CentOS-Base.repo <<'EOF'
[base]
name=CentOS-7.9.2009 - Base - aliyun vault
baseurl=http://mirrors.aliyun.com/centos-vault/7.9.2009/os/$basearch/
gpgcheck=0
enabled=1

[updates]
name=CentOS-7.9.2009 - Updates - aliyun vault
baseurl=http://mirrors.aliyun.com/centos-vault/7.9.2009/updates/$basearch/
gpgcheck=0
enabled=1

[extras]
name=CentOS-7.9.2009 - Extras - aliyun vault
baseurl=http://mirrors.aliyun.com/centos-vault/7.9.2009/extras/$basearch/
gpgcheck=0
enabled=1
EOF

# 之后所有 yum 命令统一带参数，绕开 fastestmirror 卡死：
yum --disableplugin=fastestmirror clean all
yum --disableplugin=fastestmirror makecache
```

回滚：`rm -rf /etc/yum.repos.d && mv /etc/yum.repos.d.bak /etc/yum.repos.d`

## 3. 装包（题目涉及的工具）

```bash
yum -y --disableplugin=fastestmirror install tree zip unzip bzip2 finger redhat-lsb-core
```

- `lsb_release` 由 `redhat-lsb-core` 提供；**不要**装元包 `redhat-lsb`（会拖进桌面依赖）。
- 验证：`rpm -q tree zip unzip bzip2 finger redhat-lsb-core; lsb_release -a`。
- 报告里记 `wc -l /var/log/yum.log` 证明装了什么。

## 4. 非交互替代表（Agent 通道无 TTY，交互命令必须换壳）

| 题目要求的命令 | 替代写法 | 说明 |
|---|---|---|
| `vi file` 写入/编辑 | `printf '%s\n' '内容' > file`；多行用 `cat > file <<'EOF'`；改行用 `sed -i '1d' file` / `sed -i 's/old/new/' file`；防引号转义用 `base64 -d > file`；有 `ex` 时 `printf '...\nwq\n' \| ex -s file` | 命令本体仍是文件编辑器，报告注明"vi 交互用 printf 等效" |
| `tail -f file` | `timeout -s INT 3 tail -f file` | 3 秒后发 SIGINT 模拟 Ctrl+C，有输出即算过 |
| `more file` / `more -5 file` | `more -5 file \| head -20` | 非 TTY 下 more 已直接输出，`\| head` 防刷屏 |
| `less file` / `less -N file` | `less -N file \| head -15` | 同上 |
| `top` | `top -b -n 1` | 批处理一次快照；报告注明等价交互 top |
| `rm -i file` | `echo y \| rm -i file` | 管道喂确认 |
| `clear` | `clear` | 无 TTY 可能只是输出转义序列，rc=0 即算过 |
| `history` 里看不到本会话命令 | 每条命令后用 `history -w` 或 `cat ~/.bash_history >> backup` 先落盘；`history -c` 前务必先存 `history 20 > /tmp/xxx` | 报告留档 |
| `passwd` / `fdisk` 交互 | 不在本批 20 题内；`fdisk -l` 是非交互的 | — |

## 5. 破坏性 / 系统态命令守则

- `hostname X` 只改内存中主机名，改完验证立刻恢复（可先 `old=$(hostname)` 暂存，验证后用 `hostname "$old"` 恢复），报告只记“已恢复原值”，不写私人主机名。
- `history -c` 不可逆：先把输出重定向落盘（如 `history 20 > /root/history_proof.txt`），再清。
- `rm -rf` 只指向题目自建目录（如 `/home/compress_test/folder2`、`/home/iot_lab/...`），执行前 `ls -d` 确认路径。
- `rm -rf dir_c` 这类演示：dir_c 必须是自己刚建的。

## 6. 逐题验证清单（做题时对照回读）

| 题目类型 | 必查证据 |
|---|---|
| 目录/文件创建、移动、复制 | `tree -L 2 <dir>` 或 `ls -l` 看到目标路径；cp 目录确认子文件也在 |
| 文档未给样例数据 | 自拟并在报告标"自拟"（如 file6/file7/sensor_log.txt/paste_test 三文件） |
| file 类型识别 | `file <f>` 输出 `empty` → 写入后 `ASCII text` |
| 文本截取/统计 | 命令回显实际值；`wc -l` 等把数字写进报告 |
| 权限/属主/属组 | `ls -l` 看 10 位权限串与 `user group` 两栏 |
| 打包/压缩/解压 | `ls -lh` 看包体大小；`tar -tf` / `unzip -l` 看清单；解到新目录后 `find | wc -l` 对数量 |
| 链接 | `ls -li` 或 `stat` 看 inode 与链接数（硬链接同 inode、计数 2） |
| 查找/统计 | `find ... | wc -l` 记数量；空结果如实写 0 |
| 综合题产物 | `tree <项目目录>` 最终画面贴进报告 |

## 7. 报告收尾自检

- [ ] 头部只记录发行版与用户等必要环境信息；不含公网 IP、端口、中转链路、口令、密钥或私人主机名
- [ ] "环境说明"把每条偏离都写清（源切换、插件禁用、装包、替代项、自拟数据）
- [ ] 每题一节，标题带题号 + 简述 + ✅
- [ ] 数字（行数、大小、inode、文件个数）来自真实回显
- [ ] 结论说明了题数、全部通过、替代项数量
