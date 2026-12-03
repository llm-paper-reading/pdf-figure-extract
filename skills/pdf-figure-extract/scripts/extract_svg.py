#!/usr/bin/env python3
"""
Render the figure region above "Figure N:" caption from a PDF page into SVG. Ideal for vector diagrams so output stays sharp at any
size. Requires poppler's pdftocairo on PATH.

Usage:
  python extract_svg.py <pdf> <page_1based> <fig_num> <out.svg> [--margin-pt 20]
                        [--background auto|white|transparent]
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

import fitz

# -I / -P 下脚本所在目录不会进入 sys.path，显式加入以便导入同目录的 bgutil。
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))

import bgutil


def find_caption(page, num):
    pat = re.compile(rf'^\s*Figure\s+{num}\s*[:.;]')
    caps = []
    for b in page.get_text('dict').get('blocks', []):
        for l in b.get('lines', []):
            s = ''.join(sp.get('text', '') for sp in l.get('spans', []))
            if pat.match(s):
                caps.append(fitz.Rect(b['bbox']))
                break
    return caps


def get_draw_and_image_rects(page):
    rects = []
    for b in page.get_text('dict').get('blocks', []):
        if b.get('type') == 1:
            rects.append(fitz.Rect(b['bbox']))
    try:
        for d in page.get_drawings():
            r = d.get('rect')
            if r and r.width > 5 and r.height > 5:
                rects.append(fitz.Rect(r))
    except Exception:
        pass
    return rects


def union(rects):
    r = fitz.Rect(rects[0])
    for q in rects[1:]:
        r |= q
    return r


def figure_clip(page, cap, margin_pt=20):
    pr = page.rect
    rects = get_draw_and_image_rects(page)
    above = [r for r in rects if r.y1 <= cap.y0 + 2]  # exclude caption itself
    if not above:
        above = [r for r in rects if r.y1 < cap.y0 + cap.height * 0.5] or rects
    if not above:
        raise RuntimeError('no image/vector content above caption')
    u = union(above)
    # 图内文字（图例、轴标签）是 TXT 块，不在 drawings 里——把「贴着图区底部与 caption 之间的
    # 文本行」也并入，否则 clip 会切掉图例（如 FlashAttention Figure 1 的 "Inner Loop" 标签）。
    gap = fitz.Rect(u.x0, u.y1, u.x1, cap.y0)
    if gap.height > 0:
        for b in page.get_text('dict').get('blocks', []):
            if b.get('type', 0) != 0:
                continue
            for l in b.get('lines', []):
                r = fitz.Rect(l['bbox'])
                if r.y0 >= u.y1 - 1 and r.y1 <= cap.y0 + 1 and gap.intersects(r):
                    u |= r
    return fitz.Rect(max(pr.x0, u.x0 - margin_pt),
                     max(pr.y0, u.y0 - margin_pt),
                     min(pr.x1, u.x1 + margin_pt),
                     min(pr.y1, min(u.y1 + margin_pt, cap.y0 - 1)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf'); ap.add_argument('page', type=int)
    ap.add_argument('fig'); ap.add_argument('out')
    ap.add_argument('--margin-pt', type=float, default=20)
    ap.add_argument('--clip', type=str, default=None,
                    help='explicit clip rect x0,y0,x1,y1 in pt (for two-column pages)')
    ap.add_argument('--background', choices=bgutil.MODES, default='auto',
                    help='auto (default): keep a painted dark background, otherwise white; '
                         'white forces white; transparent leaves the SVG unpainted')
    args = ap.parse_args()
    doc = fitz.open(args.pdf)
    page = doc.load_page(args.page - 1)
    if args.clip:
        clip = fitz.Rect(*[float(v) for v in args.clip.split(',')])
    else:
        caps = find_caption(page, args.fig)
        if not caps:
            sys.exit(f'ERROR: no caption "Figure {args.fig}:" on page {args.page}')
        cap = caps[0]
        clip = figure_clip(page, cap, margin_pt=args.margin_pt)
    tmp_pdf = args.out + '.tmp.pdf'
    outdoc = fitz.open()
    outdoc.insert_pdf(doc, from_page=page.number, to_page=page.number,
                      links=False, annots=False)
    outdoc.load_page(0).set_cropbox(clip)
    outdoc.save(tmp_pdf, garbage=4, deflate=True)
    outdoc.close()
    os.makedirs(os.path.dirname(args.out) or '.', exist_ok=True)
    info = bgutil.analyze(page, clip)
    bg = bgutil.resolve(args.background, info)
    # 用 argv 列表调用，避免 args.out / tmp_pdf 进入 shell 解析（路径含引号或分号时会被注入）。
    tool = shutil.which('pdftocairo')
    if not tool:
        os.unlink(tmp_pdf)
        sys.exit('ERROR: pdftocairo not found; install poppler '
                 '(macOS: brew install poppler; Debian/Ubuntu: apt install poppler-utils)')
    proc = subprocess.run([tool, '-svg', tmp_pdf, args.out],
                          capture_output=True, text=True)
    os.unlink(tmp_pdf)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or '').strip()
        sys.exit(f'ERROR: pdftocairo failed ({proc.returncode})'
                 + (f': {detail}' if detail else ''))
    if bg in bgutil.HEX:
        bgutil.svg_add_background(args.out, bg)
    sz = os.path.getsize(args.out)
    if sz < 200:
        sys.exit(f'ERROR: suspicious SVG size {sz} bytes')
    warn = bgutil.contrast_warning(bg, info, args.background)
    print(f'{args.out}: clip={tuple(round(v, 1) for v in clip)} bytes={sz} '
          f'{bgutil.describe(bg, info)}')
    if warn:
        print(f'WARN {warn}', file=sys.stderr)


if __name__ == '__main__':
    main()
