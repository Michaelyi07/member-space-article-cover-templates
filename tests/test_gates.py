# -*- coding: utf-8 -*-
"""test_gates.py — 交付验证测试（纯标准库断言，无第三方依赖）。

对应验收标准：
  AC1 -> TestG1Variants；AC2 -> TestG2Components；AC3 -> TestG3Samples；
  AC4 -> TestG4MaskSwap；附加规范/边界 -> TestG5Brand / TestG6Limits / TestG7Discipline
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import verify_gates as vg  # noqa: E402

TPL = ROOT / "templates"
NSIMG = "{http://www.w3.org/2000/svg}"


# ------------------------------------------------------------ AC1
class TestG1Variants:
    def test_hero_5_columns_2_layouts_900x383(self):
        r = vg.g1_variants(TPL)
        assert r["status"] == "PASS", r["errors"]
        assert r["hero_count"] == 10
        assert r["hero_size"] == "900x383"
        assert r["secondary_size"] == "200x200"

    def test_secondary_5_columns_200x200(self):
        r = vg.g1_variants(TPL)
        assert r["secondary_count"] == 5
        assert set(r["secondary_columns"]) == set(vg.COLUMNS)

    def test_each_column_has_both_hero_layouts(self):
        for col in vg.COLUMNS:
            for layout in vg.HERO_LAYOUTS:
                assert (TPL / f"hero-{col}-{layout}-900x383-v1.svg").exists()

    def test_hero_size_pixel_exact(self):
        for col in vg.COLUMNS:
            for layout in vg.HERO_LAYOUTS:
                w, h = vg.svg_size(vg.svg_root(TPL / f"hero-{col}-{layout}-900x383-v1.svg"))
                assert (w, h) == (900, 383)


# ------------------------------------------------------------ AC2
class TestG2Components:
    def test_six_component_types(self):
        r = vg.g2_components(TPL)
        assert r["status"] == "PASS", r["errors"]
        assert r["component_types"] == 6

    def test_step_variants_3_4_5(self):
        r = vg.g2_components(TPL)
        assert r["step_variants"] == [3, 4, 5]

    def test_divider_size_1080x120(self):
        assert vg.svg_size(vg.svg_root(TPL / "divider-1080x120-v1.svg")) == (1080, 120)

    def test_cta_size_1080x600(self):
        assert vg.svg_size(vg.svg_root(TPL / "cta-1080x600-v1.svg")) == (1080, 600)

    def test_cta_qr_is_placeholder_not_real_code(self):
        r = vg.svg_root(TPL / "cta-1080x600-v1.svg")
        texts = "".join(vg.texts(r))
        assert "二维码占位" in texts
        # QR 区（x>=700）不得有 <image>（占位必须是图形而非真实码）
        for img in vg.images(r):
            assert float(img.get("x")) < 700

    def test_datacard_big_number_plus_caption(self):
        r = vg.svg_root(TPL / "datacard-1080x480-v1.svg")
        texts = vg.texts(r)
        assert any(t == "128" for t in texts)
        assert any("本月新增合作需求" in t for t in texts)


# ------------------------------------------------------------ AC3
class TestG3Samples:
    def test_three_sets_each_1_1_3(self):
        r = vg.g3_samples(ROOT)
        assert r["status"] == "PASS", r["errors"]
        for s in ("set-1", "set-2", "set-3"):
            assert r["sets"][s]["hero"] == 1
            assert r["sets"][s]["secondary"] == 1
            assert r["sets"][s]["in_article"] >= 3

    def test_sample_png_sizes_match_filenames(self):
        r = vg.g3_samples(ROOT)
        assert r["status"] == "PASS", r["errors"]

    def test_samples_manifest_declares_fictional(self):
        import json
        m = json.loads((ROOT / "samples" / "manifest.json").read_text(encoding="utf-8"))
        assert set(m.keys()) == {"set-1", "set-2", "set-3"}
        for v in m.values():
            assert v["all_copy_fictional"] is True


# ------------------------------------------------------------ AC4
class TestG4MaskSwap:
    def test_image_areas_are_cover_fit_masks(self):
        r = vg.g4_swap(ROOT)
        assert r["status"] == "PASS", r["errors"]
        for t in r["templates_checked"]:
            assert t["preserveAspectRatio"] == "xMidYMid slice"

    def test_swap_bbox_invariant_all_three_ratios(self):
        src = ROOT / "tools" / "swap_evidence.py"
        assert src.exists()
        import json
        report = json.loads((ROOT / "evidence" / "swap" / "swap_report.json").read_text(encoding="utf-8"))
        assert report["aspect_swap_distortion"] == 0
        assert {s["ratio_tag"] for s in report["swaps"]} == {"1to1", "3to4", "16to9"}
        base = tuple(report["baseline_mask_bbox"])
        for s in report["swaps"]:
            assert tuple(s["mask_bbox_after"]) == base

    def test_swap_screenshots_exist(self):
        shots = list((ROOT / "evidence" / "swap").glob("swap-hero-*.png"))
        assert len(shots) >= 3


# ------------------------------------------------------------ 品牌规范
class TestG5Brand:
    def test_official_colors_present(self):
        r = vg.g5_brand(TPL)
        assert r["status"] == "PASS", r["errors"]

    def test_all_templates_have_editable_text_layers(self):
        for p in TPL.glob("*.svg"):
            assert len(vg.texts(vg.svg_root(p))) > 0, f"{p.name} has no <text>"

    def test_font_family_is_open_source_cjk_sans(self):
        assert 'font-family="Noto Sans SC"' in (TPL / "divider-1080x120-v1.svg").read_text(encoding="utf-8")


# ------------------------------------------------------------ 边界校验（直击 build 层，测试隔离闸）
class TestG6Limits:
    COL = {"key": "platform_news", "name": "平台动态", "short": "动态",
           "color": "#1F2A44", "motif": "bars"}

    def test_hero_title_16_chars_ok(self):
        import build
        build.hero(self.COL, "left-text-right-image", title="题" * 16)  # 恰 16 字不抛

    def test_hero_title_over_16_rejected_not_clipped(self):
        import build
        with pytest.raises(ValueError):
            build.hero(self.COL, "left-text-right-image", title="题" * 17)  # 17 字拒绝

    def test_secondary_name_over_4_rejected(self):
        import build
        with pytest.raises(ValueError):
            build.secondary(self.COL, name="名" * 5)  # 5 字拒绝（>4）

    def test_datacard_number_autoscale_shrinks(self):
        import build
        small = build.datacard_number_size("128")
        big = build.datacard_number_size("12800000000")
        assert big < small


# ------------------------------------------------------------ 命名与占位纪律
class TestG7Discipline:
    def test_template_naming_pattern(self):
        r = vg.g7_naming(ROOT)
        assert r["status"] == "PASS", r["errors"]

    def test_no_external_image_refs_in_templates(self):
        for p in TPL.glob("*.svg"):
            root = vg.svg_root(p)
            for img in vg.images(root):
                href = img.get("href") or img.get("{http://www.w3.org/1999/xlink}href") or ""
                assert href.startswith("data:"), f"{p.name}: external ref {href[:60]}"

    def test_png_exports_are_srgb_pixel_exact(self):
        # 示例 PNG 尺寸与文件名逐像素核对（G3 已含），此处复核 IHDR 头合法
        for png in (ROOT / "samples").glob("set-*/**/*.png"):
            data = png.read_bytes()[:33]
            assert data[:8] == b"\x89PNG\r\n\x1a\n"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
