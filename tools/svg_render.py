# -*- coding: utf-8 -*-
"""svg_render.py — SVG 转 PNG 渲染管线（Edge headless 截图）。

无 cairosvg/PIL 环境下的 SVG→PNG 通路：把 SVG 包进最小 HTML，用本机 Edge headless
截图导出位图。要点：
  1. 必须用独立临时 user-data-dir——复用系统 profile 会撞单例挂死（第 3 次调用起 hang）；
  2. --force-device-scale-factor 控制输出倍率（默认 2，文字清晰）；
  3. 渲染后读 PNG IHDR 校验尺寸 = 画布 × scale，不符即报错退出；
  4. 临时 profile 用完即删；
  5. 不 taskkill msedge.exe 全量杀——会误伤用户浏览器会话；独立 profile 下
     headless 进程随命令退出，残留仅当超时兜底杀（按 profile 参数精确匹配）。

用法：
  python tools/svg_render.py --svg <in.svg> --out <out.png> [--width 1560] [--height 1195] [--scale 2]
  （width/height 默认从 SVG 根元素 width/height 属性读取）
"""
from __future__ import annotations

import argparse
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

EDGE_CANDIDATES = [
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
]


def find_browser() -> str:
    for p in EDGE_CANDIDATES:
        if Path(p).exists():
            return p
    raise SystemExit("ABORT: 未找到 Edge/Chrome 可执行文件，请人工指定")


def svg_size(svg_path: Path) -> tuple[int, int]:
    root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
    w, h = root.get("width"), root.get("height")
    if not w or not h:
        vb = (root.get("viewBox") or "").replace(",", " ").split()
        if len(vb) == 4:
            return int(float(vb[2])), int(float(vb[3]))
        raise SystemExit("ABORT: SVG 无 width/height 也无 viewBox，请用 --width/--height 指定")
    return int(float(w)), int(float(h))


def png_size(png_path: Path) -> tuple[int, int]:
    data = png_path.read_bytes()[:33]
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit(f"ABORT: 输出不是合法 PNG: {png_path}")
    return struct.unpack(">II", data[16:24])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--svg", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=None)
    ap.add_argument("--height", type=int, default=None)
    ap.add_argument("--scale", type=int, default=2, help="设备倍率，输出像素 = 画布 x scale")
    ap.add_argument("--timeout", type=int, default=60, help="渲染超时秒数")
    a = ap.parse_args()

    svg_path = Path(a.svg).resolve()
    out_path = Path(a.out).resolve()
    if not svg_path.exists():
        raise SystemExit(f"ABORT: SVG 不存在: {svg_path}")
    w, h = a.width, a.height
    if not (w and h):
        sw, sh = svg_size(svg_path)
        w, h = w or sw, h or sh

    browser = find_browser()
    # 临时工作目录：HTML 包装 + 独立 profile（防单例挂死），渲染完整体删除
    tmp = Path(tempfile.mkdtemp(prefix="svgrender_", dir="D:/tmp"))
    try:
        html = tmp / "chart.html"
        html.write_text(
            '<!DOCTYPE html><html><head><meta charset="utf-8">'
            "<style>html,body{margin:0;padding:0;background:#ffffff;overflow:hidden}</style></head><body>\n"
            + svg_path.read_text(encoding="utf-8")
            + "\n</body></html>\n",
            encoding="utf-8",
        )
        profile = tmp / "profile"
        cmd = [
            browser,
            "--headless",
            "--disable-gpu",
            "--no-first-run",
            f"--user-data-dir={profile}",
            f"--screenshot={out_path}",
            f"--window-size={w},{h}",
            f"--force-device-scale-factor={a.scale}",
            "--default-background-color=FFFFFFFF",
            html.as_uri(),
        ]
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        png_ok = False
        while time.time() - t0 < a.timeout:
            time.sleep(0.5)
            if out_path.exists() and out_path.stat().st_size > 0:
                png_ok = True
                break
            if proc.poll() is not None:  # 浏览器已退出
                if out_path.exists() and out_path.stat().st_size > 0:
                    png_ok = True
                break
        if not png_ok:
            # 兜底：PowerShell 按命令行含独立 profile 精确杀（不动用户浏览器会话）
            ps = (
                "Get-CimInstance Win32_Process -Filter \"Name like '%msedge%' or Name like '%chrome%'\" "
                f"| Where-Object {{$_.CommandLine -like '*{profile.as_posix()}*'}} "
                "| ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
            )
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True)
            raise SystemExit(f"ABORT: 渲染超时（{a.timeout}s）未产出 PNG，残留进程已按 profile 清理")
        proc.terminate()

        ew, eh = png_size(out_path)
        expect = (w * a.scale, h * a.scale)
        ok = (ew, eh) == expect
        print(json.dumps({
            "svg": str(svg_path), "out": str(out_path),
            "canvas": [w, h], "scale": a.scale,
            "png_size": [ew, eh], "size_ok": ok,
            "seconds": round(time.time() - t0, 1),
        }, ensure_ascii=False))
        if not ok:
            raise SystemExit(f"ABORT: PNG 尺寸 {ew}x{eh} != 预期 {expect[0]}x{expect[1]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
