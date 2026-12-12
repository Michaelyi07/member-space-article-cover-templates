# Article Cover & In-Article Image Templates — Member Space Platform

图文文章封面与配图模板包：首图 / 次图 / 6 类文内配图组件 / 3 套虚构示例 / 1 页套用说明。
为每周发布资讯的运营人员设计，全部文字为可编辑图层，图片区为蒙版占位，替换图片不变形。

## Contents

```
content.py      内容单一正源（色板/栏目/文案/规格，虚构占位内容）
build.py        内容模型 → SVG 模板发射器
templates/      23 个 SVG 模板（首图 10 = 5 栏目 × 2 版式；次图 5；组件 8）
samples/        3 套虚构示例成品（每套 首图1 + 次图1 + 文内图3；PNG 像素精确尺寸）
docs/           usage_guide.pdf（1 页套用说明：换标题/换图/选栏目/导出设置）
tools/          svg_render.py（SVG→PNG 渲染）、verify_gates.py（7 道机械闸）、
                make_samples.py（示例生成）、swap_evidence.py（蒙版换图证据）、
                make_guide.py（说明 PDF 生成）、check_manifest.py（合规自扫）
tests/          pytest 测试 26 项（纯标准库断言）
assets/fonts/   Noto Sans SC 400/500/700 子集（按交付字符集，SIL OFL 1.1 可商用）
evidence/       闸门日志 / pytest 原始输出 / 蒙版换图截图与环境记录
```

## 模板规格（对应验收标准）

| 验收标准 | 交付 | 验证 |
|---|---|---|
| AC1 首图 900×383 × 5 栏目变体；次图 200×200 × 5 栏目变体 | `templates/hero-<栏目>-<版式>-900x383-v1.svg` ×10（5 个栏目变体 × 左文右图/居中两版式，AC1 的「5 个栏目变体」即按栏目计）；`secondary-<栏目>-200x200-v1.svg` ×5 | `pytest tests/ -v`（TestG1Variants） |
| AC2 文内组件 6 类 | divider 1080×120 / subheading 1080×96 / quote 1080×360 / datacard 1080×480 / steps 3·4·5 1080×560 / cta 1080×600（二维码占位框） | TestG2Components |
| AC3 3 套虚构示例（每套 首图+次图+≥3 文内图） | `samples/set-{1,2,3}/`，覆盖 平台动态/会员故事/创始人播客 与 3/4/5 步 | TestG3Samples |
| AC4 图片区替换任意宽高比不变形 | clipPath 蒙版 + `preserveAspectRatio="xMidYMid slice"` cover-fit；1:1/3:4/16:9 换源实测 bbox 不变 + 截图 | TestG4MaskSwap + `evidence/swap/` |

边界校验：标题 >16 字 / 次图栏目名 >4 字在构建层拒绝（不裁切）；数据卡大数字按位数自动缩字。

## Run

```bash
# 1. 重建全部模板（Python 3.11+，无第三方依赖）
python build.py

# 2. 生成 3 套示例（调用 Edge headless 渲染 PNG）
python tools/make_samples.py

# 3. 蒙版换图证据（1:1 / 3:4 / 16:9；依赖 Pillow）
python tools/swap_evidence.py

# 4. 机械闸 G1–G7（纯标准库）
python tools/verify_gates.py

# 5. 测试（pytest.ini 已配 pythonpath=.）
python -m pytest tests/ -v

# 6. 单图渲染 PNG（scale=2 更清晰）
python tools/svg_render.py --svg templates/hero-platform_news-centered-900x383-v1.svg --out out.png --scale 2

# 7. 重新生成 1 页套用说明 PDF（依赖 pypdf 校验页数）
python tools/make_guide.py
```

## 品牌规范

- 主色 `#1F2A44` / 辅色 `#E8DCC8` / 强调色 `#E4572E`（`content.py` 逐字断言）。
- 字体 Noto Sans SC（可商用开源中文黑体，SIL Open Font License 1.1）；
  `assets/fonts/` 提供按交付字符集子集化的 400/500/700 三档，SVG 按字体族名引用，
  安装全量字体或使用子集均可正常显示与编辑。
- 5 栏目：平台动态 / 会员故事 / 活动预告 / 资源快讯 / 创始人播客，各有标识色与图形记号。
  次图栏目名受「不超过 4 字」约束，「创始人播客」在次图使用简称「播客」（首图仍用全名）。

## 边界与声明

- 全部文案为虚构占位内容；无真实个人/企业信息；不含客户名称。
- 二维码为占位框（非真实码），上线前自行替换。
- 无第三方 SDK、无网络请求、无遥测；纯 SVG + Python 标准库构建。
- 对接点：模板可直接嵌入微信图文编辑器 / 小程序 / 官网 CMS；若需程序化生成，
  复用 `build.py` 的发射函数（`hero()/secondary()/divider()/...`）。
