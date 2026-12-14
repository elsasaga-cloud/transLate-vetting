# ICOS CLI Command Reference 3.3.2 (Revision A) —— 英文交付说明

> **交付件（已入库）**
> - `RTL9301_ICOS-CLI-Command-Reference-3.3.2-RevA-EN.pdf` —— 55 页，141 条书签
> - `RTL9301_ICOS-CLI-Command-Reference-3.3.2-RevA-EN.docx` —— 同一版式的可编辑 Word 版
>
> **内容源**：`CLI命令参考手册_ICOS CLI Command Reference 3.3.2_修正版A.pdf`（28 页，中文，1,115 行文本层）
> **版式模板**：`RTL软件CLI说明.pdf`（1,321 页，英文 ICOS Software User Manual / CLI Command Reference 3.3.1）
> 两个源文件均**未作任何改动**。

---

## 一、任务与四项已确认决策

要求：把「精简修正版 3.3.2 修正版A」**全文译成英文**，**保留旧版（3.3.1）的版式**，产出 **Word + PDF** 并入库。
旧版 1,321 页只作**格式参考**，不作内容源；内容一律以精简修正版为准。

动手前用 `ask_user` 确认了 4 项，按下述选择执行：

| 项 | 选择 | 落地方式 |
|---|---|---|
| **语言** | 纯英文 | 全文英文，与旧版 ICOS Software User Manual 一致；不做中英对照 |
| **品牌** | 原样保留 RTL9301 | 封面写 `RTL9301`，忠实于内容源，不做去品牌处理 |
| **页眉/封面字样** | 沿用旧版字样，版本号改 3.3.2 | 封面 `Software User Manual` / `RTL9301` / `CLI Command Reference` / `ICOS CLI Command Reference` / `SOFTWARE VERSION 3.3.2` / `Revision A`；页眉左 `ICOS Software User Manual`，右为当前章节名 |
| **附加内容** | 全部保留，按旧版版式重排 | 命令模式转换 ASCII 图 → 等宽代码块；Section 10「与 3.3.1 差异」→ 表格；`【待上板确认】`类标注 → `Note:` 提示块；Section 9 典型配置示例 → 代码块；`show` 关键字大表 → 旧版表格样式 |

---

## 二、文档结构（与内容源逐项对应）

| 项目 | 数量 |
|---|---|
| 章节 | 11 节（Using the CLI、User EXEC、Privileged EXEC、Global Config、Interface Config、VLAN/Line Config、Router Config、ACL & QoS、show、Typical Config Examples、Differences）＋ Appendix A 命令索引 |
| 书签 / 目录条目 | **141**（12 个一级 + 129 个二级） |
| 命令条目 | **117** 个命令标题，索引按首字母分 **18** 组，共 117 条 |
| Format / Mode / Default 行 | 内容源 **334** 行 → 交付稿 **334** 行，0 缺失 |
| Example 代码块 | **70** 个，0 缺失 |
| 表格 | **9** 张（Table 1 提示符与命令模式、Table 2 参数约定、Table 3 `poe watchdog` 参数、Table 4 OSPF、Table 5 RIP、Table 6 BGP、Table 7 `show` 关键字、Table 8 差异一览、Table 9 改名与语法变化） |
| `Note:` 提示块 | **12** 条（见第五节） |
| 正文汉字 | **0**（PDF 与 DOCX 均为 0） |

技术事实**逐字保留**，未做任何"合理化"改动。抽样：端口 `0/1–0/24` 千兆电口、`0/25–0/28` SFP+；PoE 外置电源 24 口 2336 W、PSE 状态 OFF；
`media-type {sfp-fiber|fiber10g|dac50cm|dac100cm|dac300cm|dac500cm}`；`mtu <1500-12270>`；`forward-time <4-30>` / `max-age <6-40>`；
`poe power limit user-defined <3000-90000>`；`poe auto-reset min-packets <10-1000000>` / `period <0-10000>`；
`poe watchdog interval <5-300>` / `failure-count <3-15>` / `start-delay <10-100000>` / `off-delay <1-600>` / `detect-mode {arp|icmp|tcping}`；
`access-list {<1-99>|<100-199>}`；`monitor session <1-4>`；`load-interval <30-600>`；`vlan <1-4094>`；`clock timezone 8 CST`；
OSPF `default-metric <1-16777214>` / `auto-cost reference-bandwidth <1-4294967>`；RIP `default-metric <1-15>`；
`network mac-address` 的 U/L 位必须为 1；命令模式转换图 7 个分支。

---

## 三、版式复刻（实测旧版规格 → 交付稿）

规格以 `tools/cli_en/model.py` 为唯一真源，全部数值由脚本从旧版 PDF **实测**得出（非目测）：

| 元素 | 旧版实测 | 交付稿 |
|---|---|---|
| 页面 / 版心 | Letter 612×792，文字列 x 63–549 | 同 |
| 页眉 | Arial 9 pt @ y 33.1 ＋ 1.02 pt 横线 `[63,49,549,50]` | 同（DOCX 用 1 pt 段落下框线） |
| 页脚 | 仅 0.78 pt 横线 `[63.4,725.8,549,726.5]`，**无页码** | 同 |
| 节标题 | Arial Bold 20，居中 @ y 77.3，节用 `#000000`、附录用 `#000033` | 同 |
| 二级标题 | Bold 16.6 `#000033` ＋ 3 pt 蓝条 x 63–179，条到字形间距 **0.2 pt** | 同（实测 0.2） |
| 命令标题 | Bold 13.5 `#000033`，形如 `cmd (Mode)` | 同 |
| 正文 | Arial 10 / 行距 13；行内代码 Consolas 9；变量 Consolas-Italic 9 | 同 |
| Format/Mode/Default | 标签 Bold 10 @ x 64，值 @ x 132.5，行距 15.9 | 同 |
| Example | `Example:` BoldItalic @ x 78.8，代码 Consolas 9 @ x 63、行距 11.0、**无边框** | 同 |
| 表格 | 题注 BoldItalic 居中 `Table N:  X`；表头灰 0.902、行高 19.0；正文行距 11.5；**仅 0.24 pt 横线，无竖线** | 同 |
| 目录 | 标题 Bold 17.5 navy 居中；点线右端齐 x ≈ 548.6 | 同 |
| 交叉引用 | `#0000ff` | 同 |
| 封面 | 全右齐 x = 549，六行文字 + 灰条 `[63,94.1,550,96.1]` | 同（PDF 用 canvas 按 `COVER_LAYOUT` 逐行定位） |

**字体说明**：沙箱内没有 Arial / Consolas 字体文件，PDF 侧用 reportlab 自带的 Helvetica 系列（与 Arial 度量兼容）＋ DejaVu Sans Mono（补齐 `─`、`▼` 等制表符）；
**DOCX 侧写的就是 `Arial` / `Consolas`**，在装有 Office 的机器上会正常落到真字体；东亚字体名保留 `SimSun` 兜底，避免中文标点回退到别字形。

**分页控制**：二级标题＋引导段＋代码块用 `KeepTogether` 成组（命令模式转换图与其标题同页，实测在 p8）；段落若紧跟表格则 `keepWithNext`；索引字母组 `keepWithNext`，不会出现"孤字母标题"。

---

## 四、源文档缺陷（**只报告，未静默修改语义**）

内容源 PDF 的文本层有若干缺陷。处理原则：**语法与数值按语义重建，可疑之处一律标 `Note:` 留给上板确认，绝不臆造**。

1. **`{a|b}` 的竖线丢失**：多处选择项在文本层只剩 `{a b}`。按 CLI 惯例恢复 `|`（如 `detect-mode {arp|icmp|tcping}`、`media-type {sfp-fiber|fiber10g|…}`）。
2. **标签与值分行/错位**：`Format` 标签单独成行、值落到别的文本块（源 p21 第 679 行、p22 第 764/801 行）。已按块坐标归位。
3. **3 个空 Format 值**：源里 `Format` 后无内容（另有 3 行是"只有标签没有值"）。按上下文命令语法补齐，补齐内容均可在该命令的 Example 或参数表中印证。
4. **反引号跨行截断**：代码片段被换行切断。按整行重组。
5. **中文占位符泄漏到语法行**：如 `<参数>`、`<秒>`、`<1-20 字符>`、`<月><日><年>`、`<偏移>`、`<源><目的>`、`mst（本机现网）`。
   统一译为 `<parameters>`、`<seconds>`、`<1-20 characters>`、`<month> <day> <year>`、`<offset>`、`<source> <destination>`、`mst (the mode in use on this device)`。
   **尖括号与取值范围一律保留原样**，只译里面的说明词。
6. **15 个重复 Format 值**（203 个不同值中）：同一语法在不同命令下重复出现，属正常，未去重。
7. **源 PDF 无书签、无图**，由 pdfFactory Pro 5.25 生成，文本层顺序在个别页与视觉顺序不一致 —— 目录/索引/书签均为本次**新建**。

> 与上一轮 RTL Web 手册修订一致的原则：**源文档缺陷只报告，不静默修复**；凡需业务或研发拍板的，一律进 `Note:` 清单。

---

## 五、`Note:` 清单 —— **12 条待上板确认**

交付稿中以下 12 处以 `Note:` 提示块标出，请研发/测试在真机上确认后回填：

| # | 位置 | 待确认内容 |
|---|---|---|
| 1 | Section 1 | 帮助输出通常不单列 `no` 形式，故本手册不为每条命令重复 `no` 形式 —— 确认这一编排约定是否可接受 |
| 2 | Section 2 | `reload` / `write erase` 类操作不可逆，执行前须备份配置 |
| 3 | Section 2 | `update` 为高风险操作，勿在生产设备上随意执行 |
| 4 | Section 2 | 修改管理地址会断开当前 telnet 会话 |
| 5 | Section 3 | `snmp-server community` 的**读写权限参数**待上板确认 |
| 6 | Section 3 | 采集样机上 PSE 状态为 OFF、供电功能未启用（PoE 全局默认值据此记录） |
| 7 | Section 3 | `poe high-power dot3bt`：帮助输出里列出了 `dot3bt`，但提交时报 `Poe High-Power mode must be <legacy/pre-dot3at/dot3at>` —— **疑似固件帮助与校验不一致** |
| 8 | Section 4 | `storm-control` 阈值单位（pps 还是 kbps）待上板确认 |
| 9 | Section 4 | `bandwidth-control` 速率单位待上板确认 |
| 10 | Section 4 | 接口下提交 `dot3bt` 报 `Could not enable PoE high power mode on PoE port 0/1.` —— 端口支持情况待确认 |
| 11 | Section 4 | 撤销 PoE 配置须用 `no poe`（清除该接口全部 PoE 配置）；`no poe manual` **不支持**，返回 `Invalid input` |
| 12 | Section 9 | 示例中 `username` 行的 *privilege* 与 *password* 参数待上板确认 |

另有几处源文里的说明性标注，已按语义并入正文或 `Note:`：`Default: mst`（本机现网模式）、"示例为本机实采，可作量产基线"、`show ?` 列出 100+ 子命令、`vlan database` 为旧版残留命令。

---

## 六、校验（`tools/cli_en/qa_cli.py`，**35 项断言，0 FAIL**）

全部断言由脚本直接解析生成物完成，非人工目视。完整输出：`tools/cli_en/logs/qa_report.txt`。

**PDF（16 项）**
- 内容源 334 条 Format/Mode/Default 行、70 条 Example 行**全部逐字命中**（占位符按第四节第 5 条的固定译法归一化后比对），0 缺失；
- 正文**汉字 0**；
- 除封面外**每一页**都有：页眉横线（y 49.0–50.0，宽 > 480 pt）、页脚横线（y 725.8）、左页眉 `ICOS Software User Manual`、右侧跑题；
- 封面关键行落在模板位置（`Software User Manual` y 41.9、`RTL9301` y 62.7、`CLI Command Reference` y 194.3，容差 1.5 pt）＋ 灰条 `[63,94.1,550,96.1]`；其余三行（`ICOS CLI Command Reference` / `SOFTWARE VERSION 3.3.2` / `Revision A`）按同一 `COVER_LAYOUT` 表定位；
- 节标题 Helvetica-Bold 20 @ y 77.3 且独占一页；
- 文字列左缘 x = 63.0、右缘不超过 549.3；
- 蓝条到二级标题字形间距 0.2 pt（全部 h2 一致）；
- 9 张表格题注 `Table 1..9` 连续编号；
- 书签 141 条、层级不跳级、且**与内容模型逐项一致**。

**DOCX（19 项）**
- 45 个 XML 部件全部可解析；334 条 Format/Mode/Default 行、70 条 Example 行全部命中；正文汉字 0；
- 142 个书签（141 个标题 + 目录标题）；**264 个 PAGEREF 域全部指向真实存在的书签**（0 悬空），且**每个书签都能从目录或索引到达**（0 孤儿）；
- 14 个 Word 分节 + 14 个页眉部件，逐节跑题正确（`Table of Contents` → `Using the Command-Line Interface` → … → `Command Index`）；
- `settings.xml` 含 `<w:updateFields w:val="true"/>`；`docProps` 作者 OLYCOM、主题含 3.3.2；
- 表格 123 张 = 9 张带题注表 + 114 个 Format/Mode/Default 标签行块；
- 标题字体/字号集合恰为 `{Arial 20.0, Arial 16.5, Arial 13.5, Arial 17.5}`（Word 字号只有半点刻度，16.6 → 16.5）；Consolas 代码 run 只有 9 pt 一种；
- **DOCX 的标题文字与大纲层级和 PDF 书签逐项一致（141 vs 141）**；
- 页面 Letter 8.5×11 in、左右边距 0.875 in（63 pt）。

---

## 七、使用提示

1. **Word 目录/索引页码**：交付稿的目录条目与命令索引用的是 `PAGEREF` 域，域结果里已写入 **PDF 分页算出的页码**（打开即可读）；
   文件同时写了 `<w:updateFields w:val="true"/>`，Word 打开时会提示更新域，选"是"即按 Word 自己的分页重算。
   若没有提示：`Ctrl+A` → `F9` → 更新整个目录。**沙箱内无 Word / LibreOffice，无法代为刷新**，Word 的实际分页可能与 PDF 相差一两页。
2. **PDF 为准的版式件**：需要"和旧版一模一样"的观感请用 PDF；需要继续编辑、走审校流程请用 DOCX。
3. PDF 已内嵌 141 条书签，Word 的导航窗格同样可用（层级与书签一致）。

---

## 八、复现步骤

```bash
python3 tools/cli_en/build_pdf.py  RTL9301_ICOS-CLI-Command-Reference-3.3.2-RevA-EN.pdf  tools/cli_en/logs/pages.json
python3 tools/cli_en/build_docx.py RTL9301_ICOS-CLI-Command-Reference-3.3.2-RevA-EN.docx tools/cli_en/logs/pages.json
python3 tools/cli_en/qa_cli.py     RTL9301_ICOS-CLI-Command-Reference-3.3.2-RevA-EN.pdf  RTL9301_ICOS-CLI-Command-Reference-3.3.2-RevA-EN.docx
```

PDF 先跑：它把"锚点 → 页码"写进 `logs/pages.json`，DOCX 再用这份映射填 PAGEREF 域的缓存结果，两份交付件的页码因此一致。

| 文件 | 说明 |
|---|---|
| `tools/cli_en/model.py` | **版式规格真源**：所有从旧版 PDF 实测得到的尺寸、字号、颜色、坐标常量 |
| `tools/cli_en/content_a.py` … `content_f.py` | 各节英文内容（封面、命令模式图、Table 1–2 在 `content_a`；Table 3 在 `content_d`；路由表列宽在 `content_e`；Section 8–10 与 Table 8–9 在 `content_f`） |
| `tools/cli_en/content.py` | 装配器：`SECTIONS`、页眉字样、`headings()`（锚点/目录层级/大纲层级）、`command_list()`、`command_index()` |
| `tools/cli_en/build_pdf.py` | reportlab 渲染：canvas 封面、页眉页脚、KeepTogether 分页组、多趟构建回填目录页码 |
| `tools/cli_en/build_docx.py` | python-docx 渲染：逐节分节 + 独立页眉、PAGEREF 域目录与索引、表格边框与表头底纹 |
| `tools/cli_en/qa_cli.py` | 35 项断言（内容覆盖 / 汉字 / 页面家具 / 几何 / 书签 / 域 / 分节） |
| `tools/cli_en/source_lines.json` | 内容源 PDF 的逐行抽取（1,115 行，带页码），覆盖率比对用 |
| `tools/cli_en/logs/` | `build.log`、`qa_report.txt`、`pages.json`（锚点 → 页码） |
