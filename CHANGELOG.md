# Changelog

All notable changes to this project are documented here.

## [1.1] - 2026-08-17

### Added
- **More font sources in `validate.py`** — the Windows enumerator now covers
  every source `queryLocalFonts()` reports, not just `C:\Windows\Fonts`:
  - Per-user font directories (`%LOCALAPPDATA%\Microsoft\Windows\Fonts`,
    `%LOCALAPPDATA%\Fonts`) for Store / user-installed fonts.
  - The **HKCU (per-user) font registry** plus its app sub-keys (e.g. Cascadia
    via Windows Terminal, Office fonts). Values may be absolute paths or bare
    file names resolved against the Fonts dir.
  - HKLM sub-key scanning is also handled.
- **New entries** — the map grows to **124** entries. Notable additions from
  per-user/registry sources: 方正博雅刊宋 (`FZBoYaKanSongK`), 方正超粗黑简体,
  方正兰亭圆_GBK, 方正盛世楷书简体, plus more macOS/汉仪/方正 S-variants.
- **More validated entries** — `_validated` grows to **43** (was 32).

### Fixed
- **`FZHei-B01`** value corrected to 方正黑体_GBK (previously 方正黑体简体).

### Changed
- `validate.py` is now a genuine cross-platform **generator**: run it on
  Windows / macOS / Linux with `--add` to fold each platform's localized names
  into the map.

## [1.0] - 2026-08-17

### Added
- Initial `cjk-font-names.json` (114 entries) with a `_validated` provenance
  list.
- `validate.py` — validates the map against installed fonts via `fonttools`
  (reads each font's `name` table); `--add` appends missing CJK fonts.
- Bilingual READMEs with the full mapping table, data-quality priority and the
  hybrid native+static architecture notes.
