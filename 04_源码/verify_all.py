import pathlib, re, html, sys
from collections import Counter

# 动态定位：既能在归档项目里直接跑(python 04_源码/verify_all.py)，
# 也能在扁平 analysis/ 目录里跑(python verify_all.py)，不写死本机路径
script_dir = pathlib.Path(__file__).resolve().parent
project_root = script_dir.parent
search_roots = [pathlib.Path.cwd(), project_root, script_dir]
if len(sys.argv) > 1:
    search_roots.insert(0, pathlib.Path(sys.argv[1]))

def find_file(name, subdirs=('',)):
    for base in search_roots:
        for sub in subdirs:
            for candidate in (base / sub / name, base / sub / 'restore' / name):
                if candidate.is_file():
                    return candidate
    raise FileNotFoundError(f'找不到 {name}，请在项目根目录或指定 analysis 目录运行')

raw = find_file('raw.html', ('', '01_原始资料')).read_text(encoding='utf-8', errors='replace')
body = find_file('js_content.html', ('', '01_原始资料')).read_text(encoding='utf-8')
svg = find_file('svg_body.txt', ('', '06_素材')).read_text(encoding='utf-8')
restore = find_file('restore.html', ('', '02_最终交付')).read_text(encoding='utf-8')
demo = find_file('minimal-demo.html', ('', '02_最终交付')).read_text(encoding='utf-8')
md = find_file('analysis.md', ('', '02_最终交付')).read_text(encoding='utf-8')

print('=== 1. 原文元信息 ===')
for pat in [r'var title\s*=\s*"?([^";\n]+)', r'var author\s*=\s*"?([^";\n]+)',
            r'var ct\s*=\s*"?([0-9]+)', r'var biz\s*=\s*"?([^";\n]+)',
            r'var mid\s*=\s*"?([^";\n]+)', r'var idx\s*=\s*"?([^";\n]+)',
            r'var sn\s*=\s*"?([^";\n]+)', r'<meta property="og:title" content="([^"]+)"',
            r'<meta property="og:description" content="([^"]+)"']:
    m = re.search(pat, raw)
    print(pat[:35], '=>', m.group(1)[:120] if m else 'NONE')

print('\n=== 2. 全文媒体标签 ===')
for tag in ['<img', '<video', '<iframe', '<svg', '.gif', 'data-src', 'mpvoice', 'mpvideo', '<audio']:
    print(tag, len(re.findall(re.escape(tag), raw, re.I)))
# skill 抓到的 gif 出处
gif = find_file('art01_img01.gif', ('', '01_原始资料/images', 'articles-md/images'))
print('skill gif exists', gif.exists(), gif.stat().st_size if gif.exists() else 0)
for m in list(re.finditer(r'[^"\'<>\s]*\.gif[^"\'<>\s]*', raw, re.I))[:3]:
    print('  gif url:', m.group(0)[:160])

print('\n=== 3. 正文 SVG 结构 ===')
# 找 js_content 内所有直接子 svg 的层次
start = body.find('data-wechat="SVG2021"')
start = body.rfind('<section', 0, start)
block = body[start: body.rfind('</svg></section>') + len('</svg></section>')]
print('block len', len(block), 'equals svg_body.txt?', block == svg)
svgs = list(re.finditer(r'<svg\b[^>]*>', block, re.I))
print('svg count', len(svgs))
for i, m in enumerate(svgs, 1):
    t = m.group(0)
    print(f'  svg#{i} pos={m.start()} viewBox={re.search(r"viewbox=\"([^\"]+)\"",t,re.I).group(1) if re.search(r"viewbox=\"([^\"]+)\"",t,re.I) else "none"} copyright={"yiwebsite" in t} opacity={re.search(r"opacity=\"([^\"]+)\"",t).group(1) if re.search(r"opacity=\"([^\"]+)\"",t) else "-"}')
print('零高容器 count', len(re.findall(r'<section style="height:0;overflow:visible', block)))
print('外层 section style', re.search(r'<section style="([^"]*)" powered-by', block).group(1))

print('\n=== 4. 图形元素计数 ===')
for tag in ['<text', '<path', '<g\\b', '<image', '<rect', '<circle', '<animateMotion', '<set\\b', '<style', '<script', 'id=']:
    print(tag, len(re.findall(tag, block, re.I)))
hrefs = re.findall(r'<image[^>]*?href="([^"]+)"', block, re.I)
print('image href total', len(hrefs), 'unique', len(set(hrefs)))
print('href hosts', Counter(re.search(r'https?://([^/]+)', html.unescape(u)).group(1) if re.search(r'https?://([^/]+)', html.unescape(u)) else 'local' for u in set(hrefs)))

print('\n=== 5. 动画元素精确分类 ===')
anims = re.findall(r'<(animate|animateTransform|animateMotion|set)\b([^>]*)>', block, re.I)
print('total anim elements', len(anims))
print('by tag', Counter(a[0].lower() for a in anims))
print('begin=" count', len(re.findall(r'\bbegin="', block, re.I)))
attr = Counter(re.search(r'attributename="([^"]+)"', a[1], re.I).group(1) for a in anims if re.search(r'attributename="([^"]+)"', a[1], re.I))
print('attributeName distribution', attr.most_common())
no_attr = [a for a in anims if not re.search(r'attributename="', a[1], re.I)]
print('animations WITHOUT attributeName', len(no_attr))
for a in no_attr[:5]: print('  ', '<'+a[0]+a[1][:200]+'>')
begins = [float(x) for x in re.findall(r'\bbegin="([0-9.]+)"', block)]
print('begin min/max', min(begins), max(begins), 'count', len(begins))
print('repeatCount=indefinite', len(re.findall(r'repeatcount="indefinite"', block, re.I)))

print('\n=== 6. 伸长器核对 ===')
last = block.rfind('<svg data-copyright="yiwebsite" viewbox="0 0 1080 2000"')
tail = block[last:]
print('tail len', len(tail), 'anims in tail', len(re.findall(r'<animate\b', tail, re.I)))
width_all = re.findall(r'<animate[^>]*attributename="width"[^>]*>', block, re.I)
width_tail = re.findall(r'<animate[^>]*attributename="width"[^>]*>', tail, re.I)
print('width anims all', len(width_all), 'in stretcher', len(width_tail), 'elsewhere', len(width_all)-len(width_tail))
for a in width_all:
    if a not in width_tail:
        print('  elsewhere:', a[:250])
vals = [re.search(r'values="([^"]+)"', a).group(1) for a in width_tail]
print('first stretch', vals[0], 'last stretch', vals[-1])
start_pct = float(vals[0].split(';')[0].rstrip('%'))
end_pct = float(vals[-1].split(';')[1].rstrip('%'))
W = 677.0
print(f'W={W}: main svg height={W*59006/1080:.1f}px, start={W*start_pct/100*2000/1080:.1f}px, end={W*end_pct/100*2000/1080:.1f}px')

print('\n=== 7. 还原页核对 ===')
print('restore has mmbiz.qpic.cn?', 'mmbiz.qpic.cn' in restore)
print('restore assets refs', len(re.findall(r'href="assets/', restore)))
assets_dir = next((base / sub / 'assets' for base in search_roots
                   for sub in ('', '02_最终交付', 'restore') if (base / sub / 'assets').is_dir()), None)
print('assets files', len(list(assets_dir.glob('*'))) if assets_dir else 'MISSING')
print('restore svg data-copyright count', len(re.findall(r'data-copyright="yiwebsite"', restore)))
print('demo has <script', bool(re.search(r'<script', demo, re.I)), 'has <style', bool(re.search(r'<style', demo, re.I)), 'has id=', bool(re.search(r'\bid=', demo, re.I)))

print('\n=== 8. 文档数字核对 ===')
for kw in ['730', '265', '154', '70', '197.798', '967', '36988', '36984', '213', '158', '23', '6', '86', '488', '570', '124']:
    print('md contains', kw, kw in md)
