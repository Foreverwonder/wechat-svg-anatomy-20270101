#!/usr/bin/env python3
"""从公众号文章原始 HTML 中提取「零高容器 + 宽度伸长 + SMIL」SVG 长动画，生成本地可播放还原页。

用法:
    python extract_svg_article.py <raw.html> --out-dir <dir>

原理:
    微信正文里这类 SVG 长动画通常带 data-wechat="SVG2021" 或 powered-by="yiwebsite"。
    结构 = 零高容器(<section style="height:0;overflow:visible">) + 全幅长 SVG +
           末尾一个 opacity:0 的伸长 SVG(<animate attributeName="width">)。
    本脚本把正文 SVG 抠出来、把 <image href> 里的远程图本地化，包一层带时间轴调试条的 HTML。
"""
import argparse
import html
import pathlib
import re
import urllib.parse

import requests


def extract_svg_block(body: str) -> str:
    """定位并截取 yiwebsite 的整块 SVG 内容（从外层 section 到最后一个 </svg></section>）。"""
    marker = body.find('data-wechat="SVG2021"')
    if marker < 0:
        marker = body.find('data-copyright="yiwebsite"')
    if marker < 0:
        raise ValueError('没找到 SVG 黑科技排版标记，这篇文章可能不是这类结构')
    start = body.rfind('<section', 0, marker)
    end = body.rfind('</svg></section>')
    if end < 0:
        raise ValueError('没找到 SVG 块结束标记')
    return body[start:end + len('</svg></section>')]


def localize_images(svg: str, assets_dir: pathlib.Path) -> tuple[str, int]:
    """把 <image href="https://mmbiz.qpic.cn/..."> 下载到 assets/，返回改写后的 svg。"""
    assets_dir.mkdir(parents=True, exist_ok=True)
    urls = sorted(set(re.findall(r'<image[^>]*?href="([^"]+)"', svg, re.I)))
    mapping = {}
    for idx, encoded in enumerate(urls, 1):
        url = html.unescape(encoded)
        ext = urllib.parse.urlparse(url).path.split('.')[-1].lower()
        if ext not in ('png', 'jpg', 'jpeg', 'gif', 'webp'):
            ext = 'png'
        fname = f'img{idx:03d}.{ext}'
        target = assets_dir / fname
        if not target.exists():
            r = requests.get(url, timeout=30, headers={'User-Agent': 'Mozilla/5.0'})
            r.raise_for_status()
            target.write_bytes(r.content)
        mapping[encoded] = f'assets/{fname}'
    for encoded, local in mapping.items():
        svg = svg.replace(f'href="{encoded}"', f'href="{local}"')
    return svg, len(mapping)


def build_html(svg: str, title: str) -> str:
    begins = [float(x) for x in re.findall(r'begin="([0-9.]+)', svg)]
    total = max(begins) if begins else 200
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0,maximum-scale=1.0,user-scalable=0">
<title>{title} · SVG 长动画还原</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #efece6; font: 14px/1.5 system-ui,-apple-system,"PingFang SC",sans-serif; }}
  .bar {{ position: fixed; top: 0; left: 0; right: 0; z-index: 99; height: 46px;
    display: flex; align-items: center; gap: 10px; padding: 0 14px;
    background: rgba(24,24,26,.92); color: #f5f5f5; backdrop-filter: blur(8px); }}
  .bar button {{ background: #eb3123; color: #fff; border: 0; border-radius: 6px;
    padding: 5px 12px; cursor: pointer; font-size: 13px; }}
  .bar input[type=range] {{ flex: 1; accent-color: #eb3123; }}
  .bar .t {{ font-variant-numeric: tabular-nums; min-width: 96px; text-align: right; opacity: .85; }}
  .stage {{ width: 100%; max-width: 677px; margin: 46px auto 0; background: #fffbf3; }}
  .stage svg {{ max-width: 100%; }}
</style>
</head>
<body>
<div class="bar">
  <button id="toggle">暂停</button>
  <input id="scrub" type="range" min="0" max="{total + 2:.1f}" step="0.1" value="0">
  <span class="t" id="clock">0.0 / {total:.1f}s</span>
</div>
<div class="stage" id="stage">
{svg}
</div>
<script>
  // 原文顶层可能有多个 svg(背景层 / 动画层 / 伸长层)，必须一起 seek 才能同步
  const roots = Array.from(document.querySelectorAll('#stage svg[data-copyright="yiwebsite"]'));
  const root = roots[0];
  const toggle = document.getElementById('toggle');
  const scrub = document.getElementById('scrub');
  const clock = document.getElementById('clock');
  const total = parseFloat(scrub.max);
  function setT(t) {{ roots.forEach(r => r.setCurrentTime(t)); }}
  function tick() {{
    if (!root) return;
    const t = root.getCurrentTime();
    scrub.value = Math.min(t, total);
    clock.textContent = t.toFixed(1) + ' / ' + total.toFixed(1) + 's · 高 ' + Math.round(document.body.scrollHeight) + 'px';
    requestAnimationFrame(tick);
  }}
  toggle.onclick = () => {{
    if (!root) return;
    if (root.animationsPaused()) {{ roots.forEach(r => r.unpauseAnimations()); toggle.textContent = '暂停'; }}
    else {{ roots.forEach(r => r.pauseAnimations()); toggle.textContent = '播放'; }}
  }};
  scrub.oninput = () => setT(parseFloat(scrub.value));
  const initT = new URLSearchParams(location.search).get('t');
  if (initT !== null) setT(parseFloat(initT));
  tick();
</script>
</body>
</html>
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw_html', help='公众号文章原始 HTML 文件路径')
    ap.add_argument('--out-dir', default='restore', help='输出目录')
    ap.add_argument('--title', default='公众号 SVG 长动画还原')
    args = ap.parse_args()

    raw = pathlib.Path(args.raw_html).read_text(encoding='utf-8', errors='replace')
    svg = extract_svg_block(raw)
    out = pathlib.Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    svg, n = localize_images(svg, out / 'assets')
    (out / 'restore.html').write_text(build_html(svg, args.title), encoding='utf-8')
    (out / 'svg_body.txt').write_text(svg, encoding='utf-8')

    begins = [float(x) for x in re.findall(r'begin="([0-9.]+)', svg)]
    tag_counts = {t: len(re.findall(r'<' + t + r'\b', svg, re.I))
                  for t in ('animate', 'animateTransform', 'animateMotion', 'set')}
    # 伸长段只统计末尾 viewBox="0 0 1080 2000" 的透明伸长器，
    # 不能把动画层里做色块展开的 width 动画混进来
    last = svg.rfind('<svg data-copyright="yiwebsite" viewbox="0 0 1080 2000"')
    stretcher = svg[last:] if last >= 0 else ''
    stretches = re.findall(r'<animate[^>]*attributename="width"[^>]*>', stretcher, re.I)
    print(f'SVG 长度: {len(svg)} 字符')
    print(f'动画总数: {len(begins)}  (时间轴 0 ~ {max(begins):.3f}s)  {tag_counts}')
    print(f'伸长段数(伸长器内): {len(stretches)}')
    print(f'本地化图片: {n} 张 -> assets/')
    print(f'还原页: {out / "restore.html"}')


if __name__ == '__main__':
    main()
