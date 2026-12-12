# Verification Log — 图文文章封面与配图模板（验证记录）

> 环境：Windows 10 (19045) / Python 3.13.14 / pytest 9.2.0 / Microsoft Edge 159.0.4402.55（headless 渲染器）。
> 渲染管线：SVG → Edge headless 截图 → PNG（IHDR 尺寸校验，画布 × scale）。
> 所有输出为真实命令原始输出（路径已脱敏为 `<repo-root>`）。

## 1. 构建（真实命令）

```
$ python build.py
emitted 23 templates -> <repo-root>\templates
  cta-1080x600-v1.svg
  ...（23 行文件清单）
```

## 2. 机械闸 G1–G7（`python tools/verify_gates.py`）

```
[PASS] G1_ac1_variants        （首图 10=5栏目×2版式 900×383；次图 5 200×200）
[PASS] G2_ac2_components      （component_types==6；step_variants==[3,4,5]；QR 占位）
[PASS] G3_ac3_samples         （set-1/2/3 各 hero==1 secondary==1 in_article>=3）
[PASS] G4_ac4_mask_swap       （aspect_swap_distortion==0；1to1/3to4/16to9 截图齐）
[PASS] G5_brand_palette_font  （#1F2A44/#E8DCC8/#E4572E 在场；Noto Sans SC；全模板有可编辑 <text>）
[PASS] G6_length_limits       （标题>16 字拒绝；次图栏目名>4 字拒绝）
[PASS] G7_naming_qr_discipline（命名 <尺寸>-v<n>；QR 区无 <image>）
ALL_PASS
```
完整 JSON：`evidence/gates_run.json`、`evidence/gates_output.txt`。

## 3. 测试（真实命令与原始输出，见 `evidence/pytest_output.txt`）

```
$ python -m pytest tests/ -v
tests/test_gates.py::TestG1Variants::test_hero_5_columns_2_layouts_900x383 PASSED [  3%]
...（26 项逐行输出）
============================= 26 passed in 0.48s ==============================
```
测试隔离说明：26 项测试全部为纯标准库几何/结构断言；AC4 的换图不变形由
「蒙版框 bbox 数值不变 + preserveAspectRatio 恒为 xMidYMid slice」双重断言承载
（删掉 build.py 的 clipPath 或 slice 实现，TestG4MaskSwap 必红）。

## 4. 蒙版换图证据（AC4，`evidence/swap/`）

```
$ python tools/swap_evidence.py
baseline_mask_bbox: ["560","0","340","383"]   preserveAspectRatio: xMidYMid slice
swap 1to1 (400×400)   -> mask_bbox_after 不变  aspect_swap_distortion=0  swap-hero-1to1.png
swap 3to4 (600×800)   -> mask_bbox_after 不变  aspect_swap_distortion=0  swap-hero-3to4.png
swap 16to9 (1280×720) -> mask_bbox_after 不变  aspect_swap_distortion=0  swap-hero-16to9.png
```
替换源为 PIL 生成实图（data URI 嵌入），原始报告 `evidence/swap/swap_report.json`。

## 5. 示例成品（AC3，`python tools/make_samples.py`）

| 套 | 栏目 | 首图版式 | 文内图 |
|---|---|---|---|
| set-1 | 平台动态 | 左文右图 | 引用块 / 数据卡片 128 / 分隔条 |
| set-2 | 会员故事 | 居中 | 小标题条 / 步骤图 4 步 / 引用块 |
| set-3 | 创始人播客 | 左文右图 | 数据卡片 96% / 步骤图 5 步 / 分隔条 |
全部 PNG 像素尺寸与文件名逐一核对通过（G3/C4 双闸）。

## 6. 合规自扫（`python tools/check_manifest.py`）

```
RESULT: ALL PASS
```
（C1 计数与规格 / C2 AC 映射 / C3 零真实品牌名·零工单编号·零内部标识 / C4 示例核对 / C5 字体许可与体积闸）

## 7. 套用说明 PDF（`docs/usage_guide.pdf`）

```
$ python tools/make_guide.py
usage_guide.pdf pages=1 size=650689
```
（pypdf 校验页数 == 1；HTML 源一并入库 docs/usage_guide.html）

## 8. 字体子集（assets/fonts/）

Noto Sans SC 可变字体实例化（wght=400/500/700，fonttools varLib.instancer）后按交付
字符集（427 字符）pyftsubset 子集化：NotoSansSC-400/500/700.ttf 各约 167KB，< 2MB 体积闸。
字体族名不变（Noto Sans SC），可编辑性不受损；SIL OFL 1.1 允许再分发。
