#!/usr/bin/env python3
"""Build docs/flow.svg: a stacked PDF-page pile on the left, four extracted SVGs on the right.

The page renders are committed under docs/pages/ and were produced with poppler:

    curl -sL -o fa.pdf https://arxiv.org/pdf/2205.14135
    pdftocairo -svg -f 2 -l 2 fa.pdf docs/pages/flashattention-p2.svg

    curl -sL -o ppo.pdf https://arxiv.org/pdf/1707.06347
    pdftocairo -svg -f 2 -l 2 ppo.pdf docs/pages/ppo-p2.svg
    pdftocairo -svg -f 5 -l 5 ppo.pdf docs/pages/ppo-p5.svg
    pdftocairo -svg -f 6 -l 6 ppo.pdf docs/pages/ppo-p6.svg

Run from the repository root:

    python tools/build_flow.py

The output is self-contained: page and extraction SVGs are inlined with prefixed
ids, so it renders as a normal <img> on GitHub without loading external files.
"""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

W, H = 1600, 820
INK = '#0f172a'
MUTED = '#64748b'
BORDER = '#dbe3ee'
BG = '#f7f9fc'
PANEL = '#f8fafc'
FONT = ("Inter, 'Helvetica Neue', Helvetica, Arial, "
        "'PingFang SC', 'Noto Sans CJK SC', sans-serif")

ROWS = [
    dict(key='fig', color='#4f46e5', page='flashattention-p2.svg',
         title='Figure 1 — FlashAttention',
         meta='架构图 · FlashAttention · 第 2 页 · 424 × 170 pt',
         out='docs/comparison/flash-attention-figure1.svg',
         clip=(89.6, 64.6, 513.3, 235.1)),
    dict(key='table', color='#d97706', page='ppo-p6.svg',
         title='Table 1 — PPO',
         meta='实验表格 · PPO · 第 6 页 · 265 × 177 pt',
         out='docs/examples/ppo-table1.svg',
         clip=(165, 370, 430, 547)),
    dict(key='algo', color='#0d9488', page='ppo-p5.svg',
         title='Algorithm 1 — PPO',
         meta='算法伪代码 · PPO · 第 5 页 · 475 × 145 pt',
         out='docs/examples/ppo-algorithm1.svg',
         clip=(60, 455, 535, 600)),
    dict(key='formula', color='#db2777', page='ppo-p2.svg',
         title='Equations (3)(4) — PPO',
         meta='公式 · PPO · 第 2 页 · 225 × 63 pt',
         out='docs/examples/ppo-formulas-3-4.svg',
         clip=(185, 446, 410, 509)),
]

# Bottom strip: four advantages, adapted from the project banner.
ADVANTAGES = [
    ('精准抽取', '智能识别，精确定位目标区域', '#4f46e5', 'target'),
    ('保持完整', '保留原始样式与细节', '#0d9488', 'image'),
    ('支持多种内容', '插图、表格、公式、伪代码', '#d97706', 'grid'),
    ('多格式输出', '导出为 SVG 矢量或 PNG 位图', '#db2777', 'file'),
]

# Left pile: four pages overlap into roughly two page heights. Alternating
# left edges expose a side strip of each covered page, so part of its content
# stays visible even when the rest is occluded.
PAGE_TOPS = [170, 245, 320, 395]
PAGE_H = 260
LEFT_EDGES = [64, 154, 74, 164]
ROTS = [-3.0, 2.2, -2.0, 2.8]

# Right outputs: two rows of two cards.
CARD_X = [576, 1076]
CARD_Y = [166, 426]
CARD_W, CARD_H = 460, 242


def inner_svg(text):
    m = re.search(r'<svg\b[^>]*>', text)
    end = text.rfind('</svg>')
    if not m or end < 0:
        raise ValueError('not an svg')
    return text[m.end():end]


def svg_size(text):
    m = re.search(r'<svg\b[^>]*\bwidth="([\d.]+)(?:pt|px)?"[^>]*\bheight="([\d.]+)(?:pt|px)?"', text)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text)
    if not m:
        raise ValueError('no size')
    return float(m.group(1)), float(m.group(2))


def prefix_ids(content, prefix):
    content = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}-{m.group(1)}"', content)
    content = re.sub(r'(xlink:href|href)="#([^"]+)"',
                     lambda m: f'{m.group(1)}="#{prefix}-{m.group(2)}"', content)
    content = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}-{m.group(1)})', content)
    return re.sub(r'>\s+<', '><', content).strip()


def load(path, prefix):
    text = Path(path).read_text(encoding='utf-8')
    return prefix_ids(inner_svg(text), prefix), svg_size(text)


def file_kb(path):
    return f'{Path(path).stat().st_size / 1024:.0f} KB'


def advantage_icon(kind, x, y, color):
    """Return line-icon paths inside a 46 x 46 box whose top-left is (x, y)."""
    cx, cy = x + 23, y + 23
    s = f'fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    if kind == 'target':
        return [
            f'<circle cx="{cx}" cy="{cy}" r="11" {s}/>',
            f'<circle cx="{cx}" cy="{cy}" r="4" {s}/>',
            f'<path d="M{cx},{cy - 16} V{cy - 7} M{cx},{cy + 7} V{cy + 16} '
            f'M{cx - 16},{cy} H{cx - 7} M{cx + 7},{cy} H{cx + 16}" {s}/>',
        ]
    if kind == 'image':
        return [
            f'<rect x="{x + 9}" y="{y + 11}" width="28" height="24" rx="4" {s}/>',
            f'<circle cx="{x + 17}" cy="{y + 19}" r="2.6" {s}/>',
            f'<path d="M{x + 11},{y + 33} L{x + 21},{y + 23} L{x + 28},{y + 30} '
            f'L{x + 32},{y + 26} L{x + 35},{y + 29}" {s}/>',
        ]
    if kind == 'grid':
        return [
            f'<rect x="{x + 9}" y="{y + 9}" width="28" height="28" rx="4" {s}/>',
            f'<path d="M{x + 9},{y + 18.3} H{x + 37} M{x + 9},{y + 27.6} H{x + 37} '
            f'M{x + 18.3},{y + 9} V{y + 37} M{x + 27.6},{y + 9} V{y + 37}" {s}/>',
        ]
    if kind == 'file':
        return [
            f'<path d="M{x + 13},{y + 8} H{x + 27} L{x + 34},{y + 15} V{y + 38} '
            f'H{x + 13} Z" {s}/>',
            f'<path d="M{x + 27},{y + 8} V{y + 15} H{x + 34}" {s}/>',
            f'<path d="M{x + 17.5},{y + 23} H{x + 29.5} M{x + 17.5},{y + 29} '
            f'H{x + 29.5}" {s}/>',
        ]
    raise ValueError(f'unknown icon: {kind}')


def build(pages_dir, out_path):
    parts = []
    a = parts.append

    a(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
      f'width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FONT}">')
    a('<title>pdf-figure-extract 全流程</title>')
    a('<desc>左侧为四个 PDF 原文页面叠成的纸堆，右侧为对应的 SVG 抽取结果，编号一一对应；'
      '底部为精准抽取、保持完整、支持多种内容、多格式输出四项优势。</desc>')
    a(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

    # header
    a(f'<text x="64" y="78" font-size="34" font-weight="700" fill="{INK}" '
      f'letter-spacing="-0.5">pdf-figure-extract</text>')
    a(f'<text x="64" y="108" font-size="15.5" fill="{MUTED}">'
      '从论文 PDF 页面抽取插图、表格、算法伪代码与公式等区域</text>')

    legend = [('Figure', '#4f46e5'), ('Table', '#d97706'),
              ('Algorithm', '#0d9488'), ('Formula', '#db2777')]
    lx = 1230
    for label, color in legend:
        a(f'<circle cx="{lx}" cy="70" r="5" fill="{color}"/>')
        a(f'<text x="{lx + 13}" y="75" font-size="12" fill="{MUTED}">{label}</text>')
        lx += 13 + 13 + len(label) * 7.2 + 20

    # column headers
    a(f'<text x="64" y="150" font-size="12.5" font-weight="600" fill="{MUTED}" '
      f'letter-spacing="2">输入 · PDF 页面</text>')
    a(f'<text x="576" y="150" font-size="12.5" font-weight="600" fill="{MUTED}" '
      f'letter-spacing="2">输出 · SVG 图形</text>')
    a(f'<text x="1536" y="150" font-size="11" fill="#94a3b8" text-anchor="end">已排除图注与正文</text>')
    a(f'<line x1="64" y1="160" x2="360" y2="160" stroke="{BORDER}"/>')
    a(f'<line x1="576" y1="160" x2="1536" y2="160" stroke="{BORDER}"/>')

    # central process arrow: a light track into a small chevron head
    yy = 415
    ax0, ax1 = 396, 552

    a('<defs>')
    a(f'<linearGradient id="fm-arrow-line" gradientUnits="userSpaceOnUse" '
      f'x1="{ax0}" y1="0" x2="{ax1}" y2="0">'
      f'<stop offset="0" stop-color="#cbd5e1"/>'
      f'<stop offset="1" stop-color="#0d9488"/></linearGradient>')
    a('</defs>')

    # left pile: page renders, numbered tabs stay visible in the exposed top strips
    for idx, (r, top, left, rot) in enumerate(
            zip(ROWS, PAGE_TOPS, LEFT_EDGES, ROTS), 1):
        content, (pw, ph) = load(pages_dir / r['page'], f'pg{idx}')
        s = PAGE_H / ph
        dw, dh = pw * s, ph * s
        tx, ty = left, top

        a(f'<g transform="translate({tx:.2f},{ty:.2f}) rotate({rot},{dw / 2:.2f},{dh / 2:.2f})">')
        a(f'<rect x="8" y="11" width="{dw:.2f}" height="{dh:.2f}" rx="3" fill="#0f172a" opacity="0.09"/>')
        a(f'<rect x="0" y="0" width="{dw:.2f}" height="{dh:.2f}" fill="#ffffff" '
          f'stroke="#cfd8e6" stroke-width="0.8"/>')
        a(f'<g transform="scale({s:.6f})">{content}</g>')
        x0, y0, x1, y1 = r['clip']
        a(f'<g transform="scale({s:.6f})">'
          f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="3" '
          f'fill="{r["color"]}" fill-opacity="0.10" stroke="{r["color"]}" '
          f'stroke-width="4.5" stroke-dasharray="9 7"/></g>')
        a(f'<circle cx="{dw - 18:.2f}" cy="20" r="12.5" fill="{r["color"]}" '
          f'stroke="#ffffff" stroke-width="2"/>')
        a(f'<text x="{dw - 18:.2f}" y="25" font-size="13" font-weight="700" fill="#ffffff" '
          f'text-anchor="middle">{idx}</text>')
        a('</g>')

    # central process arrow
    a(f'<line x1="{ax0}" y1="{yy}" x2="{ax1 - 8}" y2="{yy}" '
      f'stroke="url(#fm-arrow-line)" stroke-width="2" stroke-linecap="round"/>')
    a(f'<path d="M{ax1 - 12},{yy - 7} L{ax1},{yy} L{ax1 - 12},{yy + 7} Z" fill="#0d9488"/>')
    a(f'<circle cx="{ax0}" cy="{yy}" r="3" fill="#cbd5e1"/>')
    a(f'<text x="{(ax0 + ax1) / 2:.0f}" y="{yy - 18}" font-size="13" font-weight="600" '
      f'fill="#475569" text-anchor="middle" letter-spacing="1">抽取</text>')
    a(f'<text x="{(ax0 + ax1) / 2:.0f}" y="{yy + 34}" font-size="10" fill="#94a3b8" '
      f'text-anchor="middle">PyMuPDF + pdftocairo</text>')

    # output cards, two by two
    for num, (r, x, y) in enumerate(
            ((r, CARD_X[i % 2], CARD_Y[i // 2]) for i, r in enumerate(ROWS)), 1):
        src_path = ROOT / r['out']
        content, (ow, oh) = load(src_path, f'out-{r["key"]}')
        meta = f'{r["meta"]} · {file_kb(src_path)}'

        a(f'<rect x="{x + 6}" y="{y + 6}" width="{CARD_W}" height="{CARD_H}" rx="14" '
          f'fill="#0f172a" opacity="0.05"/>')
        a(f'<rect x="{x}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="14" fill="#ffffff" '
          f'stroke="{BORDER}" stroke-width="1"/>')
        a(f'<rect x="{x}" y="{y + 52}" width="4" height="178" rx="2" fill="{r["color"]}"/>')
        a(f'<rect x="{x + 12}" y="{y + 52}" width="436" height="178" rx="10" fill="{PANEL}"/>')

        a(f'<circle cx="{x + 24}" cy="{y + 30}" r="12.5" fill="{r["color"]}"/>')
        a(f'<text x="{x + 24}" y="{y + 35}" font-size="14" font-weight="700" fill="#ffffff" '
          f'text-anchor="middle">{num}</text>')
        a(f'<text x="{x + 46}" y="{y + 26}" font-size="15.5" font-weight="700" '
          f'fill="{INK}">{r["title"]}</text>')
        a(f'<text x="{x + 46}" y="{y + 43}" font-size="10.5" fill="{MUTED}">{meta}</text>')

        max_w, max_h = 412, 164
        sc = min(max_w / ow, max_h / oh)
        w2, h2 = ow * sc, oh * sc
        ox = x + 12 + (436 - w2) / 2
        oy = y + 52 + (178 - h2) / 2
        a(f'<g transform="translate({ox:.2f},{oy:.2f}) scale({sc:.6f})">{content}</g>')
        a(f'<rect x="{ox:.2f}" y="{oy:.2f}" width="{w2:.2f}" height="{h2:.2f}" '
          f'fill="none" stroke="#e2e8f0" stroke-width="0.8"/>')

    # bottom advantage strip
    sep_y = H - 122
    a(f'<line x1="64" y1="{sep_y}" x2="{W - 64}" y2="{sep_y}" stroke="{BORDER}"/>')
    col_w = (W - 128) / 4
    for i, (title, sub, color, kind) in enumerate(ADVANTAGES):
        x = 64 + i * col_w
        y = sep_y + 26
        a(f'<rect x="{x:.1f}" y="{y}" width="46" height="46" rx="12" '
          f'fill="{color}" fill-opacity="0.10"/>')
        parts.extend(advantage_icon(kind, x, y, color))
        a(f'<text x="{x + 60:.1f}" y="{y + 20}" font-size="15" font-weight="700" '
          f'fill="{INK}">{title}</text>')
        a(f'<text x="{x + 60:.1f}" y="{y + 40}" font-size="11.5" '
          f'fill="{MUTED}">{sub}</text>')

    a('</svg>')

    data = '\n'.join(parts)
    Path(out_path).write_text(data, encoding='utf-8')
    return len(data)


def main():
    ap = argparse.ArgumentParser(
        description='Build docs/flow.svg: four PDF pages on the left, '
                    'four extracted SVGs on the right.',
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pages', type=Path, default=ROOT / 'docs' / 'pages',
                    help='directory with the full-page SVGs (default: docs/pages)')
    ap.add_argument('--out', type=Path, default=ROOT / 'docs' / 'flow.svg',
                    help='output SVG (default: docs/flow.svg)')
    args = ap.parse_args()
    size = build(args.pages, args.out)
    print(f'{args.out}: {size} bytes')


if __name__ == '__main__':
    main()
