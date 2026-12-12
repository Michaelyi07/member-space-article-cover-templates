# -*- coding: utf-8 -*-
"""make_samples.py — 生成 3 套虚构内容示例成品（PNG 导出）。

每套 = 首图 1 + 次图 1 + 文内配图 ≥3；三套覆盖不同栏目与不同步骤数：
  set-1 平台动态（左文右图）   + 引用块 / 数据卡片 / 分隔条
  set-2 会员故事（居中）       + 小标题条 / 步骤图 4 步 / 引用块
  set-3 创始人播客（左文右图） + 数据卡片 96% / 步骤图 5 步 / 分隔条
全部文案虚构（见 content.py）；渲染走 tools/svg_render.py（Edge headless）。
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import build
from content import COLUMNS

ROOT = Path(__file__).resolve().parent.parent
RENDER = Path(__file__).resolve().parent / "svg_render.py"

COLS = {c["key"]: c for c in COLUMNS}

SETS = [
    ("set-1", "platform_news", "left-text-right-image", [
        ("quote", lambda: build.quote_block(0), "quote-1080x360-v1"),
        ("datacard", lambda: build.datacard("128"), "datacard-1080x480-v1"),
        ("divider", lambda: build.divider(), "divider-1080x120-v1"),
    ]),
    ("set-2", "member_stories", "centered", [
        ("subheading", lambda: build.subheading(), "subheading-1080x96-v1"),
        ("steps-4", lambda: build.steps(4), "steps-4-1080x560-v1"),
        ("quote", lambda: build.quote_block(1), "quote-1080x360-v1"),
    ]),
    ("set-3", "founder_podcast", "left-text-right-image", [
        ("datacard", lambda: build.datacard("96%"), "datacard-1080x480-v1"),
        ("steps-5", lambda: build.steps(5), "steps-5-1080x560-v1"),
        ("divider", lambda: build.divider(), "divider-1080x120-v1"),
    ]),
]


def render(svg_path: Path, out_png: Path) -> None:
    r = subprocess.run([sys.executable, str(RENDER), "--svg", str(svg_path),
                        "--out", str(out_png), "--scale", "1"],
                       capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        raise SystemExit(f"ABORT: render failed for {svg_path}\n{r.stdout}\n{r.stderr}")


def main() -> None:
    manifest = {}
    for set_name, col_key, layout, articles in SETS:
        col = COLS[col_key]
        sdir = ROOT / "samples" / set_name
        src = sdir / "src"
        src.mkdir(parents=True, exist_ok=True)
        files = []

        def emit(svg_text: str, stem: str) -> str:
            svg_path = src / f"{stem}.svg"
            svg_path.write_text(svg_text, encoding="utf-8")
            png_name = f"{stem}.png"
            render(svg_path, sdir / png_name)
            files.append(png_name)
            return png_name

        emit(build.hero(col, layout), f"hero-{col_key}-{layout}-900x383-v1")
        emit(build.secondary(col), f"secondary-{col_key}-200x200-v1")
        for _, fn, stem in articles:
            emit(fn(), stem)
        manifest[set_name] = {
            "column": col["name"], "hero_layout": layout,
            "png_files": files, "all_copy_fictional": True,
        }
    out = ROOT / "samples" / "manifest.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"manifest -> {out}")


if __name__ == "__main__":
    main()
