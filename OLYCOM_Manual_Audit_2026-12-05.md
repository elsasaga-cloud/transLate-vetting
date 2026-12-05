# OLYCOM 10G 8-SFP 手册审核问题清单

> 审核对象：`RTL_olycom-Software-Web-Configuration-Guide-v1_0-EN.docx`  
> 10G 8-SFP Series Managed Switch · Web Configuration Guide / User Manual v1.0（2026-11）  
> 审核日期：2026-12-05

## 0. 先看这里

| 级别 | 含义 | 条数 |
|---|---|---|
| **P0 必改** | 硬伤：客户或工程师一眼能看出，或会误导操作 | 10 |
| **P1 应改** | 明确的错误，影响专业度，但不至于误导操作 | 9 |
| **P2 建议** | 格式与规范性问题，可放在后面处理 | 3 |
| **Q 待确认** | 需要研发、真机或你来拍板，我无法自行判断 | 10 |

合计 32 条。

**页码说明**：页码都是估算值（带 ≈）：文档里 Word 保存的分页标记不完整，我以文档自带目录的页码为锚点做了校准，一般误差在 ±2 页内；你改动文档后页码会变。章节名、表号、原文片段是精确定位，可以直接用 Word 的查找（Ctrl+F）定位。

**建议处理顺序**

1. **先拿答复（不依赖文档编辑，越早越好）**：研发给真机菜单树、确认 P0-02 要不要隐藏芯片信息、固件占位字段（P0-03）、Q 类待确认项。
2. **一次性整理结构**：统一章标题样式（P0-07）→ 解决第 3 章缺失（P0-05）→ 重建目录（P0-06）→ 交叉引用改成域（P0-08）→ 表号（P1-01）→ 章首列表（P1-02）。结构不先理顺，后面改一次页码就乱一次。
3. **修文字**：品牌残留（P0-01）、第11章上传/下载方向（P0-10）、粘连文字（P0-09，工作量最大，优先找源文件）。
4. **重写菜单路径**：P0-04，拿到菜单树后可以批量映射，再人工抽检。
5. **收尾**：P1/P2 的内容与格式项，最后更新目录域（F9），我可以再跑一遍校验脚本复查。

**最大的三个问题**

1. 截图里有 Realtek 芯片型号、FASTPATH MIB 名和测试样机的占位数据（P0-02、P0-03），整份手册品牌不一致。
2. 约 215 条菜单路径与真实界面层级不符，按手册点不到页面（P0-04）。
3. 439 个段落单词粘连，集中在第 5–8 章和附录 B（P0-09）。

---

## 1. 问题明细

### P0 必改（10 条）

#### P0-01 · 正文残留 NETGEAR 品牌与网址（5 处）

- 类别：品牌/来源残留　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.7 | 第1章开头 Note（含一个指向 http://support.netgear.com/ 的外部超链接） |  |
| ≈P.11 | 第1章 › Online Help 小节 |  |
| ≈P.202 | 第5章 › VLAN Overview |  |
| ≈P.291 | 第7章 › Multicast Overview | 整句沿用他牌产品描述 |
| ≈P.537 | 附录C › UPoE 条目 | 本机为 8×SFP+，没有 PoE，该条也不适用 |

**错在哪**：对外发布的 OLYCOM 手册里出现他牌名称、官网和产品线名；Multicast、UPoE 两处是整句沿用他牌描述，不只是漏改名字。

**原文 / 证据**

- `please visit the support website support.netgear.com.`
- `You can connect to the online support site at netgear.com when you are logged into the switch.`
- `This section shows how to configure the NETGEAR switch to support VLAN routing.`
- `The NETGEAR Pro Safe Managed Multicast component is best suited for video and audio traffic ...`
- `NETGEAR UPoE supports power delivery of up to 60 W per port.`

**怎么改**

1. 第1章 Note：改成 OLYCOM 的支持渠道，或直接删除；并删除超链接对象（右键取消超链接后，再检查文档关系里是否还有该外链）。
2. Online Help：删除"online support site"整句，或改为 OLYCOM 官网。
3. 第5章：`NETGEAR switch` → `the switch`。
4. 第7章 Multicast Overview：整句重写，不要保留他牌描述。
5. 附录C：UPoE 整行删除（PoE / PoE+ 两行是否保留，按本机实际决定；LLDP 章里的 PoE TLV 字段属 LLDP 通用字段，可保留）。
6. 这些残留说明文字有较大比例沿用自他牌手册，发布前建议确认文字来源和授权范围（这点我不做法律判断）。

#### P0-02 · 截图暴露芯片厂商与型号（Realtek RTL9303）及 FASTPATH MIB 名

- 类别：品牌/芯片信息　|　处理人：研发（固件）+ 文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.19 | 第2章 › Initial Settings › Hardware Information 截图 | Machine Type = Realtek RTL9303 - 8 SFP+；Machine Model = RTL9303-8 |
| ≈P.21 | 第2章 › Initial Settings › Device Information 截图 | Product Name = Realtek RTL9303 - 8 SFP+ |
| ≈P.75 | 第2章 › Configuring SNMP › MIB Support List 截图 | 多行 FASTPATH-* MIB 名，通常对应 Broadcom FASTPATH 软件栈 |
| ≈P.79 | 第2章 › LLDP Overview › 邻居信息截图 | System Description = Realtek RTL9303 -8 SFP+ |
| ≈P.87 | 第2章 › Configuring ISDP 截图 | Device ID = RTL9303-8 |

**错在哪**：正文文字里没有芯片厂商信息，但 5 张截图里都有；整份手册是 OLYCOM 品牌，截图里却出现 Realtek 和 FASTPATH，品牌不一致，也等于告诉客户方案来源。文件名以 RTL_ 开头，说明内部清楚这是 RTL 平台。

**原文 / 证据**

- `Machine Type: Realtek RTL9303 - 8 SFP+`
- `Machine Model: RTL9303-8`
- `Device ID: RTL9303-8`
- `FASTPATH-POWER-ETHERNETMIB / FASTPATH Power Ethernet Extensions MIB`

**怎么改**

1. 先确认：你们是否有意展示芯片方案？如果有意，可忽略本条；如果不是，按下面处理。
2. 固件里的 Product Name、Machine Type/Model、Device ID、System Description 改成 OLYCOM 产品型号（与封面型号对应），改完重新截图。
3. MIB 列表里的 FASTPATH 名称是固件内置字符串，需研发确认能否改名；不能改的话，这张图建议换成不含该列表的截图，或在正文改用文字描述支持的 MIB。
4. 不建议用修图软件涂抹，后续固件变化时会反复出问题。

#### P0-03 · 截图里是测试样机的占位值：中文厂商名、全 0 MAC、空版本号、内部构建名

- 类别：截图数据/固件字段　|　处理人：研发（固件）+ 文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.19 | 第2章 › Hardware Information 截图 | Manufacturer = 深圳市电子制造@（中文，带多余的 @）；Hardware Version 为空；Maintenance Level = A；Boot Version 末尾带 .mtdlog |
| ≈P.21 | 第2章 › Device Information 截图 | MAC = 02:00:00:00:00:00；System Name/Location/Contact、Hardware Version、Serial Number 全空；Firmware Version = NOSRTM_0.0.26.112-B5_20261106；System Time = 01/01/2021；Certification Code = No certificate |

**错在哪**：这些是未量产固件或测试样机的占位数据：英文手册里出现中文厂商名和多余的 @；02:00:00:00:00:00 是本地管理的占位 MAC；NOSRTM、B5 是内部构建名和测试批次；序列号和硬件版本为空，显得手册没完成。

**原文 / 证据**

- `Manufacturer  深圳市电子制造@`
- `MAC Address  02:00:00:00:00:00`
- `Firmware Version  NOSRTM_0.0.26.112-B5_20261106, 0.0.26.112`
- `System Time  01/01/2021 00:25:25 (UTC+0:00)`

**怎么改**

1. 用量产固件、正式序列号、正式 MAC、硬件版本重新截图。
2. Manufacturer 改成英文公司名，去掉 @。
3. 在封面或前言写明"适用固件版本"，并和 Version 1.0 / 发布号 2026-1109-01 建立对应关系。
4. System Time 建议用接近真实使用的时间（或先校时再截图）。

#### P0-04 · 步骤里的菜单路径与真实 UI 层级不符（约 215 条）

- 类别：菜单导航路径　|　处理人：文档（需要真机菜单树）

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.13–92 | System Management > …（65 条） | UI 顶部 Tab 实际叫 System |
| ≈P.95–162 | L2 Switching Management > …（57 条） | UI 顶部 Tab 实际叫 Switching |
| ≈P.362–456 | Security Management > …（73 条） | UI 顶部 Tab 实际叫 Security |
| ≈P.458–488 | Monitoring Management > …（20 条） | UI 顶部 Tab 实际叫 Monitoring |
| ≈P.166–335 | Routing>… 101 条 / QoS>… 12 条 / Maintenance > … 16 条 | 首段与 UI 一致，但中间层级未逐条核对；Routing/QoS 写法 ">" 两侧无空格 |
| ≈P.299 | 第7章 IGMP 小节 | 出现 "theRouting>IP Multicast>…"，多了 the |

**错在哪**：真机界面是：顶部 7 个 Tab（System / Switching / Routing / QoS / Security / Monitoring / Maintenance）→ 二级 Tab → 左侧菜单 → 子项。文档里的路径是另一套层级和叫法，按文档点不到。

**原文 / 证据**

- `文档（≈P.27）：Click System Management > Basic Management > Loopback Interface.`
- `真机：System（顶部）> Management（二级 Tab）> Loopback Interface（左侧菜单）。左侧菜单依次为 System Information、Hardware Information、Device Information、Switch Statistics、System CPU Status、Network Interface、Loopback Interface、Time、SDM Template Preference。`
- `文档（≈P.363）：Click Security Management > System Access Management > Local Switch Users > Add New User.`
- `真机：Security（顶部）> Mgmt Security（二级 Tab）> Local_User > Create New User。Security 下二级 Tab 为 Mgmt Security / Access / Denial of Service / Port Authentication / Traffic Control / Control / ACL。`

**怎么改**

1. 以真机为准重写全部路径，统一格式：`System > Management > Loopback Interface`（每级首字母大写，">" 两侧各一个空格）。
2. 只靠 Word 查找替换只能改首段（Security Management → Security 等），二三级要逐条改。
3. 最省事的做法：导出真机完整菜单树（或把每个 Tab 的左侧菜单截图发我），我做"文档路径 → 真机路径"映射表，批量替换后再人工抽检。
4. 二级 Tab 的叫法也要对齐：例如 UI 叫 Timer Schedule，正文标题却叫 Scheduled Task Table。
5. 全部路径清单见附录B。

#### P0-05 · 第 3 章缺失：章号 1、2、4、5 … 直接跳号

- 类别：章节结构　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.3–5 | 目录：第2章（P.13）后直接是第4章（P.94） |  |
| ≈P.93→94 | 正文：第2章结尾与第4章开头之间 |  |

**错在哪**：目录和正文都没有第 3 章。第2章开头的小节列表里还留着 "Configuring Basic PoE"，推测第 3 章原本是 PoE 章，因本机无 PoE 被整章删除，但章号没有顺延（这是推测，请确认）。全文没有 "Chapter N" 形式的正文引用，所以重排章号不会连带改引用。

**原文 / 证据**

- `目录：2. Configuring System Information 13 → 4. Configuring Switching Information 94`
- `第2章开头列表：… Configuring Basic PoE …`

**怎么改**

1. 把第 4–11 章依次改为第 3–10 章（附录 A/B/C 不变）；章号在标题文字里是手工输入的，需要逐个改。
2. 同时删除第2章开头列表里的 "Configuring Basic PoE"（见 P1-02）。
3. 如果其实想保留一章（比如 PoE 或别的内容），则需补写；本机是 8×SFP+，按现有规格不需要。

#### P0-06 · 目录条目错误：多余数字列、缺页码、标题与正文不一致、标题粘连

- 类别：目录　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.3–5 | 目录 第5、6、7、8 章条目 | 条目里多出一列章号：`5. Routing  5  165`、`6. OSPF and OSPFv3  6  225`、`7. Multicast Routing  7  289`、`8. Configure Quality of Service  8  335` |
| ≈P.3–5 | 目录 › TACACS Overview | 没有页码 |
| ≈P.3–5 | 目录 › Traffic Control（P.406） | 正文对应标题是 Flow Control |
| ≈P.3–5 | 目录 › 粘连标题 | Multiple RegistrationProtocol Overview / ConfiguretheRouterIP / Configure Routing Parameters for theSwitch / VLANOverview / ConfigureVirtualRouterRedundancyProtocol / Configure the Multicast AdminBoundary / Differentiated Services(DiffServ) |

**错在哪**：目录是在章标题样式不规范的状态下生成的（见 P0-07），第 1、5、6、7、10、11 章和附录 A 没有被识别为一级标题，只能手工补在目录里，所以出现多余数字、缺页码和错标题。目录页码本身是静态值，改动文档后不会自动变。

**原文 / 证据**

- `5. Routing<tab>5<tab>165`
- `TACACS Overview<tab>（空）`
- `目录写 Traffic Control，正文标题为 Flow Control`

**怎么改**

1. 先完成 P0-07（统一章标题样式），再删除旧目录。
2. 引用 → 目录 → 自定义目录，显示级别选 2，重新生成。
3. 全文改完后，全选按 F9 更新目录和页码。
4. 目录条目里的粘连标题，改的是正文标题本身（见 P0-09），目录会自动同步。

#### P0-07 · 7 个章标题不是"标题 1"样式，其中 3 个末尾还带多余数字

- 类别：章节结构　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.7 | 第1章 Getting Started | 样式为 Normal |
| ≈P.165 | 第5章 Routing | 样式为 Normal；标题末尾多一个 "5" |
| ≈P.225 | 第6章 OSPF and OSPFv3 | 样式为 Normal；标题末尾多一个 "6" |
| ≈P.289 | 第7章 Multicast Routing | 样式为 Normal；标题末尾多一个 "7" |
| ≈P.457 | 第10章 System Monitoring | 样式为 Normal |
| ≈P.488 | 第11章 Maintenance | 样式为 Normal |
| ≈P.509 | 附录A Default Settings | 样式为 Normal |

**错在哪**：只有第 2、4、8、9 章和附录 B、C 用了"标题 1"。其余章节在导航窗格里看不到，也无法生成自动目录。第 5/6/7 章标题末尾的数字是转换残留，读起来是 "5. Routing5"。

**原文 / 证据**

- `正文标题实际文字：5. Routing5 / 6. OSPF and OSPFv36 / 7. Multicast Routing7`

**怎么改**

1. 这 7 个标题统一套用"标题 1"，删掉第 5/6/7 章标题末尾多余的数字。
2. 章号建议改用 Word 多级列表自动编号，避免手工输入（P0-05 重排章号时也更省事）。

#### P0-08 · 4 处写死的页码引用全部指错页

- 类别：交叉引用　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.6 | 前置页「Available Publications and Online Help」末句 | "See Online Help on page 19"；目标 Online Help 实际在 ≈P.11 |
| ≈P.116 | 第4章 › Spanning Tree Protocol | "see Configuring CST Port Settings on page 236"；目标实际在 ≈P.123（P.236 落在第6章 OSPF 里） |
| ≈P.514 | 附录B › Virtual LANs (VLANs) | "see Configure Port PVID Settings on page 204"；目标实际标题是 Configuring Port PVID Settings，在 ≈P.102（标题名也对不上） |
| ≈P.525 | 附录B › Differentiated Services (DiffServ) | "See Configure the DiffServ Service Interface on page 536"；目标实际在 ≈P.359（P.536 已在附录C） |

**错在哪**：页码是手工敲进去的纯文本，是上一版文档的页码，章节重排和删章后全部失效。

**原文 / 证据**

- `See Online Help on page 19.`
- `see Configuring CST Port Settings on page 236`
- `see Configure Port PVID Settings on page 204`
- `See Configure the DiffServ Service Interface on page 536`

**怎么改**

1. 全部改成 Word 交叉引用：插入 → 交叉引用 → 标题 → 选目标 → 引用内容选"页码"。这样以后目录和页码一起更新。
2. 或者改成不带页码的写法："see Configuring CST Port Settings"。
3. 全文查找 "on page " 复核是否只有这 4 处（我这次扫描只发现这 4 处）。

#### P0-09 · 大量段落单词粘连（空格丢失），共 439 段，集中在第5–8章和附录B

- 类别：文字排版损坏　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.46 | 第2章 Configuring System Information | 1 段含 22 字母以上的连写词 |
| ≈P.127–165 | 第4章 Configuring Switching Information | 6 段含 22 字母以上的连写词 |
| ≈P.166–224 | 第5章 Routing | 108 段含 22 字母以上的连写词 |
| ≈P.227–289 | 第6章 OSPF and OSPFv3 | 147 段含 22 字母以上的连写词 |
| ≈P.292–335 | 第7章 Multicast Routing | 63 段含 22 字母以上的连写词 |
| ≈P.336–360 | 第8章 Configure Quality of Service | 49 段含 22 字母以上的连写词 |
| ≈P.464–468 | 第10章 System Monitoring | 4 段含 22 字母以上的连写词 |
| ≈P.512–532 | 附录B Configuration Example Reference | 52 段含 22 字母以上的连写词 |
| ≈P.533–538 | 附录C Abbreviations | 9 段含 22 字母以上的连写词 |

**错在哪**：这是 PDF 转 Word 时丢失空格的典型症状，正文读不下去。上面的数字是下限：只统计了含 22 个字母以上连写词的段落，更短的粘连（如 todo、theSwitch、VLANOverview）没有计入。第 9、10、11 章和第 2 章基本是干净的，说明这些章节来自另一份更好的源文件。

**原文 / 证据**

- `portformatandclickthegobutton（出现 8 次）`
- `thefollowingtabledescribesthenonconfigurabledatathatisdisplayed（出现 8 次）`
- `ConfiguretheRouterIP / ConfigureVirtualRouterRedundancyProtocol（标题本身也粘连）`
- `NoIEEEstandardexistsyetforUPoE（附录C）`
- `regardlessofphysicallocation（附录B）`

**怎么改**

1. 首选：回到这几章的原始源文件重新导出，而不是在 Word 里补空格。
2. 没有源文件时：我可以用分词词典批量修复，加上术语白名单（OSPF、IGMP、sFlow 等），修完再逐章人工复核。这种方式无法保证 100% 正确，必须复核，尤其是表格里的参数说明。
3. 修之前先把 P0-07 的标题样式统一，标题粘连会在目录里同步体现。
4. 逐段清单（页码、章节、粘连片段）见附录A。

#### P0-10 · 第11章"上传/下载"方向自相矛盾

- 类别：内容自相矛盾　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.489 | 第11章章首列表 | 写成 "Uploading Files from the Switch" / "Downloading Files to the Switch" |
| ≈P.491 | 第11章 › Downloading Files from the Switch | 正文是"从交换机复制到 TFTP 服务器"，方向正确 |
| ≈P.494 | 第11章 › Uploading Files to the Switch › Uploading Files | 步骤句写成 "To download files, perform the following steps" |
| ≈P.494 | 第11章 › Uploading Files to the Switch | 开头句写成 "…using TFTP or HTTP to download system files from a remote system to the Flash…" |

**错在哪**：同一章里，章首列表的方向和正文标题是反的；"Uploading Files to the Switch"这一节的正文又全写成 download。真机菜单是 Maintenance > Download Configuration File（设备 → 外部）和 Maintenance > Update Device File > File Upload（外部 → 设备），与正文标题一致。这一节涉及固件升级和配置备份，方向写反会直接误导操作。

**原文 / 证据**

- `章首：Uploading Files from the Switch / Downloading Files to the Switch`
- `节标题：Downloading Files from the Switch / Uploading Files to the Switch`
- `上传节正文：To download files, perform the following steps:`

**怎么改**

1. 统一约定：设备 → 电脑/TFTP 服务器 = download from the switch；电脑/TFTP → 设备 = upload to the switch。
2. 章首列表改成 "Downloading Files from the Switch" / "Uploading Files to the Switch"。
3. 上传节两句 download 改成 upload / transfer。
4. 注意：HTTP 上传（P.494 起）和 TFTP 的步骤说明也一并通读一遍。

### P1 应改（9 条）

#### P1-01 · 表格编号错乱：续表误编号、重号、缺号

- 类别：表格编号　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.173 | 第5章 › Configure the Router IP | `Table 124 IP Basic Statistics (continued)`：前后都是 Table 65，应为 65 |
| ≈P.178 | 第5章 › Configure Routing Parameters for the Switch | `Table 126 IPStatistics (continued)`：前后都是 Table 67，应为 67；题注还缺空格 |
| ≈P.302 | 第7章 › Configure Multicast IGMP Settings | `Table 166 Multicast IGMP Routing Interface Statistics`：前后是 115 和 117，应为 116 |
| ≈P.314 | 第7章 › Configure PIM Settings | Table 124 Multicast PIM Neighbor（这个 124 是对的，但与上面误号重号） |
| ≈P.316 | 第7章 › Configure PIM Settings | Table 126 MulticastBSRCandidateConfiguration（126 是对的，题注粘连；与上面误号重号） |
| ≈P.431 | 第9章 › DHCP Snooping | Table 166 DAI Statistics（这个 166 是对的） |
| ≈P.256–267 | 第6章 OSPF → OSPFv3 之间 | Table 96 之后直接是 Table 98，缺 97；请检查这一段是否有未编号的表 |
| ≈P.509–510 | 附录A › Default Settings | 同一张默认值表连续 3 次都是 `Table 183 Default Settings`，应只编一次，后面标 (continued) |
| ≈P.533–537 | 附录C › Abbreviations | 同一张缩略语表被编成 Table 184、185、186、187 四张 |

**错在哪**：全文 214 个表题注是手工输入的，不是 Word 题注，续表时直接复制了别处的编号。除上述外，其余编号连续。

**原文 / 证据**

- `65 → 124 → 65`
- `67 → 126 → 67`
- `115 → 166 → 117`
- `96 → 98`

**怎么改**

1. 续表只写 "Table N. 表名 (continued)"，沿用原编号，不占新号。
2. 长期做法：用 Word"插入题注"（标签 Table）自动编号，之后新增或删表不会再乱。
3. 改完做一次全书编号复核（我可以重新跑一遍校验脚本）。

#### P1-02 · 6 个章首"本章包含"列表与本章实际小节标题对不上

- 类别：章节结构　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.7 | 第1章章首 | 列出 "Valid documentation manuals and online help"、"Registering your product"，正文没有这两个小节；"Understanding the user management interface" 与正文标题 "Understanding the User Interface" 不一致 |
| ≈P.13 | 第2章章首 | 列出 "Configuring Basic PoE"（正文没有，本机无 PoE）、"Timer Schedule"（正文标题是 "Scheduled Task Table"）；漏列 IPv4 Management VLAN Overview、Time、Configuring DNS Settings、DHCP L2 Relay |
| ≈P.94 | 第4章章首 | "Layer 2 Multicast / Configuring MVR / Multiple Registration Protocol (MRP) Overview" 对正文 "Multicast / MVR / Multiple Registration Protocol Overview" |
| ≈P.361 | 第9章章首 | 列表写 Traffic Control，正文标题是 Flow Control（UI 的 Security 二级 Tab 叫 Traffic Control） |
| ≈P.488 | 第11章章首 | 上传/下载方向反了（见 P0-10） |
| ≈P.512 | 附录B章首 | 列表 "Virtual Local Area Networks (VLANs)" 对正文 "Virtual LANs (VLANs)" |

**错在哪**：章首列表是手工打的，和正文标题没有联动，改过章节但没同步。

**原文 / 证据**

- `第2章：Configuring Basic PoE / Timer Schedule`
- `第1章：Registering your product`

**怎么改**

1. 章首列表逐条对照本章 Heading 2 重写。
2. Registering your product：要么补写 OLYCOM 的产品注册/保修流程，要么删掉。
3. 第9章 Flow Control 小节的标题和 UI 菜单名要选一个统一（以真机为准）。

#### P1-03 · Device View 被写成 Java applet，与实际界面不符

- 类别：内容与产品不符　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.11 | 第1章 › Web Management Interface Device View |  |

**错在哪**：真机的 Device View 是普通网页里的前面板图（第1章自带截图可见），不是 Java applet；Java applet 在现代浏览器里也早已不支持，客户看到会以为要装 Java。该段是沿用他牌手册的描述。

**原文 / 证据**

- `The DeviceView is a Java® applet that displays the ports on the switch.`

**怎么改**

1. 改成："Device View is a graphical front-panel display of the switch ports. It provides an alternate way to navigate to configuration and monitoring pages." 去掉 Java® 商标。
2. 顺手核对本节后面对 Device View 功能的描述是否都真实存在（点击端口跳转等）。

#### P1-04 · 端口速率描述前后矛盾，与 8×SFP+ 实机不符

- 类别：内容与产品不符　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.11 | 第1章 › Interface Naming Conventions 正文 | "Physical ports are Gigabit interfaces" |
| ≈P.11 | 第1章 › Table 2. Interface Naming Conventions | "Gigabit and 10-Gigabit Ethernet interfaces" |

**错在哪**：正文说物理口是千兆，表 2 说千兆和万兆，而 Device View 显示的是 1 个 console + 8 个 SFP+ 口。同一页三种说法。

**原文 / 证据**

- `Physical ports are Gigabit interfaces`
- `Physical ports are Gigabit and 10-Gigabit Ethernet interfaces`

**怎么改**

1. 按实机统一，例如："Physical ports are SFP+ interfaces (1G/10G, depending on the installed module)"（是否支持 1G 光模块以规格书为准）。
2. Table 2 的端口示例 0/1、0/2、0/3 要和真机端口命名对照（见 Q-07）。

#### P1-05 · "保存配置"一节：步骤缺字、结论语义错误

- 类别：内容错误　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.489 | 第11章 › Saving the Configuration | 步骤 "Click and select the check box." 缺少复选框名称（疑似 UI 元素名被丢掉） |
| ≈P.489 | 第11章 › Saving the Configuration | "The configuration changes you made are saved when the system restarts." |

**错在哪**：第二句说"系统重启时才保存"，与上文（点 Apply 保存，下次重启加载）矛盾，也容易让用户理解为"要重启才会保存"。原意应是"保存后重启也不会丢"。

**原文 / 证据**

- `Click and select the check box.`
- `The configuration changes you made are saved when the system restarts.`

**怎么改**

1. 补上复选框的真实名称（以真机为准）。
2. 改成："The saved configuration is retained across a system restart. The switch keeps all changes committed since the last save."
3. 路径 Maintenance > Save Configuration > Save Operation 也核对真机。

#### P1-06 · 书名、产品名写法不统一，出版物列表来源不明

- 类别：命名/版本　|　处理人：文档 + 你确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.1 | 封面与页眉 | `10G 8-SFP Series Managed Switch`（带 Series） |
| ≈P.1 | 封面副标题 | User Manual；而文件名是 Software-Web-Configuration-Guide |
| ≈P.6 | Available Publications 列表 | 写成 `10G 8-SFP Managed …`（无 Series）；列了 6 本手册，其中 Software Configuration Manual、Software Management Manual 与本手册定位重叠，且未必存在 |
| ≈P.7 | 第1章开头 | `10G 8-SFP managed switch` |

**错在哪**：同一产品在封面、页眉、正文、引用手册名里至少有三种叫法；本手册到底叫 User Manual 还是 Web Configuration Guide 也不一致。

**原文 / 证据**

- `封面：10G 8-SFP Series Managed Switch / User Manual`
- `列表：10G 8-SFP Managed User Manual (this document)`
- `文件名：…Software-Web-Configuration-Guide…`

**怎么改**

1. 定一个正式书名和型号写法（建议带上具体型号，而不是只写 "10G 8-SFP"）。
2. 封面、页眉、出版物列表、文件名、正文引用全部按它统一。
3. 出版物列表只保留确实会交付的手册（见 Q-06）。

#### P1-07 · 目录后面残留一行 "AppendixCAcronyms and Abbreviations"

- 类别：残留段落　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.6 | 目录末尾、Available Publications 之前 |  |

**错在哪**：目录转换残留，单词粘连，位置也不对。

**原文 / 证据**

- `AppendixCAcronyms and Abbreviations`

**怎么改**

1. 直接删除这一行（重建目录时会一并清掉）。

#### P1-08 · 表 1 按钮说明与界面不一致：Log out / Logout，缺 Save，Apply 的描述不完整

- 类别：内容与产品不符　|　处理人：文档（真机确认）

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.10 | 第1章 › Table 1. Web Interface Command Buttons | 按钮写成 "Log out"，界面右上角是 Logout |
| ≈P.10 | 第1章 › Table 1 | Apply "takes effect immediately"，但没提需要 Save 才写入启动配置；表里也没有界面右上角常驻的 Save |

**错在哪**：界面右上角有 Save / Logout 两个常驻按钮，表 1 没有 Save；而第11章又要求通过 Save Operation 保存，读者会以为 Apply 之后就已永久保存。

**原文 / 证据**

- `Clicking the Log out button ends the session.`
- `Clicking the Apply button sends the updated configuration to the switch; the configuration change takes effect immediately.`

**怎么改**

1. 按钮名改成 Logout，增加 Save 一行。
2. Apply 补一句："Changes take effect immediately but are not retained after a restart unless saved."（需研发确认真实行为后再写）。

#### P1-09 · SDM 模板小节被放在 "Configuring DNS Settings" 下面

- 类别：章节结构　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.45–46 | 第2章 › Configuring DNS Settings › Configuring the Switch Database Management Template Preference（三级标题） | 步骤路径为 System Management > Basic Management > SDM Template Preference；紧跟其后的 Table 17 也在这里 |

**错在哪**：SDM 模板偏好和 DNS 没有关系；真机里它在 System > Management 左侧菜单下，与 Loopback Interface、Time 并列。放在 DNS 里读者找不到，目录也看不到（它只是三级标题）。

**原文 / 证据**

- `Configuring the Switch Database Management Template Preference`
- `Table17.SDMTemplatePreferenceSummary`

**怎么改**

1. 把这一小节挪到 Initial Settings 的相关位置，或单独建一个二级标题 "Configuring the SDM Template Preference"。
2. 题注 Table17 本身也粘连（见 P0-09），一起修。

### P2 建议（3 条）

#### P2-01 · 无效字符表里是框线字符；OUI 默认列表里 MAC 地址带空格

- 类别：格式细节　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.11 | 第1章 › 无效字符表 | 一个单元格是框线字符 "│"（U+2502），不是竖线 "\|" |
| ≈P.115 | 第4章 › Auto-VoIP › 默认 OUI 列表 | `00:03:6 B-CISCO1`、`00:0 F:E2-H3C` 的 MAC 中间有空格；同列表其他条目也要检查 |

**错在哪**：格式性错误。OUI 空格是粘连/断字残留，MAC 写错会误导。

**原文 / 证据**

- `00:03:6 B-CISCO1`
- `00:0 F:E2-H3C`

**怎么改**

1. 无效字符表该格改成 "|"（并确认真机是否真的禁用这个字符）。
2. OUI 列表逐条对照真机默认值重打。

#### P2-02 · 374 张图只有 2 个图题注，且没有任何替代文字

- 类别：图表　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.527 | 附录B › 802.1X | `Figure 1. 802.1XA uthenticationRoles`：题注本身有断字和粘连 |
| ≈P.530 | 附录B › MSTP | Figure 2. MSTP sample configuration |

**错在哪**：截图类图片不加题注是常见做法，但拓扑示意图应有题注；所有图片都缺替代文字，对读屏和合规要求不友好（欧美 B2B 客户有时会要求）。

**原文 / 证据**

- `Figure 1. 802.1XA uthenticationRoles`

**怎么改**

1. 拓扑图补题注，改用 Word 题注。
2. 关键图片补替代文字（右键图片 → 查看替代文字）。优先级低，放在其他问题之后。

#### P2-03 · 修订页、文档属性可以更规范

- 类别：文档元数据　|　处理人：文档

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.2 | 修订历史表 | Publication Release Number = 2026-1109-01，Release Date = November 2026，Remarks = First release |
| 文件属性 | 文档属性 | 创建时间 2021-08-14（沿用旧模板），作者/最后修改者为空 |

**错在哪**：不算硬伤。发布号编码规则没有说明；文档属性里还留着旧模板的创建时间。

**原文 / 证据**

- `创建：2021-08-14；修改：2026-11-27`

**怎么改**

1. 发布号建议说明规则（年-月日-序号），并和"适用固件版本"一起放在封面或修订页。
2. 文档属性里填标题、主题、作者（OLYCOM）。

### Q 待确认（10 条）

#### Q-01 · UI 有 BFD、BGP、CLI Paging、Certification Code 等入口，手册没有对应章节

- 类别：功能覆盖　|　处理人：研发确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.21 | 第2章 › Device Information 截图 | "Device Status and Quick Configurations" 列出 BFD、BGP、GVRP、UDP Relay、SSL、SSH、Telnet、CLI Paging 等；手册里 BFD 0 次，BGP 只出现在缩略语和 ACL 端口名里，没有配置章节 |

**错在哪**：不确定是手册漏写，还是 UI 上有入口但功能没做。

**原文 / 证据**

- `手册全文检索：BFD = 0 处；BGP = 仅缩略语与 ACL 端口名`

**怎么改**

1. 请研发确认这些功能在 Web 里有没有配置页：有 → 手册要补章节；没有 → 该状态页应隐藏相应行。

#### Q-02 · "The default user name is invalid." 含义不清

- 类别：语义不清　|　处理人：研发确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.363 | 第9章 › Managing Security Settings › Local Switch Users › 新建用户步骤 2 |  |

**错在哪**：与第1章写的默认账号 admin 并存，读者不知道"默认用户名无效"指什么（不能再创建同名用户？还是默认名不可用？）。

**原文 / 证据**

- `…Valid characters include all alphanumeric characters as well as the hyphen (-) and underscore (_) characters. The default user name is invalid.`

**怎么改**

1. 确认固件行为后改写成明确的一句，如 "You cannot create a user named admin."（以真机为准）。

#### Q-03 · 几个沿用来的数值需以固件为准

- 类别：数值待核　|　处理人：研发确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.10 | 第1章 | 用户自定义字段 1–159 个字符 |
| ≈P.11 | 第1章 › Table 2 | CPU 管理接口示例 5/1 |
| ≈P.115 | 第4章 › Auto-VoIP | 最多 128 个 OUI；描述最长 32 字符 |
| 全文 | 各小节参数范围 | "255 characters"、"up to 64 characters" 等范围值 |

**错在哪**：159、5/1 这类不常见数值多半是沿用他牌手册，未必适用本机。

**原文 / 证据**

- `User-defined fields can contain 1 to 159 characters …`

**怎么改**

1. 由研发给一份"字段长度/容量上限"清单，对照修改；至少核对上面三处。

#### Q-04 · 附录A默认值需与真机逐项对照

- 类别：默认值　|　处理人：研发确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.509–511 | 附录A › Default Settings | 3 张表（题注都是 Table 183） |
| ≈P.21 | 第2章 › Device Information 截图 | 截图里 Telnet、Web、SNMP、DNS Resolver、RIP、BGP 显示 Enabled |

**错在哪**：未逐项核对，只发现截图里的默认状态很可能和附录不完全一致。

**原文 / 证据**

- `截图：Telnet Enabled / RIP Enabled / BGP Enabled`

**怎么改**

1. 以出厂默认配置的真机为准，逐项对照附录A。

#### Q-05 · 默认账号 admin/admin，手册没有任何改密码提示

- 类别：安全提示（建议）　|　处理人：你确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.10 | 第1章 › Accessing and Logging In to the Switch Through a Web Browser | The default administrator user name is admin and the default administrator password is admin. |

**错在哪**：不算错误。面向欧美 B2B 客户，审计时常会要求"首次登录强制/提示修改默认密码"。

**原文 / 证据**

- `The default administrator user name is admin and the default administrator password is admin.`

**怎么改**

1. 如果固件有强制改密，写进手册；没有的话，加一条 Note 建议首次登录后立即修改默认密码。

#### Q-06 · 出版物列表里的 6 本手册是否真实存在

- 类别：文档集　|　处理人：你确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.6 | Available Publications and Online Help | Hardware Installation / Module Installation / Software Configuration / User Manual / Command Line Reference / Software Management |

**错在哪**：列表是沿用来的，手册集合是否真的会交付未知。

**原文 / 证据**

- `A series of documents supporting your managed switch has been published, including the following:`

**怎么改**

1. 只保留会交付的手册；"has been published" 改成客户能找到的真实获取方式。

#### Q-07 · 端口命名示例 0/1、0/2 与 UI 里的 1–8 是否一致

- 类别：端口命名　|　处理人：研发确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.11 | 第1章 › Table 2 | 示例 0/1、0/2、0/3 |
| ≈P.11 | 第1章 Device View 截图 | 前面板图上端口标号为 1–8 |

**错在哪**：不确定端口配置页和状态页里端口到底显示成 0/1 还是 1。

**原文 / 证据**

- `Device View 端口标号：1 2 3 4 5 6 7 8`

**怎么改**

1. 以端口配置页的实际显示为准改 Table 2；全文端口示例同步。

#### Q-08 · OUI 默认列表里的 Siemens/Cisco/H3C/Nitsuko 是否保留

- 类别：品牌展示　|　处理人：你确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.115 | 第4章 › Auto-VoIP | 默认 OUI 列表（截图里也是这几条） |

**错在哪**：这是设备默认配置本身，不算错，但属于对外手册里出现他牌名称。

**原文 / 证据**

- `00:01:E3-SIEMENS / 00:03:6B-CISCO1 / 00:12:43-CISCO2 / 00:0F:E2-H3C / 00:60:B9-NITSUKO`

**怎么改**

1. 如果固件默认值可改，可以去掉；不改的话保留并确保 MAC 书写正确（见 P2-01）。

#### Q-09 · 浏览器要求只写了 HTML 4.0 / HTTP 1.1

- 类别：运行环境　|　处理人：你确认

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| ≈P.8 | 第1章 › Software Requirements for Using the Web Interface |  |

**错在哪**：写法过时，客户无法据此判断是否兼容。

**原文 / 证据**

- `HTML version 4.0 or later / HTTP version 1.1 or later`

**怎么改**

1. 改成已测试的浏览器和版本（如 Chrome / Edge / Firefox 最新版），并注明分辨率建议。

#### Q-10 · 还没覆盖的部分

- 类别：审核覆盖　|　处理人：后续

**位置**

| 页码 | 位置 | 说明 |
|---|---|---|
| 全文 | 参数说明与固件逐项核对 | 未做 |
| 全文 | 正文步骤与截图逐张对应 | 只目视了 4 张截图，其余 370 张只做了 OCR 关键词扫描（OCR 识别不了中文） |
| ≈P.165–334 | 第5–7章技术内容（Routing/OSPF/Multicast） | 这三章粘连严重，技术准确性需要在修复文字后再审 |

**错在哪**：这些需要真机或修复文字后才能核。

**原文 / 证据**

- `—`

**怎么改**

1. 发我菜单树/真机访问方式或修复后的版本，我可以接着审。

---

## 附录 A　单词粘连段落清单（439 段）

只统计含 22 个字母以上连写词的段落，是下限。片段里 `…` 表示截取。

| 页码 | 章节 | 粘连片段（节选） |
|---|---|---|
| ≈P.46 | 第2章 Configuring System Information › Configuring DNS Settings | `Table17.SDMTemplatePreferenceSummary` |
| ≈P.127 | 第4章 Configuring Switching Information › Spanning Tree Protocol | `AutoCalculatedExternal Port Path Cost` |
| ≈P.163 | 第4章 Configuring Switching Information › Multiple Registration Protocol Overview | `…ices in anetwork. MRPprovidesanapplicationtoregisterattributessuchasbandwidthforagivenAVstream and MAC address i…` |
| ≈P.163 | 第4章 Configuring Switching Information › Multiple Registration Protocol Overview | `MultipleStreamReservationProtocol (MSRP)` |
| ≈P.163 | 第4章 Configuring Switching Information › Multiple Registration Protocol Overview | `…or many talkers). Eachflowrequiresspecificbandwidth, frame rate, and …` |
| ≈P.165 | 第4章 Configuring Switching Information › Multiple Registration Protocol Overview | `MVRPregistersVLANsinthenetwork, enabling automat…` |
| ≈P.165 | 第4章 Configuring Switching Information › Multiple Registration Protocol Overview | `Networkattributesarelikelytochangefrequently, requiring reconf…` |
| ≈P.166 | 第5章 Routing | `ConfigureVirtualRouterRedundancyProtocol` |
| ≈P.167 | 第5章 Routing › Manage Routes | `…P Addressdisplays theoutgoingrouterIPaddresstousewhenforwardingtraffictothenextrouter (if any) in the p…` |
| ≈P.167 | 第5章 Routing › Manage Routes | `Youcanspecifythepreferencevalue (sometimes called…` |
| ≈P.167 | 第5章 Routing › Manage Routes | `… specified route. Thepossibilitiesareoneofthe following:` |
| ≈P.168 | 第5章 Routing › Manage Routes | `Administrativecostofthepathtothedestination. If no value is e…` |
| ≈P.168 | 第5章 Routing › Manage Routes | `…utes,120 for RIP. Thesevaluesarearbitraryvaluesintherangeof1to255 andare inde…` |
| ≈P.170 | 第5章 Routing › ConfiguretheRouterIP | `If thisisenabledgloballyandonaninterfacelevel, then only the ro…` |
| ≈P.171 | 第5章 Routing › ConfiguretheRouterIP | `…e is 100 packets. Whentheburstintervalis0, then configurin…` |
| ≈P.171 | 第5章 Routing › ConfiguretheRouterIP | `UseClick toconfigureGlobalDefaultGatewaytoedittheGlobalDefaultGatewayfield.` |
| ≈P.171 | 第5章 Routing › ConfiguretheRouterIP | `…se Global Default Gatewaytosettheglobaldefaultgatewaytothemanuallyconfiguredvalue. Adefault gateway…` |
| ≈P.172 | 第5章 Routing › ConfiguretheRouterIP | `…ample,0.0.0.0)and addressesofunsupportedclasses (ClassE). For ent…` |
| ≈P.173 | 第5章 Routing › ConfiguretheRouterIP | `…inal destination. InentitiesthatdonotactasIPgateways, this counter inc…` |
| ≈P.173 | 第5章 Routing › ConfiguretheRouterIP | `…ion. This counter doesnotincludeanydatagramscountedinipForwDatagrams.` |
| ≈P.173 | 第5章 Routing › ConfiguretheRouterIP | `…hat a host cannot routebecauseallofitsdefaultgatewaysaredown.` |
| ≈P.174 | 第5章 Routing › ConfiguretheRouterIP | `ThenumberofICMPrimestamp reply messages re…` |
| ≈P.175 | 第5章 Routing › ConfiguretheRouterIP | `…CMP layer such as theinabilityofIPtoroutetheresultantdatagram. In some implemen…` |
| ≈P.175 | 第5章 Routing › ConfiguretheRouterIP | `The numberofICMPaddressmaskrequestmessagessent.` |
| ≈P.176 | 第5章 Routing › Configure Routing Parameters for the Switch | `Use Routing ModetoselectEnableorDisable.` |
| ≈P.176 | 第5章 Routing › Configure Routing Parameters for the Switch | `… packets that are allowedperburstinterval.` |
| ≈P.176 | 第5章 Routing › Configure Routing Parameters for the Switch | `…mit Burst Size to controltheICMPerrorpacketsbyspecifying the number of ICM…` |
| ≈P.176 | 第5章 Routing › Configure Routing Parameters for the Switch | `UseClick toConfigureGlobalDefaultGatewaytoedittheGlobalDefaultGatewayfield.` |
| ≈P.176 | 第5章 Routing › Configure Routing Parameters for the Switch | `…se Global Default Gatewaytosettheglobaldefaultgatewaytothemanuallyconfiguredvalue.` |
| ≈P.177 | 第5章 Routing › Configure Routing Parameters for the Switch | `…an be configured. Ifyouinvokethiscommandmultiple times, each comma…` |
| ≈P.178 | 第5章 Routing › Configure Routing Parameters for the Switch | `…e total number of inputdatagramsreceived from interfaces, …` |
| ≈P.178 | 第5章 Routing › Configure Routing Parameters for the Switch | `…inal destination. InentitiesthatdonotactasIPgateways, this counter inc…` |
| ≈P.178 | 第5章 Routing › Configure Routing Parameters for the Switch | `…ived successfully butdiscardedbecauseofanunknownorunsupportedprotocol.` |
| ≈P.178 | 第5章 Routing › Configure Routing Parameters for the Switch | `… of buffer space. Thiscounterdoesnotincludeanydatagramsdiscardedwhileawaitingre-assembly.` |
| ≈P.178 | 第5章 Routing › Configure Routing Parameters for the Switch | `…ion. This counter doesnotincludeanydatagramscountedinipForwDatagrams.` |
| ≈P.178 | 第5章 Routing › Configure Routing Parameters for the Switch | `…e held while they areawaitingreassemblyatthisentity.` |
| ≈P.181 | 第5章 Routing › Configure Routing Parameters for the Switch | `…. This value does notincludeerrorsdiscoveredoutsidetheICMPLayersuchastheinabilityofIPtoroutetheresultantdatagram. In some implemen…` |
| ≈P.182 | 第5章 Routing › Configure Routing Parameters for the Switch | `…ng>IP>Advanced>IP InterfaceConfiguration.` |
| ≈P.182 | 第5章 Routing › Configure Routing Parameters for the Switch | `…face in unit/slot/portformatandclicktheGobutton. The entry corres…` |
| ≈P.182 | 第5章 Routing › Configure Routing Parameters for the Switch | `…ess Configuration MethodtoenterthemethodbywhichanIPaddressisconfigured on the interface.` |
| ≈P.183 | 第5章 Routing › Configure Routing Parameters for the Switch | `UseEncapsulationTypetoselectthelinklayerencapsulationtype for packets trans…` |
| ≈P.184 | 第5章 Routing › Configure Routing Parameters for the Switch | `…IP Address field, addasecondaryIPaddresstotheselectedinterface.` |
| ≈P.184 | 第5章 Routing › Configure Routing Parameters for the Switch | `…n of theinterface’sIPaddressthatisusedtoidentifytheattached network. This val…` |
| ≈P.185 | 第5章 Routing › IPv6 | `… Hop Limit field, enteravaluefortheunicasthopcountused in IPv6 packets o…` |
| ≈P.185 | 第5章 Routing › IPv6 | `IntheICMPv6RateLimitErrorIntervalfield, specifythenumber…` |
| ≈P.185 | 第5章 Routing › IPv6 | `… this field to 0. Thevalidrateintervalmustbeintherange0to2147483647mseco…` |
| ≈P.187 | 第5章 Routing › IPv6 | `…face in unit/slot/portformatandclicktheGobutton.The entry corresp…` |
| ≈P.187 | 第5章 Routing › IPv6 | `Click EnableorDisableintheIPv6Modelist.` |
| ≈P.187 | 第5章 Routing › IPv6 | `…e list, select to EnableorDisabletheroutingmodeofaninterface. The default is D…` |
| ≈P.187 | 第5章 Routing › IPv6 | `… Admin Mode list, selecttoEnableorDisableIPv6mode.` |
| ≈P.188 | 第5章 Routing › IPv6 | `IntheAdvNSIntervalfield, specify there tr…` |
| ≈P.188 | 第5章 Routing › IPv6 | `…le to specify the routeradvertisementotherstatefulconfigurationflag.` |
| ≈P.188 | 第5章 Routing › IPv6 | `…or Disable router advertisementsuppression on an interface.` |
| ≈P.188 | 第5章 Routing › IPv6 | `In the DestinationUnreachables list, select to E…` |
| ≈P.188 | 第5章 Routing › IPv6 | `… of an interface. ThedefaultvalueisDisable.` |
| ≈P.189 | 第5章 Routing › IPv6 | `IntheEUI64list, selecttoEnableorDisablethespecified64-bit unicast pre…` |
| ≈P.189 | 第5章 Routing › IPv6 | `InthePreferredLifeTimefield, specify the rout…` |
| ≈P.189 | 第5章 Routing › IPv6 | `Thisspecifieswhethertheselectedprefixcanbeusedforon-link determinatio…` |
| ≈P.190 | 第5章 Routing › IPv6 | `…the IPV6 address. ThestateisTENTifroutingisdisabledorDADfails. The state is Act…` |
| ≈P.192 | 第5章 Routing › IPv6 | `ReceivedDatagramsDiscardedDueToMTU` |
| ≈P.192 | 第5章 Routing › IPv6 | `…size exceeded the linkMTUofoutgoinginterface.` |
| ≈P.192 | 第5章 Routing › IPv6 | `…for example, ::0) andunsupportedaddresses (such as addresse…` |
| ≈P.192 | 第5章 Routing › IPv6 | `ReceivedDatagramsDiscardedDutToTruncatedData` |
| ≈P.192 | 第5章 Routing › IPv6 | `… of buffer space. Thiscounterdoesnotincludeanydatagramsdiscardedwhileawaitingre-assembly.` |
| ≈P.193 | 第5章 Routing › IPv6 | `…sthat this entity successfullytransmitted from this output …` |
| ≈P.193 | 第5章 Routing › IPv6 | `DatagramsFailedToFragment` |
| ≈P.194 | 第5章 Routing › IPv6 | `Thenumberofmulticastpacketsreceivedbytheinterface.` |
| ≈P.194 | 第5章 Routing › IPv6 | `ThenumberofICMPDestinationUnreachablemessagesreceivedbytheinterface.` |
| ≈P.194 | 第5章 Routing › IPv6 | `ThenumberofICMPPacketTooBigmessagesreceivedbytheinterface.` |
| ≈P.195 | 第5章 Routing › IPv6 | `ICMPv6MessagesNotTransmittedDueToError` |
| ≈P.195 | 第5章 Routing › IPv6 | `…theinabilityofIPv6toroutetheresultantdatagram. In some implemen…` |
| ≈P.196 | 第5章 Routing › IPv6 | `…ation Unreachable/CommunicationAdministratively Prohibited messag…` |
| ≈P.198 | 第5章 Routing › IPv6 | `ICMPv6 Group MembershipResponseMessages Transmitted` |
| ≈P.198 | 第5章 Routing › IPv6 | `UsetheSearchByfieldtosearch for IPv6 routes b…` |
| ≈P.198 | 第5章 Routing › IPv6 | `Theinterfacewhosesettingsaredisplayedinthe current table row…` |
| ≈P.199 | 第5章 Routing › IPv6 | `Reach. PositiveconfirmationwasreceivedwithinthelastReachableTimemillisecondsthattheforwardpathtotheneighborwasfunctioningproperly. While in REACH s…` |
| ≈P.199 | 第5章 Routing › IPv6 | `…e in STALE state, thedevicetakesnoactionuntilapacketissent.` |
| ≈P.199 | 第5章 Routing › IPv6 | `…OBE_TIME seconds. IfnoreachabilityconfirmationisreceivedwithinDELAY_FIRST_PROBE_TIME …` |
| ≈P.200 | 第5章 Routing › IPv6 | `Click fromtheInterfacelisttospecify in unit/slot/port…` |
| ≈P.200 | 第5章 Routing › IPv6 | `Specify the route Preferenceoftheconfiguredroute.` |
| ≈P.201 | 第5章 Routing › IPv6 | `…y other protocol. Thebestroutetoadestinationischosenbyselectingtheroute with the lowest p…` |
| ≈P.202 | 第5章 Routing › VLAN Overview | `…led for the VLAN, andtheMACDAofaninboundunicastpacketisthatoftheinternal bridge-router int…` |
| ≈P.203 | 第5章 Routing › VLAN Overview | `UseIPAddresstoentertheIPaddresstobeconfigured for the VLAN rout…` |
| ≈P.203 | 第5章 Routing › Address Resolution Protocol Overview | `…net Protocol (IP) andisusedtotranslateanIPaddress to a media (MAC) …` |
| ≈P.204 | 第5章 Routing › Address Resolution Protocol Overview | `…etwork. ARP cache entriesarelearnedbyexaminingthesourceinformationintheARPpacketpayloadfields, regardlessof whe…` |
| ≈P.206 | 第5章 Routing › Address Resolution Protocol Overview | `UseIPAddresstoentertheIPaddress to add.` |
| ≈P.206 | 第5章 Routing › Address Resolution Protocol Overview | `ItmustbetheIPaddressofadevice on a subnet attac…` |
| ≈P.208 | 第5章 Routing › Address Resolution Protocol Overview | `ThestaticARPentryisaddedtotheswitch.` |
| ≈P.208 | 第5章 Routing › Address Resolution Protocol Overview | `TodeletetheselectedstaticARPentryfromtheswitch,Click Delete.` |
| ≈P.208 | 第5章 Routing › Address Resolution Protocol Overview | `… enter an integer thatspecifiesthemaximumnumberofentriesfortheARPcache.` |
| ≈P.209 | 第5章 Routing › Address Resolution Protocol Overview | `Totalnumberofentriesinthe ARP table.` |
| ≈P.209 | 第5章 Routing › Address Resolution Protocol Overview | `Totalnumberofconfigured static entries in…` |
| ≈P.211 | 第5章 Routing › Configure RIP | `IntheDefaultInformationOriginatefield,select to Enable …` |
| ≈P.212 | 第5章 Routing › Configure RIP | `…face in unit/slot/portformatandclicktheGobutton.` |
| ≈P.212 | 第5章 Routing › Configure RIP | `…end RIP version 2–formattedpacketsthroughbroadcast.` |
| ≈P.212 | 第5章 Routing › Configure RIP | `Click EnableorDisablefromtheRIPModelist.` |
| ≈P.212 | 第5章 Routing › Configure RIP | `…e, you must first enablenetworkdirectedbroadcastmodeonthecorrespondinginterface. The default valu…` |
| ≈P.213 | 第5章 Routing › Configure RIP | `…ribute Mode list, selecttoEnableorDisableRIPredistributemode.The default is Di…` |
| ≈P.213 | 第5章 Routing › Configure RIP | `UsetheDistributeListfieldtosettheaccesslistthatfilterstheroutestoberedistributedbythe destination proto…` |
| ≈P.214 | 第5章 Routing › Configure RIP | `Tip: A1inthemaskindicatesadonotcareinthecorrespondingaddressbit.` |
| ≈P.215 | 第5章 Routing › Configure Router Discovery | `… Discovery>Router DiscoveryConfiguration.` |
| ≈P.215 | 第5章 Routing › Configure Router Discovery | `Use Interfacetoselecttherouterinterface.` |
| ≈P.215 | 第5章 Routing › Configure Router Discovery | `Use Advertise AddresstoselectEnableorDisable.` |
| ≈P.215 | 第5章 Routing › Configure Router Discovery | `…time (in seconds) allowedbetweenrouteradvertisementssentfromtheinterface.` |
| ≈P.217 | 第5章 Routing › Configure Router Discovery | `…value (inseconds) tobeusedasthelifetimefieldinrouter advertisements se…` |
| ≈P.217 | 第5章 Routing › Configure Router Discovery | `…ence level of the routerasadefaultrouterrelativeto other routers on …` |
| ≈P.217 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `ConfigureVirtualRouterRedundancyProtocol` |
| ≈P.217 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `TheVRIDfieldisconfigurableonlyifyouarecreatinganewvirtualrouter. Enter the VRID. …` |
| ≈P.219 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `TheVRIDfieldisconfigurableonlyifyouarecreatinganewvirtualrouter. The valid values…` |
| ≈P.219 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `…outer's priority, providedthemasterisnottheownerofthevirtualrouter IP address. The d…` |
| ≈P.220 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `0-None. No authenticationisperformed. The default is N…` |
| ≈P.220 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `…the Status field, selecttheActiveorInactive option to start o…` |
| ≈P.220 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `…VRRP and a backup virtualroutertransitionstobecomeanewmaster.` |
| ≈P.222 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `Thenonconfigurablefield, Tracked Interfac…` |
| ≈P.224 | 第5章 Routing › ConfigureVirtualRouterRedundancyProtocol | `TheVRIDfortheselectedvirtualrouter.` |
| ≈P.227 | 第6章 OSPF and OSPFv3 › OSPF | `…integer in dotted-decimalformatthatuniquelyidentifiestherouter within the autono…` |
| ≈P.227 | 第6章 OSPF and OSPFv3 › OSPF | `… Originate field, selecttheEnableorDisable option.` |
| ≈P.227 | 第6章 OSPF and OSPFv3 › OSPF | `…ou select Enable, OSPForiginatesanexternalLSAadvertisingadefaultroute(0.0.0.0/0.0.0.0).…` |
| ≈P.227 | 第6章 OSPF and OSPFv3 › OSPF | `… option is False, OSPForiginatesadefaultrouteonlyifadefaultrouteisalreadyintherouter’sroutingtable.` |
| ≈P.229 | 第6章 OSPF and OSPFv3 › OSPF | `…ou select Enable, OSPFisactivatedfortheswitch. The default valu…` |
| ≈P.229 | 第6章 OSPF and OSPFv3 › OSPF | `ConfiguretheSPFDelayTime.` |
| ≈P.229 | 第6章 OSPF and OSPFv3 › OSPF | `…lay; that is, the SPFcalculationisstarted upon a topology c…` |
| ≈P.229 | 第6章 OSPF and OSPFv3 › OSPF | `ConfiguretheSPFHoldTime.` |
| ≈P.230 | 第6章 OSPF and OSPFv3 › OSPF | `…o delay; that is, twoSPFcalculationscanbedone, one immediately …` |
| ≈P.230 | 第6章 OSPF and OSPFv3 › OSPF | `UsetheExternalLSDBLimitfieldtosetthenumberoftheexternalLSDBlimitforOSPF.` |
| ≈P.230 | 第6章 OSPF and OSPFv3 › OSPF | `…et identically in allroutersattachedtotheOSPFbackboneand/or any regular OS…` |
| ≈P.230 | 第6章 OSPF and OSPFv3 › OSPF | `UsetheMaximumPathsfieldtosetthenumberofpathsthatOSPFcanreport for a given desti…` |
| ≈P.230 | 第6章 OSPF and OSPFv3 › OSPF | `…st is configured, thelinkcostiscomputedbydividing the reference ban…` |
| ≈P.230 | 第6章 OSPF and OSPFv3 › OSPF | `… from the list to configuretheglobalpassivemodesettingforallOSPFinterfaces.` |
| ≈P.230 | 第6章 OSPF and OSPFv3 › OSPF | `Configuringthisfieldoverwritesanypresentinterfacelevelpassivemodesetting. OSPF does not fo…` |
| ≈P.231 | 第6章 OSPF and OSPFv3 › OSPF | `…iven OSPF area, a routeroriginatesseveralLSAs. Each router orig…` |
| ≈P.232 | 第6章 OSPF and OSPFv3 › OSPF | `Thefollowingtabledescribesthenonconfigurabledatathatisdisplayed.` |
| ≈P.232 | 第6章 OSPF and OSPFv3 › OSPF | `…s initially zero, andiscalculatedineachSPF pass.` |
| ≈P.233 | 第6章 OSPF and OSPFv3 › OSPF | `…tering the metric valuetobeappliedforthedefaultrouteadvertised to the stub area.` |
| ≈P.233 | 第6章 OSPF and OSPFv3 › OSPF | `Theareaisconfiguredasastub area.` |
| ≈P.234 | 第6章 OSPF and OSPFv3 › OSPF | `…s initially zero, andiscalculatedineachSPF pass.` |
| ≈P.235 | 第6章 OSPF and OSPFv3 › OSPF | `…tric Value field, setthedefaultmetricvaluefordefaultinformationoriginate. The value range …` |
| ≈P.236 | 第6章 OSPF and OSPFv3 › OSPF | `Candidate. Causetheroutertoparticipateinthetranslatorelectionprocesswhenitattainsborderrouterstatus.` |
| ≈P.236 | 第6章 OSPF and OSPFv3 › OSPF | `IntheTranslatorStabilityInterval field, configure …` |
| ≈P.236 | 第6章 OSPF and OSPFv3 › OSPF | `TheareaisconfiguredasanNSSAarea.` |
| ≈P.236 | 第6章 OSPF and OSPFv3 › OSPF | `…s initially zero, andiscalculatedineachSPF pass.` |
| ≈P.237 | 第6章 OSPF and OSPFv3 › OSPF | `…k state database, andtocomparethelinkstatedatabaseoftworouters.` |
| ≈P.239 | 第6章 OSPF and OSPFv3 › OSPF | `…face in unit/slot/portformatandclicktheGobutton. The entry corres…` |
| ≈P.239 | 第6章 OSPF and OSPFv3 › OSPF | `…nable admin mode. Thefollowinginformationisdisplayedonlyif admin mode is ena…` |
| ≈P.239 | 第6章 OSPF and OSPFv3 › OSPF | `…. The defaultis1, whichisthehighestrouterpriority. A value of 0 ind…` |
| ≈P.239 | 第6章 OSPF and OSPFv3 › OSPF | `ConfiguretheRetransmitIntervalbyenteringtheOSPFretransmitintervalforthespecifiedinterface.` |
| ≈P.240 | 第6章 OSPF and OSPFv3 › OSPF | `…dvertisements for adjacenciesbelongingtothisrouterinterface. This value is al…` |
| ≈P.240 | 第6章 OSPF and OSPFv3 › OSPF | `…nfigure the Hello IntervalbyenteringtheOSPFhellointervalforthespecifiedinterfaceinseconds.` |
| ≈P.240 | 第6章 OSPF and OSPFv3 › OSPF | `…value is Disable (MTUmismatchdetectionisenabled).` |
| ≈P.240 | 第6章 OSPF and OSPFv3 › OSPF | `ConfigurePassiveModebyselecting Enable or Disable…` |
| ≈P.240 | 第6章 OSPF and OSPFv3 › OSPF | `…ult, meaning that thepassivemodedefaultisDisable.` |
| ≈P.241 | 第6章 OSPF and OSPFv3 › OSPF | `YouarepromptedtoenteranIDonlyifyouselectEncryptastheauthenticationtype. The I Dis a numb…` |
| ≈P.241 | 第6章 OSPF and OSPFv3 › OSPF | `Thefollowingtabledescribesthenonconfigurabledatathatisdisplayed.` |
| ≈P.242 | 第6章 OSPF and OSPFv3 › OSPF | `…ers are disabled, andtherearenoadjacenciesassociatedwiththeinterface.` |
| ≈P.242 | 第6章 OSPF and OSPFv3 › OSPF | `…ware or software. Theinterfaceisunavailableforregulardatatraffic. You can get info…` |
| ≈P.242 | 第6章 OSPF and OSPFv3 › OSPF | `…d to the network. TheroutermustalsooriginateanetworkLSAforthenetworknode. The network LSA …` |
| ≈P.242 | 第6章 OSPF and OSPFv3 › OSPF | `…attached network. Itispromotedtodesignatedrouterifthepresentdesignatedrouterfails. The route resta …` |
| ≈P.242 | 第6章 OSPF and OSPFv3 › OSPF | `…e is connected to abroadcastonwhichotherroutersarethedesignatedrouterandbackupdesignatedrouter. The router attem…` |
| ≈P.243 | 第6章 OSPF and OSPFv3 › OSPF | `…vertising router. ThedesignatedrouterisidentifiedherebyitsrouterID. The value 0.0.0.…` |
| ≈P.244 | 第6章 OSPF and OSPFv3 › OSPF | `…s initially zero, andiscalculatedineachSPF pass.` |
| ≈P.244 | 第6章 OSPF and OSPFv3 › OSPF | `…s initially zero, andiscalculatedineachSPFpass.` |
| ≈P.244 | 第6章 OSPF and OSPFv3 › OSPF | `…ce and is not the AllDrRoutersorAllSpfRoutersmulticast addresses.` |
| ≈P.247 | 第6章 OSPF and OSPFv3 › OSPF | `…. OnNBMAnetworks, hellopacketscanstillbesenttoDownneighbors, although ata red…` |
| ≈P.247 | 第6章 OSPF and OSPFv3 › OSPF | `…eighbor. However, bidirectionalcommunicationwasnotyetestablishedwiththeneighbor (for example, the…` |
| ≈P.247 | 第6章 OSPF and OSPFv3 › OSPF | `Exchange Start. Thisisthefirststepincreatinganadjacencybetweenthetwoneighboring routers. The goal…` |
| ≈P.247 | 第6章 OSPF and OSPFv3 › OSPF | `Exchange. Therouterisdescribingitsentirelinkstatedatabasebysendingdatabasedescriptionpacketstotheneighbor. The link state r…` |
| ≈P.249 | 第6章 OSPF and OSPFv3 › OSPF | `Neighbor uptime; howlongsincetheadjacencylastreachedtheFullstate.` |
| ≈P.250 | 第6章 OSPF and OSPFv3 › OSPF | `…iguration screen. TochangetherouterIDyoumustfirstdisableOSPF. After you set th…` |
| ≈P.252 | 第6章 OSPF and OSPFv3 › OSPF | `TheOptionsfieldinthelinkstateadvertisementheaderindicateswhichoptional capabilities are …` |
| ≈P.252 | 第6章 OSPF and OSPFv3 › OSPF | `…rded according to thestandardspecifications.` |
| ≈P.253 | 第6章 OSPF and OSPFv3 › OSPF | `…value is 0.0.0.0, althoughthisisnotavalid router ID.` |
| ≈P.255 | 第6章 OSPF and OSPFv3 › OSPF | `ThelinkstateIDidentifiesthepieceofthe routing domain th…` |
| ≈P.255 | 第6章 OSPF and OSPFv3 › OSPF | `…is being flooded, orwhileitisbeingheldinarouter's memory. This fi…` |
| ≈P.256 | 第6章 OSPF and OSPFv3 › OSPF | `Virtuallinkscanbeconfiguredbetweenanypairofareaborderroutershavinginterfacestoacommon (non-backbone) ar…` |
| ≈P.256 | 第6章 OSPF and OSPFv3 › OSPF | `IntheIftransitDelayIntervalfield, enter the OSPF t…` |
| ≈P.256 | 第6章 OSPF and OSPFv3 › OSPF | `…t Interval field, entertheOSPFretransmitinterval for the specified…` |
| ≈P.256 | 第6章 OSPF and OSPFv3 › OSPF | `…dvertisements for adjacenciesbelongingtothisrouterinterface. Thisvalueisalsou…` |
| ≈P.256 | 第6章 OSPF and OSPFv3 › OSPF | `Encrypt. IfyouselectEncryptyouarepromptedtoenterbothanauthenticationkeyand an authentication…` |
| ≈P.256 | 第6章 OSPF and OSPFv3 › OSPF | `…leges; otherwise, itisdisplayedasasterisks.` |
| ≈P.256 | 第6章 OSPF and OSPFv3 › OSPF | `Toremovethespecifiedvirtual link from the swi…` |
| ≈P.257 | 第6章 OSPF and OSPFv3 › OSPF | `…r initial values. Allinterfacetimersaredisabled, andtherearenoadj…` |
| ≈P.257 | 第6章 OSPF and OSPFv3 › OSPF | `…to elect a backup designatedrouteroradesignated router until it t…` |
| ≈P.257 | 第6章 OSPF and OSPFv3 › OSPF | `…the virtual link. Onenteringthisstatetherouterattemptstoformanadjacencywiththeneighboringrouter. hello packets ar…` |
| ≈P.257 | 第6章 OSPF and OSPFv3 › OSPF | `…attached network. Adjacenciesareestablished to all other rout…` |
| ≈P.258 | 第6章 OSPF and OSPFv3 › OSPF | `…esignated Router. TheinterfaceisconnectedtoabroadcastorNBMAnetworkonwhichotherrouterswereselectedtobethedesignatedrouterandbackupdesignatedroutereither. Therouterattempt…` |
| ≈P.259 | 第6章 OSPF and OSPFv3 › OSPF | `…r initial values. Allinterfacetimersaredisabled, andtherearenoadj…` |
| ≈P.259 | 第6章 OSPF and OSPFv3 › OSPF | `…ts. The router is notallowedtoelectabackup designated router…` |
| ≈P.259 | 第6章 OSPF and OSPFv3 › OSPF | `…the virtual link. Onenteringthisstatetherouterattemptstoformanadjacencywiththeneighboringrouter. hello packets ar…` |
| ≈P.260 | 第6章 OSPF and OSPFv3 › OSPF | `…d to the network. Theroutermustalsooriginateanetwork-LSA for the netwo…` |
| ≈P.260 | 第6章 OSPF and OSPFv3 › OSPF | `…esignated Router. TheinterfaceisconnectedtoabroadcastorNBMAnetworkonwhichotherrouterswereselectedtobethedesignatedrouterandbackupdesignatedroutereither. Therouterattempt…` |
| ≈P.261 | 第6章 OSPF and OSPFv3 › OSPF | `… the Source menu, selectfromthelistofavailable source routes tha…` |
| ≈P.261 | 第6章 OSPF and OSPFv3 › OSPF | `SettheTagfieldinroutesredistributed.` |
| ≈P.261 | 第6章 OSPF and OSPFv3 › OSPF | `Thisfielddisplaysthetagifthesourcewaspreconfigured; otherwise, the t…` |
| ≈P.262 | 第6章 OSPF and OSPFv3 › OSPF | `…he Sub nets list, selectwhetherthesubnettedrouteswillberedistributed(Enable) ornot (Di…` |
| ≈P.262 | 第6章 OSPF and OSPFv3 › OSPF | `…sthe routes to be redistributedbythedestination protocol.` |
| ≈P.262 | 第6章 OSPF and OSPFv3 › OSPF | `Tip: A1inthemaskindicatesadonotcareinthecorrespondingaddressbit.` |
| ≈P.263 | 第6章 OSPF and OSPFv3 › OSPFv3 | `… enabled.You must configurearouterIDbeforeOSPFv3canbecomeoperatio…` |
| ≈P.264 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…the Metric field, specifythemetricofthedefaultroute.` |
| ≈P.265 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…more information, seeConfiguretheRouterIPonpage325.` |
| ≈P.266 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ow interval of 0, therouterdoesnotleavetheoverflow state until it is…` |
| ≈P.266 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…xternal-LSAs that canbestoredinthedatabase.` |
| ≈P.266 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…hat can be saved. Thevalidrangeofvaluesis–1 to 2147483647. …` |
| ≈P.266 | 第6章 OSPF and OSPFv3 › OSPFv3 | `UsetheMaximumPathsfieldtoconfigurethemaximumnumberofpathsthatOSPFv3canreport to a gi…` |
| ≈P.267 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…bled implies that therouterisanareaborderrouter. Disabled implies…` |
| ≈P.267 | 第6章 OSPF and OSPFv3 › OSPFv3 | `… does not include newerinstantiationsofself-originated LSAs.` |
| ≈P.267 | 第6章 OSPF and OSPFv3 › OSPFv3 | `Thefollowingtabledescribesthenonconfigurabledatathatisdisplayed.` |
| ≈P.267 | 第6章 OSPF and OSPFv3 › OSPFv3 | `… enter the metric valuetobeappliedforthedefaultrouteadvertisedinto the stub area.` |
| ≈P.268 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…sisinitiallyzero, andiscalculatedineachSPF Pass.` |
| ≈P.269 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ble, summary LSAs areimportedintostubareas.` |
| ≈P.270 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…he type of metric specifiedintheMetricValuefield. Options areas fo…` |
| ≈P.270 | 第6章 OSPF and OSPFv3 › OSPFv3 | `Click theTranslatorRoleofthe NSSA.Options area…` |
| ≈P.270 | 第6章 OSPF and OSPFv3 › OSPFv3 | `IntheTranslatorStabilityInterval field,configure t…` |
| ≈P.270 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ibute Mode field, selecttoEnableorDisable.` |
| ≈P.271 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…s initially zero, andiscalculatedineachSPF pass.` |
| ≈P.271 | 第6章 OSPF and OSPFv3 › OSPFv3 | `Disabled. ThecandidateNSSAborderrouterisNOTtranslatingType7LSAsintoType5.` |
| ≈P.273 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…face in unit/slot/portformatandclicktheGobutton.` |
| ≈P.273 | 第6章 OSPF and OSPFv3 › OSPFv3 | `Click thecheckboxnexttotheInterfaceforwhichdataistobedisplayedorconfigured.` |
| ≈P.273 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…t does not exist, theareaiscreatedwithdefaultvalues.` |
| ≈P.273 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…nable admin mode. Thefollowinginformationisdisplayedonlyif admin mode is ena…` |
| ≈P.274 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…The default is 1, whichisthehighestrouterpriority. A value of 0 ind…` |
| ≈P.274 | 第6章 OSPF and OSPFv3 › OSPFv3 | `ConfiguretheRetransmitIntervalbyenteringtheOSPFv3retransmitinterva…` |
| ≈P.274 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…dvertisements for adjacenciesbelongingtothisrouterinterface. This value is al…` |
| ≈P.274 | 第6章 OSPF and OSPFv3 › OSPFv3 | `ConfiguretheHelloIntervalbyenteringtheOSPFv3hellointervalfort…` |
| ≈P.275 | 第6章 OSPF and OSPFv3 › OSPFv3 | `ConfigurePassiveModebyselecting Enable or Disable…` |
| ≈P.275 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ult, meaning that thepassivemodedefaultisDisable.` |
| ≈P.275 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…twork Type on the interfacebyselectingeitherBroadcastor` |
| ≈P.275 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…omorethantwoOSPFv3routerscanbepresentonapoint-to-point link. Th…` |
| ≈P.275 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…The default is 1. MetricCostisconfigurableonlyifOSPFv3 is initialized o…` |
| ≈P.276 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ers are disabled, andtherearenoadjacenciesassociatedwiththeinterface.` |
| ≈P.276 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…are advertised in routerLSAsassinglehostroutes, whose destinatio…` |
| ≈P.276 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ed hello packets. Therouterisnotallowedtoelectabackupdesignatedrouteroradesignatedrouteruntilittransitionsoutofwaitingstate. This prevents un…` |
| ≈P.276 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…d to the network. Theroutermustalsooriginateanetwork-LSA for the netwo…` |
| ≈P.276 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…attached network. Itispromotedtodesignatedrouterifthepresentdesignatedrouterfails. The route resta …` |
| ≈P.276 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…esignated Router. Theinterfaceisconnectedtoabroadcastor NBMA network on w…` |
| ≈P.276 | 第6章 OSPF and OSPFv3 › OSPFv3 | `Tip: ThestateisdisplayedonlyiftheOSPFv3 Admin mode is en…` |
| ≈P.278 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…s initially zero, andiscalculatedineachSPF pass.` |
| ≈P.278 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…s initially zero, andiscalculatedineachSPFpass.` |
| ≈P.279 | 第6章 OSPF and OSPFv3 › OSPFv3 | `ThenumberofOSPFv3packetstransmittedonthe interface.` |
| ≈P.279 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…header identifies thepacketasbelongingtothebackbone, but OSPFv3 does …` |
| ≈P.280 | 第6章 OSPF and OSPFv3 › OSPFv3 | `ThenumberofLSacknowledgements received on this …` |
| ≈P.281 | 第6章 OSPF and OSPFv3 › OSPFv3 | `TheinterfaceIDthattheneighboradvertisesinitshello packets on this l…` |
| ≈P.281 | 第6章 OSPF and OSPFv3 › OSPFv3 | `The stateoftherelationshipwiththisneighbor.` |
| ≈P.282 | 第6章 OSPF and OSPFv3 › OSPFv3 | `AS-External LSA. ThisLSAtypedescribesapathtoaprefixexternaltotheautonomoussystemandisoriginatedbyanautonomous system border rou…` |
| ≈P.284 | 第6章 OSPF and OSPFv3 › OSPFv3 | `ThelinkstateIDidentifiesthepieceofthe routing domain th…` |
| ≈P.284 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…is being flooded, orwhileitisbeingheldinarouter's memory. This fi…` |
| ≈P.285 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ast datagrams are forwardedaccordingtothestandardspecifications.` |
| ≈P.285 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ld, entertheOSPFv3hellointervalforthespecifiedinterfaceinseconds.` |
| ≈P.285 | 第6章 OSPF and OSPFv3 › OSPFv3 | `Thisparametermustbethesameforallroutersattachedtoanetwork. The valid values…` |
| ≈P.285 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ld, entertheOSPFv3transitdelayforthespecifiedinterface.` |
| ≈P.285 | 第6章 OSPF and OSPFv3 › OSPFv3 | `IntheRetransmitIntervalfield, entertheOSPFv3re…` |
| ≈P.285 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…dvertisements for adjacenciesbelongingtothisrouterinterface. This value is al…` |
| ≈P.286 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…r initial values. Allinterfacetimersaredisabled, andtherearenoadj…` |
| ≈P.286 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…the virtual link. Onenteringthisstatetherouterattemptstoformanadjacency with the neighbor…` |
| ≈P.286 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…ted router fails. Therouterestablishesadjacencies to all other rout…` |
| ≈P.286 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…esignated Router. TheinterfaceisconnectedtoabroadcastorNBMAnetwork on which other ro…` |
| ≈P.287 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…r initial values. Allinterfacetimersaredisabled, andtherearenoadj…` |
| ≈P.287 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…of waiting state. Thispreventsunnecessarychangesofbackupdesignatedrouter.` |
| ≈P.287 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…the virtual link. Onenteringthisstatetherouterattemptstoformanadjacencywiththeneighboringrouter. hello packets ar…` |
| ≈P.288 | 第6章 OSPF and OSPFv3 › OSPFv3 | `…esignated Router. TheinterfaceisconnectedtoabroadcastorNBMAnetworkonwhichotherrouterswereselectedtobethedesignatedrouterandbackupdesignatedroutereither. Therouterattempt…` |
| ≈P.289 | 第6章 OSPF and OSPFv3 › OSPFv3 | `… the Source menu, selectfromthelistofavailable source routes tha…` |
| ≈P.289 | 第6章 OSPF and OSPFv3 › OSPFv3 | `IntheRedistributeOptionlist, select to Enable…` |
| ≈P.289 | 第6章 OSPF and OSPFv3 › OSPFv3 | `SettheTagfieldinroutesredistributed.` |
| ≈P.292 | 第7章 Multicast Routing › Multicast Overview | `…face in unit/slot/portformatandclicktheGobutton.` |
| ≈P.292 | 第7章 Multicast Routing › Multicast Overview | `… a multicast data packetisnotforwardedfromtheselectedinterface.` |
| ≈P.292 | 第7章 Multicast Routing › Multicast Overview | `…ce are forwarded. Youmustconfigureatleast one router interf…` |
| ≈P.294 | 第7章 Multicast Routing › Multicast Overview | `… the first entry, followedbytheremainingentries. An exact match i…` |
| ≈P.296 | 第7章 Multicast Routing › Multicast Overview | `…orentry ages out, andisnotapplicableiftheneighborrouter's state is down.` |
| ≈P.297 | 第7章 Multicast Routing › Multicast Overview | `…witch information.Thefollowingtabledescribesthenonconfigurabledatathatisdisplayed.` |
| ≈P.298 | 第7章 Multicast Routing › Multicast Overview | `…y means the route isanaggregateforwhichnonext-hop interface exi…` |
| ≈P.299 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `ThissetstheadministrativestatusofIGMPintheroutertoactiveorinactive. The default is D…` |
| ≈P.299 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `…cast>IGMP>Routing InterfaceConfiguration.` |
| ≈P.300 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `…face in unit/slot/portformatandclicktheGobutton.` |
| ≈P.300 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `… field, enter the versionofIGMPtoconfigurefortheselectedinterface.` |
| ≈P.301 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `…r the last member queryintervalintenthsofasecond.` |
| ≈P.301 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `…ies to be sent on receivingaleavegroupreport.` |
| ≈P.303 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `… the first entry, followedbytheremainingentries. An exact match i…` |
| ≈P.305 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `…, that entry with thematchinghroupIPisdisplayedasthefirstentry, followed by the …` |
| ≈P.308 | 第7章 Multicast Routing › Configure Multicast IGMP Settings | `… addressthat is a memberofthismulticastgroup. This is the amou…` |
| ≈P.310 | 第7章 Multicast Routing › Configure PIM Settings | `…y connected LANs. TheSSMservicemodelcanbe implemented with …` |
| ≈P.310 | 第7章 Multicast Routing › Configure PIM Settings | `IntheSSMGroupAddressfield, enter the source…` |
| ≈P.312 | 第7章 Multicast Routing › Configure PIM Settings | `…ect the Enable or Disableoptiontosettheadministrativestatus of PIM in the rou…` |
| ≈P.312 | 第7章 Multicast Routing › Configure PIM Settings | `…o Interval field, enterthetimeinsecondsbetweenthetransmissionofPIM hello messages on…` |
| ≈P.312 | 第7章 Multicast Routing › Configure PIM Settings | `…in/Prune Interval,enterthetimeinsecondsatwhichPIMJoin/Prune messages ar…` |
| ≈P.312 | 第7章 Multicast Routing › Configure PIM Settings | `…Enable or Disable optiontosetthebootstraprouter (BSR) border stat…` |
| ≈P.312 | 第7章 Multicast Routing › Configure PIM Settings | `EntertheDRPriorityfortheselectedinterface.` |
| ≈P.314 | 第7章 Multicast Routing › Configure PIM Settings | `Theinterfaceonwhichtheneighborisdisplayed.` |
| ≈P.314 | 第7章 Multicast Routing › Configure PIM Settings | `The interfaceonwhichtheneighborisdisplayed.` |
| ≈P.314 | 第7章 Multicast Routing › Configure PIM Settings | `EntertheGroupAddresstransmittedincandidate-RP-advertisements…` |
| ≈P.315 | 第7章 Multicast Routing › Configure PIM Settings | `…>IP Multicast>PIM>BSRCandidateConfiguration.` |
| ≈P.315 | 第7章 Multicast Routing › Configure PIM Settings | `EntertheC-BSRHashMaskLengthtobeadvertisedinbootstrapmessages.` |
| ≈P.316 | 第7章 Multicast Routing › Configure PIM Settings | `ClicktheDeletebuttontoremove the configured Ha…` |
| ≈P.316 | 第7章 Multicast Routing › Configure PIM Settings | `Table 126. MulticastBSRCandidateConfiguration` |
| ≈P.316 | 第7章 Multicast Routing › Configure PIM Settings | `TheIPaddressoftheelectedBSR.` |
| ≈P.316 | 第7章 Multicast Routing › Configure PIM Settings | `Next CandidateRPAdvertisement (hh:mm:ss)` |
| ≈P.318 | 第7章 Multicast Routing › Configure the Multicast Admin Boundary | `ThecombinationofthemaskandthegroupIPgivestherangeofadministrativelyscopedaddressesfor the selected inte…` |
| ≈P.318 | 第7章 Multicast Routing › Configure the Multicast Admin Boundary | `Theadministrativelyscopedboundary is added.` |
| ≈P.319 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `… is disabled. The DisableoptionsetstheadministrativestatusofPMinthe router to active …` |
| ≈P.319 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…e delivery trees. Itisusedbetweenrouterssothattheycantrackwhichmulticastpacketsto` |
| ≈P.320 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `IntheSSMGroupAddressfield, enter the source…` |
| ≈P.320 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…ulticast>IPv6 PIM>InterfaceConfiguration.` |
| ≈P.320 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…face in unit/slot/portformatandclicktheGobutton.` |
| ≈P.322 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `ThissetstheadministrativestatusofPIM-SMintherouter. Th…` |
| ≈P.322 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…o Interval field, enterthetimeinsecondsbetweenthetransmissionofPIM hello messages on…` |
| ≈P.322 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…Enable or Disable optiontosetthebootstraprouter (BSR) border stat…` |
| ≈P.322 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `EntertheDRPriorityfortheselected interface.` |
| ≈P.322 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `Table 128. IPv6PIMInterfaceConfiguration` |
| ≈P.324 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…Pv6 Prefix Length transmittedincandidate-RP-advertisements` |
| ≈P.324 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…ulticast>IPv6 PIM>BSRCandidateConfiguration.` |
| ≈P.324 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `EntertheC-BSRHashMaskLengthtobeadvertisedinbootstrapmessages.` |
| ≈P.324 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…e Priority field, enterthepriorityoftheC-BSR.` |
| ≈P.325 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `Table 130. IPv6PIMBSRCandidateConfiguration` |
| ≈P.325 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `TheIPaddressoftheelectedBSR.` |
| ≈P.328 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…he administrative statusofMLDontheselectedroutinginterface. The default is D…` |
| ≈P.328 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…n field,enter the versiontoconfigurefortheselectedinterface.Valid values are …` |
| ≈P.328 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `… field, enter the lastmemberqueryintervalinmilliseconds.` |
| ≈P.329 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…ies to be sent on receivingaleavegroupreport.` |
| ≈P.329 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `Thefollowingtabledescribesthenonconfigurabledatathatisdisplayed.` |
| ≈P.329 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…can be increased. MLDisrobusttorobustnessvariable–1 packet losses. …` |
| ≈P.329 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…witch information.Thefollowingtabledescribesthenonconfigurabledatathatisdisplayed.` |
| ≈P.330 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `… addressthat is a memberofthismulticastgroup. This is the amou…` |
| ≈P.330 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `…witch information.Thefollowingtabledescribesthenonconfigurabledatathatisdisplayed.` |
| ≈P.331 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `Table 135. IPv6MulticastMLDProxyInterfaceConfiguration` |
| ≈P.334 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `The versionofMLDproxypacketsreceived.` |
| ≈P.334 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `Sourceaddressesthataremembersofthis multicast address…` |
| ≈P.335 | 第7章 Multicast Routing › Configure IPv6 Multicast Settings | `Click theinterfacenumberfromtheRPFInterfacelist.` |
| ≈P.336 | 第8章 Configure Quality of Service › QoS Overview | `… QoS capable. The presenceofatleastonenodethatisnotQoScapablecreatesadeficiencyinthenetworkpathandtheperformanceoftheentirepacketflow is compromised.` |
| ≈P.337 | 第8章 Configure Quality of Service › Class of Service | `…o specify all CoS configurableinterfaces.` |
| ≈P.337 | 第8章 Configure Quality of Service › Class of Service | `Use Global Trust Modetospecifywhethertotrustaparticularpacketmarkingatingress.Global Trust Mode…` |
| ≈P.338 | 第8章 Configure Quality of Service › Class of Service | `Thedefaultvalueistrustdot1p.` |
| ≈P.338 | 第8章 Configure Quality of Service › Class of Service | `…pecify whether to trustaparticularpacketmarkingatingress.Interface Trust m…` |
| ≈P.339 | 第8章 Configure Quality of Service › Class of Service | `…tion settings per-interfaceorforallCoSconfigurableinterfaces.` |
| ≈P.339 | 第8章 Configure Quality of Service › Class of Service | `…he traffic class. Thetrafficclassisthehardwarequeuefor a port. Higher tr…` |
| ≈P.340 | 第8章 Configure Quality of Service › Class of Service | `… each DSCP value, specifywhichinternaltrafficclasstomapthecorrespondingIPDSCP value.` |
| ≈P.341 | 第8章 Configure Quality of Service › Class of Service | `UseMinimumBandwidthtospecifytheminimumguaranteedbandwidthallottedtothisqueue.` |
| ≈P.341 | 第8章 Configure Quality of Service › Class of Service | `Queue ManagementTypedisplaysthequeuedepthmanagementtechniqueusedforqueues on this interface…` |
| ≈P.341 | 第8章 Configure Quality of Service › Class of Service | `…gement Type menu, selecteitherTailDroporWRED.The default value…` |
| ≈P.342 | 第8章 Configure Quality of Service › Class of Service | `UseWREDMinimumThresholdtospecifytheweightedREDminimumqueuethresholdbelow which no packets …` |
| ≈P.342 | 第8章 Configure Quality of Service › Class of Service | `UseWREDMaximumThresholdtospecifytheweightedREDmaximumqueuethresholdabove which all packets…` |
| ≈P.342 | 第8章 Configure Quality of Service › Class of Service | `UseWREDDropProbabilityScaletodeterminethepacketdropprobabilityfor the currentdrop p…` |
| ≈P.343 | 第8章 Configure Quality of Service › Class of Service | `WREDDropProbabilityScale` |
| ≈P.343 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…, any degradation ofservicehasundesirableeffectsonapplicationswithstricttimingrequirements,such as voice or …` |
| ≈P.344 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…icy's attributes. Policyattributescanbedefined on a per–class in…` |
| ≈P.344 | 第8章 Configure Quality of Service › Differentiated Services Overview | `HTTP. SetsthematchcriteriatoHTTPdestinationport.` |
| ≈P.344 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…o Simple. Traffic whichconformstotheClassMatchcriteriaisprocessedaccordingtotheOutboundPriorityselection. Outbound Priorit…` |
| ≈P.344 | 第8章 Configure Quality of Service › Differentiated Services Overview | `High. Setsthepolicingactiontomarkdscpef.` |
| ≈P.344 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Med. Setsthepolicingactiontomarkdscpaf31.` |
| ≈P.344 | 第8章 Configure Quality of Service › Differentiated Services Overview | `High. Setsthepolicymarktoipdscpef.` |
| ≈P.345 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…s instance basis, anditistheseattributesthatareappliedwhenamatchoccurs.` |
| ≈P.346 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Thefollowingtabledescribesthenonconfigurabledatathatisdisplayed.` |
| ≈P.346 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…eria for a class. Thenoneormoreclassesareaddedtoapolicy. Policies are the…` |
| ≈P.349 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…teria in a class. ThelogicisaBooleanlogical-ANDfor this crite…` |
| ≈P.350 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…s all the various matchcriteriadefinedfortheclassissatisfiedforapacketmatch. All signifies th…` |
| ≈P.350 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Define the criteriatoassociatewithaDiffServclass:` |
| ≈P.350 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Match Every.Thisaddstothespecifiedclassdefinitionamatchconditionwherebyallpackets are considered to…` |
| ≈P.352 | 第8章 Configure Quality of Service › Differentiated Services Overview | `ToS Bits. ThisistheTypeofServiceoctetvalueintherange00tofftocompareaga…` |
| ≈P.353 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…teria defined for theclassissatisfiedforapacketmatch. All signifies th…` |
| ≈P.354 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Youcanspecifytheclasstypeonlywhenyouarecreatinganewclass. After the class …` |
| ≈P.354 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Define the criteriatoassociatewithaDiffServclass:` |
| ≈P.354 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Match Every-Thisaddstothespecifiedclassdefinitionamatchconditionwherebyallpacketsareconsidered to belong to the …` |
| ≈P.354 | 第8章 Configure Quality of Service › Differentiated Services Overview | `… includes 'other' asanoptionfortheremaining values.` |
| ≈P.355 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…anIPv6packet. The prefixisalwaysspecifiedwiththeprefixlength. The prefix can b…` |
| ≈P.356 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Youcanassociateacollectionofclasseswithoneormore policy statements…` |
| ≈P.356 | 第8章 Configure Quality of Service › Differentiated Services Overview | `… Delete button to deletethecurrentlyselectedpolicyfromtheswitch.` |
| ≈P.357 | 第8章 Configure Quality of Service › Differentiated Services Overview | `… priority bits of allpacketsastheinnerVLANtagpriority. This essentially…` |
| ≈P.357 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Simple Policy-Usethisattributetoestablishthetrafficpolicingstyleforthespecifiedclass. This command use…` |
| ≈P.358 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…onforming packets accordingtothepolicingmetrics, from which one c…` |
| ≈P.358 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…These packets are markedbyDiffServwiththespecifiedDSCPvalue before being pres…` |
| ≈P.359 | 第8章 Configure Quality of Service › Differentiated Services Overview | `Send-ThesepacketsarepresentedunmodifiedbyDiffServtothesystemforwardingelement.` |
| ≈P.359 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…ark IP Precedence-ThesepacketsaremarkedbyDiffServwiththespecifiedIPPrecedence value before bein…` |
| ≈P.359 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…>Advanced>Service InterfaceConfiguration.` |
| ≈P.360 | 第8章 Configure Quality of Service › Differentiated Services Overview | `… instance for the specifiedinterfaceanddirection.` |
| ≈P.360 | 第8章 Configure Quality of Service › Differentiated Services Overview | `IftheentrywithamatchingMemberClassexists, that entry is di…` |
| ≈P.360 | 第8章 Configure Quality of Service › Differentiated Services Overview | `ListofthetrafficdirectionofinterfaceasIn. Shows only the d…` |
| ≈P.360 | 第8章 Configure Quality of Service › Differentiated Services Overview | `…y attached to the specifiedinterfaceanddirection. The value is eit…` |
| ≈P.464 | 第10章 System Monitoring › Viewing Port Statistics | `Total Packets TransmittedSuccessfully` |
| ≈P.466 | 第10章 System Monitoring › Viewing Port Statistics | `GVRPFailedRegistrations` |
| ≈P.466 | 第10章 System Monitoring › Viewing Port Statistics | `GMRPFailedRegistrations` |
| ≈P.468 | 第10章 System Monitoring › Viewing Port Statistics | `EAPOLLogoffFramesReceived` |
| ≈P.512 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…eed for a router. RoutersconnectLANstogether, routing the traf…` |
| ≈P.513 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…to a single VLAN, theycanshareresourcesandbandwidthasiftheywereconnectedtothesamesegment. The resources of…` |
| ≈P.513 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…nto common VLANs, regardlessofphysicallocation. Each group’straf…` |
| ≈P.513 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…ealt with quickly andconvenientlyfromamanagementinterfaceratherthanfromthewiringcloset.` |
| ≈P.514 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…rship properties. AUforagivenportmeansthatpacketsleavingtheswitchfromthatportareuntagged. Inversely, aTfor…` |
| ≈P.514 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…ple given in this sectioncomprisesnumerousstepstoillustrateawiderangeofconfigurationstohelpprovideanunderstandingoftaggedVLANs.` |
| ≈P.514 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…te two new VLANs, changetheportmembershipfordefaultVLAN1, and assign port…` |
| ≈P.514 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…ings on page 204),specifythePVIDforportsg1andg4sothatpacket…` |
| ≈P.515 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…on thatyou setup, thefollowingsituationsproduceresultsasdescribed:` |
| ≈P.515 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…10 enter sport 3, thepackethasaccesstoport1andport 2. If the…` |
| ≈P.515 | 附录B Configuration Example Reference › Virtual LANs (VLANs) | `…ort 5 and port 6. Theoutgoingpacketisstrippedofitstagtobecome an untagged packe…` |
| ≈P.515 | 附录B Configuration Example Reference › Access Control Lists (ACLs) | `… for the network. ACLsarenormallyusedinfirewallroutersthatarepositionedbetweentheinternalnetworkandanexternal network, suchasth…` |
| ≈P.516 | 附录B Configuration Example Reference › Access Control Lists (ACLs) | `…3000/GS3100/GS3600allowACLstobeboundtophysicalportsandLAGs. The switch softw…` |
| ≈P.516 | 附录B Configuration Example Reference › Access Control Lists (ACLs) | `…w to create a MAC-basedACLthatpermitsEthernettrafficfromtheSalesdepartmentonspecifiedportsanddeniesallothertrafficonthoseports.` |
| ≈P.518 | 附录B Configuration Example Reference › Access Control Lists (ACLs) | `…ding information (SeeVieworDeleteMACACLBindingsintheMACBindingTableonpage655).` |
| ≈P.519 | 附录B Configuration Example Reference › Access Control Lists (ACLs) | `… IP Binding Table screentoviewtheinterfaces and IP ACL bindin…` |
| ≈P.519 | 附录B Configuration Example Reference › Access Control Lists (ACLs) | `TheIPACLinthisexamplematchesall packets with the …` |
| ≈P.520 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…ntiated Services: networkresourcesareapportionedbased on traffic classi…` |
| ≈P.521 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `Youcancombinetheseclassifierswith logical AND or OR…` |
| ≈P.522 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…F-class if i ers (byspecifyingaclasstypeofallorany,respectively). Th…` |
| ≈P.522 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…orwarding classes/PHBsidentifiedbyagivenDSCPvalue, ontheegressinter…` |
| ≈P.522 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…nditioning Policy:apolicyappliedtoaDiffServtrafficclass` |
| ≈P.522 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `Youmustmanuallyconfigurethevariousstatementsandrulesusedinthetrafficconditioningand service provision…` |
| ≈P.522 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…incoming traffic. ThereareseveraldistinctQoSactionsassociatedwithtrafficconditioning:` |
| ≈P.522 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…on using DiffServ,especiallywhenDiffServandACLcannotco-exist on the same…` |
| ≈P.523 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `….1p).Setsthethree-bitpriorityfieldinthefirst/only 802.1p heade…` |
| ≈P.523 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…conforming color. Thecolorofexceedingtrafficcanbeoptionallyspecifiedaswell.` |
| ≈P.523 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…e queues are used forhandlingpacketsbelongingtothe class.` |
| ≈P.524 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `… a DiffServ Class/Policyandattachittoaswitchinterface, follow these ste…` |
| ≈P.524 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `FromthePolicyConfigurationscreen, createanewpolicy…` |
| ≈P.525 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…iguration screen, selectthecheckboxnexttointerfacesg7andg8toattach the…` |
| ≈P.525 | 附录B Configuration Example Reference › Differentiated Services (DiffServ) | `…ueue. By default, datatrafficuseshardwarequeue0, which is design…` |
| ≈P.526 | 附录B Configuration Example Reference › 802.1X | `…such environments youmightwanttorestrictaccesstotheservicesofferedbytheLANtothoseusersanddevicesthatarepermittedto use those service…` |
| ≈P.526 | 附录B Configuration Example Reference › 802.1X | `…orts of an 802.1X authenticatorswitchprovidethemeansinwhichitcanofferservicesto other systems rea…` |
| ≈P.526 | 附录B Configuration Example Reference › 802.1X | `…ered by a system. ControlovertheaccesstoaswitchandtheLANtowhichitisconnectedcanbedesirablewhenyourestrictaccesstopubliclyaccessiblebridgeports or to restrict ac…` |
| ≈P.526 | 附录B Configuration Example Reference › 802.1X | `…cant: A Port that attemptstoaccessservicesoffered by the Authentica…` |
| ≈P.526 | 附录B Configuration Example Reference › 802.1X | `…ver: Performs the authenticationfunction necessary to chec…` |
| ≈P.526 | 附录B Configuration Example Reference › 802.1X | `… also responsible forsubmittingtheinformationreceivedfromtheSupplicanttotheAuthenticationServerinorder forthecredentials…` |
| ≈P.527 | 附录B Configuration Example Reference › 802.1X | `…0/8). These ports areavailabletovisitorsandmustbeauthenticatedbeforegrantingaccesstothenetwork. The authenticati…` |
| ≈P.528 | 附录B Configuration Example Reference › 802.1X | `FromtheRADIUSServerConfigurationscreen,configure a RADIU…` |
| ≈P.528 | 附录B Configuration Example Reference › 802.1X | `…hod (SeeConfigure aLoginAuthenticationListonpage555).` |
| ≈P.530 | 附录B Configuration Example Reference › MSTP | `ConfigurationIdentifierFormatSelector` |
| ≈P.530 | 附录B Configuration Example Reference › MSTP | `…uration Digest:16-bytesignatureoftypeHMAC-MD5 createdfrom t…` |
| ≈P.530 | 附录B Configuration Example Reference › MSTP | `EnsuringthattheallocationofVIDstoFIDsisunambiguous.` |
| ≈P.530 | 附录B Configuration Example Reference › MSTP | `EnsuringthateachFIDsupportedbytheBridgeisallocatedtoexactlyoneSpanningTreeInstance.` |
| ≈P.530 | 附录B Configuration Example Reference › MSTP | `ThecombinationofVIDtoFIDandthenFIDtoMSTIallocationdefinesamappingofVIDstospanningtreeinstances, represented by t…` |
| ≈P.530 | 附录B Configuration Example Reference › MSTP | `AninstancemightoccurthathasnoVIDsallocatedtoit, but every VLAN m…` |
| ≈P.530 | 附录B Configuration Example Reference › MSTP | `…wo bridges in the sameMSTRegiontraversesonlyMSTbridgesandLANsinthatregion, and never Bridge…` |
| ≈P.530 | 附录B Configuration Example Reference › MSTP | `ThisexampleshowshowtocreateanMSTPinstancefromtheGS3000/GS3100/GS3600…` |
| ≈P.531 | 附录B Configuration Example Reference › MSTP | `UsetheVLANMembershipscreentoinclude ports 1/0/1–1/0/8…` |
| ≈P.531 | 附录B Configuration Example Reference › MSTP | `…the Configuration NameistheswitchMACaddress.` |
| ≈P.532 | 附录B Configuration Example Reference › MSTP | `…0, MST instance 1 tocommunicatewiththehostsonSwitch 3 directly.` |
| ≈P.533 | 附录C Abbreviations | `…ket’sdestination. Arouterusesadefaultroutetoforwardpacketsthatdonotmatch amore specific ro…` |
| ≈P.534 | 附录C Abbreviations | `ExtensibleAuthenticationProtocoloverLAN` |
| ≈P.534 | 附录C Abbreviations | `EqualCostMultiplePaths` |
| ≈P.534 | 附录C Abbreviations | `HypertextTransferProtocol` |
| ≈P.534 | 附录C Abbreviations | `HypertextTransferProtocolSecure` |
| ≈P.534 | 附录C Abbreviations | `…tching interface. AnIPinterfacemustbeassignedoneormore IP addresses. Als…` |
| ≈P.537 | 附录C Abbreviations | `Uni-DirectionalLinkDetection` |
| ≈P.537 | 附录C Abbreviations | `…er over Ethernet. NoIEEEstandardexistsyetforUPoE. NETGEARUPoEsuppo…` |
| ≈P.538 | 附录C Abbreviations | `TheVRRProuterthatisassumingtheresponsibilityofforwardingpacketssenttotheIPaddress (es) associated w…` |

## 附录 B　菜单路径清单（345 条）

"UI 首段"列是真机界面顶部 Tab 的实际名称；"首段一致"表示首段没问题，但中间层级仍需核对。

| 页码 | 核对结果 | 文档原文 |
|---|---|---|
| ≈P.13 | UI 首段：System | `Click System Management > SNMP Management > SNMPv3 > User Name Management.` |
| ≈P.13 | UI 首段：System | `Click System Management > Basic Management > System Information Management.` |
| ≈P.15 | UI 首段：System | `Click System Management > Basic Management > System Initial Management.` |
| ≈P.16 | UI 首段：System | `Click System Management > Basic Management > System Information Management; the Initial Setup screen is displayed.` |
| ≈P.16 | UI 首段：System | `Click System Management > Basic Management > System Information Management.` |
| ≈P.18 | UI 首段：System | `Click System Management > Basic Management > System Information Management.` |
| ≈P.19 | UI 首段：System | `Click System Management > Basic Management > Hardware Module Information.` |
| ≈P.21 | UI 首段：System | `Click System Management > Basic Management > Device Information and Status.` |
| ≈P.21 | UI 首段：System | `Click System Management > Basic Management > CPU System Resources.` |
| ≈P.22 | UI 首段：System | `Click System Management > Basic Management > CPU System Resources > CPU Utilization Threshold.` |
| ≈P.24 | UI 首段：System | `Click System Management > Basic Management > Switch Count Statistics.` |
| ≈P.27 | UI 首段：System | `Click System Management > Basic Management > Loopback Interface.` |
| ≈P.27 | UI 首段：System | `Click System Management > Basic Management > Network Management Interface > IPv4 Network Management Interface.` |
| ≈P.28 | UI 首段：System | `Click System Management > Basic Management > Network Management Interface > IPv6 Network Management Interface.` |
| ≈P.29 | UI 首段：System | `Click System Management > Basic Management > Network Management Interface > IPv6 Network Neighbors.` |
| ≈P.30 | UI 首段：System | `Click System Management > Basic Management > Time > System Time Configuration.` |
| ≈P.31 | UI 首段：System | `Click System Management > Basic Management > Time > SNTP Global Management.` |
| ≈P.34 | UI 首段：System | `Click System Management > Basic Management > Time > SNTP Global Management.` |
| ≈P.36 | UI 首段：System | `Click System Management > Basic Management > Time > SNTP Server Configuration.` |
| ≈P.40 | UI 首段：System | `Click System Management > Basic Management > Time > Daylight Saving Time Configuration.` |
| ≈P.42 | UI 首段：System | `Click System Management > Basic Management > Time > Daylight Saving Time Configuration.` |
| ≈P.42 | UI 首段：System | `Click System Management > DNS Management > DNS Client Configuration.` |
| ≈P.45 | UI 首段：System | `Click System Management > DNS Management > Host Name Configuration.` |
| ≈P.45 | UI 首段：System | `Click System Management > Basic Management > SDM Template Preference.` |
| ≈P.47 | UI 首段：System | `Click System Management > Built-in Services > DHCP Server > DHCP Server Configuration.` |
| ≈P.47 | UI 首段：System | `Click System Management > Built-in Services > DHCP Server > DHCP Address Pool Configuration.` |
| ≈P.50 | UI 首段：System | `Click System Management > Internal Services > DHCP Server > DHCP Options Configuration.` |
| ≈P.50 | UI 首段：System | `Click System Management > Built-in Services > DHCP Server > DHCP Server Counter Statistics.` |
| ≈P.52 | UI 首段：System | `Click System Management > Built-in Services > DHCP Server > DHCP Address Assignment Information.` |
| ≈P.54 | UI 首段：System | `Click System Management > Built-in Services > DHCP Server > DHCP Address Conflict Information.` |
| ≈P.54 | UI 首段：System | `Click System Management > Internal Services > IP Relay Agent > DHCP L3 Relay Agent.` |
| ≈P.55 | UI 首段：System | `Click System Management > Internal Services > DHCP L2 Relay Agent > DHCP Relay Global Configuration.` |
| ≈P.56 | UI 首段：System | `Click System Management > Internal Services > DHCP L2 Relay Agent > DHCP Relay Port Configuration.` |
| ≈P.57 | UI 首段：System | `Click System Management > Internal Services > DHCP L2 Relay Agent > DHCP Relay Port Packet Statistics.` |
| ≈P.58 | UI 首段：System | `Click System Management > Internal Services > IP Relay Agent > UDP Broadcast Relay Global Configuration.` |
| ≈P.61 | UI 首段：System | `Click System Management > Internal Services > IP Relay Agent > UDP Broadcast Relay Port Configuration.` |
| ≈P.63 | UI 首段：System | `Click System Management > Internal Services > DHCPv6 Server > DHCPv6 Server Configuration.` |
| ≈P.63 | UI 首段：System | `Click System Management > Internal Services > DHCPv6 Server > DHCPv6 Pool Configuration.` |
| ≈P.64 | UI 首段：System | `Click System Management > Internal Services > DHCPv6 Server > DHCPv6 Prefix Delegation Configuration.` |
| ≈P.65 | UI 首段：System | `Click System Management > Internal Services > DHCPv6 Server > DHCPv6 Interface Configuration.` |
| ≈P.67 | UI 首段：System | `Click System Management > Internal Services > DHCPv6 Server > DHCPv6 Bindings Information.` |
| ≈P.67 | UI 首段：System | `Click System Management > Internal Services > DHCPv6 Server > DHCPv6 Server Statistics.` |
| ≈P.69 | UI 首段：System | `Click System Management > Internal Services > DHCPv6 Relay.` |
| ≈P.70 | UI 首段：System | `Click System Management > SNMP Management > SNMP V1/V2 > Community Configuration.` |
| ≈P.71 | UI 首段：System | `Click System Management > SNMP Management > Trap Message Configuration > SNMP V1/V2 Trap Messages.` |
| ≈P.72 | UI 首段：System | `Click System Management > SNMP Management > Trap Message Configuration > Trap Message Categories.` |
| ≈P.73 | UI 首段：System | `Click System Management > SNMP Management > SNMP V3 > User Name Configuration.` |
| ≈P.74 | UI 首段：System | `Click System Management > SNMP Management > MIB Support List.` |
| ≈P.76 | UI 首段：System | `Click System Management > LLDP > Global Configuration.` |
| ≈P.76 | UI 首段：System | `Click System Management > LLDP Management > Port Configuration.` |
| ≈P.76 | UI 首段：System | `Click System Management > LLDP > LLDP Statistics.` |
| ≈P.79 | UI 首段：System | `Click System Management > LLDP > Local Device Information.` |
| ≈P.80 | UI 首段：System | `Click System Management > LLDP Management > LLDP Remote Device Information.` |
| ≈P.81 | UI 首段：System | `Click System Management > LLDP Management > LLDP Management > LLDP Remote Device Statistics Table.` |
| ≈P.82 | UI 首段：System | `Click System Management > LLDP Management > LLDP-MED > Global Configuration.` |
| ≈P.82 | UI 首段：System | `Click System Management > LLDP Management > LLDP-MED > Port Configuration.` |
| ≈P.82 | UI 首段：System | `Click System Management > LLDP Management > LLDP-MED > LLDP-MED Local Device Information.` |
| ≈P.85 | UI 首段：System | `Click System Management > LLDP Management > LLDP-MED > LLDP-MED Remote Device Information.` |
| ≈P.87 | UI 首段：System | `Click System Management > LLDP Management > LLDP-MED > LLDP-MED Remote Device Statistics Table.` |
| ≈P.87 | UI 首段：System | `Click System Management > ISDP Management > Basic Management > Global Configuration.` |
| ≈P.87 | UI 首段：System | `Click System Management > ISDP Management > Advanced Management Information > Port Configuration.` |
| ≈P.87 | UI 首段：System | `Click System Management > ISDP Management > Advanced Management Information > ISDP Neighbor List.` |
| ≈P.87 | UI 首段：System | `Click System Management > ISDP Management > Advanced Management Information > ISDP Packet Statistics.` |
| ≈P.92 | UI 首段：System | `Click System Management > Timer Schedule Management > Advanced Management Information > Global Configuration.` |
| ≈P.92 | UI 首段：System | `Click System Management > Timer Schedule Management > Advanced Management Information > Timer Schedule List.` |
| ≈P.95 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Basic Management Information > VLAN Configuration.` |
| ≈P.97 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Advanced Management > VLAN Configuration.` |
| ≈P.98 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Advanced Management > VLAN Management.` |
| ≈P.98 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Advanced Management > VLAN Trunking Mode Configuration.` |
| ≈P.100 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Advanced Management > VLAN Port Member Configuration.` |
| ≈P.101 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Advanced Management > VLAN Operating Status.` |
| ≈P.102 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Advanced Management > Port Attribute Configuration.` |
| ≈P.105 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Protocol VLAN > MAC Address-Based VLAN.` |
| ≈P.105 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Protocol VLAN > Ethernet Packet Type-Based VLAN.` |
| ≈P.106 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Protocol VLAN > Port Member Configuration for Ethernet Packet Type-Based VLAN.` |
| ≈P.107 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Protocol VLAN > IP Address Range-Based VLAN.` |
| ≈P.107 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > 802.1Q Double Tagging > DVLAN Double Tagging Port Attribute Configuration.` |
| ≈P.108 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Voice VLAN Configuration.` |
| ≈P.110 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Advanced Management > GARP Protocol Configuration.` |
| ≈P.110 | UI 首段：Switching | `Click L2 Switching Management > VLAN Management > Advanced Management > GARP Protocol Port Attribute Configuration.` |
| ≈P.112 | UI 首段：Switching | `Click L2 Switching Management > Auto-VoIP > Basic Configuration > Port Attribute Configuration.` |
| ≈P.113 | UI 首段：Switching | `Click L2 Switching Management > Auto-VoIP > OUI-based > Attribute Configuration.` |
| ≈P.114 | UI 首段：Switching | `Click L2 Switching Management > Auto-VoIP > OUI-based > Port Attribute Configuration.` |
| ≈P.114 | UI 首段：Switching | `Click L2 Switching Management > Auto-VoIP > OUI-based > OUI Table Configuration.` |
| ≈P.116 | UI 首段：Switching | `Click L2 Switching Management > Auto-VoIP > OUI-based > Auto-VoIP Operating Status.` |
| ≈P.117 | UI 首段：Switching | `Click L2 Switching Management > STP Management > Basic Information Management > Spanning Tree Management.` |
| ≈P.119 | UI 首段：Switching | `Click L2 Switching Management > STP Management > Advanced Management > Spanning Tree Management.` |
| ≈P.121 | UI 首段：Switching | `Click L2 Switching Management > STP Management > Advanced Management > CST Tree Management.` |
| ≈P.124 | UI 首段：Switching | `Click L2 Switching Management > STP Management > Advanced Management > CST Tree Port Attribute Management.` |
| ≈P.127 | UI 首段：Switching | `Click L2 Switching Management > STP Management > Advanced Management > CST Tree Port Status.` |
| ≈P.130 | UI 首段：Switching | `Click L2 Switching Management > STP Management > Advanced Management > MST Tree Management.` |
| ≈P.131 | UI 首段：Switching | `Click L2 Switching Management > STP Management > Advanced Management > MST Tree Port Status.` |
| ≈P.133 | UI 首段：Switching | `Click L2 Switching Management > STP Management > Advanced Management > Spanning Tree Packet Statistics.` |
| ≈P.133 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MFDB > Multicast Address Table.` |
| ≈P.134 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MFDB > Multicast Address Table Statistics.` |
| ≈P.135 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > IGMP Snooping > Global Configuration.` |
| ≈P.136 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > IGMP Snooping > Port Configuration.` |
| ≈P.138 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > IGMP Snooping > Multicast VLAN Configuration.` |
| ≈P.139 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > IGMP Snooping > Multicast Router Port Configuration.` |
| ≈P.140 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > IGMP Snooping > Multicast Router VLAN Configuration.` |
| ≈P.141 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > IGMP Snooping > Querier Configuration.` |
| ≈P.142 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > IGMP Snooping > Querier VLAN Configuration.` |
| ≈P.143 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MLD Snooping > IPv6 Multicast Global Configuration.` |
| ≈P.143 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MLD Snooping > Port Configuration.` |
| ≈P.146 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MLD Snooping > IPv6 Multicast VLAN Configuration.` |
| ≈P.146 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MLD Snooping > Multicast Router Port Configuration.` |
| ≈P.147 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MLD Snooping > Multicast Router VLAN Configuration.` |
| ≈P.148 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MLD Snooping > Querier Configuration.` |
| ≈P.149 | UI 首段：Switching | `Click L2 Switching Management > IP Multicast > MLD Snooping > Querier VLAN Configuration.` |
| ≈P.149 | UI 首段：Switching | `Click L2 Switching Management > MVR > Basic Management > MVR Protocol Configuration.` |
| ≈P.150 | UI 首段：Switching | `Click L2 Switching Management > MVR > Advanced Management > MVR Protocol Configuration.` |
| ≈P.150 | UI 首段：Switching | `Click L2 Switching Management > MVR > Advanced Management > MVR Group Configuration.` |
| ≈P.151 | UI 首段：Switching | `Click L2 Switching Management > MVR > Advanced Management > MVR Port Attribute Configuration.` |
| ≈P.151 | UI 首段：Switching | `Click L2 Switching Management > MVR > Advanced Management > MVR Group Member Configuration.` |
| ≈P.152 | UI 首段：Switching | `Click L2 Switching Management > MVR > Advanced Management > MVR Protocol Packet Statistics.` |
| ≈P.154 | UI 首段：Switching | `Click L2 Switching Management > MAC Management > Basic Management Information > MAC Address List.` |
| ≈P.155 | UI 首段：Switching | `Click L2 Switching Management > MAC Management > Advanced Management > Dynamic MAC Address Configuration.` |
| ≈P.156 | UI 首段：Switching | `Click L2 Switching Management > MAC Management > Advanced Management > Static MAC Address Management.` |
| ≈P.157 | UI 首段：Switching | `Click L2 Switching Management > Port Management > Port Physical Connection Configuration.` |
| ≈P.159 | UI 首段：Switching | `Click L2 Switching Management > Port Management > Port Name Description.` |
| ≈P.160 | UI 首段：Switching | `Click L2 Switching Management > LAG > Aggregation Group Management.` |
| ≈P.162 | UI 首段：Switching | `Click L2 Switching Management > LAG > Aggregation Members.` |
| ≈P.166 | 首段一致 | `Click Routing>Routing Table>Advanced>Route Configuration.` |
| ≈P.169 | 首段一致 | `Click Routing>Routing Table> Advanced >Route Preferences.` |
| ≈P.170 | 首段一致 | `Click Routing>IP>Basic>IP Configuration.` |
| ≈P.171 | 首段一致 | `Click Routing>IP>Basic>Statistics.` |
| ≈P.175 | 首段一致 | `Click Routing>IP>Advanced>IP Configuration.` |
| ≈P.177 | 首段一致 | `Click Routing>IP>Advanced>Statistics.` |
| ≈P.182 | 首段一致 | `Click Routing>IP>Advanced>IP InterfaceConfiguration.` |
| ≈P.184 | 首段一致 | `Click Routing>IP>Advanced>Secondary IP.` |
| ≈P.185 | 首段一致 | `Click Routing>IPv6>Basic>GlobalConfiguration.` |
| ≈P.186 | 首段一致 | `Click Routing>IPv6>Basic>Route Table.` |
| ≈P.186 | 首段一致 | `Click Routing>IPv6> Advanced >Interface Configuration.` |
| ≈P.189 | 首段一致 | `Click Routing>IPv6>Advanced>Prefix Configuration.` |
| ≈P.190 | 首段一致 | `Click Routing>IPv6>Advanced>Statistics.` |
| ≈P.198 | 首段一致 | `Click Routing>IPv6>Advanced>Neighbor Table.` |
| ≈P.199 | 首段一致 | `Click Routing>IPv6>Advanced>Static Route Configuration.` |
| ≈P.200 | 首段一致 | `Click Routing>IPv6>Advanced>Route Table.` |
| ≈P.201 | 首段一致 | `Click Routing>IPv6>Advanced>Route Preference.` |
| ≈P.202 | 首段一致 | `Click Routing>L3 INTF>VLANRouting.` |
| ≈P.204 | 首段一致 | `Click Routing>ARP>Basic>ARP Cache.` |
| ≈P.206 | 首段一致 | `Click Routing>ARP>Advanced>ARPCache.` |
| ≈P.208 | 首段一致 | `Click Routing>ARP>Advanced>ARP Table Configuration.` |
| ≈P.210 | 首段一致 | `Click Routing>RIP>Basic>RIP Configuration.` |
| ≈P.210 | 首段一致 | `Click Routing>RIP>Advanced>RIP Configuration.` |
| ≈P.211 | 首段一致 | `Click Routing>RIP>Advanced>Interface Configuration.` |
| ≈P.213 | 首段一致 | `Click Routing>RIP>Advanced>Route Redistribution.` |
| ≈P.215 | 首段一致 | `Click Routing>Router Discovery>Router DiscoveryConfiguration.` |
| ≈P.217 | 首段一致 | `Click Routing>VRRP>Basic>VRRP Configuration.` |
| ≈P.218 | 首段一致 | `Click Routing>VRRP>Advanced>VRRP Configuration.` |
| ≈P.221 | 首段一致 | `Click Routing>VRRP>Advanced>VRRP Secondary IP Address Configuration.` |
| ≈P.222 | 首段一致 | `Click Routing>VRRP>Advanced>TrackingConfiguration.` |
| ≈P.223 | 首段一致 | `Click Routing>VRRP>Advanced>Statistics.` |
| ≈P.226 | 首段一致 | `Click Routing>OSPF>Basic>OSPF Configuration.` |
| ≈P.227 | 首段一致 | `Click Routing>OSPF>Advanced>OSPF Configuration.` |
| ≈P.228 | 首段一致 | `Click Routing>OSPF>Advanced>OSPF Configuration.` |
| ≈P.232 | 首段一致 | `Click Routing>OSPF>Advanced>Common Area Configuration.` |
| ≈P.233 | 首段一致 | `1.Click Routing>OSPF>Advanced>Stub Area Configuration.` |
| ≈P.234 | 首段一致 | `Click Routing>OSPF>Advanced>NSSA Area Configuration.` |
| ≈P.237 | 首段一致 | `Click Routing>OSPF>Advanced>Area Range Configuration.` |
| ≈P.238 | 首段一致 | `Click Routing>OSPF>Advanced>Interface Configuration.` |
| ≈P.244 | 首段一致 | `Click Routing>OSPF>Advanced>Interface Statistics.` |
| ≈P.245 | 首段一致 | `Click Routing>OSPF>Advanced>Neighbor Table.` |
| ≈P.249 | 首段一致 | `Click Routing>OSPF>Advanced>LinkState Database.` |
| ≈P.255 | 首段一致 | `Click Routing>OSPF>Advanced>Virtual Link Configuration.` |
| ≈P.261 | 首段一致 | `Click Routing>OSPF>Advanced>Route Redistribution.` |
| ≈P.263 | 首段一致 | `Click Routing>OSPFv3>Basic>OSPFv3 Configuration.` |
| ≈P.263 | 首段一致 | `Click Routing>OSPFv3>Advanced>OSPFv3 Configuration.` |
| ≈P.264 | 首段一致 | `Click Routing>OSPFv3>Advanced>OSPFv3 Configuration.` |
| ≈P.267 | 首段一致 | `Click Routing>OSPFv3>Advanced>Common Area Configuration.` |
| ≈P.267 | 首段一致 | `Click Routing>OSPFv3>Advanced>Stub Area Configuration.` |
| ≈P.269 | 首段一致 | `Click Routing>OSPFv3>Advanced>NSSA Area Configuration.` |
| ≈P.271 | 首段一致 | `Click Routing>OSPFv3>Advanced>Area Range Configuration.` |
| ≈P.272 | 首段一致 | `Click Routing>OSPFv3>Advanced>Interface Configuration.` |
| ≈P.277 | 首段一致 | `Click Routing>OSPFv3>Advanced>Interface Statistics.` |
| ≈P.280 | 首段一致 | `Click Routing>OSPFv3>Advanced>Neighbor Table.` |
| ≈P.281 | 首段一致 | `Click Routing>OSPFv3>Advanced>Link StateDatabase.` |
| ≈P.285 | 首段一致 | `Click Routing> OSPFv3 >Advanced> Virtual Link Configuration.` |
| ≈P.289 | 首段一致 | `Click Routing>OSPFv3>Advanced>Route Redistribution.` |
| ≈P.291 | 首段一致 | `Click Routing>IP Multicast>Mroute Table.` |
| ≈P.292 | 首段一致 | `Click Routing>IP Multicast>Global Configuration.` |
| ≈P.292 | 首段一致 | `Click Routing>IP Multicast>Interface Configuration.` |
| ≈P.293 | 首段一致 | `Click Routing>IP Multicast>DVMRP>GlobalConfiguration.` |
| ≈P.293 | 首段一致 | `Click Routing>IP Multicast>DVMRP>Interface Configuration.` |
| ≈P.294 | 首段一致 | `Click Routing>IP Multicast>DVMRP>DVMRP Neighbor.` |
| ≈P.296 | 首段一致 | `Click Routing>IP Multicast>DVMRP>DVMRP NextHop.` |
| ≈P.297 | 首段一致 | `Click Routing>IP Multicast>DVMRP>DVMRP Prune.` |
| ≈P.298 | 首段一致 | `Click Routing>IP Multicast>DVMRP>DVMRP Route.` |
| ≈P.299 | 首段一致 | `Click Routing>IP Multicast>IGMP>Global Configuration.` |
| ≈P.299 | 笔误 | `Click theRouting>IP Multicast>IGMP>Routing InterfaceConfiguration.` |
| ≈P.301 | 首段一致 | `Click Routing>IP Multicast>IGMP>Routing Interface Statistics.` |
| ≈P.303 | 首段一致 | `Click Routing>IP Multicast>IGMP>IGMP Groups.` |
| ≈P.303 | 首段一致 | `Click Routing>IP Multicast>IGMP>IGMP Membership.` |
| ≈P.305 | 首段一致 | `Click Routing>IP Multicast>IGMP>Proxy Interface Configuration.` |
| ≈P.307 | 首段一致 | `Click Routing>IP Multicast>IGMP>Proxy Interface Statistics.` |
| ≈P.308 | 首段一致 | `Click Routing>IP Multicast>IGMP>ProxyGroups.` |
| ≈P.309 | 首段一致 | `Click Routing>IP Multicast>PIM>Global Configuration.` |
| ≈P.310 | 首段一致 | `Click Routing>IP Multicast>PIM>SSMConfiguration.` |
| ≈P.310 | 首段一致 | `Click Routing>IP Multicast>PIM>Interface Configuration.` |
| ≈P.312 | 首段一致 | `Click Routing>IP Multicast>PIM>PIM Neighbor.` |
| ≈P.314 | 首段一致 | `Click Routing>IP Multicast>PIM>Candidate RP Configuration.` |
| ≈P.314 | 首段一致 | `Click Routing>IP Multicast>PIM>PIM Neighbor.` |
| ≈P.314 | 首段一致 | `Click Routing>IP Multicast>PIM>Candidate RP Configuration.` |
| ≈P.315 | 首段一致 | `Click Routing>IP Multicast>PIM>BSRCandidateConfiguration.` |
| ≈P.316 | 首段一致 | `Click Routing>IP Multicast>PIM>StaticRPConfiguration.` |
| ≈P.317 | 首段一致 | `Click Routing>IP Multicast>StaticRoutes Configuration.` |
| ≈P.318 | 首段一致 | `Click Routing>IP Multicast>Admin Boundary Configuration.` |
| ≈P.318 | 首段一致 | `Click Routing>IPv6 Multicast>Mroute Table.` |
| ≈P.319 | 首段一致 | `Click Routing>IPv6 Multicast>IPv6 PIM>Global Configuration.` |
| ≈P.320 | 首段一致 | `Click Routing>IPv6 Multicast>IPv6 PIM>SSMConfiguration.` |
| ≈P.320 | 首段一致 | `Click Routing>IPv6 Multicast>IPv6 PIM>InterfaceConfiguration.` |
| ≈P.322 | 首段一致 | `Click Routing>IPv6 Multicast>IPv6 PIM>PIM Neighbor.` |
| ≈P.323 | 首段一致 | `Click Routing>IPv6 Multicast>IPv6 PIM>Candidate RP Configuration.` |
| ≈P.324 | 首段一致 | `Click Routing>IPv6 Multicast>IPv6 PIM>BSRCandidateConfiguration.` |
| ≈P.325 | 首段一致 | `Click Routing>IPv6 Multicast>IPv6 PIM>StaticRP Configuration.` |
| ≈P.326 | 首段一致 | `Click Routing>IPv6 Multicast>MLD>Global Configuration.` |
| ≈P.326 | 首段一致 | `Click Routing>IPv6 Multicast>MLD>Routing Interface Configuration.` |
| ≈P.329 | 首段一致 | `Click Routing>IPv6 Multicast>MLD>Routing Interface Statistics.` |
| ≈P.329 | 首段一致 | `Click Routing>IPv6 Multicast>MLD>MLD Groups.` |
| ≈P.330 | 首段一致 | `Click Routing>IPv6 Multicast>MLD>MLD Traffic.` |
| ≈P.331 | 首段一致 | `Click Routing>IPv6 Multicast>MLD>Proxy Interface Configuration.` |
| ≈P.332 | 首段一致 | `Click Routing>IPv6 Multicast>MLD>Proxy Interface Statistics.` |
| ≈P.334 | 首段一致 | `Click Routing>IPv6 Multicast>MLD>Proxy Membership.` |
| ≈P.335 | 首段一致 | `Click Routing>IPv6 Multicast>Static Routes Configuration.` |
| ≈P.337 | 首段一致 | `Click QoS>CoS>Basic>CoSConfiguration.` |
| ≈P.338 | 首段一致 | `Click QoS>CoS>Advanced>802.1ptoQueueMapping.` |
| ≈P.339 | 首段一致 | `Click QoS>CoS>Advanced>IP DSCP to Queue Mapping.` |
| ≈P.340 | 首段一致 | `Click QoS>CoS>Advanced>InterfaceQueue Configuration.` |
| ≈P.341 | 首段一致 | `Click QoS>CoS>Advanced>CoS QueueDrop Precedence Configuration` |
| ≈P.345 | 首段一致 | `Click QoS>DiffServ>Basic>DiffServ Configuration.` |
| ≈P.347 | 首段一致 | `Click QoS>DiffServ>Advanced>Diffserv Configuration.` |
| ≈P.349 | 首段一致 | `Click QoS>DiffServ>Advanced>Class Detail Configuration.` |
| ≈P.353 | 首段一致 | `Click QoS>DiffServ>Advanced>IPv6 Class Detail Configuration.` |
| ≈P.356 | 首段一致 | `Click QoS>DiffServ>Advanced>Policy Configuration` |
| ≈P.359 | 首段一致 | `Click QoS>DiffServ>Advanced>Service InterfaceConfiguration.` |
| ≈P.360 | 首段一致 | `Click QoS>DiffServ>Advanced>Service Statistics.` |
| ≈P.362 | UI 首段：Security | `Click Security Management > System Access Management > Local Switch Users > User Management.` |
| ≈P.363 | UI 首段：Security | `Click Security Management > System Access Management > Local Switch Users > Add New User.` |
| ≈P.363 | UI 首段：Security | `Click Security Management > System Access Management > Local Switch Users > User Password Security Management.` |
| ≈P.364 | UI 首段：Security | `Click Security Management > System Access Management > Enable Authentication Password Configuration.` |
| ≈P.365 | UI 首段：Security | `Click Security Management > System Access Management > Line Login Password Management.` |
| ≈P.366 | UI 首段：Security | `Click Security Management > System Access Management > RADIUS > Radius Attribute Configuration.` |
| ≈P.367 | UI 首段：Security | `Click Security Management > System Access Management > RADIUS > Server Management.` |
| ≈P.369 | UI 首段：Security | `Click Security Management > System Access Management > RADIUS > Accounting Server Management.` |
| ≈P.372 | UI 首段：Security | `Click Security Management > System Access Management > TACACS > TACACS Attribute Configuration.` |
| ≈P.372 | UI 首段：Security | `Click Security Management > System Access Management > TACACS > TACACS Server Management.` |
| ≈P.373 | UI 首段：Security | `Click Security Management > System Access Management > Login Authentication List > Terminal Login Authentication Management.` |
| ≈P.375 | UI 首段：Security | `Click Security Management > System Access Management > Login Authentication List > Enable Level Authentication Management.` |
| ≈P.376 | UI 首段：Security | `Click Security Management > System Access Management > Login Authentication List > Dot1x Authentication Management.` |
| ≈P.376 | UI 首段：Security | `Click Security Management > System Access Management > Login Authentication List > HTTP Authentication Management.` |
| ≈P.377 | UI 首段：Security | `Click Security Management > System Access Management > Login Authentication List > HTTPS Authentication Management.` |
| ≈P.378 | UI 首段：Security | `Click Security Management > System Access Management > Login Session Status.` |
| ≈P.379 | UI 首段：Security | `Click Security Management > Session Attribute Management > HTTP > HTTP Login Configuration.` |
| ≈P.381 | UI 首段：Security | `Click Security Management > Session Attribute Management > HTTPS > HTTPS Login Configuration.` |
| ≈P.382 | UI 首段：Security | `Click Security Management > Session Attribute Management > HTTPS > Certificate Management.` |
| ≈P.384 | UI 首段：Security | `Click Security Management > Session Attribute Management > HTTPS > Upload Certificate Operation.` |
| ≈P.385 | UI 首段：Security | `Click Security Management > Session Attribute Management > SSH > SSH Login Configuration.` |
| ≈P.387 | UI 首段：Security | `Click Security Management > Session Attribute Management > SSH > Service Key Management.` |
| ≈P.388 | UI 首段：Security | `Click Security Management > Session Attribute Management > SSH > Service Key Operation.` |
| ≈P.389 | UI 首段：Security | `Click Security Management > Session Attribute Management > Telnet.` |
| ≈P.389 | UI 首段：Security | `Click Security Management > Session Attribute Management > Telnet.` |
| ≈P.390 | UI 首段：Security | `Click Security Management > Session Attribute Management > Serial Terminal Configuration.` |
| ≈P.393 | UI 首段：Security | `Click Security Management > Session Attribute Management > Access Mgmt > Access Management Configuration.` |
| ≈P.393 | UI 首段：Security | `Click Security Management > Session Attribute Management > Access Mgmt > Access Management Statistics.` |
| ≈P.394 | UI 首段：Security | `Click Security Management > DoS Attack Configuration > DoS Attack Configuration.` |
| ≈P.397 | UI 首段：Security | `Click Security Management > Port Access Security Management > Basic Management > 802.1X Configuration.` |
| ≈P.398 | UI 首段：Security | `Click Security Management > Port Access Security Management > Advanced Management > 802.1X Configuration.` |
| ≈P.399 | UI 首段：Security | `Click Security Management > Port Access Security Management > Advanced Management > Port Authentication - Authentication Mode Configuration.` |
| ≈P.402 | UI 首段：Security | `Click Security Management > Port Access Security Management > Advanced Management > Port Status.` |
| ≈P.405 | UI 首段：Security | `Click Security Management > Port Access Security Management > Advanced Management > Client Status.` |
| ≈P.406 | UI 首段：Security | `Click Security Management > Port Traffic Control > MAC Address Filtering.` |
| ≈P.407 | UI 首段：Security | `Click Security Management > Port Traffic Control > MAC Address Filtering > MAC Address Filtering Status.` |
| ≈P.408 | UI 首段：Security | `Click Security Management > Port Traffic Control > Port Security > Port Security Configuration.` |
| ≈P.409 | UI 首段：Security | `Click Security Management > Port Traffic Control > Port Security > Port Configuration.` |
| ≈P.411 | UI 首段：Security | `Click Security Management > Port Traffic Control > Dynamic Addresses > Dynamic Addresses.` |
| ≈P.411 | UI 首段：Security | `Click Security Management > Port Traffic Control > Port Security > Static MAC Address Management.` |
| ≈P.412 | UI 首段：Security | `Click Security Management > Port Traffic Control > Port Isolation.` |
| ≈P.412 | UI 首段：Security | `Click Security Management > Port Traffic Control > Private VLAN > Private VLAN Type Configuration.` |
| ≈P.412 | UI 首段：Security | `Click Security Management > Port Traffic Control > Private VLAN > VLAN Association Configuration.` |
| ≈P.413 | UI 首段：Security | `Click Security Management > Port Traffic Control > Private VLAN > Port Mode Configuration.` |
| ≈P.413 | UI 首段：Security | `Click Security Management > Port Traffic Control > Private VLAN > Host Interface Configuration.` |
| ≈P.415 | UI 首段：Security | `Click Security Management > Port Traffic Control > Private VLAN > Port Promiscuous Mode Configuration.` |
| ≈P.416 | UI 首段：Security | `Click Security Management > Port Traffic Control > Traffic Storm Control > Traffic Storm Global Configuration.` |
| ≈P.417 | UI 首段：Security | `Click Security Management > Port Traffic Control > Traffic Storm Control > Port Configuration.` |
| ≈P.420 | UI 首段：Security | `Click Security Management > Port IP Security Management > DHCP Snooping > Global Configuration.` |
| ≈P.421 | UI 首段：Security | `Click Security Management > Port IP Security Management > DHCP Snooping > Port Configuration.` |
| ≈P.422 | UI 首段：Security | `Click Security Management > Port IP Security Management > DHCP Snooping > Address Binding Management.` |
| ≈P.423 | UI 首段：Security | `Click Security Management > Port IP Security Management > DHCP Snooping > Address Table Save Configuration.` |
| ≈P.424 | UI 首段：Security | `Click Security Management > Port IP Security Management > DHCP Snooping > Packet Statistics.` |
| ≈P.425 | UI 首段：Security | `Click Security Management > Port IP Security Management > IPSG Management > Port Configuration.` |
| ≈P.427 | UI 首段：Security | `Click Security Management > Port IP Security Management > IPSG Management > Address Binding Management.` |
| ≈P.428 | UI 首段：Security | `Click Security Management > Port IP Security Management > Dynamic ARP Inspection > DAI Configuration.` |
| ≈P.428 | UI 首段：Security | `Click Security Management > Port IP Security Management > Dynamic ARP Inspection > DAI Protected VLAN Configuration.` |
| ≈P.429 | UI 首段：Security | `Click Security Management > Port IP Security Management > Dynamic ARP Inspection > DAI Port Configuration.` |
| ≈P.430 | UI 首段：Security | `Click Security Management > Port IP Security Management > Dynamic ARP Inspection > Create ACL.` |
| ≈P.431 | UI 首段：Security | `Click Security Management > Port IP Security Management > Dynamic ARP Inspection > ACL Rule Management.` |
| ≈P.431 | UI 首段：Security | `Click Security Management > Port IP Security Management > Dynamic ARP Inspection > DAI Packet Statistics.` |
| ≈P.433 | UI 首段：Security | `Click Security Management > ACL > Basic Management Information > MAC ACL Table.` |
| ≈P.433 | UI 首段：Security | `Click Security Management > ACL > Basic > MAC Rules Table.` |
| ≈P.434 | UI 首段：Security | `Click Security Management > ACL > Basic > ACL Match Rule Editing.` |
| ≈P.439 | UI 首段：Security | `Click Security Management > ACL > Basic Management > ACL Binding Port Configuration.` |
| ≈P.440 | UI 首段：Security | `Click Security Management > ACL > Basic > ACL Binding List.` |
| ≈P.441 | UI 首段：Security | `Click Security Management > ACL > Advanced Management > IPv4 ACL Table.` |
| ≈P.442 | UI 首段：Security | `Click Security Management > ACL > Advanced Management > IPv4 Rule List.` |
| ≈P.443 | UI 首段：Security | `Click Security Management > ACL > Advanced Management > IPv4 Extended Rule List.` |
| ≈P.448 | UI 首段：Security | `Click Security Management > ACL > Advanced Management > IPv6 ACL Table.` |
| ≈P.449 | UI 首段：Security | `Click Security Management > ACL > Advanced Management > IPv6 Rule List.` |
| ≈P.454 | UI 首段：Security | `Click Security Management > ACL > Advanced Management > IP Binding Configuration.` |
| ≈P.456 | UI 首段：Security | `Click Security Management > ACL > Advanced Management > ACL Binding List.` |
| ≈P.458 | UI 首段：Monitoring | `Click Monitoring Management > Ports > Port Statistics.` |
| ≈P.459 | UI 首段：Monitoring | `Click Monitoring Management > Ports > Port Detailed Statistics.` |
| ≈P.467 | UI 首段：Monitoring | `Click Monitoring Management > Ports > Port EAP Packet Statistics.` |
| ≈P.469 | UI 首段：Monitoring | `Click Monitoring Management > Ports > Port Cable Test.` |
| ≈P.469 | UI 首段：Monitoring | `Click Monitoring Management > Ports > SFP Optical Module Information.` |
| ≈P.470 | UI 首段：Monitoring | `Click Monitoring Management > Log Management > Temporary Log Information.` |
| ≈P.472 | UI 首段：Monitoring | `Click Monitoring Management > Log Management > Operation Log Recording Configuration.` |
| ≈P.473 | UI 首段：Monitoring | `Click Monitoring Management > Log Management > CLI Command Log Recording Configuration.` |
| ≈P.474 | UI 首段：Monitoring | `Click Monitoring Management > Log Management > Sys Log Server Configuration.` |
| ≈P.475 | UI 首段：Monitoring | `Click Monitoring Management > Log Management > Trap Log Messages.` |
| ≈P.476 | UI 首段：Monitoring | `Click Monitoring Management > Log Management > Event Log Messages.` |
| ≈P.477 | UI 首段：Monitoring | `Click Monitoring Management > Log Management > Saved Log Information.` |
| ≈P.478 | UI 首段：Monitoring | `Click Monitoring Management > Mirroring Management > Mirroring Configuration.` |
| ≈P.480 | UI 首段：Monitoring | `Click Monitoring Management > Mirroring Management > RSPAN VLAN.` |
| ≈P.480 | UI 首段：Monitoring | `Click Monitoring Management > Mirroring Management > RSPAN Source Switch Configuration.` |
| ≈P.482 | UI 首段：Monitoring | `Click Monitoring Management > Mirroring Management > RSPAN Destination Switch Configuration.` |
| ≈P.483 | UI 首段：Monitoring | `Click Monitoring Management > sFlow Management > Basic Management Information > sFlow Agent.` |
| ≈P.484 | UI 首段：Monitoring | `Click Monitoring Management > sFlow Management > Advanced Management Information > sFlow Agent.` |
| ≈P.486 | UI 首段：Monitoring | `Click Monitoring Management > sFlow > Advanced Management > sFlow Receiver Configuration.` |
| ≈P.488 | UI 首段：Monitoring | `Click Monitoring Management > sFlow > Advanced Management Information > sFlow Interface Configuration.` |
| ≈P.489 | 首段一致 | `Click Maintenance > Save Configuration > Save Operation.` |
| ≈P.490 | 首段一致 | `Click Maintenance > Restart Device > Restart Operation.` |
| ≈P.490 | 首段一致 | `Click Maintenance > Restart Device > Restore Factory Device.` |
| ≈P.490 | 首段一致 | `Click Maintenance > Restart Device > Password Clear.` |
| ≈P.491 | 首段一致 | `Click Maintenance > Download Configuration File > Save File Download.` |
| ≈P.493 | 首段一致 | `Click Maintenance > Download Configuration File > HTTP File Download.` |
| ≈P.493 | 首段一致 | `Click Maintenance > Download Configuration File > USB File Download.` |
| ≈P.494 | 首段一致 | `Click Maintenance > Update Device File > File Upload.` |
| ≈P.497 | 首段一致 | `Click Maintenance > Update Device File > HTTP Upload.` |
| ≈P.499 | 首段一致 | `Click Maintenance > Update Device File > USB File Download.` |
| ≈P.500 | 首段一致 | `Click Maintenance > IMG File Management > File Copy.` |
| ≈P.501 | 首段一致 | `Click Maintenance > IMG File Management > Dual Firmware Management.` |
| ≈P.502 | 首段一致 | `Click Maintenance > Diagnostic Tools > Ping IPv4.` |
| ≈P.503 | 首段一致 | `Click Maintenance > Diagnostic Tools > Ping IPv6.` |
| ≈P.505 | 首段一致 | `Click Maintenance > Diagnostic Tools > Traceroute IPv4.` |
| ≈P.507 | 首段一致 | `Click Maintenance > Diagnostic Tools > Traceroute IPv6.` |

## 附录 C　审核范围

**已做**

- 全文文本扫描（约 538 页、374 张图、217 张表）
- 章节结构、目录、章首列表、章标题样式比对
- 表格题注编号逐个核对（214 个）
- 页码交叉引用检查
- 345 条菜单路径与真机界面截图比对
- 374 张截图的英文 OCR 关键词扫描（品牌、芯片、型号）
- 目视核对 4 张截图：登录后 Device View、Hardware Information、Device Information、Security 用户管理

**未做 / 做不了**

- 各参数说明、取值范围与固件的逐项核对
- 正文步骤与截图逐张对应
- 第 5–7 章技术内容准确性（文字粘连严重，建议修复后再审）
- 截图里的中文字符：OCR 只装了英文识别，中文残留只能靠目视，所以其余 370 张图里可能还有类似 P0-03 的情况
