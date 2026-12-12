# -*- coding: utf-8 -*-
"""build.py — 内容模型 → SVG 模板发射器。

产出（templates/）：
  首图 hero-<column>-900x383-<layout>-v1.svg   （5 栏目 × 左文右图/居中 两版式）
  次图 secondary-<column>-200x200-v1.svg        （5 栏目）
  文内组件 6 类：
    divider-1080x120-v1.svg（分隔条）   subheading-1080x96-v1.svg（小标题条）
    quote-1080x360-v1.svg（引用块）     datacard-1080x480-v1.svg（数据卡片）
    steps-{3,4,5}-1080x560-v1.svg（步骤图三种）
    cta-1080x600-v1.svg（结尾关注引导卡，二维码占位）

纪律：
  - 所有文字为 <text> 可编辑图层（禁曲线化/位图文字）；
  - 图片区 = <clipPath> 蒙版 + <image preserveAspectRatio="xMidYMid slice">（cover-fit，
    任意宽高比替换不变形，蒙版框几何锁定）；
  - 订单原词逐字（栏目名/组件名/占位文字「会员空间平台」）。
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from content import (
    COLUMNS, CTA_TEXT, CTA_W, CTA_H, DIVIDER_W, DIVIDER_H,
    HERO_H, HERO_LAYOUTS, HERO_TITLE_MAX, HERO_W, LABEL, PALETTE,
    QR_NOTE, SAMPLE_DATA, SAMPLE_QUOTES, SAMPLE_STEPS, SAMPLE_TITLES,
    SECONDARY_H, SECONDARY_NAME_MAX, SECONDARY_W, STEP_VARIANTS,
)

ROOT = Path(__file__).resolve().parent
TPL = ROOT / "templates"
TPL.mkdir(exist_ok=True)

FONT = "Noto Sans SC"
F = 'font-family="%s"' % FONT

# ------------------------------------------------------------ 工具
def esc(t: str) -> str:
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def text(x, y, t, size, fill, weight=400, anchor="start", spacing=0, opacity=1):
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    op = f' opacity="{opacity}"' if opacity != 1 else ""
    return (f'<text x="{x}" y="{y}" {F} font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{sp}{op}>{esc(t)}</text>')

def ph_data_uri(label: str, w: int, h: int) -> str:
    """灰底斜线图片占位（data URI，自包含，替换时整段换掉）。"""
    diag = []
    step = 48
    for i in range(-h, w + h, step):
        diag.append(f'<line x1="{i}" y1="0" x2="{i+h}" y2="{h}" stroke="#D8D2C4" stroke-width="1"/>')
    inner = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
             f'<rect width="{w}" height="{h}" fill="#EFEAE0"/>'
             + "".join(diag) +
             f'<text x="{w//2}" y="{h//2+8}" text-anchor="middle" font-family="{FONT}" '
             f'font-size="{max(14, h//8)}" fill="#8A7B5C">{esc(label)}</text></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(inner.encode("utf-8")).decode("ascii")

def image_mask(cid: str, x, y, w, h, label="图片占位", cover_slice=True):
    """蒙版图片区：clipPath 锁框 + cover-fit image（替换任意宽高比不变形）。"""
    par = "xMidYMid slice" if cover_slice else "none"
    uri = ph_data_uri(label, w, h)
    return (
        f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
        f'<g clip-path="url(#{cid})">'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#EFEAE0"/>'
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="{par}" '
        f'href="{uri}" xlink:href="{uri}"/></g>'
    )

def svg_open(w, h, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">'
            f'<title>{esc(title)}</title>')

def wrap(title: str, per_line: int):
    lines, cur = [], ""
    for ch in title:
        cur += ch
        if len(cur) >= per_line:
            lines.append(cur); cur = ""
    if cur:
        lines.append(cur)
    return lines

def motif(kind: str, x: int, y: int, size: int, color: str) -> str:
    """栏目图形记号（几何图形，互异）。(x,y)=左上角，size=整体边长。"""
    s = size
    if kind == "bars":      # 三根阶梯竖条（平台动态）
        w = s // 5
        return "".join(
            f'<rect x="{x + i * (w + 2)}" y="{y + s - h}" width="{w}" height="{h}" rx="{w//2}" fill="{color}"/>'
            for i, h in enumerate((s * 0.45, s * 0.7, s)))
    if kind == "quote":     # 引号圆点（会员故事）
        r = s // 4
        return (f'<circle cx="{x + r + 2}" cy="{y + s//2 - r}" r="{r}" fill="{color}"/>'
                f'<circle cx="{x + 3*r + 6}" cy="{y + s//2 - r}" r="{r}" fill="{color}"/>'
                f'<rect x="{x + 2}" y="{y + s//2 + 2}" width="{s - 4}" height="{r}" rx="{r//2}" fill="{color}"/>')
    if kind == "calendar":  # 日历方块（活动预告）
        return (f'<rect x="{x}" y="{y + s*0.2}" width="{s}" height="{s*0.8}" rx="3" fill="none" '
                f'stroke="{color}" stroke-width="{max(2, s//12)}"/>'
                f'<line x1="{x}" y1="{y + s*0.42}" x2="{x + s}" y2="{y + s*0.42}" '
                f'stroke="{color}" stroke-width="{max(2, s//12)}"/>'
                f'<line x1="{x + s*0.3}" y1="{y}" x2="{x + s*0.3}" y2="{y + s*0.28}" stroke="{color}" '
                f'stroke-width="{max(2, s//12)}"/>'
                f'<line x1="{x + s*0.7}" y1="{y}" x2="{x + s*0.7}" y2="{y + s*0.28}" stroke="{color}" '
                f'stroke-width="{max(2, s//12)}"/>')
    if kind == "arrow":     # 箭头行进（资源快讯）
        m = max(2, s // 12)
        return (f'<path d="M {x} {y + s/2} H {x + s*0.72} M {x + s*0.45} {y + s*0.18} '
                f'L {x + s*0.78} {y + s/2} L {x + s*0.45} {y + s*0.82}" fill="none" '
                f'stroke="{color}" stroke-width="{m}" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "waves":     # 声波（创始人播客）
        w = max(2, s // 9)
        hs = (0.35, 0.62, 1.0, 0.62, 0.35)
        return "".join(
            f'<rect x="{x + i * (w + 3)}" y="{y + s - s * h}" width="{w}" height="{s * h}" '
            f'rx="{w/2}" fill="{color}"/>' for i, h in enumerate(hs))
    raise ValueError(kind)

def chip(col: dict, x, y, scale=1.0, light_bg=False):
    """栏目徽标：记号 + 栏目名（首图用全名）。"""
    s = 18 * scale
    name_size = 16 * scale
    txt_color = PALETTE["paper"] if light_bg else col["color"]
    icon_color = PALETTE["cream"] if light_bg else col["color"]
    inner = motif(col["motif"], x, y + (name_size - s) / 2 * 0.4, s, icon_color)
    return inner + text(x + s + 8, y + name_size, col["name"], name_size, txt_color, 700)

def brand_mark(x, y, light_bg=False, anchor="start", scale=1.0):
    c = PALETTE["paper"] if light_bg else PALETTE["navy"]
    return (text(x, y, LABEL, 14 * scale, c, 500, anchor)
            + f'<rect x="{x if anchor=="start" else x - 46*scale}" y="{y + 6*scale}" width="{46*scale}" height="{3*scale}" fill="{PALETTE["accent"]}"/>')

# ------------------------------------------------------------ 校验（拒绝式，不裁切）
def validate_hero_title(title: str) -> str:
    if len(title) > HERO_TITLE_MAX:
        raise ValueError(f"hero title too long: {len(title)} > {HERO_TITLE_MAX}")
    return title

def validate_secondary_name(name: str) -> str:
    if len(name) > SECONDARY_NAME_MAX:
        raise ValueError(f"secondary name too long: {len(name)} > {SECONDARY_NAME_MAX}")
    return name

def hero(col: dict, layout: str, title: str | None = None) -> str:
    title = validate_hero_title(title if title is not None else SAMPLE_TITLES[col["key"]])
    parts = []
    if layout == "left-text-right-image":
        ix, iw = 560, HERO_W - 560          # 右侧图区 340×383 全高
        parts.append(f'<rect width="{HERO_W}" height="{HERO_H}" fill="{PALETTE["paper"]}"/>')
        parts.append(image_mask(f"hero-{col['key']}-left", ix, 0, iw, HERO_H))
        parts.append(f'<rect x="{ix}" y="0" width="{iw}" height="{HERO_H}" fill="none"/>')
        # 顶部色带（栏目色）
        parts.append(f'<rect x="0" y="0" width="{ix}" height="10" fill="{col["color"]}"/>')
        parts.append(chip(col, 44, 52))
        lines = wrap(title, 9)
        ty = 190
        for ln in lines:
            parts.append(text(44, ty, ln, 36, PALETTE["navy"], 700))
            ty += 46
        parts.append(f'<rect x="44" y="{ty - 20}" width="52" height="4" fill="{PALETTE["accent"]}"/>')
        parts.append(text(44, ty + 26, "示例标题占位 · 每周资讯（虚构）", 16, PALETTE["ink"], 400, opacity=0.75))
        parts.append(brand_mark(44, HERO_H - 28))
    else:  # centered 居中版式：整幅图区蒙版 + 深色遮罩 + 居中文字
        parts.append(image_mask(f"hero-{col['key']}-center", 0, 0, HERO_W, HERO_H))
        parts.append(f'<rect width="{HERO_W}" height="{HERO_H}" fill="{PALETTE["navy_deep"]}" opacity="0.72"/>')
        parts.append(chip(col, HERO_W // 2 - 62, 84, light_bg=True))
        lines = wrap(title, 16)
        ty = HERO_H // 2 + 10
        for ln in lines:
            parts.append(text(HERO_W // 2, ty, ln, 40, PALETTE["paper"], 700, "middle"))
            ty += 50
        ty += 6
        parts.append(f'<rect x="{HERO_W//2 - 30}" y="{ty}" width="60" height="4" fill="{PALETTE["accent"]}"/>')
        parts.append(brand_mark(HERO_W // 2, HERO_H - 30, light_bg=True, anchor="middle"))
    return svg_open(HERO_W, HERO_H, f"首图 {col['name']} {layout} 900x383") + "".join(parts) + "</svg>\n"

def secondary(col: dict, name: str | None = None) -> str:
    name = validate_secondary_name(name if name is not None else col["short"])
    parts = [
        f'<rect width="{SECONDARY_W}" height="{SECONDARY_H}" rx="28" fill="{col["color"]}"/>',
        motif(col["motif"], SECONDARY_W // 2 - 30, 52, 60, PALETTE["cream"]),
        text(SECONDARY_W // 2, 168, name, 34, PALETTE["paper"], 700, "middle"),
    ]
    return svg_open(SECONDARY_W, SECONDARY_H, f"次图 {col['name']} 200x200") + "".join(parts) + "</svg>\n"

def divider() -> str:
    cx = DIVIDER_W // 2
    parts = [
        f'<rect width="{DIVIDER_W}" height="{DIVIDER_H}" fill="{PALETTE["paper"]}"/>',
        f'<line x1="{cx-210}" y1="{DIVIDER_H//2}" x2="{cx-28}" y2="{DIVIDER_H//2}" stroke="{PALETTE["cream_dark"]}" stroke-width="2"/>',
        f'<line x1="{cx+28}" y1="{DIVIDER_H//2}" x2="{cx+210}" y2="{DIVIDER_H//2}" stroke="{PALETTE["cream_dark"]}" stroke-width="2"/>',
        f'<rect x="{cx-9}" y="{DIVIDER_H//2-9}" width="18" height="18" transform="rotate(45 {cx} {DIVIDER_H//2})" fill="{PALETTE["accent"]}"/>',
        text(cx, DIVIDER_H // 2 - 22, LABEL, 13, PALETTE["cream_dark"], 500, "middle", 4),
    ]
    return svg_open(DIVIDER_W, DIVIDER_H, "分隔条 1080x120") + "".join(parts) + "</svg>\n"

def subheading() -> str:
    parts = [
        f'<rect width="1080" height="96" fill="{PALETTE["paper"]}"/>',
        f'<rect x="40" y="18" width="8" height="60" rx="2" fill="{PALETTE["accent"]}"/>',
        text(72, 60, "小标题条 · 章节标题占位", 30, PALETTE["navy"], 700),
        f'<line x1="72" y1="82" x2="1040" y2="82" stroke="{PALETTE["line"]}" stroke-width="1"/>',
    ]
    return svg_open(1080, 96, "小标题条 1080x96") + "".join(parts) + "</svg>\n"

def quote_block(idx: int = 0) -> str:
    q = SAMPLE_QUOTES[idx]
    parts = [
        f'<rect width="1080" height="360" fill="{PALETTE["paper"]}"/>',
        f'<rect x="0" y="0" width="8" height="360" fill="{PALETTE["cream"]}"/>',
        text(64, 120, "“", 110, PALETTE["accent"], 700),
        f'<rect x="150" y="96" width="860" height="168" rx="12" fill="{PALETTE["cream"]}" opacity="0.35"/>',
        text(190, 170, q["text"], 28, PALETTE["navy"], 500),
        text(190, 234, f'—— {q["by"]}', 20, PALETTE["ink"], 400, opacity=0.8),
    ]
    return svg_open(1080, 360, "引用块 1080x360") + "".join(parts) + "</svg>\n"

def datacard_number_size(number: str, base: int = 96, max_w: int = 560, ratio: float = 0.62) -> int:
    """大数字自适应缩字：位数变长字号按宽度收敛（不裁切）。"""
    return min(base, int(max_w / (ratio * len(number))))

def datacard(number: str | None = None) -> str:
    """数据卡片（大数字 + 说明）。number 变长时字号自适应缩字（不裁切）。"""
    d = SAMPLE_DATA[0] if number is None else {"number": number, "caption": SAMPLE_DATA[0]["caption"]}
    size = datacard_number_size(d["number"])
    parts = [
        f'<rect width="1080" height="480" fill="{PALETTE["paper"]}"/>',
        f'<rect x="0" y="0" width="1080" height="10" fill="{PALETTE["navy"]}"/>',
        text(70, 110, "数据卡片", 18, PALETTE["cream_dark"], 500, spacing=6),
        text(70, 260, d["number"], size, PALETTE["accent"], 700),
        f'<rect x="74" y="300" width="120" height="6" fill="{PALETTE["accent"]}"/>',
        text(70, 372, d["caption"], 24, PALETTE["ink"], 400),
        text(70, 420, "说明文字占位：口径与统计周期在此注明（虚构）", 16, PALETTE["ink"], 400, opacity=0.6),
    ]
    return svg_open(1080, 480, "数据卡片 1080x480") + "".join(parts) + "</svg>\n"

def steps(n: int) -> str:
    assert n in STEP_VARIANTS
    names = SAMPLE_STEPS[n]
    W, H = 1080, 560
    x0, x1 = 100, W - 100
    cy = 240
    gap = (x1 - x0) / (n - 1) if n > 1 else 0
    parts = [
        f'<rect width="{W}" height="{H}" fill="{PALETTE["paper"]}"/>',
        f'<rect x="0" y="0" width="{W}" height="10" fill="{PALETTE["navy"]}"/>',
        text(100, 110, f"步骤图 · {n} 步流程占位", 20, PALETTE["cream_dark"], 500, spacing=4),
        f'<line x1="{x0}" y1="{cy}" x2="{x1}" y2="{cy}" stroke="{PALETTE["line"]}" stroke-width="4"/>',
    ]
    for i, name in enumerate(names):
        cx = x0 + i * gap
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="44" fill="{PALETTE["navy"]}"/>')
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{PALETTE["accent"]}" stroke-width="3"/>')
        parts.append(text(cx, cy + 10, str(i + 1), 28, PALETTE["paper"], 700, "middle"))
        parts.append(text(cx, cy + 92, name, 22, PALETTE["navy"], 700, "middle"))
        parts.append(text(cx, cy + 126, "步骤说明占位", 14, PALETTE["ink"], 400, "middle", opacity=0.6))
    parts.append(text(W // 2, H - 40, "每步可替换为实际动作名称（虚构示例）", 14, PALETTE["cream_dark"], 400, "middle"))
    return svg_open(W, H, f"步骤图 {n} 步 1080x560") + "".join(parts) + "</svg>\n"

def cta() -> str:
    parts = [
        f'<rect width="{CTA_W}" height="{CTA_H}" fill="{PALETTE["navy"]}"/>',
        f'<rect x="0" y="0" width="{CTA_W}" height="8" fill="{PALETTE["accent"]}"/>',
        text(90, 130, "每周三篇行业资讯", 20, PALETTE["cream"], 500, spacing=6),
    ]
    ty = 240
    for ln in CTA_TEXT.split("\n"):
        parts.append(text(90, ty, ln, 40, PALETTE["paper"], 700))
        ty += 58
    parts.append(f'<rect x="90" y="{ty - 10}" width="180" height="52" rx="26" fill="{PALETTE["accent"]}"/>')
    parts.append(text(180, ty + 26, "扫码关注", 22, PALETTE["paper"], 700, "middle"))
    # 二维码占位框（非真实码）
    qx, qy, qs = 760, 160, 260
    parts.append(
        f'<rect x="{qx}" y="{qy}" width="{qs}" height="{qs}" rx="16" fill="{PALETTE["paper"]}"/>'
        f'<rect x="{qx+14}" y="{qy+14}" width="{qs-28}" height="{qs-28}" rx="10" fill="none" '
        f'stroke="{PALETTE["cream_dark"]}" stroke-width="2" stroke-dasharray="10 8"/>'
        f'<rect x="{qx+64}" y="{qy+64}" width="{qs-128}" height="{qs-128}" fill="{PALETTE["navy"]}" opacity="0.08"/>'
        + text(qx + qs / 2, qy + qs / 2 + 6, "QR", 40, PALETTE["cream_dark"], 700, "middle")
        + text(qx + qs / 2, qy + qs + 36, QR_NOTE, 18, PALETTE["cream"], 500, "middle"))
    parts.append(brand_mark(90, CTA_H - 60, light_bg=True))
    return svg_open(CTA_W, CTA_H, "结尾关注引导卡 1080x600") + "".join(parts) + "</svg>\n"

# ------------------------------------------------------------ 发射
def emit_all() -> dict:
    out = {}
    for col in COLUMNS:
        for layout in HERO_LAYOUTS:
            name = f"hero-{col['key']}-{layout}-900x383-v1.svg"
            (TPL / name).write_text(hero(col, layout), encoding="utf-8")
            out[name] = (HERO_W, HERO_H)
        name = f"secondary-{col['key']}-200x200-v1.svg"
        (TPL / name).write_text(secondary(col), encoding="utf-8")
        out[name] = (SECONDARY_W, SECONDARY_H)
    comps = {
        "divider-1080x120-v1.svg": (divider(), DIVIDER_W, DIVIDER_H),
        "subheading-1080x96-v1.svg": (subheading(), 1080, 96),
        "quote-1080x360-v1.svg": (quote_block(), 1080, 360),
        "datacard-1080x480-v1.svg": (datacard(), 1080, 480),
        "cta-1080x600-v1.svg": (cta(), CTA_W, CTA_H),
    }
    for n in STEP_VARIANTS:
        comps[f"steps-{n}-1080x560-v1.svg"] = (steps(n), 1080, 560)
    for name, (body, w, h) in comps.items():
        (TPL / name).write_text(body, encoding="utf-8")
        out[name] = (w, h)
    return out

if __name__ == "__main__":
    files = emit_all()
    print(f"emitted {len(files)} templates -> {TPL}")
    for k in sorted(files):
        print(" ", k)
