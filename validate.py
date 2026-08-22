#!/usr/bin/env python3
r"""Validate cjk-font-names.json against the fonts actually installed on this
system, using fonttools to read each font's name table.

For every installed font we read its English family name (nameID 1, en) and its
localized family name (nameID 1, zh/ja/ko). Then:

1. If the English family is a key in the map, the map value must equal the
   localized name read from the font (catches wrong/mismatched entries).
2. Installed CJK fonts whose English family is NOT in the map are reported as
   candidates to add (and, if --add, appended to the map automatically).

Cross-platform: enumerating font files differs per OS (Windows registry,
fontconfig on macOS/Linux), but reading the name table is identical via
fonttools.

Usage:
    python validate.py [cjk-font-names.json] [--add]
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

CJK = re.compile(r"[\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]")
# langID for zh-CN / zh-TW / ja / ko
LOCALE_IDS = (0x804, 0x404, 0x411, 0x412)


def _utf8():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except (ValueError, OSError):
            pass


def _macos_coretext_fonts():
    """Registered font file paths via native CoreText (macOS only), pure
    ctypes — no PyObjC dependency.

    Mirrors Chromium's queryLocalFonts() on macOS:
    CTFontCollectionCreateFromAvailableFonts -> CreateMatchingFontDescriptors ->
    read kCTFontURLAttribute per descriptor. A .ttc collection yields one path,
    expanded into faces later by fontTools. Adapted from
    FindSystemFontsFilename (moi15moi), MIT-licensed.
    """
    import ctypes
    from ctypes import util as ctypes_util

    def _load_framework(name):
        lib = ctypes_util.find_library(name)
        if lib is None:
            # macOS 11+ util.find_library can return None.
            lib = f"/System/Library/Frameworks/{name}.framework/{name}"
        return ctypes.CDLL(lib)

    core_foundation = _load_framework("CoreFoundation")
    core_text = _load_framework("CoreText")

    # --- CoreFoundation: CFRelease, CFArray, CFString ---
    CFRelease = core_foundation.CFRelease
    CFRelease.restype = None
    CFRelease.argtypes = [ctypes.c_void_p]
    CFArrayGetCount = core_foundation.CFArrayGetCount
    CFArrayGetCount.restype = ctypes.c_long
    CFArrayGetCount.argtypes = [ctypes.c_void_p]
    CFArrayGetValueAtIndex = core_foundation.CFArrayGetValueAtIndex
    CFArrayGetValueAtIndex.restype = ctypes.c_void_p
    CFArrayGetValueAtIndex.argtypes = [ctypes.c_void_p, ctypes.c_long]
    CFStringGetLength = core_foundation.CFStringGetLength
    CFStringGetLength.restype = ctypes.c_long
    CFStringGetLength.argtypes = [ctypes.c_void_p]
    CFStringGetMaximumSizeForEncoding = (
        core_foundation.CFStringGetMaximumSizeForEncoding
    )
    CFStringGetMaximumSizeForEncoding.restype = ctypes.c_long
    CFStringGetMaximumSizeForEncoding.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    CFStringGetCString = core_foundation.CFStringGetCString
    CFStringGetCString.restype = ctypes.c_bool
    CFStringGetCString.argtypes = [
        ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long, ctypes.c_ulong,
    ]
    CFURLCopyFileSystemPath = core_foundation.CFURLCopyFileSystemPath
    CFURLCopyFileSystemPath.restype = ctypes.c_void_p
    CFURLCopyFileSystemPath.argtypes = [ctypes.c_void_p, ctypes.c_long]

    # --- CoreText: collection / descriptors / attribute keys ---
    CTFontCollectionCreateFromAvailableFonts = (
        core_text.CTFontCollectionCreateFromAvailableFonts
    )
    CTFontCollectionCreateFromAvailableFonts.restype = ctypes.c_void_p
    CTFontCollectionCreateFromAvailableFonts.argtypes = [ctypes.c_void_p]
    CTFontCollectionCreateMatchingFontDescriptors = (
        core_text.CTFontCollectionCreateMatchingFontDescriptors
    )
    CTFontCollectionCreateMatchingFontDescriptors.restype = ctypes.c_void_p
    CTFontCollectionCreateMatchingFontDescriptors.argtypes = [ctypes.c_void_p]
    CTFontDescriptorCopyAttribute = core_text.CTFontDescriptorCopyAttribute
    CTFontDescriptorCopyAttribute.restype = ctypes.c_void_p
    CTFontDescriptorCopyAttribute.argtypes = [ctypes.c_void_p, ctypes.c_void_p]

    kCTFontURLAttribute = ctypes.c_void_p.in_dll(core_text, "kCTFontURLAttribute")

    # kCFStringEncodingUTF8
    UTF8_ENCODING = 0x08000100
    kCFURLPOSIXPathStyle = 0

    def _cfstring_to_str(cfstring):
        length = CFStringGetLength(cfstring)
        size = CFStringGetMaximumSizeForEncoding(length, UTF8_ENCODING)
        buf = ctypes.create_string_buffer(size + 1)
        ok = CFStringGetCString(cfstring, buf, len(buf), UTF8_ENCODING)
        return buf.value.decode("utf-8", errors="replace") if ok else ""

    font_collection = CTFontCollectionCreateFromAvailableFonts(None)
    if not font_collection:
        return set()
    try:
        font_array = CTFontCollectionCreateMatchingFontDescriptors(font_collection)
        if not font_array:
            return set()
        count = CFArrayGetCount(font_array)
        paths = set()
        for i in range(count):
            descriptor = CFArrayGetValueAtIndex(font_array, i)
            url = CTFontDescriptorCopyAttribute(descriptor, kCTFontURLAttribute)
            if not url:
                continue
            try:
                path_str = CFURLCopyFileSystemPath(url, kCFURLPOSIXPathStyle)
                if not path_str:
                    continue
                try:
                    path = _cfstring_to_str(path_str)
                    if path:
                        paths.add(path)
                finally:
                    CFRelease(path_str)
            finally:
                CFRelease(url)
        return paths
    finally:
        CFRelease(font_collection)


def _extra_font_dirs():
    """Font files from user-configured extra directories. Reads
    CJK_FONT_EXTRA_DIRS (semicolon-separated paths, any platform) and adds
    every font-like file (and, for non-Windows, every regular file — the
    extension-less convention is not Windows-specific)."""
    import glob as _glob

    extra_dirs = list(
        filter(None, os.environ.get("CJK_FONT_EXTRA_DIRS", "").split(";"))
    )
    files = set()
    for ed in extra_dirs:
        if not os.path.isdir(ed):
            continue
        for ext in ("*.ttf", "*.ttc", "*.otf", "*.woff", "*.woff2"):
            files.update(_glob.glob(os.path.join(ed, ext)))
        # Extension-less / URL-encoded file names (e.g. 方正字加 downloads).
        for fn in os.listdir(ed):
            fp = os.path.join(ed, fn)
            if os.path.isfile(fp):
                files.add(fp)
    return files


def font_files():
    if sys.platform == "win32":
        import winreg
        import glob as _glob

        files = set()

        # 1) HKLM system fonts registry (paths relative to C:\Windows\Fonts)
        fonts_dir = r"C:\Windows\Fonts"
        key = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts"
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as hk:
                i = 0
                while True:
                    try:
                        _, file, _ = winreg.EnumValue(hk, i)
                    except OSError:
                        break
                    i += 1
                    files.add(file if ":" in file else fonts_dir + "\\" + file)
        except OSError:
            pass

        # 2) User-level font directories (Store/user-installed fonts are NOT in
        #    C:\Windows\Fonts). These are the fonts queryLocalFonts() also lists.
        for user_dir in (
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"),
            os.path.expandvars(r"%LOCALAPPDATA%\Fonts"),
        ):
            if os.path.isdir(user_dir):
                for ext in ("*.ttf", "*.ttc", "*.otf", "*.woff", "*.woff2"):
                    files.update(_glob.glob(os.path.join(user_dir, ext)))

        # 3) Per-user (HKCU) font registry: fonts installed per-user (not HKLM)
        #    plus sub-keys holding app fonts (Cascadia via Terminal, etc.). Values
        #    may be absolute paths or bare file names (resolved against Fonts dir).
        def _scan_registry(hkey, base_key):
            try:
                with winreg.OpenKey(hkey, base_key) as hk:
                    i = 0
                    while True:
                        try:
                            _, val, _ = winreg.EnumValue(hk, i)
                        except OSError:
                            break
                        i += 1
                        if isinstance(val, str) and val.lower().endswith(
                            (".ttf", ".otc", ".ttc", ".otf", ".woff", ".woff2")
                        ):
                            files.add(val if ":" in val else fonts_dir + "\\" + val)
                    # enumerate sub-keys (app-specific font dirs)
                    j = 0
                    while True:
                        try:
                            sub_name = winreg.EnumKey(hk, j)
                        except OSError:
                            break
                        j += 1
                        try:
                            with winreg.OpenKey(hk, sub_name) as sub:
                                k = 0
                                while True:
                                    try:
                                        _, val, _ = winreg.EnumValue(sub, k)
                                    except OSError:
                                        break
                                    k += 1
                                    if isinstance(val, str) and val.lower().endswith(
                                        (".ttf", ".otc", ".ttc", ".otf", ".woff", ".woff2")
                                    ):
                                        files.add(val if ":" in val else fonts_dir + "\\" + val)
                        except OSError:
                            pass
            except OSError:
                pass

        _scan_registry(winreg.HKEY_LOCAL_MACHINE, key)  # covers HKLM sub-keys too
        _scan_registry(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows NT\CurrentVersion\Fonts",
        )

        # 4) Extra user-configured font directories. Third-party font managers
        #    (e.g. 方正字加 / FounderType) keep fonts in their own folders that
        #    are NOT registered in the standard Fonts keys. CJK_FONT_EXTRA_DIRS
        #    (any platform) plus the Windows-specific 字加 dirs below.
        files.update(_extra_font_dirs())
        extra_dirs = [
            r"C:\zijia\Font",  # 方正字加 default font dir
            r"C:\zijia\MyFont",
            os.path.expandvars(r"%APPDATA%\founderfont"),  # 字加下载
        ]
        for ed in extra_dirs:
            if os.path.isdir(ed):
                for ext in ("*.ttf", "*.ttc", "*.otf", "*.woff", "*.woff2"):
                    files.update(_glob.glob(os.path.join(ed, ext)))
                # founderfont stores fonts under URL-encoded file names with NO
                # extension (e.g. AsYG...%3d) - add every regular file.
                for fn in os.listdir(ed):
                    fp = os.path.join(ed, fn)
                    if os.path.isfile(fp):
                        files.add(fp)

        # 5) 方正字加 activation manifest: authoritative id -> path -> font_name.
        #    Paths it lists are guaranteed fonts (even extension-less/encoded).
        act = os.path.join(
            os.path.expandvars(r"%APPDATA%\founderfont\activation"),
            "activation.json",
        )
        if os.path.isfile(act):
            try:
                with open(act, encoding="utf-8") as f:
                    act_fonts = json.load(f).get("fonts", [])
                for item in act_fonts:
                    p = item.get("path")
                    if p and os.path.isfile(p):
                        files.add(p)
            except Exception:
                pass

        # Dedupe by realpath: on Windows the same font can be reached via
        # differently-cased paths (e.g. %APPDATA%\founderfont vs the casing
        # recorded in activation.json), which would otherwise double-enumerate
        # every such face.
        return sorted({os.path.realpath(f) for f in files if os.path.exists(f)})
    if sys.platform == "darwin":
        # macOS: native CoreText (what Chromium's queryLocalFonts() uses, and
        # the engine behind Font Book). Preferred over fontconfig because it
        # covers AssetsV2 on-demand and dynamically-registered fonts that a
        # directory scan misses. Falls back to fc-list (if fontconfig happens
        # to be installed) then to the standard font dirs.
        files = set()
        try:
            files.update(_macos_coretext_fonts())
        except Exception:
            pass
        if not files:
            try:
                import subprocess
                out = subprocess.check_output(
                    ["fc-list", "--format=%{file}\n"], text=True, errors="replace"
                )
                files.update(l.strip() for l in out.splitlines() if l.strip())
            except (OSError, subprocess.SubprocessError):
                pass
        if not files:
            for d in ("/System/Library/Fonts", "/Library/Fonts",
                      os.path.expanduser("~/Library/Fonts")):
                for root, _, fns in os.walk(d):
                    for fn in fns:
                        if fn.lower().endswith(
                            (".ttf", ".ttc", ".otf", ".otc", ".woff", ".woff2")
                        ):
                            files.add(os.path.join(root, fn))
        files.update(_extra_font_dirs())
        return sorted(f for f in files if os.path.exists(f))
    # Linux: fontconfig (system /usr/share/fonts + per-user ~/.local/share/fonts
    # are unified by fontconfig; no registry split like Windows).
    files = set()
    try:
        import subprocess
        out = subprocess.check_output(
            ["fc-list", "--format=%{file}\n"], text=True, errors="replace"
        )
        files.update(l.strip() for l in out.splitlines() if l.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    files.update(_extra_font_dirs())
    return sorted(f for f in files if os.path.exists(f))


def all_faces(path):
    """Yield one face record per font face in the file, matching what
    queryLocalFonts() actually reports:

        { "family": typographic family (nameID 16; falls back to nameID 1),
          "style":   face style (nameID 2, e.g. "Regular"/"Light"/"Bold"),
          "full":    full name (nameID 4; falls back to nameID 1),
          "ps":      PostScript name (nameID 6),
          "loc":     localized family (zh/ja/ko), nameID 16 first then nameID 1,
          "weight":  CSS weight (fvar named instance when variable, else
                     OS/2 usWeightClass),
          "variable": True when the font has an 'fvar' table }

    A .ttc/.otc collection may hold several faces, and queryLocalFonts() lists
    each of them, so only reading fontNumber=0 would miss the others. For
    variable fonts each fvar named instance is expanded to its own face
    (queryLocalFonts returns one entry per instance, e.g. 思源黑体 Thin/Light/
    DemiLight/Regular/Medium/Bold/Black), carrying the instance's PostScript
    name when the font defines one.

    The `family`/`loc` pair deliberately uses nameID 16 (typographic) FIRST for
    BOTH english and localized: queryLocalFonts() reports the typographic
    family and DROPS weight suffixes (e.g. 'Microsoft YaHei UI Light' ->
    'Microsoft YaHei UI'), so map keys and localized values must follow the
    same rule or multi-weight faces (等线 Light, 微软雅黑 Light) read as
    mismatches against their base family."""

    def _open(path):
        try:
            from fontTools.ttLib import TTCollection
            coll = TTCollection(path, lazy=True)
            return list(coll.fonts)
        except Exception:
            # single-face file: plain TTFont. WOFF/WOFF2 are compressed and do
            # not support lazy reading, so retry non-lazy.
            try:
                return [TTFont(path, fontNumber=0, lazy=True)]
            except Exception:
                try:
                    return [TTFont(path, fontNumber=0, lazy=False)]
                except Exception:
                    return []

    for f in _open(path):
        def get(name_id, lang=None):
            for rec in f["name"].names:
                if rec.nameID == name_id and (lang is None or rec.langID == lang):
                    try:
                        return rec.toUnicode().strip()
                    except Exception:
                        continue
            return None

        def get_localized(name_id):
            for lid in LOCALE_IDS:
                v = get(name_id, lid)
                if v:
                    return v
            return get(name_id)

        family = get(16, 0x409) or get(1, 0x409) or get(16) or get(1)
        loc = get_localized(16) or get_localized(1)
        style = get(2, 0x409) or get(2)
        full = get(4, 0x409) or get(1, 0x409) or get(4) or get(1)
        ps = get(6, 0x409) or get(6)
        if not (family or loc):
            continue

        # Dot-prefixed family names (e.g. '.PingFang SC', '.SF NS') are Apple's
        # system-private aliases used by system UI / `system-ui` — no program
        # selects them by name and they are invisible to users. Strip the dot
        # so they normalize to their real family ('.PingFang SC' -> 'PingFang
        # SC'), matching how Chromium's font matching treats them. Same for the
        # localized form.
        family = family.lstrip(".")
        if loc:
            loc = loc.lstrip(".")

        weight = None
        variable = False
        try:
            variable = "fvar" in f
        except Exception:
            variable = False

        if variable:
            # Expand each fvar named instance to its own face.
            try:
                fvar = f["fvar"]
            except Exception:
                fvar = None
            if fvar is not None:
                names = {}
                try:
                    for rec in f["name"].names:
                        if rec.langID in (0x409, 0x409 | 0x8000):
                            try:
                                names[rec.nameID] = rec.toUnicode().strip()
                            except Exception:
                                pass
                except Exception:
                    pass
                for inst in fvar.instances:
                    w = inst.coordinates.get("wght")
                    if w is None:
                        continue
                    inst_style = names.get(inst.subfamilyNameID) or style
                    inst_ps = names.get(inst.postscriptNameID) or ps
                    yield {
                        "family": family,
                        "style": inst_style,
                        "full": full,
                        "ps": inst_ps,
                        "loc": loc,
                        "weight": int(w),
                        "variable": True,
                    }
                continue

        # Static font: weight from OS/2 usWeightClass.
        if not variable:
            try:
                os2 = f.get("OS/2")
                if os2 is not None:
                    weight = os2.usWeightClass
            except Exception:
                weight = None

        yield {
            "family": family,
            "style": style,
            "full": full,
            "ps": ps,
            "loc": loc,
            "weight": weight,
            "variable": variable,
        }


def main() -> int:
    _utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("json", nargs="?", default="cjk-font-names.json")
    ap.add_argument("--add", action="store_true", help="append missing CJK fonts to the map")
    ap.add_argument(
        "--faces",
        action="store_true",
        help="print a queryLocalFonts-style per-face list (family/style/"
        "weight/variable) of every installed font",
    )
    args = ap.parse_args()

    path = Path(args.json)
    data = json.loads(path.read_text(encoding="utf-8"))
    # "_validated" holds family keys verified against a real system's name table.
    validated = set(data.pop("_validated", []))
    # "_manual" holds family keys whose value is a HAND-WRITTEN display name,
    # NOT read from the system name table — e.g. Noto Sans SC/Serif SC, whose
    # name tables carry no CJK name, so the localized value is a manual choice
    # that intentionally differs from the system's English loc.
    manual = set(data.pop("_manual", []))

    files = font_files()
    print(f"Enumerated {len(files)} font files.")
    if not files:
        print("WARN: could not enumerate fonts; nothing to validate.")
        return 1

    mismatches = []
    missing = {}
    face_records = []
    for p in files:
        for face in all_faces(p):
            en = face["family"]
            loc = face["loc"]
            if args.faces:
                face_records.append(face)
            # Manual display names intentionally differ from the system's name
            # table (e.g. Noto Sans SC -> 思源黑体（Noto Sans SC）) — skip them
            # in both the CJK-filtered and strict full checks.
            if en in manual:
                continue
            if not (en and loc and CJK.search(loc)):
                continue
            if en in data:
                if data[en] != loc:
                    mismatches.append(f"{en}: map='{data[en]}' system='{loc}'")
                else:
                    validated.add(en)
            elif CJK.search(en) or loc != en:
                missing.setdefault(en, loc)

    problems = 0
    if mismatches:
        print(f"FAIL: {len(mismatches)} map entries disagree with the system:")
        for m in mismatches:
            print("  -", m)
        problems += 1
    else:
        print("OK: all matched map entries agree with the system.")

    if args.faces:
        face_records.sort(key=lambda r: (r["family"] or "", r["style"] or ""))
        print(f"\n{len(face_records)} faces (queryLocalFonts view):")
        print(f"{'FAMILY':<32} {'STYLE':<14} {'W':<5} {'VAR':<5} PS-NAME")
        for r in face_records:
            fam = (r["family"] or "")[:31]
            sty = (r["style"] or "")[:13]
            w = str(r["weight"] or "-")
            var = "VAR" if r["variable"] else "---"
            ps = r["ps"] or "-"
            print(f"{fam:<32} {sty:<14} {w:<5} {var:<5} {ps}")

    if missing:
        print(f"NOTE: {len(missing)} installed CJK fonts are NOT in the map.")
        if args.add:
            for en, loc in sorted(missing.items()):
                data[en] = loc
                validated.add(en)
        else:
            for en, loc in list(sorted(missing.items()))[:20]:
                print(f"  - {en!r} -> {loc!r}")
            if len(missing) > 20:
                print(f"  ... and {len(missing) - 20} more")

    # Persist whenever --add: fold the newly verified keys back into the map.
    if args.add:
        print(f"Writing {path} with {len(validated)} validated keys.")
        path.write_text(_dump(data, validated, manual) + "\n", encoding="utf-8")

    unvalidated = [k for k in data if k not in validated]
    print(f"Validated: {len(validated)}/{len(data)} entries "
          f"({len(unvalidated)} not yet verified).")
    if manual:
        print(f"Manual (hand-written display names, not system-verified): "
              f"{len(manual)} -> {', '.join(sorted(manual))}")
    if unvalidated:
        print("  Not verified:", ", ".join(sorted(unvalidated)[:15]))

    return 1 if problems else 0


def _dump(data: dict, validated: set, manual: set) -> str:
    out = dict(sorted(data.items()))
    out["_validated"] = sorted(validated)
    out["_manual"] = sorted(manual)
    return json.dumps(out, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    raise SystemExit(main())
