# -*- coding: utf-8 -*-
"""make_guide.py — 生成 1 页《套用说明》PDF（docs/usage_guide.pdf）。

内容：如何换标题 / 如何换图 / 如何选栏目变体 / 导出设置。
管线：HTML（A4 单页，品牌色排版）→ Edge headless --print-to-pdf。
产出校验：PDF 页数 == 1（pypdf，装在交付 venv）。
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
OUT_HTML = ROOT / "docs" / "usage_guide.html"
OUT_PDF = ROOT / "docs" / "usage_guide.pdf"

HTML = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<style>
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #fff; }
body { width: 210mm; font-family: "Noto Sans SC", sans-serif; color: #2B2B2B; }
.page { padding: 12mm 14mm; }
.header { background: #1F2A44; color: #fff; padding: 7mm 8mm; border-top: 3mm solid #E4572E; }
.header h1 { margin: 0; font-size: 20pt; font-weight: 700; }
.header p { margin: 2mm 0 0; font-size: 9pt; color: #E8DCC8; }
h2 { font-size: 12pt; color: #1F2A44; border-left: 3mm solid #E4572E; padding-left: 3mm; margin: 5mm 0 2mm; }
p, li { font-size: 9pt; line-height: 1.55; margin: 1mm 0; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0; }
th, td { border: 0.3mm solid #D8D2C4; font-size: 8.5pt; padding: 1.4mm 2mm; text-align: left; }
th { background: #EFEAE0; color: #1F2A44; }
code { font-size: 8.5pt; background: #EFEAE0; padding: 0 1.5mm; border-radius: 1mm; }
.two { display: flex; gap: 6mm; }
.two > div { flex: 1; }
.foot { margin-top: 5mm; padding-top: 2.5mm; border-top: 0.3mm solid #D8D2C4;
        font-size: 7.5pt; color: #8A7B5C; display: flex; justify-content: space-between; }
</style></head><body><div class="page">
<div class="header">
  <h1>图文文章封面与配图模板 · 套用说明</h1>
  <p>会员空间平台 · 每周资讯发布用模板包｜首图 / 次图 / 6 类文内配图组件｜占位品牌「会员空间平台」</p>
</div>

<h2>一、模板清单</h2>
<table>
<tr><th>类别</th><th>文件（templates/）</th><th>规格</th></tr>
<tr><td>首图（2 版式 × 5 栏目）</td><td><code>hero-&lt;栏目&gt;-&lt;版式&gt;-900x383-v1.svg</code></td><td>900×383 px；标题区 ≤ 16 字</td></tr>
<tr><td>次图（5 栏目）</td><td><code>secondary-&lt;栏目&gt;-200x200-v1.svg</code></td><td>200×200 px；图标 + ≤ 4 字栏目名</td></tr>
<tr><td>分隔条</td><td><code>divider-1080x120-v1.svg</code></td><td>1080×120 px</td></tr>
<tr><td>小标题条</td><td><code>subheading-1080x96-v1.svg</code></td><td>1080×96 px</td></tr>
<tr><td>引用块</td><td><code>quote-1080x360-v1.svg</code></td><td>1080×360 px</td></tr>
<tr><td>数据卡片</td><td><code>datacard-1080x480-v1.svg</code></td><td>1080×480 px；大数字自动缩字</td></tr>
<tr><td>步骤图</td><td><code>steps-{3,4,5}-1080x560-v1.svg</code></td><td>3 / 4 / 5 步三种</td></tr>
<tr><td>结尾关注引导卡</td><td><code>cta-1080x600-v1.svg</code></td><td>1080×600 px；二维码为占位框</td></tr>
</table>

<div class="two"><div>
<h2>二、如何换标题</h2>
<p>用任意文本编辑器或矢量软件打开 SVG，首图的标题是一行 <code>&lt;text&gt;</code> 可编辑文字，直接改 <code>&gt;…&lt;/text&gt;</code> 之间的文字即可。标题区不超过 <b>16 个字</b>（超长会被校验拒绝，不会裁切）；左文右图版式每行最多 9 字自动折行，居中版式单行排。改完保存，重新导出。</p>
<h2>三、如何换图</h2>
<p>找到 <code>&lt;image</code> 元素，把 <code>href</code>（和 <code>xlink:href</code>）的 data URI 换成你的图片链接或新 data URI。<b>任意宽高比都不会变形</b>：图片区是蒙版框（<code>clipPath</code> 锁定边界）+ cover-fit 裁切（<code>preserveAspectRatio="xMidYMid slice"</code>），多余部分居中裁掉、绝不拉伸。</p>
</div><div>
<h2>四、如何选栏目变体</h2>
<table>
<tr><th>栏目</th><th>标识色</th><th>图形记号</th><th>次图简称</th></tr>
<tr><td>平台动态</td><td>#1F2A44 主色</td><td>阶梯竖条</td><td>动态</td></tr>
<tr><td>会员故事</td><td>#B23A1D 深强调</td><td>引号圆点</td><td>故事</td></tr>
<tr><td>活动预告</td><td>#3E4C6E 减淡主色</td><td>日历方块</td><td>活动</td></tr>
<tr><td>资源快讯</td><td>#8A7B5C 辅色加深</td><td>箭头行进</td><td>快讯</td></tr>
<tr><td>创始人播客</td><td>#141C30 加深主色</td><td>声波</td><td>播客</td></tr>
</table>
<p>按文章所属栏目选择对应文件名中的 <code>&lt;栏目&gt;</code> 即可；首图与次图都有全套栏目变体。</p>
<h2>五、导出设置</h2>
<p>· PNG 导出：sRGB 色彩空间，尺寸与文件名逐一对应（如 900×383 / 200×200 / 1080×120 / 1080×600），不要缩放。</p>
<p>· 自带渲染脚本：<code>python tools/svg_render.py --svg templates/…svg --out out.png --scale 2</code>（scale=2 输出 2 倍像素，更清晰）。</p>
<p>· 运营不想改代码：把 SVG 拖进 Figma / 即时设计，文字与图片区均为图层，改完按上述尺寸导出 PNG。</p>
</div></div>

<div class="foot">
<span>字体：Noto Sans SC（SIL Open Font License 1.1，可商用），assets/fonts/ 内含按交付字符集子集化的 400/500/700 三档字重。</span>
<span>全部文案为虚构占位内容 · 二维码为占位框，请自行替换为真实二维码</span>
</div>
</div></body></html>
"""


def main() -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(HTML, encoding="utf-8")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from svg_render import find_browser
    browser = find_browser()
    cmd = [browser, "--headless", "--disable-gpu", "--no-first-run",
           "--no-pdf-header-footer",
           f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if not OUT_PDF.exists() or OUT_PDF.stat().st_size == 0:
        raise SystemExit(f"ABORT: print-to-pdf failed\n{r.stdout}\n{r.stderr}")
    from pypdf import PdfReader
    n = len(PdfReader(str(OUT_PDF)).pages)
    print(f"usage_guide.pdf pages={n} size={OUT_PDF.stat().st_size}")
    if n != 1:
        raise SystemExit(f"ABORT: guide must be 1 page, got {n}")


if __name__ == "__main__":
    main()
