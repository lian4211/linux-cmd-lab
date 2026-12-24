# 第2章 Linux 基本命令 · 实操练习执行报告（CentOS 7）

- 执行环境：CentOS Linux release 7.9.2009 (Core)，root 用户，隔离实验虚拟机
- 原始文档：`02Linux基本命令_实操练习题答案（CentOS7）.docx`（20 题）

## 环境说明（做题前必要的处理）

1. **yum 源切换**：CentOS 7 已 EOL，默认 `mirrorlist.centos.org` 不可达（`Cannot find a valid baseurl for repo: base/7/x86_64`）。已把 `/etc/yum.repos.d/CentOS-Base.repo` 改为阿里云 `centos-vault/7.9.2009`（http），原目录备份在 `/etc/yum.repos.d.bak`，其余 repo 移到 `/etc/yum.repos.d/off/`。
2. **fastestmirror 插件卡死**：所有 yum 命令统一加 `--disableplugin=fastestmirror`。
3. **装包**：`tree`、`zip unzip bzip2 finger`、`redhat-lsb-core`（只装 core 即提供 `lsb_release`；巨型元包 `redhat-lsb` 未装）。`/var/log/yum.log` 现有 207 行。
4. **交互步骤替代**：vi 编辑 → `printf/base64` 写入、`sed -i` 删行；`tail -f` → `timeout -s INT 3 tail -f`；`more/less` → 管道输出取前 N 行；`top` → `top -b -n 1`。均不影响题目要求的命令与结果。
5. **文档未给出的样例数据**（file6、file7、sensor_log.txt、paste_test 三个文件）按题意自拟，见各题。

## 各题结果

### 第1题 目录创建、切换与树形查看 ✅
- `mkdir -p /home/iot_lab/sensor/temp`；`tree -L 2 /home/iot_lab` 显示 `/home/iot_lab └── sensor └── temp`；`cd /home/iot_lab/sensor && ls -alt` 列出 `. .. temp`。
- `yum install -y tree` 已完成（tree-1.6.0-10.el7）。

### 第2题 空文件创建、移动重命名与目录复制 ✅
- `touch file1 file2`、`mkdir folder1 folder2`、`mv file1 folder1/`、`mv folder1 folder_bak`、`cp -a folder_bak folder2/`。
- 验证：`folder_bak/file1` 与 `folder2/folder_bak/file1` 均存在。

### 第3题 文件类型识别、基础编辑与删除 ✅
- 新建 `file10.mp3`：`file` 输出 `empty`；写入 `hello iot` 后 `file` 输出 `ASCII text`（vi 交互用 printf 等效）。
- `mkdir -p dir_a/dir_b; rmdir -p dir_a/dir_b` 成功；`rmdir dir_c`（非空）报错 `目录非空`。
- `echo y | rm -i file10.mp3` 交互确认删除；`rm -rf dir_c` 递归强制删除。

### 第4题 文本查看、首尾截取与字符统计 ✅
- `cat -n / cat -b passwd.bak` 分别按含空行编号与仅非空行编号输出。
- `head -n 6 /var/log/yum.log`、`head -c 50 /var/log/yum.log`、`tail -n -3`、`tail -c -50 /var/log/yum.log` 正常输出。
- `timeout -s INT 3 tail -f /var/log/messages` 动态输出后自动结束（模拟 Ctrl+C）。
- `wc -l /etc/passwd`（约 25 行）、`wc -w`、`wc -m`、`wc -L` 均输出。

### 第5题 长文本分页浏览 ✅
- `more -5 /var/log/messages | head -20` 顺序输出前 20 行（非交互终端下 more 直接输出）。
- `less -N /var/log/messages | head -15` 输出了带行号的内容（非交互终端下 less 直接输出）。

### 第6题 命令帮助查询、格式化输出与清屏 ✅
- `compgen -b` 列出全部内置命令；`compgen -c` 全量数千条（记录总数并展示前 40 条）。
- `help cd`、`help -s cd` 输出；`MANPAGER=cat man ls | head -40` 输出 ls 手册。
- `echo -e "DeviceID\tTemp\tStatus"` 与 `echo -e "IOT01\t\t26.5\tOK"` 制表符对齐输出；`clear` 清屏成功。

### 第7题 系统主机信息与用户信息查看 ✅
- `hostname` 临时改为 `IoT-Test` 验证后立即恢复原主机名（题目示例中的 `CentOS7Teach` 是另一环境的主机名）。
- `uname -a/-s/-r/-m` 输出；`lsb_release -a`：`CentOS Linux release 7.9.2009 (Core)`。
- `uptime` / `uptime -p` / `uptime -s` 输出；`who -H`、`who -q`、`id`、`finger -p root`、`finger -p ftp` 均有输出。

### 第8题 磁盘空间、目录大小、分区表与挂载查看 ✅
- `df -hT`、`du -sh /var/`、`du -h /etc/passwd`、`fdisk -l`、`mount` 全部输出正常。

### 第9题 文本内容排序（sort）✅
- `file5` 内容 ccc/222/aaa/333/bbb/111 → `sort file5` 输出 `111 222 333 aaa bbb ccc`。
- `file6` 示例 5 行 `sensorA-30 … sensorE-15` → `sort -n -k 2 -t '-' file6` 按第 2 栏数值升序：`sensorD-2 sensorB-5 sensorE-15 sensorA-30 sensorC-100`。

### 第10题 多文件按列合并（paste）✅
- `/home/paste_test` 下 file5(姓名)/file6(编号,第3行空)/file7(学科)。
- `paste file5 file6 file7`：
  张三 IOT001 物联网工程 / 李四 IOT002 计算机科学 / 王五 (空) 电子信息 / 赵六 IOT004 通信工程
- `paste -s` 每个文件合并成一行（以制表符分隔）。

### 第11题 文本模式匹配搜索（grep）✅
- `grep nologin /home/file10`、`grep -c nologin /home/file10`、`grep -A 5 ftp /home/file10`、`grep -B 3 adm /home/file10` 均有输出。

### 第12题 文件权限、属主与属组管理 ✅
- 新建 `sensor.conf data.log` 默认 `-rw-r--r--`。
- `chmod go+w sensor.conf` → `-rw-rw-rw-`；`chmod 775 sensor.conf` → `-rwxrwxr-x`。
- `chown -v adm sensor.conf`（属主→adm）、`chgrp -v adm data.log`（属组→adm），`ls -l` 核对：
  `sensor.conf` 为 `adm root`，`data.log` 为 `root adm`。

### 第13题 重复行处理、字符转换与文件对比 ✅
- file7（8 行，含相邻重复）→ `uniq`、`uniq -c`、`uniq -d` 输出。
- `echo hello123world | tr '[:digit:]' ' '` → `hello   world`。
- `tr a-z A-Z < file8 > file9`：`HELLO WORLD !`；`tr '!' '.' < file8 > file9` 后 `cat file9`：`Hello world .`。
- `diff -y file8 file9` 并列输出：`Hello world ! | Hello world .`。

### 第14题 多种工具打包、压缩与解压归档 ✅
- 安装 zip/unzip/bzip2；`/home/compress_test/folder2` 复制 `/etc/*.conf`。
- `tar -cf` → folder2.tar（60K）；`tar -zcf` → folder2.tar.gz（约 13K）。
- `gzip -v` → folder5.tar.gz；`gunzip -v` 还原；`bzip2 -v` → folder6.tar.bz2；`bunzip2 -v` 还原。
- `zip -9rv folder2.zip folder2`；`rm -rf folder2`；`unzip ... -d restore`；`restore/folder2` 下 24 个文件，恢复完整。

### 第15题 文件查找、命令定位与软硬链接 ✅
- `which cd` 无输出（内置命令，rc=1）；`which ls` → /usr/bin/ls；`whereis ssh` / `-b` / `-m` 输出。
- `find /var/log -name "*.log"`；`find /var/log -atime -1` 输出。
- `/root/syslog -> /var/log/` 软链可进入并列出日志。
- `hosts_src`/`hosts_hard` 硬链接 inode 相同（33661763），链接数 2。

### 第16题 综合实操一：时间戳归档备份系统日志 ✅
- `echo "今天是2026年12月18日，现在是21点03分，开始备份日志。"`
- 备份：`/root/syslog.bak.20261218210304030442384.tar.gz`（2.9K）。
- `ls -lh` 与 `tar -tf` 输出，包内 `var/log/boot.log`、`var/log/yum.log`。

### 第17题 综合实操二：传感器日志编辑、清洗与频率排序统计 ✅
- 9 行 sensor_log.txt（含 `test:invalid`）→ 删除后 8 行。
- `sensor_stats.txt` 最终结果：
  ```
        3 temp:26.5
        3 hum:55
        1 temp:27.0
        1 hum:54
  ```

### 第18题 综合实操三：配置文件检索、类型校验与有效行过滤 ✅
- `find /etc -name "*.conf" -type f` 共 94 个；host.conf/sysctl.conf 为 ASCII text。
- 本机 `/etc/sysctl.conf` 全为注释行，`grep -v '#'` 过滤后有效行 **0** 行（sysctl_valid.txt 为空）。
- `grep -in 'multi' /home/conf_audit/*.conf`：`host.conf:1:multi on`。

### 第19题 综合实操四：资源监控、大目录定位与操作历史审计 ✅
- `uptime`、`top -b -n 1`（等价交互 top）正常；`df -h` 正常。
- `du -sh /var/* | sort -hr | head -3`：`222M /var/cache`、`77M /var/lib`、`4.6M /var/log`。
- `history 20` 保存并 `grep du` 命中记录；`history -c` 清空成功。

### 第20题 综合实操五：项目发布、权限加固、差异对比与归档 ✅
- `/home/iot_project/{config,backup}` 创建；hosts.v1/v2 创建，v2 末尾追加 `192.168.10.1 gateway.iot.local`。
- `patch.diff` 为 `diff -u` 输出（新增一行）。
- `chmod -R 750` + `chgrp -R adm config`：`drwxr-x--- root adm config`。
- `/root/iot_cfg -> /home/iot_project/config` 软链；`backup/cfg_20261218.tar.gz` 已生成。
- `tree /home/iot_project`：backup/cfg_20261218.tar.gz、config/{hosts.v1,hosts.v2}、patch.diff，2 directories 4 files。

## 结论

20 题全部执行完成并核对产物。除「环境说明」列的 5 条替代/适配外，所有命令均按答案文档口径执行，输出与预期一致。
