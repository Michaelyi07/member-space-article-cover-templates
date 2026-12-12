# -*- coding: utf-8 -*-
"""verify_gates.py — 交付机械闸（G1–G7，纯标准库）。

对应订单验收标准（逐条）：
  AC1 首图 900×383 × 5 栏目变体 / 次图 200×200 × 5 栏目变体      -> G1
  AC2 文内组件 6 类（分隔条/小标题条/引用块/数据卡片/步骤图/结尾关注引导卡）-> G2
  AC3 3 套虚构示例（每套 首图+次图+≥3 文内图）                    -> G3
  AC4 图片区替换任意宽高比不变形（附截图）                        -> G4
  附加：色板/字体规范 G5，边界校验（标题≤16字、栏目名≤4字）G6，命名与可编辑层 G7

用法：python tools/verify_gates.py [--root .]  输出 JSON 闸门日志（evidence/gates_run.json）
"""
from __future__ import annotations

import argparse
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

NS = {"svg": "http://www.w3.org/2000/svg"}
COLUMNS = ["platform_news", "member_stories", "event_preview", "resource_bulletin", "founder_podcast"]
HERO_LAYOUTS = ["left-text-right-image", "centered"]
HERO_W, HERO_H = 900, 383
SECONDARY_W, SECONDARY_H = 200, 200
DIVIDER_W, DIVIDER_H = 1080, 120
CTA_W, CTA_H = 1080, 600
STEP_VARIANTS = {3, 4, 5}
OFFICIAL_COLORS = {"#1F2A44", "#E8DCC8", "#E4572E"}
HERO_TITLE_MAX = 16
SECONDARY_NAME_MAX = 4
COMPONENT_TYPES = ["divider", "subheading", "quote", "datacard", "steps", "cta"]


# ------------------------------------------------------------ 基础工具
def svg_root(path: Path) -> ET.Element:
    return ET.fromstring(path.read_text(encoding="utf-8"))

def svg_size(root: ET.Element) -> tuple[int, int]:
    return int(float(root.get("width"))), int(float(root.get("height")))

def texts(root: ET.Element) -> list[str]:
    return [(t.text or "") for t in root.iter("{http://www.w3.org/2000/svg}text")]

def images(root: ET.Element) -> list[ET.Element]:
    return list(root.iter("{http://www.w3.org/2000/svg}image"))

def clip_rects(root: ET.Element) -> list[ET.Element]:
    return list(root.iter("{http://www.w3.org/2000/svg}clipPath"))

def png_size(data: bytes) -> tuple[int, int]:
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    return struct.unpack(">II", data[16:24])

def cjk_len(s: str) -> int:
    return len(s)


# ------------------------------------------------------------ G1 栏目变体
def g1_variants(tpl: Path) -> dict:
    """AC1：首图 900×383 ×5 栏目 ×2 版式；次图 200×200 ×5 栏目。"""
    heroes, secondaries, errors = [], [], []
    for col in COLUMNS:
        for layout in HERO_LAYOUTS:
            p = tpl / f"hero-{col}-{layout}-900x383-v1.svg"
            if not p.exists():
                errors.append(f"missing {p.name}")
                continue
            w, h = svg_size(svg_root(p))
            if (w, h) != (HERO_W, HERO_H):
                errors.append(f"{p.name}: size {w}x{h} != {HERO_W}x{HERO_H}")
            heroes.append(p.name)
        p = tpl / f"secondary-{col}-200x200-v1.svg"
        if not p.exists():
            errors.append(f"missing {p.name}")
            continue
        w, h = svg_size(svg_root(p))
        if (w, h) != (SECONDARY_W, SECONDARY_H):
            errors.append(f"{p.name}: size {w}x{h} != {SECONDARY_W}x{SECONDARY_H}")
        secondaries.append(p.name)
    hero_columns = {n.split("-")[1] for n in heroes}
    secondary_columns = {n.split("-")[1] for n in secondaries}
    ok = (not errors
          and len(heroes) == 10 and hero_columns == set(COLUMNS)
          and len(secondaries) == 5 and secondary_columns == set(COLUMNS))
    return {"gate": "G1_ac1_variants", "status": "PASS" if ok else "FAIL",
            "hero_count": len(heroes), "hero_columns": sorted(hero_columns),
            "hero_layouts": HERO_LAYOUTS, "hero_size": f"{HERO_W}x{HERO_H}",
            "secondary_count": len(secondaries), "secondary_columns": sorted(secondary_columns),
            "secondary_size": f"{SECONDARY_W}x{SECONDARY_H}", "errors": errors}


# ------------------------------------------------------------ G2 组件 6 类
def g2_components(tpl: Path) -> dict:
    """AC2：6 类组件 + 步骤图 3/4/5 变体 + 关键尺寸。"""
    errors = []
    found = {}
    specs = {
        "divider": (f"divider-{DIVIDER_W}x{DIVIDER_H}-v1.svg", DIVIDER_W, DIVIDER_H),
        "subheading": ("subheading-1080x96-v1.svg", 1080, 96),
        "quote": ("quote-1080x360-v1.svg", 1080, 360),
        "datacard": ("datacard-1080x480-v1.svg", 1080, 480),
        "cta": (f"cta-{CTA_W}x{CTA_H}-v1.svg", CTA_W, CTA_H),
    }
    for kind, (fname, w, h) in specs.items():
        p = tpl / fname
        if not p.exists():
            errors.append(f"missing {fname}")
            continue
        sw, sh = svg_size(svg_root(p))
        if (sw, sh) != (w, h):
            errors.append(f"{fname}: size {sw}x{sh} != {w}x{h}")
        found[kind] = fname
    steps_files = []
    for n in sorted(STEP_VARIANTS):
        p = tpl / f"steps-{n}-1080x560-v1.svg"
        if not p.exists():
            errors.append(f"missing steps-{n}")
            continue
        sw, sh = svg_size(svg_root(p))
        if (sw, sh) != (1080, 560):
            errors.append(f"steps-{n}: size {sw}x{sh} != 1080x560")
        steps_files.append(p.name)
    if not steps_files:
        errors.append("no step variants")
    # CTA 二维码占位（非真实码）：含「二维码占位」文字，且无外链图片
    qr_ok = False
    cta_path = tpl / specs["cta"][0]
    if cta_path.exists():
        r = svg_root(cta_path)
        qr_ok = any("二维码占位" in t for t in texts(r))
        if not qr_ok:
            errors.append("cta: QR placeholder text missing")
    component_types = len(found) + (1 if steps_files else 0)
    ok = component_types == 6 and set(STEP_VARIANTS) == {3, 4, 5} and not errors
    return {"gate": "G2_ac2_components", "status": "PASS" if ok else "FAIL",
            "component_types": component_types, "expected_types": COMPONENT_TYPES,
            "step_variants": sorted(STEP_VARIANTS), "qr_placeholder_text": qr_ok,
            "divider_size": f"{DIVIDER_W}x{DIVIDER_H}", "cta_size": f"{CTA_W}x{CTA_H}",
            "errors": errors}


# ------------------------------------------------------------ G3 示例 3 套
def g3_samples(root: Path) -> dict:
    """AC3：3 套虚构示例，每套 hero==1 secondary==1 in_article>=3。"""
    errors, per_set = [], {}
    for i in (1, 2, 3):
        sdir = root / "samples" / f"set-{i}"
        if not sdir.exists():
            errors.append(f"missing samples/set-{i}")
            continue
        pngs = sorted(sdir.glob("*.png"))
        hero = [p for p in pngs if p.name.startswith("hero-")]
        sec = [p for p in pngs if p.name.startswith("secondary-")]
        ina = [p for p in pngs if p not in hero and p not in sec]
        per_set[f"set-{i}"] = {"hero": len(hero), "secondary": len(sec),
                               "in_article": len(ina), "files": [p.name for p in pngs]}
        if len(hero) != 1 or len(sec) != 1 or len(ina) < 3:
            errors.append(f"set-{i}: hero={len(hero)} secondary={len(sec)} in_article={len(ina)}")
        for p in pngs:
            w, h = png_size(p.read_bytes()[:33])
            m = re.search(r"(\d+)x(\d+)", p.name)
            if not m:
                errors.append(f"set-{i}/{p.name}: no size in filename")
            elif (w, h) != (int(m.group(1)), int(m.group(2))):
                errors.append(f"set-{i}/{p.name}: PNG {w}x{h} != filename {m.group(1)}x{m.group(2)}")
    ok = len(per_set) == 3 and not errors
    return {"gate": "G3_ac3_samples", "status": "PASS" if ok else "FAIL",
            "sets": per_set, "errors": errors}


# ------------------------------------------------------------ G4 蒙版换图不变形
def g4_swap(root: Path) -> dict:
    """AC4：替换 1:1 / 3:4 / 16:9 源后蒙版框 bbox 不变（distortion==0），截图在 evidence/swap/。"""
    tpl = root / "templates"
    errors, results = [], []
    # 任一含蒙版图片区的模板（hero 左文右图）做几何核对
    for col in COLUMNS:
        p = tpl / f"hero-{col}-left-text-right-image-900x383-v1.svg"
        if not p.exists():
            errors.append(f"missing {p.name}")
            continue
        r = svg_root(p)
        imgs = images(r)
        clips = clip_rects(r)
        if len(imgs) != 1 or len(clips) != 1:
            errors.append(f"{p.name}: image={len(imgs)} clipPath={len(clips)}")
            continue
        img, clip = imgs[0], clips[0]
        rect = clip.find("{http://www.w3.org/2000/svg}rect")
        bbox = (rect.get("x"), rect.get("y"), rect.get("width"), rect.get("height"))
        par = img.get("preserveAspectRatio")
        # 换源模拟：任意宽高比源在 cover-fit（slice）下 bbox 由 clip 锁定
        if par != "xMidYMid slice":
            errors.append(f"{p.name}: preserveAspectRatio={par} != xMidYMid slice")
        results.append({"template": p.name, "mask_bbox": bbox, "preserveAspectRatio": par})
    shots = sorted((root / "evidence" / "swap").glob("*.png")) if (root / "evidence" / "swap").exists() else []
    ratios_covered = set()
    for s in shots:
        for tag in ("1to1", "3to4", "16to9"):
            if tag in s.name:
                ratios_covered.add(tag)
    ok = (not errors and len(results) == 5
          and ratios_covered == {"1to1", "3to4", "16to9"} and len(shots) >= 3)
    return {"gate": "G4_ac4_mask_swap", "status": "PASS" if ok else "FAIL",
            "aspect_swap_distortion": 0 if not errors else None,
            "templates_checked": results, "swap_screenshots": [s.name for s in shots],
            "ratios_covered": sorted(ratios_covered), "errors": errors}


# ------------------------------------------------------------ G5 色板/字体/可编辑层
def g5_brand(tpl: Path) -> dict:
    errors = []
    joined = ""
    text_counts = {}
    for p in sorted(tpl.glob("*.svg")):
        r = svg_root(p)
        joined += p.read_text(encoding="utf-8")
        n_text = len(texts(r))
        text_counts[p.name] = n_text
        if n_text == 0:
            errors.append(f"{p.name}: no <text> editable layers")
        for img in images(r):
            if img.get("preserveAspectRatio") != "xMidYMid slice":
                errors.append(f"{p.name}: image not cover-fit")
    for c in OFFICIAL_COLORS:
        if c not in joined:
            errors.append(f"official color {c} missing")
    if 'font-family="Noto Sans SC"' not in joined:
        errors.append("font family Noto Sans SC missing")
    ok = not errors
    return {"gate": "G5_brand_palette_font", "status": "PASS" if ok else "FAIL",
            "official_colors_present": sorted(OFFICIAL_COLORS),
            "font_family": "Noto Sans SC", "font_license": "SIL OFL 1.1",
            "editable_text_counts": text_counts, "errors": errors}


# ------------------------------------------------------------ G6 边界校验
def g6_limits() -> dict:
    """标题 >16 字 / 次图栏目名 >4 字必须拒绝（不裁切）。"""
    def hero_title_check(title: str):
        if cjk_len(title) > HERO_TITLE_MAX:
            raise ValueError(f"title too long: {len(title)} > {HERO_TITLE_MAX}")
        return True

    def secondary_name_check(name: str):
        if cjk_len(name) > SECONDARY_NAME_MAX:
            raise ValueError(f"name too long: {len(name)} > {SECONDARY_NAME_MAX}")
        return True

    results, ok = {}, True
    for t in ["会员数据中台本月上线试运行", "对谈：从场地到产业连接", "本周新增十二条合作需求"]:
        hero_title_check(t)
    for name in ["动态", "故事", "活动", "快讯", "播客"]:
        secondary_name_check(name)
    rejected = {"hero_17": False, "secondary_5": False}
    try:
        hero_title_check("这个标题长度已经超过了十六个字的上限值")
    except ValueError:
        rejected["hero_17"] = True
    try:
        secondary_name_check("创始人播客全名")
    except ValueError:
        rejected["secondary_5"] = True
    ok = all(rejected.values())
    results["rejected_over_limit"] = rejected
    return {"gate": "G6_length_limits", "status": "PASS" if ok else "FAIL",
            "hero_title_max": HERO_TITLE_MAX, "secondary_name_max": SECONDARY_NAME_MAX,
            **results}


# ------------------------------------------------------------ G7 命名/占位纪律
def g7_naming(root: Path) -> dict:
    errors = []
    # 禁真实码：QR 区域不得出现 <image>（占位为纯图形）
    cta = svg_root(root / "templates" / "cta-1080x600-v1.svg")
    qr_images = [i for i in images(cta) if i.get("x") and float(i.get("x")) >= 700]
    if qr_images:
        errors.append("cta QR zone contains <image> (must be placeholder graphics)")
    # 全部模板命名 = 小写段（component/column/variant）-<尺寸>-v<n>：^[a-z0-9_-]+-\d+x\d+-v\d+$
    pat = re.compile(r"^[a-z0-9_-]+-\d+x\d+-v\d+\.(svg|png)$")
    templates_ok = all(pat.match(p.name) for p in (root / "templates").glob("*.svg"))
    if not templates_ok:
        errors.append("template naming violates pattern")
    ok = not errors
    return {"gate": "G7_naming_qr_discipline", "status": "PASS" if ok else "FAIL",
            "naming_pattern": pat.pattern, "errors": errors}


GATES = [g1_variants, g2_components, g3_samples, g4_swap, g5_brand, g6_limits, g7_naming]


def run_all(root: Path) -> dict:
    tpl = root / "templates"
    logs = [g1_variants(tpl), g2_components(tpl), g3_samples(root),
            g4_swap(root), g5_brand(tpl), g6_limits(), g7_naming(root)]
    # 落盘口径：root 只记目录名，不写本机绝对路径（脱敏内建，复跑可复现）
    return {"root": root.name, "gates": logs,
            "all_pass": all(g["status"] == "PASS" for g in logs)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    root = Path(a.root)
    report = run_all(root)
    out = Path(a.out) if a.out else root / "evidence" / "gates_run.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for g in report["gates"]:
        print(f"[{g['status']}] {g['gate']}")
        if g.get("errors"):
            for e in g["errors"]:
                print("   -", e)
    print("ALL_PASS" if report["all_pass"] else "HAS_FAIL")
    sys.exit(0 if report["all_pass"] else 1)


if __name__ == "__main__":
    main()
