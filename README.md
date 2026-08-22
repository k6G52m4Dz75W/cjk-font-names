# cjk-font-names

[English](README.en.md) | **中文**

一份从英文字体**家族名（family name）**到本地化（**中文/日文/韩文**）显示名的映射表。

## 更新日志

### v1.15 — 2026-08-22
- **`Apple SD Gothic Neo` 标为 manual。** 调研确认：不带 I 的 `Apple SD Gothic
  Neo` 是用户可见的**公开族名**（CSS/NSFont/Font Book 使用，VS Code、gnuboard、
  Qt 等生产代码均引用），但 CoreText/fonttools 原始枚举返回的是隐藏注册名
  `.Apple SD Gothic NeoI`，故它无法被系统验证——这正是"一个字体可有多个正确的
  名字"的体现（类比 Windows 的 SimSun/NSimSun/宋体、MingLiU-ExtB 等 font
  linking 现象）。保留为 `_manual`（值取官方韩文名 `Apple SD 산돌고딕 Neo`），
  保证按公开名查询也能命中。映射表 **253** 条 / **177** validated /
  **7** manual。

### v1.14 — 2026-08-22
- **点前缀字体归一化（Apple 系统私有别名）。** macOS 的 `.PingFang SC`、
  `.SF NS` 等点前缀家族名是 Apple 的隐藏/系统 UI 字体（`system-ui` 等 CSS
  关键字背后的实现），程序不能按名选用、用户不可见。**以验证过的带点版本为
  准**剥离前缀：`.PingFang SC` → `PingFang SC`（苹方-简）等，覆盖纠正了旧的
  不一致值（`PingFang SC` 原为 '苹方'，`PingFang TC` 原为 '苹方（繁体）'，均
  改为系统实际值）；`.PingFang UI/Watch` 系列剥离后成为独立键保留（类似微软
  雅黑 UI 的变体，待后续处理）；`Apple SD Gothic NeoI` 保留待调研。映射表
  **253** 条 / **177** validated / **6** manual，无点前缀键。

### v1.13 — 2026-08-22
- **字体表新增 `✎` 标记区分人工命名。** `_manual` 条目（如 Noto Sans SC → 思源黑体、
  Microsoft YaHei UI → 微软雅黑 UI）既非系统验证（不可能 ✅）也不同于完全未验证
  ——它们是有意的人工中文名。字体表第三列现在用三种状态：`✅` = 系统 name 表
  验证、`✎` = 人工命名（系统无此中文名）、空 = 跨平台/本机未验证。表格行数不变
  （257），但 6 条 manual 从"空白"变为可辨识的 `✎`。

### v1.12 — 2026-08-22
- **macOS 实测验证完成（感谢 [carlchina](https://github.com/carlchina/)）。**
  在真实 Mac 上跑 `validate.py --add`，CoreText ctypes 枚举正常工作，新增
  **115 条** macOS 专用字体并全部 validated：苹方全系（PingFang SC/TC/HK/MO +
  UI/Watch 变体 + `.PingFang` 点前缀隐藏字体）、Adobe 中文字体（Adobe 黑体/宋体/
  楷体/仿宋/明體）、日文（Hiragino/小塚/游明朝/筑紫）、韩文（Nanum/BM 系列）、
  造字工房、优设、得意黑等。**0 冲突**（所有 Windows 已验证条目在 macOS 上
  交叉验证一致，证明映射表跨平台正确）。映射表 **257** 条 / **179** validated /
  **6** manual。

### v1.11 — 2026-08-22
- **`CJK_FONT_EXTRA_DIRS` 跨平台生效。** 提取公共 `_extra_font_dirs()`，从仅
  Windows 扩展到所有平台；README 增加独立跨平台说明。
- **macOS 改用原生 CoreText 枚举（纯 ctypes）。** `_macos_coretext_fonts()`
  用 Python 标准库 `ctypes` 调用 `CTFontCollectionCreateFromAvailableFonts` →
  `CreateMatchingFontDescriptors`（Chromium 实现 `queryLocalFonts()` 的同款
  调用），**零额外依赖**（无需 PyObjC/fontconfig）——覆盖 AssetsV2 按需下载与
  动态注册的字体（目录扫描会漏）。ctypes 绑定借鉴
  [FindSystemFontsFilename](https://github.com/moi15moi/FindSystemFontsFilename)
  （MIT）。CoreText 异常时依次回退 fc-list、标准字体目录。
- **字体来源文档重写。** Windows 的字加条目归并为一条；macOS/Linux 说明区分
  CoreText（原生）与 fontconfig（Linux 统一系统/用户目录）。

### v1.10 — 2026-08-22
- **常见中文字体家族的 UI 变体人工命名（`_manual` 扩充）。** 系统 name 表对这些
  UI 变体仅有英文名，但中文读者常遇，故补充约定俗成中文名，沿用**同族已验证名 +
  变体后缀**：
  - `Microsoft YaHei UI` → 微软雅黑 UI（微软雅黑 + UI）
  - `Microsoft JhengHei UI` → 微軟正黑體 UI（微軟正黑體 + UI）
  - `Yu Gothic UI` → 游ゴシック UI（游ゴシック + UI）
  - `MS UI Gothic` → MS UI ゴシック（ＭＳ ゴシック + UI 前缀）
  不加：`Microsoft PhagsPa`（八思巴文符号）、`Segoe UI Symbol`（纯符号）、
  HP/MS Reference 等边缘字体（无约定俗成中文名）。映射表 **150** 条 /
  **64** validated / **6** manual。

### v1.9 — 2026-08-22
- **新增 `_manual` 溯源标记。** 区分"系统验证"与"人工改写"：`_validated` 里的
  key 值来自系统 name 表（可信）；`_manual` 里的 key 值是**人工写的中文显示名**，
  系统 name 表里没有——如 `Noto Sans SC` → 思源黑体（Noto Sans SC）、`Noto Serif
  SC` → 思源宋体（Noto Serif SC）（name 表只有英文，中文名人工补充）。`_manual`
  的 key 不进入 `_validated`，校验时豁免（不报 mismatch），全量严格对照确认
  0 mismatch、无回退。`validate.py` 输出报告显示 manual 数。

### v1.8 — 2026-08-22
- **`--faces` 输出全部 face。** 移除 CJK 过滤——现在打印 `queryLocalFonts()`
  返回的**每个** face（573 条，含西文 Arial/Calibri/Segoe UI 等），与浏览器 API
  逐条对应（此前只显示 194 条 CJK/可变 face）。

### v1.7 — 2026-08-22
- **统一映射表 key 标准 = queryLocalFonts 的 `family`（nameID 16 typographic
  优先，nameID 1 兜底），一以贯之。** 删除 18 条旧标准残留 key（带变体后缀的
  Light/Bold/Medium/DemiBold/SemiBold/Thin/45 R/85 B/KaiTi/E，以及中文名作 key
  的 `寒蝉全圆体`）——它们源自 v1.3 用 nameID 1（带后缀）做 key，queryLocalFonts
  永远不会以这些名字返回 `family`，属死数据。**清空 `_validated` 并按新标准
  全量重验**：映射表 **146** 条 / **64** validated，0 mismatch。变体信息（字重/
  风格）改由消费方（ReadAny）用 queryLocalFonts 的 `style`/`fullName` 字段处理，
  不再塞进映射表 key。

### v1.6 — 2026-08-22
- **变体级（face）枚举对齐 `queryLocalFonts()`。** 重写枚举核心为
  `all_faces()`：每个 face 报告 `family`（nameID 16 typographic 家族名）、
  `style`（nameID 2）、`fullName`（nameID 4）、`postscriptName`（nameID 6）、
  `weight`、是否可变。
- **可变字体展开 fvar 命名实例。** 带 `fvar` 表的字体把每个命名实例展开为独立
  face——思源黑体（Noto Sans SC）7 实例（Thin 100 / Light 300 / DemiLight 350 /
  Regular 400 / Medium 500 / Bold 700 / Black 900）、思源宋体 7 实例（含
  **SemiBold 600**）、Bahnschrift 15 个 upright 实例（5 字重 × 3 压缩度）。每个
  实例带其 PostScript 名（如 `NotoSansSC-Thin`）。这是 `queryLocalFonts()`
  每 face 一条的数据源。
- **修复变体误报 mismatch。** `family`/本地化名都改用 nameID 16（typographic）
  优先——多字重字体的变体（等线 Light、微软雅黑 Light、Yu Gothic Light 等）
  不再因 nameID 1 带变体后缀而被误判为与基础 family 冲突。mismatch 从 20 → 0。
- **修复重复枚举。** Windows 路径按 `os.path.realpath()` 去重（`%APPDATA%`
  大小写差异导致同一字体被枚举两次）。
- **新增 `--faces` 命令**：打印 `queryLocalFonts` 视角的 face 级清单
  （family/style/weight/是否可变/PostScript 名），便于核对本机字体变体。
- 数据修正：`Alibaba Health Font 2.0 CN` 对齐系统实际本地化名；补充
  `ChillRoundF`（寒蝉全圆体）、`Coca-Cola Care Font`（可口可乐在乎体）、
   `FZFW Qing Yin TiS`（方正FW轻吟体 简）base key。

### v1.5 — 2026-08-17
- **读取方正"字加" `activation.json` 作为权威字体来源。** 位于
  `%APPDATA%\founderfont\activation\activation.json` 的清单记录了每个已激活
  字加字体的 id → font_name → 文件路径。其中列出的路径必然是字体（即使无扩展名
  /URL 编码），已并入枚举。（这些混淆文件名是 base64(MD5 类哈希) + URL 编码——
  不值得破解；清单才是真正的权威来源。）

### v1.4 — 2026-08-17
- **修复：遍历 `.ttc`/`.otc` 集合内的每一个字体。** `all_families()` 改用
  `TTCollection`，不再漏掉索引 0 之后的字体（如 Cambria Math、微软雅黑 UI、
  MS PGothic、MingLiU_ExtB）。映射表增至 **161** 条。
- **支持 WOFF / WOFF2。** 压缩格式不能 lazy 读取，已回退为非 lazy
  `TTFont`。六种格式全部覆盖：TTF、OTF、TTC、OTC、WOFF、WOFF2。

### v1.3 — 2026-08-17
- **扫描方正"字加"下载目录 `%APPDATA%\founderfont`。** 该目录下的字体用
  **URL 编码的文件名、无扩展名**存放，按名字扫描看不见；现在会解析其中每个
  普通文件。由此找回阿里健康体 2.0（`Alibaba Health Font 2.0 CN 45 R / 85 B`）、
  庞门正道标题体（`PangMenZhengDao`）、寒蝉全圆体。映射表增至 **157** 条。

### v1.2.2 — 2026-08-17
- **修复：带字重的 key 与 `queryLocalFonts()` 返回不一致。** 对单字重字体，
  `queryLocalFonts()` 返回的家族名**不带字重后缀**——例如钻石体枚举为
  `FZZuanShiTiJF`，而非 `FZZuanShiTiJF DemiBold`。为 6 个字加字体补充了去掉
  字重的 base key（钻石体、FW马蒂斯体、非凡体、飞虹黑、华思刻线体、趣圆、
  柔宋）。映射表现在 **151** 条。

### v1.2.1 — 2026-08-17
- 字体表同步至 **143** 条 / **62** validated（此前停留在 124/43 的旧数据）。

### v1.2 — 2026-08-17
- **修复：遍历 `.ttc` 集合内的每一个字体。** `validate.py` 之前只读
  `fontNumber=0`，多字体 TTC 里靠后的字体被静默漏掉（也不会被 `--add`）。
  现在 `all_families()` 会产出集合内的每个字体，与 `queryLocalFonts()` 报告一致。
- **支持第三方字体管理软件目录。** 方正"字加"等软件把字体放在自己的目录
  （`C:\zijia\Font`），**不注册**到标准字体键。现在会扫描这些目录，另可用
  `CJK_FONT_EXTRA_DIRS` 环境变量追加其他位置。
- 映射表增至 **143** 条、`_validated` 增至 **62** —— 新增方正钻石体 简繁
  （`FZZuanShiTiJF DemiBold`）、方正榜书行简体、方正苍颜黑 简、方正字迹-系列、
  晴雅行楷等。

### v1.1 — 2026-08-17
- `validate.py` 现在枚举 `queryLocalFonts()` 报告的**全部** Windows 字体来源，
  不再只扫 `C:\Windows\Fonts`：用户级目录
  （`%LOCALAPPDATA%\Microsoft\Windows\Fonts`、`%LOCALAPPDATA%\Fonts`）以及
  **HKCU 每用户注册表 + 应用子键**（Terminal 的 Cascadia、Office 字体等）。
  配合 `--add` 可作为跨平台生成器。
- 映射表增至 **124** 条、`_validated` 增至 **43** —— 新增方正博雅刊宋
  （`FZBoYaKanSongK`）、方正超粗黑简体、方正兰亭圆_GBK、方正盛世楷书简体等。
- **修复** `FZHei-B01` → 方正黑体_GBK（原为方正黑体简体）。

### v1.0 — 2026-08-17
- 初始 `cjk-font-names.json`（114 条）含 `_validated` 溯源列表；`validate.py`
  用 fonttools 对照本机字体校验（`--add` 自动补缺失中文字体）；双语 README。

## 缘起

它之所以存在，是因为 Web 的 [Local Font Access
API](https://developer.mozilla.org/en-US/docs/Web/API/Window/queryLocalFonts)
（`queryLocalFonts()`）无论系统语言如何，只返回字体的*英文*家族名——所以中文界面
无法把 `SimSun` 显示成"宋体"。

## 文件

- `cjk-font-names.json` — 映射数据（`{ "Family": "本地化名", ... }`），含
  `_validated` 溯源列表（经真实系统验证过的条目）。
- `validate.py` — **基于本机真实安装的字体校验映射表**，用 `fonttools` 读取每个
  字体的 `name` 表；也可作为生成器，用 `--add` 自动补入新发现的字体。版本历史见
  上方"更新日志"。

## validate.py

枚举本机每个已安装字体的**每个 face**（对齐 `queryLocalFonts()` 的视角），
读取其 typographic 家族名（nameID 16）、本地化家族名（nameID 16/1 zh-ja-ko）、
style、PostScript 名和字重，然后：

1. 校验：凡是映射表里有的 key（且本机已安装），其 value 必须和系统 name 表一致
   ——能抓出错配（例如 `Yu Gothic` → 游黑体，系统实为"游ゴシック"）。
2. 报告：本机已安装、但映射表**缺失**的中文字体；用 `--add` 可自动补入。
3. `--faces`：打印 `queryLocalFonts` 视角的**全部** face 级清单（family / style /
   字重 / 是否可变 / PostScript 名）——与浏览器 `queryLocalFonts()` 返回的每条
   记录一一对应（约 500+ 条，含西文 Arial/Calibri/Segoe UI 等全部字体）。
   **可变字体**（有 `fvar` 表）会展开每个命名实例（如思源黑体
   Thin/Light/DemiLight/Regular/Medium/Bold/Black），静态字体列出每个变体面
   （如微软雅黑 Regular/Light/Bold）。

```bash
pip install fonttools

# 检查，并从系统字体自动扩充映射表
python validate.py cjk-font-names.json
python validate.py cjk-font-names.json --add

# 打印 face 级清单（queryLocalFonts 视角）
python validate.py cjk-font-names.json --faces
```

### 字体来源

**跨平台（所有平台都适用）**：

- **`CJK_FONT_EXTRA_DIRS` 环境变量**（分号分隔的目录列表）— 追加自定义字体目录。
  第三方字体管理软件、手动下载的字体包等可放在任意位置，用该变量让校验覆盖到。
  跨平台生效，也可用 `CJK_FONT_EXTRA_DIRS="dir1;dir2" python validate.py ...` 传入。

**Windows**（枚举与 `queryLocalFonts()` 报告的范围保持一致）：

1. **HKLM 系统注册表** + `C:\Windows\Fonts`。
2. **用户级字体目录** — `%LOCALAPPDATA%\Microsoft\Windows\Fonts`、
   `%LOCALAPPDATA%\Fonts`（Microsoft Store / 用户安装的字体在这里，不在
   `C:\Windows\Fonts`）。
3. **HKCU 每用户注册表 + 应用子键** — 每用户安装的字体及应用内置字体
   （例如 Windows Terminal 的 Cascadia、Office 字体）。值可能是绝对路径，
   也可能是相对于 Fonts 目录的文件名。
4. **方正"字加"** — 第三方字体管理软件，字体存放于 `C:\zijia\Font`、
   `C:\zijia\MyFont` 与 `%APPDATA%\founderfont`（后者为 URL 编码、无扩展名的
   文件名），以及其 `activation.json` 激活清单（id → font_name → 路径，已激活
   字体的权威来源，路径必然可读）。

**macOS / Linux**：

- **macOS 用原生 CoreText 枚举**（Font Book 的底层，也是 Chromium 实现
  `queryLocalFonts()` 的方式）：**纯 ctypes 调用**（Python 标准库，无需任何
  额外安装），`CTFontCollectionCreateFromAvailableFonts` →
  `CreateMatchingFontDescriptors`，逐 descriptor 取 `kCTFontURLAttribute` 得到
  已注册字体文件路径（含 AssetsV2 按需下载、动态注册的字体，目录扫描会漏）。
  Font Book 安装字体到 `~/Library/Fonts` / `/Library/Fonts`。
- **Linux 用 fontconfig**：`fc-list` 统一管理系统级 `/usr/share/fonts/` 与用户级
  `~/.local/share/fonts/`（无 Windows 注册表分裂），默认递归扫描，一次性列全。

经 fonttools 读取 name 表在跨平台上是完全一致的——所以它同时也是一个**生成器**：
在 Windows、macOS、Linux 上各跑一次，即可汇总各平台的本地化名。


## 字体表
| 英文名 | 本地化名 | 标记 |
|---|---|---|
| AR PL UKai CN | 文鼎楷体 |  |
| AR PL UMing CN | 文鼎明体 |  |
| Adobe Fan Heiti Std | Adobe 繁黑體 Std | ✅ |
| Adobe Fangsong Std | Adobe 仿宋 Std | ✅ |
| Adobe Gothic Std | Adobe 고딕 Std | ✅ |
| Adobe Heiti Std | Adobe 黑体 Std | ✅ |
| Adobe Kaiti Std | Adobe 楷体 Std | ✅ |
| Adobe Ming Std | Adobe 明體 Std | ✅ |
| Adobe Myungjo Std | Adobe 명조 Std | ✅ |
| Adobe Song Std | Adobe 宋体 Std | ✅ |
| Alibaba Health Font 2.0 | 阿里健康体 2.0 |  |
| Alibaba Health Font 2.0 CN | 阿里健康体2.0 中文 | ✅ |
| Alibaba PuHuiTi 3.0 | 阿里巴巴普惠体 3.0 |  |
| Apple SD Gothic Neo | Apple SD 산돌고딕 Neo | ✎ |
| Apple SD Gothic NeoI | Apple SD 산돌고딕 Neo | ✅ |
| BM Dohyeon | 배달의민족 도현 | ✅ |
| BM Hanna 11yrs Old | 배달의민족 한나는 열한살 | ✅ |
| BM Hanna Air | 배달의민족 한나체 Air | ✅ |
| BM Hanna Pro | 배달의민족 한나체 Pro | ✅ |
| BM Jua | 배달의민족 주아 | ✅ |
| BM Kirang Haerang | 배달의민족 기랑해랑 | ✅ |
| BM Yeonsung | 배달의민족 연성 | ✅ |
| Baoli SC | 报隶（简体） |  |
| Baoli TC | 报隶-繁 | ✅ |
| Batang | 바탕 |  |
| BiauKaiHK | 標楷體-港澳 | ✅ |
| BiauKaiTC | 標楷體-繁 | ✅ |
| ChillRoundF | 寒蝉全圆体 | ✅ |
| Coca-Cola Care Font | 可口可乐在乎体 | ✅ |
| DengXian | 等线 | ✅ |
| FZBangShuXingS-R-GB | 方正榜书行简体 | ✅ |
| FZBoYaKanSongK | 方正博雅刊宋_GBK | ✅ |
| FZCangYanHeiS | 方正苍颜黑 简 | ✅ |
| FZCaoYuanTiS | 方正草原体 简 | ✅ |
| FZChaoCuHei-M10S | 方正超粗黑简体 | ✅ |
| FZCuHeiSongS-B-GB | 方正粗黑宋简体 | ✅ |
| FZCuQian-M17S | 方正粗倩简体 | ✅ |
| FZCuYuan-M03 | 方正粗圆简体 |  |
| FZDaHei-B02S | 方正大黑简体 |  |
| FZFW Qing Yin TiS | 方正FW轻吟体 简 | ✅ |
| FZFWMaDiSiTiS | 方正FW马蒂斯体 简 | ✅ |
| FZFangSong-Z02 | 方正仿宋简体 |  |
| FZFeiFanTiS | 方正非凡体简体 | ✅ |
| FZFeiHongHeiS | 方正飞虹黑 简 | ✅ |
| FZHei-B01 | 方正黑体_GBK | ✅ |
| FZHuPo-M04S | 方正琥珀简体 |  |
| FZHuaSiKeXianTiS | 方正华思刻线体 简 | ✅ |
| FZJunTiS | 方正筠体 简 | ✅ |
| FZKai-Z03 | 方正楷体简体 |  |
| FZLanTingHei-R-GBK | 方正兰亭黑_GBK | ✅ |
| FZLanTingHeiS-B-GB | 方正兰亭粗黑简体 | ✅ |
| FZLanTingHeiS-R-GB | 方正兰亭黑简体 | ✅ |
| FZLanTingYuan-R-GBK | 方正兰亭圆_GBK | ✅ |
| FZLanTingYuanS-EB-GB | 方正兰亭圆简体_大 | ✅ |
| FZLiBian-S02S | 方正隶变简体 |  |
| FZLiShu-S01S | 方正隶书简体 |  |
| FZMeiHei-M07S | 方正美黑简体 |  |
| FZQingYanSongS | 方正轻妍宋 简 | ✅ |
| FZQuYuanS | 方正趣圆简体 | ✅ |
| FZRouSongS | 方正柔宋 简 | ✅ |
| FZRuiZhengHeiS-B-GB | 方正锐正黑简体_粗 | ✅ |
| FZRunYuYuanSongS | 方正润玉圆宋 简 | ✅ |
| FZSJ-QINGYAXK | 晴雅行楷 | ✅ |
| FZShengShiKaiShuS-B-GB | 方正盛世楷书简体_粗 | ✅ |
| FZShengShiKaiShuS-DB-GB | 方正盛世楷书简体_中 | ✅ |
| FZShuSong-Z01 | 方正书宋简体 |  |
| FZShuTi | 方正舒体 | ✅ |
| FZShuiZhu-M08S | 方正水柱简体 |  |
| FZSong | 方正宋三简体 |  |
| FZSongHei-B07S | 方正宋黑简体 |  |
| FZWangXiZhiXingShuJF | 方正王羲之行书 简繁 | ✅ |
| FZWeiBei-S03S | 方正魏碑简体 |  |
| FZXiDengXian-Z06S | 方正细等线简体 |  |
| FZXiYuan-M01S | 方正细圆简体 |  |
| FZXiaoBiaoSong-B05S | 方正小标宋简体 |  |
| FZXingKai-S04 | 方正行楷简体 |  |
| FZYaHei | 方正雅黑 |  |
| FZYaoTi | 方正姚体 | ✅ |
| FZYaoti | 方正姚体 |  |
| FZZJ-AQWYTJW | 方正字迹-阿庆文雅体 简 | ✅ |
| FZZJ-XRSXTJW | 方正字迹-夏日手写体 简 | ✅ |
| FZZJ-YRXFTJW | 方正字迹-依然侠风体 简 | ✅ |
| FZZUANSTJF_ZHONG--GBK1-0 | 方正钻石体 简繁 DemiBold |  |
| FZZhunYuan-M02 | 方正准圆_GBK | ✅ |
| FZZhunYuan-M02S | 方正准圆简体 | ✅ |
| FZZongYi-M05S | 方正综艺简体 |  |
| FZZuanShiTiJF | 方正钻石体 简繁 | ✅ |
| FangSong | 仿宋 | ✅ |
| FangSong_GB2312 | 仿宋_GB2312 |  |
| GJJZhongQian-M16S | 迷你简中倩 | ✅ |
| Glow Sans SC | 未来荧黑 | ✅ |
| Gulim | 굴림 |  |
| HYChengXingJ | 汉仪程行体 |  |
| HYDaHeiJ | 汉仪大黑简 |  |
| HYDaSongJ | 汉仪大宋简 |  |
| HYHeiLiZhiTiJ | 汉仪黑荔枝 |  |
| HYJiaShuJ | 汉仪家书简 |  |
| HYKaiti | 汉仪楷体 |  |
| HYLeMiaoTi | 汉仪乐喵体简 |  |
| HYPPTiJ | 汉仪PP体简 |  |
| HYQihei 40S | 汉仪旗黑 40S |  |
| HYQihei 50S | 汉仪旗黑 50S |  |
| HYQihei 60S | 汉仪旗黑 60S |  |
| HYShangWeiShouShuW | 汉仪尚魏手书 |  |
| HYXiaoMaiTiJ | 汉仪小麦体 |  |
| HYYaKuHeiW | 汉仪雅酷黑 |  |
| HYZhongJianHeiJ | 汉仪中简黑简 | ✅ |
| HYZongYiJ | 汉仪综艺体简 | ✅ |
| HanaMin | 花園明朝 | ✅ |
| Hannotate SC | 手札体-简 | ✅ |
| Hannotate TC | 手札体-繁 | ✅ |
| HanziPen SC | 翩翩体-简 | ✅ |
| HanziPen TC | 翩翩体-繁 | ✅ |
| Hanzipen SC | 翩翩体-简 |  |
| HarmonyOS Sans SC | 鸿蒙 HarmonyOS Sans |  |
| Heiti SC | 黑体-简 | ✅ |
| Heiti TC | 黑体-繁 | ✅ |
| Hiragino Kaku Gothic Pro | ヒラギノ角ゴ Pro | ✅ |
| Hiragino Kaku Gothic ProN | ヒラギノ角ゴ ProN | ✅ |
| Hiragino Kaku Gothic Std | ヒラギノ角ゴ Std | ✅ |
| Hiragino Kaku Gothic StdN | ヒラギノ角ゴ StdN | ✅ |
| Hiragino Maru Gothic Pro | ヒラギノ丸ゴ Pro | ✅ |
| Hiragino Maru Gothic ProN | ヒラギノ丸ゴ ProN | ✅ |
| Hiragino Mincho Pro | ヒラギノ明朝 Pro | ✅ |
| Hiragino Mincho ProN | ヒラギノ明朝 ProN | ✅ |
| Hiragino Sans | ヒラギノ角ゴシック | ✅ |
| Hiragino Sans GB | 冬青黑体简 |  |
| HuXiaoBao-SaoBao | 胡晓波骚包体 | ✅ |
| HuXiaoBo-NanShen | 胡晓波男神体 | ✅ |
| HuXiaoBo-ZhenShuai | 胡晓波真帅体 | ✅ |
| KaiTi | 楷体 | ✅ |
| KaiTi_GB2312 | 楷体_GB2312 |  |
| Kaiti SC | 楷体（简体） |  |
| Kaiti TC | 楷体（繁体） |  |
| Klee | クレー | ✅ |
| Kozuka Gothic Pr6N | 小塚ゴシック Pr6N | ✅ |
| Kozuka Gothic Pro | 小塚ゴシック Pro | ✅ |
| Kozuka Mincho Pr6N | 小塚明朝 Pr6N | ✅ |
| Kozuka Mincho Pro | 小塚明朝 Pro | ✅ |
| LXGW WenKai | 霞鹜文楷 |  |
| LXGW WenKai Screen | 霞鹜文楷（屏幕版） |  |
| Lantinghei SC | 兰亭黑-简 | ✅ |
| Lantinghei TC | 兰亭黑-繁 | ✅ |
| LiSu | 隶书 | ✅ |
| Libian SC | 隶变-简 | ✅ |
| Libian TC | 隶变-繁 | ✅ |
| LingWai SC | 凌慧体-简 | ✅ |
| LingWai TC | 凌慧体-繁 | ✅ |
| MS Gothic | ＭＳ ゴシック | ✅ |
| MS Mincho | MS 明朝 |  |
| MS PGothic | ＭＳ Ｐゴシック | ✅ |
| MS UI Gothic | MS UI ゴシック | ✎ |
| Malgun Gothic | 맑은 고딕 | ✅ |
| Meiryo | メイリオ |  |
| MiSans | 小米 MiSans |  |
| MiSans VF | 小米 MiSans VF |  |
| Microsoft JhengHei | 微軟正黑體 | ✅ |
| Microsoft JhengHei UI | 微軟正黑體 UI | ✎ |
| Microsoft YaHei | 微软雅黑 | ✅ |
| Microsoft YaHei UI | 微软雅黑 UI | ✎ |
| MingLiU-ExtB | 細明體-ExtB | ✅ |
| MingLiU_HKSCS-ExtB | 細明體_HKSCS-ExtB | ✅ |
| MingLiU_MSCS-ExtB | 細明體_MSCS-ExtB | ✅ |
| NSimSun | 新宋体 | ✅ |
| Nanum Brush Script | 나눔손글씨 붓 | ✅ |
| Nanum Gothic | 나눔고딕 | ✅ |
| Nanum Myeongjo | 나눔명조 | ✅ |
| Nanum Pen Script | 나눔손글씨 펜 | ✅ |
| Noto Sans CJK SC | 思源黑体 |  |
| Noto Sans SC | 思源黑体（Noto Sans SC） | ✎ |
| Noto Serif CJK SC | 思源宋体 |  |
| Noto Serif SC | 思源宋体（Noto Serif SC） | ✎ |
| PMingLiU-ExtB | 新細明體-ExtB | ✅ |
| PangMenZhengDao | 庞门正道标题体 | ✅ |
| PangMenZhengDao-Cu | 庞门正道粗书体 | ✅ |
| Pangmenzhengdaoqingsongti | 庞门正道轻松体 | ✅ |
| PingFang HK | 苹方-港 | ✅ |
| PingFang MO | 苹方-澳 | ✅ |
| PingFang SC | 苹方-简 | ✅ |
| PingFang TC | 苹方-繁 | ✅ |
| PingFang UI HK | 苹方 UI-港 | ✅ |
| PingFang UI JA | 苹方 UI-日 | ✅ |
| PingFang UI MO | 苹方 UI-澳 | ✅ |
| PingFang UI SC | 苹方 UI-简 | ✅ |
| PingFang UI TC | 苹方 UI-繁 | ✅ |
| PingFang UI Watch HK | 苹方 UI Watch-港 | ✅ |
| PingFang UI Watch JA | 苹方 UI Watch-日 | ✅ |
| PingFang UI Watch MO | 苹方 UI Watch-澳 | ✅ |
| PingFang UI Watch SC | 苹方 UI Watch-简 | ✅ |
| PingFang UI Watch TC | 苹方 UI Watch-繁 | ✅ |
| PingFang Watch HK | 苹方 Watch-港 | ✅ |
| PingFang Watch MO | 苹方 Watch-澳 | ✅ |
| PingFang Watch SC | 苹方 Watch-简 | ✅ |
| PingFang Watch TC | 苹方 Watch-繁 | ✅ |
| RTWS DingDing Demo | 造字工房丁丁体演示版 | ✅ |
| RTWS ShangGothic G0v1 | 造字工房尚黑 G0v1 | ✅ |
| RTWS YueGothic Trial | 造字工房悦黑体验版 | ✅ |
| STCaiyun | 华文彩云 | ✅ |
| STFangsong | 华文仿宋 | ✅ |
| STHeiti | 华文黑体 |  |
| STHupo | 华文琥珀 | ✅ |
| STKaiti | 华文楷体 | ✅ |
| STLiti | 华文隶书 | ✅ |
| STSong | 华文宋体 | ✅ |
| STXihei | 华文细黑 | ✅ |
| STXingkai | 华文行楷 | ✅ |
| STXinwei | 华文新魏 | ✅ |
| STZhongsong | 华文中宋 | ✅ |
| SetoFont | 瀬戸フォント | ✅ |
| ShouShuti | 手书体 | ✅ |
| SimHei | 黑体 | ✅ |
| SimSong | 简宋 | ✅ |
| SimSun | 宋体 | ✅ |
| Smiley Sans | 得意黑 | ✅ |
| Songti SC | 宋体（简体） |  |
| Songti TC | 宋体（繁体） |  |
| Source Han Sans CN | 思源黑体 CN | ✅ |
| Source Han Sans SC | 思源黑体 |  |
| Source Han Serif CN | 思源宋体 CN |  |
| Source Han Serif SC | 思源宋体 |  |
| Toppan Bunkyu Gothic | 凸版文久ゴシック | ✅ |
| Toppan Bunkyu Midashi Gothic | 凸版文久見出しゴシック | ✅ |
| Toppan Bunkyu Midashi Mincho | 凸版文久見出し明朝 | ✅ |
| Toppan Bunkyu Mincho | 凸版文久明朝 | ✅ |
| Tsukushi A Round Gothic | 筑紫A丸ゴシック | ✅ |
| Tsukushi B Round Gothic | 筑紫B丸ゴシック | ✅ |
| Wawati SC | 娃娃体-简 | ✅ |
| Wawati TC | 娃娃体-繁 | ✅ |
| Weibei SC | 魏碑（简体） |  |
| Weibei TC | 魏碑-繁 | ✅ |
| WenQuanYi Micro Hei | 文泉驿微米黑 |  |
| XianErTi | 贤二体 | ✅ |
| Xingkai SC | 行楷-简 | ✅ |
| Xingkai TC | 行楷-繁 | ✅ |
| YOUSHEhaoshenti | 优设好身体 | ✅ |
| Yapi SC | 雅痞-简 |  |
| YouSheBiaoTiHei | 优设标题黑 | ✅ |
| YouYuan | 幼圆 | ✅ |
| Yu Gothic | 游ゴシック | ✅ |
| Yu Gothic UI | 游ゴシック UI | ✎ |
| Yu Mincho | 游明朝 |  |
| YuGothic | 游ゴシック体 | ✅ |
| YuKyokasho | 游教科書体 | ✅ |
| YuKyokasho Yoko | 游教科書体 横用 | ✅ |
| YuMincho | 游明朝体 | ✅ |
| YuMincho +36p Kana | 游明朝体+36ポかな | ✅ |
| Yuanti SC | 圆体（简体） |  |
| Yuanti TC | 圆体（繁体） |  |
| Yuppy SC | 雅痞-简 | ✅ |
| Yuppy TC | 雅痞-繁 | ✅ |
| ZhenyanGB | 锐字真言体免费商用 | ✅ |
| lianmengqiyilushuaizhengruiheiti | 联盟起艺卢帅正锐黑体 | ✅ |
| 迷你简胖娃 | 迷你简胖娃 | ✅ |

> 标记：`✅` = 系统 name 表验证；`✎` = 人工命名（系统无此中文名）；（空） = 跨平台/本机未验证

## 拓展方案

### 静态表的定位：混合架构

成熟产品通常把静态表与原生字体访问结合起来：

```
        ┌────────────────┐
        │ 静态字体数据库   │   （本仓库：英文家族名 -> 本地化名）
        └───────┬────────┘
                │
React Native JS ┴──────────────► 原生字体扫描器
                                        │
                          ┌─────────────┴─────────────┐
                       Android                     iOS
                       fonts.xml                   CoreText
                       font parser                 localized name
```

典型流程：

1. **原生**返回每个系统字体的 PostScript / family 名。
2. **静态表**补充本地化显示名。
3. 未知字体再**回退到解析 name 表**。

所以准确的说法是：

- React Native **JS / WebView** 无法读取字体的本地化名——`queryLocalFonts()` 只返回
  英文家族名，这正是本静态表覆盖的场景。
- React Native **原生模块**可以（Android 走 fonts.xml / font 解析，iOS 走
  CoreText，且 iOS 反而更易获取本地化名）。成熟应用把两者与本表配合使用；本表
  在桌面 WebView 上也仍然有用。

`validate.py` 通过对照真实安装字体来持续校验这张表，让它保持诚实。


### 数据质量与优先级

英文**家族名才是关键**——消费方（[ReadAny](https://github.com/k6G52m4Dz75W/ReadAny)）用它来选中字体；本地化值只是给用户看
的显示提示，不必是逐字精确的翻译。

每条数据都有来源等级，冲突时取最高级：

1. **已验证**（列于 `_validated`）——在某一台真实机器上经 fonttools 从其 name 表
   直接读出。最可信，任何争议都以此为准。
2. **人工改写**（列于 `_manual`）——系统 name 表里**没有**这个本地化名（通常是该
   字体只有英文名），中文显示名是人为补充的、有意与系统不同。`_validated` 与
   `_manual` 互斥：同一 key 不会同时出现在两者。消费方可据此区分"系统这么叫它"
   与"我们给它起的名字"。
3. **来源收录**——来自公开对照表（张鑫旭、dute.org 等）。较可靠，但可能有笔误
   （例如思源宋体被误标为 Sans）。
4. **手写**——无外部来源，尽力而为。

所以 `Microsoft JhengHei` 保持"微軟正黑體"（已验证的繁体读法），即使公开表写的是
简体"微软正黑"——已验证的优先。

## 参考来源

- [CSS font-family 中文字体对应的英文名称整理表 — 张鑫旭](https://www.zhangxinxu.com/study/201703/font-family-chinese-english.html)
- [中文字体中英名称对照表 — dute.org](https://www.dute.org/chinese-font-family)
- [FindSystemFontsFilename — 用纯 ctypes 调 CoreText 枚举 macOS 字体（macOS 分支实现参考）](https://github.com/moi15moi/FindSystemFontsFilename)
- [carlchina — 提供了 macOS 实测验证数据（苹方/Adobe 中文/日韩字体等 115 条）](https://github.com/carlchina/)
- [统一字符编码之中国文字——收录进国际统一字符编码的中国各民族各时期文字 — 知乎](https://zhuanlan.zhihu.com/p/667015510)

## 许可

MIT
