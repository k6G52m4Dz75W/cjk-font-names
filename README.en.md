# cjk-font-names

**English** | [中文](README.md)

A mapping from English font **family names** to localized
(**Chinese/Japanese/Korean**) display names for CJK fonts.

## Changelog

### v1.15 — 2026-08-22
- **`Apple SD Gothic Neo` marked manual.** Research: the non-`I` `Apple SD
  Gothic Neo` is the user-visible **public family name** (used by CSS/NSFont/Font
  Book; referenced in production code like VS Code, gnuboard, Qt), but raw
  CoreText/fonttools enumeration returns the hidden-registered
  `.Apple SD Gothic NeoI`, so it can never be system-validated — another
  instance of "one font, many valid names" (like Windows' SimSun/NSimSun/宋体,
  MingLiU-ExtB font-linking cases). Kept as `_manual` (value: the official
  Korean name `Apple SD 산돌고딕 Neo`) so lookups by the public name still hit.
  Map now **253** entries / **177** validated / **7** manual.

### v1.14 — 2026-08-22
- **Dot-prefixed font normalization (Apple system-private aliases).** macOS
  dot-prefixed family names (`.PingFang SC`, `.SF NS`, ...) are Apple's hidden
  system-UI fonts (behind CSS `system-ui` etc.), not selectable by name and
  invisible to users. Stripped the dot using the **validated dotted entries as
  authoritative**: `.PingFang SC` → `PingFang SC` (苹方-简) etc., correcting old
  inconsistent values (`PingFang SC` was '苹方', `PingFang TC` was
  '苹方（繁体）' — both now the system values); the `.PingFang UI/Watch` series
  become standalone keys after stripping (UI variants, like 微软雅黑 UI, to be
  handled later); `Apple SD Gothic NeoI` kept pending research. Map now **253**
  entries / **177** validated / **6** manual, no dot-prefixed keys.

### v1.13 — 2026-08-22
- **Font table adds a `✎` mark for hand-written names.** `_manual` entries
  (Noto Sans SC → 思源黑体, Microsoft YaHei UI → 微软雅黑 UI, ...) are neither
  system-verified (can never be ✅) nor merely unverified — they are deliberate
  hand-written CJK names. The table's third column now has three states:
  `✅` = verified from a system name table, `✎` = hand-written name (the system
  has no such CJK name), blank = cross-platform / not verified here. Row count
  unchanged (257); the 6 manual entries are now distinguishable from blank.

### v1.12 — 2026-08-22
- **macOS verified on a real machine (thanks
  [carlchina](https://github.com/carlchina/)).** Ran `validate.py --add` on
  macOS; the CoreText ctypes enumeration works, adding **115** macOS-only fonts,
  all validated: the full PingFang family (SC/TC/HK/MO + UI/Watch variants +
  `.PingFang` dot-prefixed hidden fonts), Adobe CJK (Adobe 黑体/宋体/楷体/仿宋/
  明體), Japanese (Hiragino/小塚/游明朝/筑紫), Korean (Nanum/BM), 造字工房, 优设,
  得意黑, etc. **0 conflicts** (every Windows-validated entry cross-checks the
  same on macOS, proving the map is cross-platform correct). Map now **257**
  entries / **179** validated / **6** manual.

### v1.11 — 2026-08-22
- **`CJK_FONT_EXTRA_DIRS` now cross-platform.** Extracted `_extra_font_dirs()`
  and applied it on every platform (was Windows-only); dedicated cross-platform
  section in the README.
- **macOS now enumerates via native CoreText (pure ctypes).**
  `_macos_coretext_fonts()` calls `CTFontCollectionCreateFromAvailableFonts` →
  `CreateMatchingFontDescriptors` (the same calls Chromium uses for
  `queryLocalFonts()`) through the stdlib `ctypes` — **zero extra dependencies**
  (no PyObjC / fontconfig) — covering AssetsV2 on-demand and dynamically
  registered fonts (a dir scan misses those). ctypes bindings adapted from
  [FindSystemFontsFilename](https://github.com/moi15moi/FindSystemFontsFilename)
  (MIT). Falls back to fc-list, then the standard font dirs, on CoreText error.
- **Rewrote the font-sources doc.** Merged the Windows 字加 items into one;
  distinguishes macOS CoreText (native) from Linux fontconfig (unified system /
  per-user dirs).

### v1.10 — 2026-08-22
- **Manual CJK display names for common UI variants (`_manual` extended).**
  System name tables ship English-only for several CJK UI variants that Chinese
  readers meet often, so conventional CJK names were added following the
  **verified family name + variant suffix**:
  - `Microsoft YaHei UI` → 微软雅黑 UI (微软雅黑 + UI)
  - `Microsoft JhengHei UI` → 微軟正黑體 UI (微軟正黑體 + UI)
  - `Yu Gothic UI` → 游ゴシック UI (游ゴシック + UI)
  - `MS UI Gothic` → MS UI ゴシック (ＭＳ ゴシック + UI prefix)
  NOT added: `Microsoft PhagsPa` (Phags-pa script), `Segoe UI Symbol` (pure
  symbol), HP/MS Reference edge fonts (no conventional CJK name). Map now
  **150** entries / **64** validated / **6** manual.

### v1.9 — 2026-08-22
- **New `_manual` provenance marker.** Distinguishes "system-verified" from
  "hand-written": `_validated` values come from a real system's name table;
  `_manual` values are **hand-written CJK display names that the system's name
  table does not have** — e.g. `Noto Sans SC` → 思源黑体（Noto Sans SC）,
  `Noto Serif SC` → 思源宋体（Noto Serif SC） (English-only name tables, CJK
  name hand-added). `_manual` keys never enter `_validated` and are exempt from
  validation (no mismatch reported); a strict full check confirms 0 mismatches /
  no regression. `validate.py` reports the manual count.

### v1.8 — 2026-08-22
- **`--faces` lists ALL faces.** Removed the CJK filter — it now prints every
  face `queryLocalFonts()` returns (573, incl. Latin Arial/Calibri/Segoe UI),
  one row per browser API record (previously only 194 CJK/variable faces).

### v1.7 — 2026-08-22
- **Unified map-key standard = queryLocalFonts `family` (nameID 16 typographic
  first, nameID 1 fallback), applied consistently.** Removed 18 stale keys from
  the old v1.3 standard (nameID-1 based, weight-suffixed
  Light/Bold/Medium/DemiBold/SemiBold/Thin/45 R/85 B/KaiTi/E, plus the
  CJK-keyed 寒蝉全圆体) — queryLocalFonts never returns these as `family`.
  **Cleared `_validated` and re-validated fully under the new standard:** map
  now **146** entries / **64** validated, 0 mismatches. Variant info (weight/
  style) is left to the consumer (ReadAny) via queryLocalFonts `style`/`fullName`
  instead of being folded into map keys.

### v1.6 — 2026-08-22
- **Face-level enumeration aligned with `queryLocalFonts()`.** The enumeration
  core is now `all_faces()`: every face reports `family` (nameID 16 typographic
  family), `style` (nameID 2), `fullName` (nameID 4), `postscriptName`
  (nameID 6), `weight`, and whether it is a variable font.
- **Variable fonts expand their `fvar` named instances.** Each named instance
  becomes its own face — 思源黑体 (Noto Sans SC) 7 instances (Thin 100 / Light
  300 / DemiLight 350 / Regular 400 / Medium 500 / Bold 700 / Black 900),
  思源宋体 7 instances (incl. **SemiBold 600**), Bahnschrift 15 upright
  instances (5 weights × 3 widths). Each carries its instance PostScript name
  (e.g. `NotoSansSC-Thin`). This is the exact data source behind
  `queryLocalFonts()` returning one entry per face.
- **Fix: variant faces no longer misreported as mismatches.** Both `family`
  and the localized name now prefer nameID 16 (typographic), so multi-weight
  variants (等线 Light, 微软雅黑 Light, Yu Gothic Light, …) no longer read as
  conflicting with their base family. Mismatches dropped 20 → 0.
- **Fix: duplicate enumeration.** Windows paths are deduped via
  `os.path.realpath()` (different `%APPDATA%` casing enumerated the same font
  twice).
- **New `--faces` command** prints the `queryLocalFonts`-view per-face list
  (family / style / weight / variable? / PostScript name) for auditing the
  machine's font variants.
- Data fixes: `Alibaba Health Font 2.0 CN` aligned to the real localized name;
  added base keys `ChillRoundF` (寒蝉全圆体), `Coca-Cola Care Font`
  (可口可乐在乎体), `FZFW Qing Yin TiS` (方正FW轻吟体 简).

### v1.5 — 2026-08-17
- **Read 方正字加 `activation.json` as an authoritative font source.** The
  manifest at `%APPDATA%\founderfont\activation\activation.json` maps every
  activated 字加 font's id → font_name → file path. Its paths are guaranteed
  fonts even when extension-less / URL-encoded, so they're unioned into the
  enumeration. (The obfuscated file names are base64 of an MD5-like hash +
  URL-encoding — not worth decrypting; the manifest is the real source of
  truth.)

### v1.4 — 2026-08-17
- **Fix: enumerate every face in a `.ttc`/`.otc` collection.** `all_families()`
  now uses `TTCollection`, so faces beyond index 0 are no longer missed
  (e.g. Cambria Math, Microsoft YaHei UI, MS PGothic, MingLiU_ExtB). Map now
  **161** entries.
- **WOFF / WOFF2 support.** Compressed formats can't be read lazily; fall back
  to non-lazy `TTFont`. All six formats are now covered: TTF, OTF, TTC, OTC,
  WOFF, WOFF2.

### v1.3 — 2026-08-17
- **Scan 方正字加 download dir `%APPDATA%\founderfont`.** It stores fonts under
  URL-encoded file names with no extension, so they were invisible to a
  name-based scan. Now every regular file there is parsed. This recovered
  阿里健康体 2.0 (`Alibaba Health Font 2.0 CN 45 R / 85 B`), 庞门正道标题体
  (`PangMenZhengDao`) and 寒蝉全圆体. Map now **157** entries.

### v1.2.2 — 2026-08-17
- **Fix: weight-suffixed keys vs. what queryLocalFonts returns.** `queryLocalFonts()`
  reports the family without the weight suffix for single-weight faces — e.g.
  钻石体 enumerates as `FZZuanShiTiJF`, not `FZZuanShiTiJF DemiBold`. Added the
  weight-less base keys for 6 字加 fonts (钻石体, FW马蒂斯体, 非凡体, 飞虹黑,
  华思刻线体, 趣圆, 柔宋). Map now **151** entries.

### v1.2.1 — 2026-08-17
- Map table synced to **143** entries / **62** validated (was stale at 124/43).

### v1.2 — 2026-08-17
- **Fix: enumerate every font inside a `.ttc` collection.** `validate.py` only
  read `fontNumber=0`, so faces later in a multi-font TTC were silently missed
  (and never `--add`-ed). Now `all_families()` yields every face, matching what
  `queryLocalFonts()` reports.
- **Support third-party font-manager dirs.** Font managers like 方正字加 keep
  fonts in their own folder (`C:\zijia\Font`) that is **not** registered in the
  standard Fonts keys. These dirs are now scanned, plus an overridable
  `CJK_FONT_EXTRA_DIRS` env var for other locations.
- Map grows to **143** entries, `_validated` to **62** — adds 方正钻石体 简繁
  (`FZZuanShiTiJF DemiBold`), 方正榜书行简体, 方正苍颜黑 简, 方正字迹-系列,
  晴雅行楷, etc.

### v1.1 — 2026-08-17
- `validate.py` enumerates **all** Windows font sources `queryLocalFonts()`
  reports, not just `C:\Windows\Fonts`: per-user dirs
  (`%LOCALAPPDATA%\Microsoft\Windows\Fonts`, `%LOCALAPPDATA%\Fonts`) and the
  **HKCU per-user registry + app sub-keys** (Cascadia via Terminal, Office, …).
  Acts as a cross-platform generator with `--add`.
- Map grows to **124** entries, `_validated` to **43** — adds 方正博雅刊宋
  (`FZBoYaKanSongK`), 方正超粗黑简体, 方正兰亭圆_GBK, 方正盛世楷书简体, etc.
- **Fixed** `FZHei-B01` → 方正黑体_GBK (was 方正黑体简体).

### v1.0 — 2026-08-17
- Initial `cjk-font-names.json` (114 entries) with a `_validated` provenance
  list; `validate.py` validates the map against installed fonts via fonttools
  (`--add` appends missing CJK fonts); bilingual READMEs.

## Origin

It exists because the Web [Local Font Access
API](https://developer.mozilla.org/en-US/docs/Web/API/Window/queryLocalFonts)
(`queryLocalFonts()`) returns only a font's *English* family name regardless of
the system locale — so a Chinese UI cannot show `SimSun` as 宋体.

## Files

- `cjk-font-names.json` — the mapping (`{ "Family": "本地化名", ... }`), with a
  `_validated` provenance list (entries verified against a real system).
- `validate.py` — **validates the map against the fonts actually installed on
  this machine**, using `fonttools` to read each font's `name` table. Doubles
  as a generator: `--add` folds newly found fonts into the map. Version history
  is the Changelog above.

## validate.py

For every installed font it enumerates **each face** (mirroring the
`queryLocalFonts()` view), reading the typographic family (nameID 16), the
localized family (nameID 16/1, zh/ja/ko), style, PostScript name and weight.
It then:

1. Checks that every installed font that is a key in the map has a matching
   value — catching wrong or mismatched entries (e.g. `Yu Gothic` → 游黑体,
   which the system reports as 游ゴシック).
2. Reports CJK fonts installed locally but **missing** from the map, and with
   `--add` appends them automatically.
3. `--faces` prints the `queryLocalFonts`-view **full** per-face list (family /
   style / weight / variable? / PostScript name) — one row per record that the
   browser's `queryLocalFonts()` actually returns (500+, including all Latin
   fonts like Arial / Calibri / Segoe UI). **Variable fonts** (with an `fvar`
   table) expand each named instance (e.g. 思源黑体 Thin/Light/DemiLight/
   Regular/Medium/Bold/Black); static fonts list each variant face (e.g.
   微软雅黑 Regular/Light/Bold).

```bash
pip install fonttools

# Check and auto-extend the map from your system fonts
python validate.py cjk-font-names.json
python validate.py cjk-font-names.json --add

# Print the per-face list (queryLocalFonts view)
python validate.py cjk-font-names.json --faces
```

### Font sources

**Cross-platform (applies to every OS)**:

- **`CJK_FONT_EXTRA_DIRS` env var** (semicolon-separated dirs) — append custom
  font directories. Third-party font managers or hand-downloaded font packs can
  live anywhere and still be covered. Works on every platform, e.g.
  `CJK_FONT_EXTRA_DIRS="dir1;dir2" python validate.py ...`.

**Windows** (mirrors everything `queryLocalFonts()` reports):

1. **HKLM system registry** + `C:\Windows\Fonts`.
2. **Per-user font dirs** — `%LOCALAPPDATA%\Microsoft\Windows\Fonts` and
   `%LOCALAPPDATA%\Fonts` (Microsoft Store / user-installed fonts live here, not
   in `C:\Windows\Fonts`).
3. **HKCU per-user registry + app sub-keys** — fonts installed per-user and
   app-bundled fonts (e.g. Cascadia via Windows Terminal, Office fonts). Values
   may be absolute paths or bare file names resolved against the Fonts dir.
4. **方正字加 (FounderType font manager)** — fonts stored in `C:\zijia\Font`,
   `C:\zijia\MyFont` and `%APPDATA%\founderfont` (the latter under URL-encoded,
   extension-less names), plus its `activation.json` manifest (id → font_name →
   path), the authoritative list of activated fonts whose paths are guaranteed
   readable.

**macOS / Linux**:

- **macOS uses native CoreText** (the engine behind Font Book, and how Chromium
  implements `queryLocalFonts()`): **pure ctypes** (Python stdlib, no extra
  install) — `CTFontCollectionCreateFromAvailableFonts` →
  `CreateMatchingFontDescriptors`, reading `kCTFontURLAttribute` per descriptor
  to get registered font file paths (covers AssetsV2 on-demand and dynamically
  registered fonts that a directory scan would miss). Font Book installs fonts
  into `~/Library/Fonts` / `/Library/Fonts`.
- **Linux uses fontconfig**: `fc-list` unifies system `/usr/share/fonts/` and
  per-user `~/.local/share/fonts/` (no Windows-style registry split), scanned
  recursively by default, listed in one call.

Reading the name table is identical cross-platform via fonttools — so this
doubles as a **generator**: run it on Windows, macOS and Linux to collect each
platform's localized names.


## Fonts
| English family | Localized name | Mark |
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

> Mark: `✅` = verified from a system name table; `✎` = hand-written name (the system has no such CJK name); (blank) = cross-platform / not verified here

## Extension

### Where the map fits: a hybrid architecture

Production readers combine a static table with native font access:

```
        ┌────────────────┐
        │ static font DB │   (this repo: English family -> localized name)
        └───────┬────────┘
                │
React Native JS ┴──────────────► Native Font Scanner
                                        │
                          ┌─────────────┴─────────────┐
                        Android                    iOS
                        fonts.xml                  CoreText
                        font parser                localized name
```

The typical flow:
1. **Native** returns each system font's PostScript / family name.
2. The **static table** supplies the localized display name.
3. Unknown fonts **fall back** to parsing the name table.

So the split is precise:

- React Native **JS / WebView** cannot read a font's localized name — `queryLocalFonts()`
  returns only the English family name, which is exactly what this static map
  covers.
- React Native **Native Modules** *can* (Android via fonts.xml / font parsing,
  iOS via CoreText — iOS is actually the easier of the two). A mature app uses
  those and this map together; the map also stays useful on desktop WebViews.

`validate.py` keeps the map honest by regenerating/checking it against real
installed fonts.


### Data quality & priority

The English **family name is the source of truth** — the consuming app ([ReadAny](https://github.com/k6G52m4Dz75W/ReadAny))
uses it to select the font; the localized value is only a display hint for the
user, so it need not be a perfect literal translation.

Each entry carries a provenance rank, and conflicts resolve to the highest:

1. **validated** (listed in `_validated`) — read directly from a real system's
   name table via fonttools on some machine. Most trustworthy; wins any dispute.
2. **manual** (listed in `_manual`) — the system's name table has no such
   localized name (the font typically ships English only); the CJK display name
   is a hand-written choice that intentionally differs from the system.
   `_validated` and `_manual` are mutually exclusive for a given key. Consumers
   can tell "the system calls it this" from "we gave it this name".
3. **source-sourced** — from published tables (zhangxinxu, dute.org, ...).
   Reliable but can contain typos (e.g. 思源宋体 mislabeled as Sans).
4. **hand-written** — no external source, best-effort.

So `Microsoft JhengHei` stays 微軟正黑體 (the validated Traditional reading) even
though published tables list the Simplified 微软正黑 — validated wins.

## Sources

- [CSS font-family 中文字体对应的英文名称整理表 — zhangxinxu](https://www.zhangxinxu.com/study/201703/font-family-chinese-english.html)
- [中文字体中英名称对照表 — dute.org](https://www.dute.org/chinese-font-family)
- [FindSystemFontsFilename — pure-ctypes CoreText enumeration of macOS fonts (reference for the macOS branch)](https://github.com/moi15moi/FindSystemFontsFilename)
- [carlchina — provided the macOS verified data (苹方 / Adobe CJK / ja-ko fonts, 115 entries)](https://github.com/carlchina/)
- [统一字符编码之中国文字 — scripts of China recorded in the international Unicode standard (zhihu)](https://zhuanlan.zhihu.com/p/667015510)

## License

MIT
