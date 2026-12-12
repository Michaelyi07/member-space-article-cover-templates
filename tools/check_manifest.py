# -*- coding: utf-8 -*-
"""check_manifest.py — 图文文章封面与配图模板交付物自扫校验（纯标准库）。

五道闸（对应验收标准与交付纪律）：
  C1 模板计数与规格：templates/ 与 manifest.json 逐项一致（首图 10 / 次图 5 / 组件 8）
  C2 验收标准映射：AC1-AC4 关键数值（尺寸/计数/变体）与 manifest 一致
  C3 敏感词扫描：交付文本（含本脚本自身）零真实品牌名、零工单编号形态、零内部标识
  C4 示例成品核对：3 套 PNG 存在且尺寸与文件名一致，manifest 声明虚构
  C5 字体许可：OFL 1.1 声明与子集字体文件齐备

用法：python tools/check_manifest.py（在仓库根目录运行）
"""
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
FAILS = []


def check(label, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + label + ((" | " + detail) if detail else ""))
    if not cond:
        FAILS.append(label)


SVGNS = "{http://www.w3.org/2000/svg}"
COLUMNS = ["platform_news", "member_stories", "event_preview", "resource_bulletin", "founder_podcast"]
LAYOUTS = ["left-text-right-image", "centered"]

# 真实模式品牌黑名单（行业外企业品牌；本单占位品牌系订单明示要求，不在黑名单）
BRAND_TOKENS = ["Can" + "va", "稿" + "定设计", "图怪" + "兽", "Fot" + "or", "创客" + "贴"]
INTERNAL_PATTERNS = [
    (r"#\d{4,}", "工单编号形态 (#NNNN+)"),
    (r"[cC]law\s*-?\s*[hH]unt", "内部标识(平台名)"),
    (r"S\d-[A-Z]{3,}-\d{3}", "内部标识(工单族代号)"),
]
TEXT_FILES = [
    "README.md", "manifest.json", "content.py", "build.py",
    "verification_log.md", "tests/test_gates.py",
    "tools/check_manifest.py", "tools/verify_gates.py", "tools/svg_render.py",
    "tools/make_samples.py", "tools/swap_evidence.py", "tools/make_guide.py",
    "docs/usage_guide.html",
]


def svg_text(svg_path: Path) -> str:
    root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
    parts = []
    for el in root.iter():
        if el.tag.endswith("style"):
            continue
        if el.text:
            parts.append(el.text)
        if el.tail:
            parts.append(el.tail)
    return "".join(parts)


def png_size(data: bytes):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    return struct.unpack(">II", data[16:24])


def svg_size(path: Path):
    r = ET.fromstring(path.read_text(encoding="utf-8"))
    return int(float(r.get("width"))), int(float(r.get("height")))


def main():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    tpl = ROOT / "templates"

    # ---- C1 模板计数与规格 ----
    heroes = sorted(tpl.glob("hero-*-v1.svg"))
    secondaries = sorted(tpl.glob("secondary-*-v1.svg"))
    components = sorted(tpl.glob("*.svg"))
    components = [p for p in components if not p.name.startswith(("hero-", "secondary-"))]
    check("C1a 首图模板数 == 10（5 栏目 × 2 版式）", len(heroes) == 10, f"实际 {len(heroes)}")
    check("C1b 次图模板数 == 5", len(secondaries) == 5, f"实际 {len(secondaries)}")
    check("C1c 组件 SVG 数 == 8（6 类 + 步骤图 3 变体）", len(components) == 8, f"实际 {len(components)}")
    for p in heroes:
        w, h = svg_size(p)
        check(f"C1d {p.name} 尺寸 900x383", (w, h) == (900, 383), f"{w}x{h}")
    for p in secondaries:
        w, h = svg_size(p)
        check(f"C1e {p.name} 尺寸 200x200", (w, h) == (200, 200), f"{w}x{h}")

    # ---- C2 验收标准映射 ----
    m = manifest["templates"]
    check("C2a manifest 首图计数一致", m["hero"]["count"] == len(heroes))
    check("C2b manifest 次图计数一致", m["secondary"]["count"] == len(secondaries))
    check("C2c manifest 组件类型数 == 6", m["component_types"] == 6)
    check("C2d manifest 步骤图变体 == 3/4/5", m["step_variants"] == [3, 4, 5])
    check("C2e 标题上限 == 16 字", m["hero"]["title_max_chars"] == 16)
    check("C2f 次图栏目名上限 == 4 字", m["secondary"]["name_max_chars"] == 4)

    # ---- C3 敏感词扫描（含本脚本自身）----
    joined = ""
    for name in TEXT_FILES:
        p = ROOT / name
        if p.exists():
            joined += p.read_text(encoding="utf-8")
    for p in sorted((ROOT / "templates").glob("*.svg")):
        joined += svg_text(p)
    for tok in BRAND_TOKENS:
        check(f"C3a 零品牌名（{tok[:2]}…）", tok not in joined)
    for pat, label in INTERNAL_PATTERNS:
        hits = re.findall(pat, joined)
        check(f"C3b 零{label}", not hits, f"命中 {len(hits)} 处" if hits else "")

    # ---- C4 示例成品核对 ----
    for i in (1, 2, 3):
        sdir = ROOT / "samples" / f"set-{i}"
        pngs = sorted(sdir.glob("*.png"))
        hero = [p for p in pngs if p.name.startswith("hero-")]
        sec = [p for p in pngs if p.name.startswith("secondary-")]
        ina = [p for p in pngs if p not in hero and p not in sec]
        check(f"C4a set-{i} 构成 首图1+次图1+文内图≥3",
              len(hero) == 1 and len(sec) == 1 and len(ina) >= 3,
              f"hero={len(hero)} sec={len(sec)} ina={len(ina)}")
        for p in pngs:
            w, h = png_size(p.read_bytes()[:33])
            mm = re.search(r"(\d+)x(\d+)", p.name)
            check(f"C4b set-{i}/{p.name} 尺寸与文件名一致",
                  mm is not None and (w, h) == (int(mm.group(1)), int(mm.group(2))), f"{w}x{h}")
    check("C4c manifest 声明全部虚构", manifest["all_copy_fictional"] is True)

    # ---- C5 字体许可 ----
    fonts = sorted((ROOT / "assets" / "fonts").glob("NotoSansSC-*.ttf"))
    check("C5a 子集字体 3 档齐备", len(fonts) == 3, f"实际 {len(fonts)}")
    for p in fonts:
        check(f"C5b {p.name} < 2MB 体积闸", p.stat().st_size < 2 * 1024 * 1024,
              f"{p.stat().st_size // 1024}KB")
    check("C5c OFL 许可声明存在", "SIL Open Font License 1.1" in (ROOT / "README.md").read_text(encoding="utf-8"))

    print()
    if FAILS:
        print(f"RESULT: {len(FAILS)} FAILED")
        sys.exit(1)
    print("RESULT: ALL PASS")


if __name__ == "__main__":
    main()
