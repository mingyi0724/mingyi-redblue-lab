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
## 2026-12-25 Juice Shop 每日练习 Day1（1→18/118）

打法：靶机本机 curl/python 直连 127.0.0.1:3000，用 /api/Challenges 当记分板（只看名字/类别/已解，不看提示），按类别推进、自己想 payload。
今日过题（17 新）：Security Policy（/.well-known/security.txt）、Confidential Document（/ftp/acquisitions.md）、Password Strength+Login Admin（admin 弱口令）、View Basket（普通用户 token 直接读 /rest/basket/1 IDOR）、Database Schema+User Credentials（搜索 UNION 注入：先 1→10 列试出 10 列，再拖 sqlite_master 和 Users 表）、Login Jim+Bender（登录 SQLi `邮箱'--`）、Forged Feedback（带 captcha 改 UserId=1）、Zero Stars（rating=0）、Manipulate Basket（篮子数量改 -5）、Poison Null Byte+Forgotten Developer/Sales Backup（/ftp/*.bak%2500.md 空字节绕 .md/.pdf 白名单）、Outdated Allowlist（/redirect 白名单内旧域名）、Admin Registration（注册时 role=admin 批量赋值）。
经验：
- 记分板 solved 有延迟，批量打完等几秒再查，不然误判没过（Forged Feedback、User Credentials 都晚一轮才亮）。
- whoami 认 Cookie token=，/api/* 认 Authorization Bearer，两种头别混。
- /ftp/ 目录页 urllib 会 IncompleteRead，curl 正常；列目录用 curl。
- captcha 接口把 answer 直接回在响应里，防自动化形同虚设（待打对应题验证）。
- 反馈 comment 里的 script 被服务端清掉（存空），API-only XSS 往商品 name 塞 script/iframe 都没亮，卡点留明天：换字段/编码绕 sanitizer。
- 前端 main.js 里能 grep 出 administration/score-board/accounting 路由，管理区入口已定位，明天浏览器侧验证 Admin Section。
- 重定向测试别让客户端自动跟随外链（urllib 默认跟），只看状态码。
明天：XSS 类（API-only/DOM/Reflected）+ Admin Section + 安全问题重置密码（Jim/Bender 问题已摸到，答案靠社工线索不在靶场外找）。
