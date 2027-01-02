# 红蓝队经验总结

## 2026-12-25 新加坡靶场首测

靶场：自写 Python 靶机，只绑 127.0.0.1:18080，假数据（反射 XSS、SQL 注入、IDOR、弱口令、/admin 未授权、/backup/ 目录列表、robots 泄露、无安全头）。不对外暴露，避免别人打进来当跳板碰 Hermes 和备份记忆。

工具实测（新加坡本机打靶场）：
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
- 新加坡 cron 默认没在跑，保活任务装了也要确认 cron 进程活着。
- 本地 VM 出口有代理，TCP 连接全显示开放，端口扫描结果不可信；扫描要从服务器上跑。

## 2026-12-25 靶场2（自写，通关后停用）与轮换规矩

靶场2练了路径穿越（假文件表）、开放重定向、CORS 过宽、JWT 弱密钥、JS 泄露假 key、批量赋值改 role。nikto 能报 CORS 头异常，其余靠 curl 手工验证。john 核心版没有 JWT/HMAC 格式，破解弱密钥得用 hashcat 或自写小工具。
老大定：一个靶场通关、总结完就换下一个；靶场优先找开源的（自写的太简单、练习效果差），也可以去网络开放靶场练习。下一站 OWASP Juice Shop。

## 2026-12-25 OWASP Juice Shop 上线（开源靶场）

新加坡机装 Juice Shop v20.5.0（官方 GitHub release，node22 包，md5 核对一致），改 build/server.js 只绑 127.0.0.1:3000，不对外。
首测：whatweb 认出标题和 uncommon headers；gobuster 第一次被 SPA 全 200 挡住，加 --exclude-length 9984 后扫出 /ftp、/assets、/rest、/api、/robots.txt。经验：单页应用目录爆破先测不存在路径的响应长度，再排除。

## 2026-12-25 Muse APK UI 静态分析
- 老大QQ发来 Muse.apk.1（69.55MB），QQ下载到 QQfile_recv；ADB拉取太慢只拉17MB被超时，直接上传的 base APK 70MB 完整可用，SHA256 f1b85004…a59。
- 结构：2078文件，8个dex，1887个res文件但资源名已压缩混淆、无layout目录，Jetpack Compose 1.11.2，Kotlin多平台痕迹（concurrentMain/webMain），主Activity com.facebook.aura.main.AuraMainActivity。
- apktool 2.7.0 解resources.arsc失败（新格式），jadx 1.5.7 已装主服务器 /opt/jadx 但整包加载把SSH会话挤断；先用 strings 摸结构：dex里保留415个 *Screen 名字（FeedTabScreen/HatchGoalsTabScreen/HatchIdeasTabScreen/HatchLibraryTabScreen/HatchSettingsScreen等），UI页面清单可由此还原。
- 结论：仿UI走Compose重写+页面清单对照，不扒代码素材；深挖单页再用jadx按类导出，别整包反编译。

## 2026-12-25 Muse APK UI 逆向规格
- 产出 muse-ui/REVERSE-SPEC.md：324条Screen名中真页面约193个、ScreenKey 86个、aura包786条；核心必仿约18页（聊天/五Tab/状态/设置/身份/媒体/空间）。
- 导航证据：AuraTabBarHost+AuraTabRail、HatchHistorySidePanel（Modal/Docked双形态）、类型安全ScreenKey路由、Tab页Modal变体。
- 聊天组件证据齐：HatchMessageBubble参数族、Composer全套、听写双引擎、反应乐观更新、长按菜单宿主、流式状态VM、审批卡Scaffold。
- 设计token：Optimistic字体、VDS主题系统；侧边栏尺寸常量实测（圆角24、行距10、未读点8、按钮44等）；具体色值在混淆常量里未拆，靠截图或单拆AuraColors/AuraDimens补。
- 经验：jadx单类拆逐dex试是唯一可行路（整包爆内存）；侧边栏类4528行rc=3仍出大半。Rust重写推荐Slint（声明式近Compose、安卓原生），富文本卡住退Tauri2。
- REA教训（2026-12-25老大定规矩）：叫装叫用的必须真装真用，不许绕。REA 7.1.0 本体在 ~/workspace/tools/rea，安卓分析还需 jadx-headless-mcp jar（已下到 jars/ 并验哈希），环境变量 REA_JADX_MCP_JAR + JAVA_HOME 指向本地JDK17；默认操作超时120秒不够70MB的APK，设 REA_JADX_OPERATION_TIMEOUT_MS=600000 后 inspect-android-package 成功出证据文件 rea-package-evidence.json（234K）。

## 2026-12-25 明夷壳 Rust+Slint 小样 v0.1
- ~/workspace/mingyi-shell：Slint 1.19.1，400x800，五Tab+聊天气泡+composer发送假回复+侧边栏+占位页，奶白/黑/深海蓝。cargo build 通过（debug，JOBS=2，首次全量编译10分钟，target约1.7G，debug二进制385M）。
- 本机VM无显示且缺 libxkbcommon-x11，Xvfb下 winit 起不来，没截到图；桌面/安卓环境可直接 cargo run。下一步验证中文IME/长列表/markdown，再走安卓打包（缺NDK+aarch64-linux-android target）。
- 明夷壳安卓打包（2026-12-25）：cargo-apk 0.10 + NDK r28c + platform-34（Slint 1.19.1 的 Java helper 用 UPSIDE_DOWN_CAKE，SDK只有33会挂，官方zip补platform-34-ext7）。sdkmanager被代理挡，NDK/platform都走dl.google.com官方zip直下，/tmp只有512M别往那下大文件。Skia预编译库引用新版libc++的__hash_memory，NDK r27/r28都没有，dlopen直接挂；lib.rs里用export_name补了个FNV哈希实现解决。cargo-apk签名步找不到java（PATH没带JDK bin），手动apksigner签。debug so 223M，llvm-strip后30M，手动zip+zipalign+sign重打包32M。K60普通pm install被HyperOS拦（INSTALL_FAILED_USER_RESTRICTED），su -c pm install 成功；无线ADB推包0.4-1MB/s。界面坑：气泡在ScrollView里被拉满高，VerticalLayout加alignment:start；顶栏要留34px状态栏避让。已装K60验证打开，截图 mingyi-shell/k60-screenshot.png。

## 2026-12-25 Juice Shop 每日练习 Day1（1→18/118）

打法：新加坡本机 curl/python 直连 127.0.0.1:3000，用 /api/Challenges 当记分板（只看名字/类别/已解，不看提示），按类别推进、自己想 payload。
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
- 明夷壳 v0.2 深色大改（2026-12-25 老大截图指差距）：纯黑底、气泡#262626、悬浮顶栏三件套（左圆汉堡/中头像圆+名字胶囊/右电话+…胶囊）、composer大胶囊（+/发消息/麦克风，输入后变白圆发送键）、底栏纯图标Path手绘（选中白实心/未选灰）、气泡17px。头像用 mingyi-final-headshot 裁384圆图 ui/assets/avatar.png，Slint Rectangle clip+Image cover。TextInput裸用避开LineEdit自带底色。打包：cargo apk build --lib 后 unzip、llvm-strip so（223M→29M）、zip压缩+zipalign+apksigner手动签，APK 11M。K60主通道37591 offline，k60-connect切备份27609；push /sdcard失败一次，改/data/local/tmp成功，su pm install -r Success。截图 k60-screenshot-v2.png 与老大截图对照已像。
- 明夷壳 v3（2026-12-25 老大定私人自用接API、要一模一样、素材直接用）：REA decode-android-resources 先缺 apktool launcher，官方 GitHub 下 apktool 3.0.3 jar+wrapper，REA_APKTOOL_COMMAND 指向它后成功出证据 rea-resources-evidence.json；apktool 3.0.3 直解 res 资源名完整（aura_tab_chat/feed/ideas/goals/library filled+outline 等），矢量 xml 的 pathData 转 SVG 给 Slint Image+colorize 用，共16图标+optimistic_vf.ttf。K60 未装 com.facebook.aura 读不到真机控件 bounds，用老大截图939x2048量比例+取色（底#050505/气泡#1f1f1f/顶栏钮#353638）。REA inspect AuraSidePanelTabsKt summary 无动画常量，侧边栏先300ms ease-out，方法级逆向排下一轮（通话界面/悬浮窗/长按菜单同列）。打包同v2路径 APK 11M，K60备份通道push第一次EOF失败、换27608成功，su pm install Success，截图 k60-screenshot-v3.png/-sidebar.png 对照原版已像。
- 明夷壳 v4（2026-12-25）：原版 Muse 装 K60、老大登录后 uiautomator dump 读到真机 bounds（110节点，muse-ui-bounds.xml）：汉堡48dp、头像87dp、名字104x58、右胶囊92x48、composer高49边距16、Tab格66dp；未登录时 dump 只有空壳节点，登录后语义树才全。无梯子显示「正在重新连接」、部分组件未刷新，完整复 dump 待 root 隧道与梯子同开。REA 方法级拆 AuraTransitionsKt clinit 得动画常量：pushFade 150ms、cardMorph 350、bottomSlide 250、fade 200、statusEnter scale350/fade200、exit scale300/fade150；侧边栏改 250ms。新增长按菜单450ms、通话页、应用内悬浮球。打包解包别用/tmp（512M满），workspace 内做。APK12M装K60截图v4。
- v4复测（root隧道+梯子全局并行后）：Muse完整界面dump 109节点，「正在重新连接」消失、资源库Tab出现新动态徽标语义，bounds与无梯子时逐项一致，校准值确认无误。REA全量动画常量见 muse-ui/rea-v4-notes.md：缓动四曲线FastOutSlowIn(0.4,0,0.2,1)等，侧边栏关250ms+FastOutSlowIn、折叠200、气泡agent展开280/user缩放220，气泡padding16/min68x44/宽比0.85。壳已按此改（cubic-bezier+气泡349宽）。

## 2026-12-28 Juice Shop Day2（18→26/118，新加坡机）补记
probe11-14：Exposed Metrics（/metrics）、Empty/Repetitive Registration、Five-Star Feedback（admin 删五星）、CAPTCHA Bypass（同一 captcha 10 连发，answer 明文回响应）、Forged Review（改他人评论）、Deluxe Fraud、Missing Encoding（# 图片 URL 编码取图）、Deprecated Interface（/b2b/v2/orders XML）、XXE Data Access、Upload Type（.exe 直传 204）。API-only XSS 当时未亮（后在本地回放亮，见 Day3）。
卡点：Password Hash Leak（authentication-details 密码被星号掩盖）、CSRF 改密被 Blocked illegal activity、Product Tampering 改描述带链接未亮。

## 2026-12-29 Juice Shop Day3（本地迁移，26→39/118 口径见下）
新加坡机已弃用停机、达拉斯备机连不上、主服务器磁盘配额紧（聊天记录加密存档在上面），靶场不往主服务器塞：本地 VM 部署同版本 v20.5.0（官方 release，md5 与官方一致，node22 官方包），改 build/server.js 只绑 127.0.0.1:3000，目录 ~/workspace/redblue-lab/juice-local/，进程常驻约 135MB。重启：cd juice-local/juice-shop_20.5.0 && nohup ../node-v22.14.0-linux-x64/bin/node build/app.js > ../juice.log 2>&1 &
回放 probe1-14 恢复进度到 31/118（比新加坡 26 多亮 Error Handling、API-only XSS、Reflected XSS，回放顺序/状态差异，不算新打）。
今日新过 8 题（31→39）：Score Board、Privacy Policy、DOM XSS（无头 chrome-headless-shell 访问前端路由；DOM XSS payload 会让 dump-dom 挂住，超时杀掉但题已亮）、Upload Size（150KB pdf 接受、200KB 被 Multer 拒，阈值在中间）、Easter Egg + Misplaced Signature File（ftp 拉 eastere.gg / suspicious_errors.yml 即亮）、Blockchain Hype（encrypt.pyc 是 py2 逐字 pow(ord,e,N) 教科书 RSA，uncompyle6 反编译拿 N/e，256 字符字典映射解密 announcement，得隐藏页 /#/tokensale-ico-ea）、Admin Section（CDP 注入 admin token 到 localStorage+cookie 后进 /#/administration）。
ftp 战利品分析：coupons_2013.md.bak 12 张旧券全 Invalid，后缀单字符变异（字母数字全扫 5 位）无一有效，编码方式未破，Payback Time 卡住；incident-support.kdbx 用 pykeepass 试 608 个站内词/常见口令未破，主服务器 john 核心版无 keepass2john，下次带 rockyou/hashcat 再战；package.json.bak 待查漏洞组件版本。
经验：前端触发类题（Score Board/DOM XSS/Admin Section 等）API 打不亮，必须真跑浏览器；headless shell + CDP 注入 token 是本地可行路。pyc 反编译工具 uncompyle6 装 /tmp venv 用完即弃。ssh 脚本里 ~ 会展开成 /root，路径写 /home/hatch 绝对路径。
明天：Password Hash Leak、Payback Time 券编码、kdbx 带词表、package.json.bak 漏洞组件、Bonus Payload。

## 2026-12-30 Juice Shop Day4（本地，39→45/118）
靶场进程被换机杀掉、DB 重置 0/118：重启 juice-local 后回放 probe1-15+18 恢复 32，前端路由补 Score Board/Web3 Sandbox/DOM XSS/Bonus Payload/Admin Section，probe14 头部补 Upload Type/XXE（XXE 是 file-upload 传 xml 被 410 拒时回显实体才亮，b2b/v2/orders 里塞实体不亮）。
今日真新过 7 题：Access Log（/support/logs 目录列表）、Allowlist Bypass（redirect 的 to 带白名单域名作 query/fragment 参数即放行）、Payback Time（篮子数量 -100 直接 checkout）、Web3 Sandbox（进 /#/web3-sandbox）、Bonus Payload（SoundCloud iframe 搜索）、Reset Jim's Password（安全问题答案 Samuel）、Forged Coupon。
券码破解：coupons_2013.md.bak 是 Z85 编码，解出 JAN13-10…DEC13-15（月份+年份-折扣）；伪造 DEC26-99 应用成功、checkout 后亮题。Expired Coupon 仍卡：过期券（DEC13-15、NOV26-10）应用直接 404 Invalid，改篮子 coupon 字段无接口。
卡点新记：Unsigned JWT（alg none）能过 /api/Users、Ephemeral Accountant（UNION 造 accountant@juice-sh.op 13 列登录成功、进 accounting 页）都实打通了但题不亮，判定条件待摸（可能要特定用户/接口）；Password Hash Leak 仍掩盖；CSRF 改密被 Blocked illegal activity；Product Tampering 改描述带 owasp.slack.com 链接不亮；Privacy Policy 路由这次没渲染出来（重置后丢了这题，净进度 45）。
经验：Juice Shop 重启即重置进度，回放脚本是命根子，probe 要全留；前端类题 headless dump-dom + CDP 注入 token 两条路都通，websocket-client 装 /tmp/ws-lib。
明天：Unsigned JWT/Ephemeral 判定条件、Expired Coupon、Christmas Special（UNION 搜已删商品语法待修）、kdbx 带 rockyou、NoSQL 类。

## 2027-01-02 Juice Shop Day5（本地，重置回放 38→42/118）
靶场进程又被换机杀掉、DB 重置 0/118：重启 juice-local（约 15 秒就绪），回放 probe1-15+19-21 恢复 38（前端类 Score Board/Privacy Policy/DOM XSS/Admin Section/Blockchain Hype/Web3 Sandbox/Bonus Payload 仍缺，/tmp/ws-lib 与 headless chrome 随换机丢失，CDP 路待重装）。
今日真新过 3 题 + 回放恢复 1 题：
- Christmas Special：搜索 UNION 拉全表（含 deletedAt 非空的已删商品，圣诞礼盒 id=10），直接把已删商品加进篮子 checkout 即亮。经验：UNION 全表比只查 deletedAt 更省事，deletedAt 字段直接标出已删行。
- NoSQL Exfiltration：/rest/track-order/<id> 是 JS 注入面，`'||'1'=='1` 转储全部订单即亮（邮箱仍掩码）。同面 `'||sleep(2000)||'` 真延迟约 10 秒（逐单执行），但 NoSQL DoS 未亮，sleep(5000) 也只 10 秒疑似有上限/判定不同，卡点留。
- Expired Coupon：过期券不是 Z85 月券，是前端 campaigns 字典里的活动码（WMNSDY/ORANGE 系列，validOn 写死在 main.js）；checkout 的 couponData 是 base64(码-毫秒时间戳)，把时间戳填成 validOn 当天即可绕过期校验。经验：main.js 里 grep coupon/campaign 能直接抠出前端校验逻辑，服务端不复核日期。
- Forged Coupon（恢复）：Z85 月券只认当前月，DEC26 码到 2027-01 已失效，须用当月（JAN27-99）伪造。跨年回放要注意。
卡点：NoSQL Manipulation（PUT reviews 传 id 对象只新建一条、不改存量）；Password Hash Leak（authentication-details 恒星号掩盖，参数绕不过）；Product Tampering（描述改 owasp.slack.com 链接仍不亮）；Reset Bender（Planet Express/MomCorp 等 Futurama 猜测全错，答案另有出处）；Amy/MC SafeSearch 哈希主题词字典未破，需 rockyou；Security Advisory（CSAF 三份都拉了不亮，2024 general 那份实际返回 SPA 首页）。
明天：重装 headless chrome+ws-lib 补前端 7 题；带 rockyou 破 Amy/MC/Bender 哈希；NoSQL Manipulation 换 PATCH/$set 试。
