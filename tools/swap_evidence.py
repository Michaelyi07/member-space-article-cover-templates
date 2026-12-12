# -*- coding: utf-8 -*-
"""swap_evidence.py — AC4 蒙版换图证据：1:1 / 3:4 / 16:9 三种宽高比源替换图片区。

机制：图片区 = clipPath 锁框 + <image preserveAspectRatio="xMidYMid slice">（cover-fit）。
替换源宽高比任意变化时，蒙版框 bbox 由 clipPath 锁定 → 版式不变形
（aspect_swap_distortion == 0，判定 = 蒙版框 bbox 数值不变）。

产出：
  evidence/swap/src/swap-hero-<ratio>.svg   换源后 SVG（PIL 生成实图 data URI）
  evidence/swap/swap-hero-<ratio>.png       渲染截图
证据记录：evidence/swap/swap_report.json
依赖：Pillow（生成不同宽高比的替换源图）；几何断言纯标准库。
"""
from __future__ import annotations

import base64
import io
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "templates" / "hero-platform_news-left-text-right-image-900x383-v1.svg"
OUT = ROOT / "evidence" / "swap"
RENDER = Path(__file__).resolve().parent / "svg_render.py"

SVGNS = "{http://www.w3.org/2000/svg}"

RATIOS = [
    ("1to1", (400, 400), (255, 179, 71)),
    ("3to4", (600, 800), (71, 133, 255)),
    ("16to9", (1280, 720), (107, 191, 89)),
]


def make_source_png(w: int, h: int, color: tuple) -> bytes:
    """生成替换源图（带比例标签的纯色块，无任何真实/外部素材）。"""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w, h), color)
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, w - 12, h - 12], outline=(255, 255, 255), width=6)
    label = f"ratio test {w}x{h}"
    d.text((24, 24), label, fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def mask_bbox(svg_path: Path) -> tuple:
    r = ET.fromstring(svg_path.read_text(encoding="utf-8"))
    clips = list(r.iter(f"{SVGNS}clipPath"))
    assert len(clips) == 1, f"expect 1 clipPath, got {len(clips)}"
    rect = clips[0].find(f"{SVGNS}rect")
    img = list(r.iter(f"{SVGNS}image"))
    assert len(img) == 1
    return (rect.get("x"), rect.get("y"), rect.get("width"), rect.get("height"),
            img[0].get("preserveAspectRatio"))


def main() -> None:
    (OUT / "src").mkdir(parents=True, exist_ok=True)
    baseline = mask_bbox(SRC)
    report = {"baseline_mask_bbox": baseline[:4], "preserveAspectRatio": baseline[4],
              "swaps": [], "aspect_swap_distortion": 0}
    for tag, (w, h), color in RATIOS:
        png_bytes = make_source_png(w, h, color)
        uri = "data:image/png;base64," + base64.b64encode(png_bytes).decode("ascii")
        svg = SRC.read_text(encoding="utf-8")
        # 替换 <image> 的 href / xlink:href 为新源（整段 data URI 替换）
        import re
        svg2 = re.sub(r'(xlink:href|href)="data:image/svg\+xml;base64,[^"]*"',
                      lambda m: f'{m.group(1)}="{uri}"', svg)
        out_svg = OUT / "src" / f"swap-hero-{tag}.svg"
        out_svg.write_text(svg2, encoding="utf-8")
        after = mask_bbox(out_svg)
        distortion = 0 if after[:4] == baseline[:4] and after[4] == "xMidYMid slice" else 1
        out_png = OUT / f"swap-hero-{tag}.png"
        r = subprocess.run([sys.executable, str(RENDER), "--svg", str(out_svg),
                            "--out", str(out_png), "--scale", "1"],
                           capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            raise SystemExit(f"ABORT: render failed {out_svg}\n{r.stdout}\n{r.stderr}")
        report["swaps"].append({
            "ratio_tag": tag, "source_size": [w, h],
            "mask_bbox_after": after[:4], "preserveAspectRatio": after[4],
            "aspect_swap_distortion": distortion,
            "screenshot": out_png.name,
        })
    ok = all(s["aspect_swap_distortion"] == 0 for s in report["swaps"])
    report["aspect_swap_distortion"] = 0 if ok else 1
    (OUT / "swap_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not ok:
        raise SystemExit("ABORT: swap distortion detected")


if __name__ == "__main__":
    main()
