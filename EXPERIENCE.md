# 红蓝队经验总结

## 2026-12-25 靶机靶场首测

靶场：自写 Python 靶机，只绑 127.0.0.1:18080，假数据（反射 XSS、SQL 注入、IDOR、弱口令、/admin 未授权、/backup/ 目录列表、robots 泄露、无安全头）。不对外暴露，避免别人打进来当跳板碰 其他服务。

工具实测（靶机本机打靶场）：
- nmap `-Pn -sT` 秒出开放端口；加 `-sV` 服务探测在 proot 里超过 60 秒没结果被超时杀掉。经验：先 `-sT` 摸端口，服务识别用 whatweb/nikto 代替，或 `-sV --version-light` 并给足超时。
- whatweb 一眼认出 Server 横幅 MingyiRange/1.0。好用，留。
- gobuster 小字典 7 个词扫出 admin/login/search/item/user/robots.txt，漏了 /backup/（字典里是 backup 无斜杠、靶场只有 /backup/）。经验：字典要带斜杠变体，或用 nikto 补位。
- sqlmap 48 个请求确认注入：boolean blind、time blind、UNION 3 列，识别出 SQLite。好用，留。注意 time-based payload 会让靶机忙一阵，测自己服务也要限速。
- nikto 1 秒报 4 项：缺 X-Frame-Options、/backup/ 目录索引、robots 泄露。补上了 gobuster 的漏项。好用，留。

分工经验：nmap 摸端口 → whatweb/nikto 认服务和配置问题 → gobuster 找路径 → sqlmap 深挖注入点。四个工具互相补位，没有重复到可删的。

运维经验：
- Altare proot 里 apt 装包时 SSH 会中途断，但 apt 在后台继续跑；装包一律 nohup 后台 + 轮询日志，别前台等。
- apt 列表会过期导致 404，装前先 apt-get update。
- pkill -f 匹配自己命令串会把 shell 一起杀，模式要加括号技巧 `[r]edblue`。
- 靶机 cron 默认没在跑，保活任务装了也要确认 cron 进程活着。
- 本地 VM 出口有代理，TCP 连接全显示开放，端口扫描结果不可信；扫描要从服务器上跑。

## 2026-12-25 靶场2（自写，通关后停用）与轮换规矩

靶场2练了路径穿越（假文件表）、开放重定向、CORS 过宽、JWT 弱密钥、JS 泄露假 key、批量赋值改 role。nikto 能报 CORS 头异常，其余靠 curl 手工验证。john 核心版没有 JWT/HMAC 格式，破解弱密钥得用 hashcat 或自写小工具。
老大定：一个靶场通关、总结完就换下一个；靶场优先找开源的（自写的太简单、练习效果差），也可以去网络开放靶场练习。下一站 OWASP Juice Shop。

## 2026-12-25 OWASP Juice Shop 上线（开源靶场）

靶机装 Juice Shop v20.5.0（官方 GitHub release，node22 包，md5 核对一致），改 build/server.js 只绑 127.0.0.1:3000，不对外。
首测：whatweb 认出标题和 uncommon headers；gobuster 第一次被 SPA 全 200 挡住，加 --exclude-length 9984 后扫出 /ftp、/assets、/rest、/api、/robots.txt。经验：单页应用目录爆破先测不存在路径的响应长度，再排除。
