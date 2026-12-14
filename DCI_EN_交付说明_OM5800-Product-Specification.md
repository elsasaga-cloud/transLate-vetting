# OM5800 DCI-BOX DWDM System —— Product Specification 英文交付说明

> 内容源：`ISEELINK-DCI5800_Product Specifications A3 261210.pdf`（72 页，实测全 A4 595×842；文件名中的 "A3" 与实物不符）
> 版式模板：`OM5800 DCI-BOX DWDM SYSTEM.docx`（客户模板，Olycom 品牌页眉/页脚/LOGO/样式真源）
> **交付稿：`OM5800_DCI-BOX_DWDM_Product-Specification_EN.pdf`（79 页）＋ `OM5800_DCI-BOX_DWDM_Product-Specification_EN.docx`**
> 校验：`tools/dci/qa_dci.py` —— **19 项断言 0 FAIL**；完整性审计 **0 条源文行未覆盖**

## 一、开工前已确认的决策

1. **PDF 与 Word 双格式同时交付**，二者由同一份内容模型（`tools/dci/model.json`）驱动，文字逐字一致。
2. **品牌词按模板统一替换**：`ISEELINK/Iseelink → Olycom`、`DCI5800/DCI 5800 → OM5800`、公司全称 `ShenZhen ISEELINK Communication Co., Ltd. → Shenzhen Olycom Technology Co., Ltd.`、中文 `正面/背面 → Front/Rear`（图注）。替换计数见构建日志 `rebrand:*`。
3. **源文缺陷"修且说明"**：排版性错误（丢空格、编号重复、图注张冠李戴、拼写）修复并在本说明第四节 A 列明；**疑似技术内容错误一律原样保留**，只在第四节 B 报告，不做"合理化"改动。
4. OSC 卡章节号源文重复印 `1.3.9`，经需求方批准**顺延为 1.3.10**。

## 二、流水线与复现

```bash
pip install --break-system-packages pymupdf reportlab python-docx lxml wordfreq pillow
python3 tools/dci/extract.py     # 源 PDF → model.json + img/x*.png + defects.json
python3 tools/dci/fix_images.py  # 位图级修复：x141 抹标牌、x699 图内中文改英文（幂等）
python3 tools/dci/build_pdf.py   # model.json → PDF（同时写 toc.json 供 DOCX 目录预填）
python3 tools/dci/build_docx.py  # 模板 + model.json → DOCX
python3 tools/dci/qa_dci.py      # 19 项校验（含对源 PDF 的完整性审计）
```

- `extract.py`：pymupdf rawdict 逐字符重建；源 PDF 存在"有空格字距、无空格字符"的排印缺陷，按 `max(0.6, 0.113×字号)` pt 的字距阈值补回 **79 处**；另有 95 处词间粘连按规则修复（open-paren 44 / comma 33 / word-digit 14 / acronym 3 / close-paren 1）。边框不完整的带框表（p7 两块、p33 一块）`find_tables()` 整体漏检，用 `get_drawings()` 自建网格重建，合并单元格以 `(rowspan, colspan)` 记录。
- 产出统计：**543 块 / 40 标题 / 79 表 / 83 图 / 141 条 bullet**。

## 三、版式复刻对照（模板 → 交付稿）

| 项目 | 模板实测 | 交付稿 |
|---|---|---|
| 页面 | A4 纵向；页边 左/右 61.7pt、上 53.8pt、下 66.2pt；版心宽 472.0pt（9429 dxa） | 同（PDF 与 DOCX 表格列宽按 9429 dxa 归一铺满） |
| 页眉 | OLYCOM LOGO（84.5×24.9pt 浮动）＋右对齐两行：slogan / 公司全称 | 同；LOGO 取自模板 `media/image1.jpeg` |
| 页脚 | 文本框三行：`Web: www.olycom.com.cn` / `E mail: simon@olycom.com.cn` / `VR Link: <ecer 链接>` ＋ `PAGE` 域页码右对齐 | 同（PDF 逐页绘制；DOCX 沿用模板 footer 部件与 PAGE 域） |
| 表头行 | 底纹 `1F497D` 藏青 | 同；**run 字色统一置白加粗**（模板自带表未设字色、呈黑字藏青底，交付稿为可读性统一白字，与 PDF 一致） |
| 表格框线 | 六边 single sz4（0.5pt）黑；tblInd 122 dxa；cellMar 左/右 108 dxa | 同 |
| 项目符号 | Wingdings `0x6C`（实心菱片） | PDF 用同形 Unicode `◆`；DOCX 直接复用模板 numbering（numId 8） |
| 图注 | 居中、9pt | 同；成对_front/rear_ 图按源文左右并排（2×2 无边框表） |
| 目录 | `Catalog` ＋ TOC 域 `\o "1-3" \h \u` | 保留模板域结构；缓存条目按新大纲重写并预填 PDF 页码；`<w:updateFields>` 已置位，Word 打开即按自身分页重算 |
| 分节 | 模板原有 2 节（断点 body[447]，后半为旧内容空壳） | 合并为 1 节，沿用模板 header/footer 部件与 `pgNumType start=1` |
| 正文字体 | Arial Narrow 12pt（sz24）两端对齐 | DOCX 同；**PDF 沙箱无 Arial Narrow，用 DejaVu Sans 替代**（覆盖 ≤ ± ℃ × 等技术字符），装机环境以 DOCX 为准 |

## 四、源文缺陷报告

### A. 已修复并说明（`tools/dci/defects.json`）

| 页 | 源文 | 交付稿 | 性质 |
|---|---|---|---|
| 63 | `1.3.9 OSC Card` 与上一节编号重复 | `1.3.10 OSC Card` | 编号；需求方批准顺延 |
| 4 | 2U 机箱背面图注误写 `OM5800-1U Rear` | `OM5800-2U Rear` | 图注 |
| — | `Netconf` ×2 | `NetConf` | 拼写（与全文其余写法统一） |
| — | `OTU2with` / `Occupied Sots` / `Unware mode` ×2 | `OTU2 with` / `Occupied Slots` / `Unaware mode` | 拼写/丢空格 |
| 全文 | 79 处"有字距无空格字符" + 95 处词间粘连 | 补空格 | 排印缺陷，规则见第二节 |
| p4 图 | `x141.png` 机箱左耳丝印标牌 **"Iseelink ＋ 光派通信"** | 墨水（深色字形＋红色 swoosh）按行中位色回填为**素银面板**，几何不动（`fix_images.py`） | 位图品牌残留；文本层查不到 |
| p65 图 | `x699.png` 图内中文："说明：不能同时有两路输入选择同一输出！这样的命令是非法命令。"/"32×32 光开关内部光路示意图" | 清除后按原框线版式**英文重排**：`Note: Two inputs cannot select the same output at the same time; such a command is invalid.` / `32×32 Optical Switch Internal Optical Path Diagram` | 位图内嵌中文 |

**位图级品牌审计（83 张逐张目视）**：6 张联络表全览 + x141/x160/x138/x139 全尺寸复核；除 x141 外**其余 82 张均无 ISEELINK/光派/中文标牌**（卡照片与面板图仅型号丝印）。源文本层 "光派" **0 处**——只存在于 x141 位图。修复后 QA 增加 2 项位图断言（图片集与 DOCX 包内嵌副本均无墨水残留）。

### B. 原样保留、仅报告（疑似技术内容错误，未擅改）

| 页 | 原文 | 疑点 |
|---|---|---|
| 50 | `VOA Setprecision` | 疑为 `VOA Set precision` / `VOA Setting precision` |
| 51/53 | 表头 `Typ` | 疑为 `Typ.` 或 `Typical` |
| 52 | `±(3.125n-9)(where n is the 6.25GHz frequency gap)` | 公式与 n 的定义（6.25GHz 栅格）对不上，疑指数/系数笔误 |
| 54 | `For 40 G/100 G, or mixed (10G /40G /100G/400G)` | 空格使用不一致 |
| 66 | `The 48-channel DWDM100GHz interval …`；`The odd-numbered wavelength range of 48 is C-band 1529.163nm~1566.723nm.` | `DWDM100GHz` 丢空格；后句语序混乱（与前句 odd 重复，疑漏 even 对照） |
| 72 | `8G SFP+ 1310nm 10km 8G SFP+ 850nm 100m`（16G/32G 行同）；`PTM-E, PTM-W PTM-E, PTM-W`；`T8E2.M10S1` | 两规格挤同一单元格无分隔；适用卡重复抄写；卡型号间缺分隔符 |

## 五、校验结果（`qa_dci.py`，21 项 0 FAIL）

- **完整性**：源 PDF 第 4–72 页逐行归一化后与 model.json 全字符串比对，**0 条未覆盖**。
- **PDF**：2422 条模型字符串全 present；40 条书签与模型标题逐项一致；A4 纵向 79 页；每页页眉/页脚齐全；无 `ISEELINK/DCI5800` 残留；无 CJK 残留。
- **DOCX**：2422 条字符串全 present；40 个 outlineLvl 标题；表 = 79 模型表 + 2 并排图表 + 1 符号表；图 = 83 + 4 符号图；TOC 域 begin/separate…end 结构完整；`updateFields` 置位；单节且挂模板页眉/页脚；封面日期 `Issue Date: 2026-12`。
- **位图**：x141 标牌区在 `tools/dci/img` 与 DOCX 包内嵌副本中均 0 墨水残留（行中位偏差 ≤14 灰阶）。

## 六、⚠️ 使用提示

- Word 打开会提示"是否更新域"，选**是**即按 Word 分页重算 Catalog 页码；未刷新时显示的是预填的 PDF 页码。
- 四级标题（如 `1.3.2.1 OP1`）按模板域开关 `\o "1-3"` **不进 Catalog**，但进 PDF 书签与 Word 导航窗格。
- 源图透明底统一合成白底、长边压至 1600px（照片 JPEG q88 / 线条图 PNG），PDF 9.7MB、DOCX 6.7MB；模板中 55 个不再引用的媒体部件已从 DOCX 包内清除。
- 沙箱无 Word/LibreOffice，DOCX 实际分页未能代为刷新；装机后首次打开更新一次域即为定稿页码。

## 七、文件清单

| 文件 | 说明 |
|---|---|
| `OM5800_DCI-BOX_DWDM_Product-Specification_EN.pdf` | 版式件：79 页、40 书签、Catalog 点线目录、模板页眉页脚 |
| `OM5800_DCI-BOX_DWDM_Product-Specification_EN.docx` | 可编辑件：模板样式/编号/页眉页脚原样沿用，TOC 域 + updateFields |
| `tools/dci/extract.py` | 源 PDF → 内容模型（含补空格、粘连修复、自建表格网格、品牌替换、缺陷登记） |
| `tools/dci/fix_images.py` | 位图级修复（x141 抹标牌 / x699 图内中文改英文），extract 之后幂等可重跑 |
| `tools/dci/build_pdf.py` / `build_docx.py` | 双格式装配器（同一 model.json 驱动） |
| `tools/dci/qa_dci.py` | 19 项校验 + 源文完整性审计 |
| `tools/dci/model.json` / `defects.json` / `toc.json` / `img/` | 中间产物（模型、缺陷登记、目录页码、83 张源图 + 模板符号图/LOGO；不入库，可由 extract.py 重生） |
