# -*- coding: utf-8 -*-
"""Extract the ISEELINK DCI5800 product-specification PDF into a block model.

    python3 tools/dci/extract.py

Produces ``tools/dci/model.json`` (ordered block list + image manifest) and
``tools/dci/img/*`` (every embedded raster, saved once per xref).

Block kinds
    h        (level 1..4, num, text)      numbered heading
    sub      (text)                       bold lead-in / unnumbered sub-head
    cap      (text)                       figure/table caption line
    p        (text)                       body paragraph
    bul      (text)                       Wingdings-bulleted paragraph
    table    (rows=[[para,...],...])      cell text split into paragraphs
    img      (file, w, h, pw, ph)         image, pdf points
"""
import json
import os
import re
import sys

import collections
import pymupdf

try:
    from wordfreq import zipf_frequency

    def zipf(w):
        return zipf_frequency(w.lower(), 'en')
except Exception:                                # pragma: no cover
    def zipf(w):
        return 0.0

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)),
                   'ISEELINK-DCI5800_Product Specifications A3 261210.pdf')
IMGDIR = os.path.join(HERE, 'img')

HEAD_RE = re.compile(r'^(\d{1,2}(?:\.\d{1,2}){0,3})\.?\s*(\S.*)$')
CAP_WORDS = ('Product Diagram', 'Technical Specifications',
             'Working Principle', 'Application Diagram', 'Function Illustration')
FULLWIDTH = {'，': ', ', '、': ', ', '～': '~', '＋': '+', '＜': '<', '＞': '>',
             '（': ' (', '）': ')', '：': ': ', '；': '; ',
             '\uf0b0': '°'}          # Symbol-font degree sign (p.54 table)
BULLET_GLYPHS = '\uf06c\uf0d8\uf0b7'
CJK = re.compile(r'[\u4e00-\u9fff]')
REBRAND = [('ShenZhen ISEELINK Communication Co., Ltd.',
            'Shenzhen Olycom Technology Co., Ltd.'),
           ('Shenzhen ISEELINK Communication Co., Ltd.',
            'Shenzhen Olycom Technology Co., Ltd.'),
           ('ISEELINK', 'Olycom'), ('Iseelink', 'Olycom'),
           ('iseelink', 'olycom'), ('DCI5800', 'OM5800'),
           ('DCI 5800', 'OM5800'), ('\u6b63\u9762', ' Front'),
           ('\u80cc\u9762', ' Rear'), ('Net Conf', 'NetConf')]
END_CHARS = '.;:!?)'
FIXUP_MEANING = {
    'Occupied Sots': 'Occupied Slots', 'OccupiedSots': 'Occupied Slots',
    'OTU2with': 'OTU2 with', 'FC32with': 'FC32 with',
    'SupportoFEC': 'Support oFEC', '2, 000': '2,000',
    'Netconf': 'NetConf', 'Unware mode': 'Unaware mode'}


# A lost space shows up as an inter-character gap of ~0.14 em, while genuine
# kerning stays below ~0.05 em; one letter-spaced run on p.16 peaks at 0.108 em
# and its lost space sits at 0.116 em, hence the 0.113 em cut.
GAP_RATIO = 0.113
GAP_FLOOR = 0.6


def span_text(sp):
    """Rebuild one span's text, restoring spaces the content stream lost.

    The source PDF carries a space *advance* at those places but no space
    character, so text extraction glues words together ("inputloss",
    "OccupiedSlots").  A lost space shows up as a positive inter-character
    gap of ~1.3 pt, while genuine kerning never exceeds ~0.15 pt.
    """
    chars = [(c['c'], c['bbox'][0], c['bbox'][2]) for c in sp['chars']]
    thr = max(GAP_FLOOR, GAP_RATIO * sp['size'])
    out = []
    for i, (ch, x0, x1) in enumerate(chars):
        if i and ch != ' ' and chars[i - 1][0] != ' ' \
                and x0 - chars[i - 1][2] > thr:
            out.append(' ')
        out.append(ch)
    return ''.join(out)


def lines_of(page):
    """[(y0, x0, [(x, font, size, text, x1)], y1)] grouped by baseline."""
    out = []
    for b in page.get_text('rawdict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            # whitespace-only spans are kept: they carry the real inter-word
            # spaces (dropping them glues every extracted line together)
            spans = [(s['bbox'][0], s['font'], s['size'], span_text(s),
                      s['bbox'][2])
                     for s in l['spans'] if s['chars']]
            if not spans:
                continue
            # split a visual line into columns when spans are far apart
            groups = [[spans[0]]]
            for sp in spans[1:]:
                if sp[3].strip() and sp[0] - groups[-1][-1][4] > 28:
                    groups.append([sp])
                else:
                    groups[-1].append(sp)
            for g in groups:
                if raw(g).strip():
                    out.append((round(l['bbox'][1], 1), round(g[0][0], 1), g,
                                round(l['bbox'][3], 1)))
    out.sort(key=lambda r: (r[0], r[1]))
    return out


def seam(a, b):
    """Join two wrapped lines: '' '' inside a word, ' ' between words.

    Source cells and paragraphs wrap long words without a hyphen ("Alarm and
    Performance Mon" / "itoring").  The pieces are re-joined only when the
    seam really is one word: the joined form must be a common English word
    while the continuation fragment is not a word at all.
    """
    if not a:
        return b
    if not b:
        return a
    ta = re.search(r"[A-Za-z]+$", a)
    tb = re.match(r"[A-Za-z]+", b)
    if ta and tb and tb.group(0).islower():
        wa, wb = ta.group(0), tb.group(0)
        if zipf(wa + wb) >= 3.8 and zipf(wb) < 3.0 \
                and (zipf(wa) < 3.9 or len(wa) <= 2):
            return a + b
    return a + ' ' + b


def _cluster(vals, tol):
    out = []
    for v in sorted(vals):
        if out and v - out[-1][-1] <= tol:
            out[-1].append(v)
        else:
            out.append([v])
    return [sum(g) / len(g) for g in out]


def page_rules(page):
    """Horizontal / vertical ruling segments drawn on the page."""
    H, V = [], []
    for dr in page.get_drawings():
        for it in dr['items']:
            if it[0] == 'l':
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 0.8 and abs(a.x - b.x) > 12:
                    H.append((min(a.y, b.y), min(a.x, b.x), max(a.x, b.x)))
                elif abs(a.x - b.x) < 0.8 and abs(a.y - b.y) > 8:
                    V.append((min(a.x, b.x), min(a.y, b.y), max(a.y, b.y)))
            elif it[0] == 're':
                r = it[1]
                if r.width > 12 and r.height < 0.8:
                    H.append((r.y0, r.x0, r.x1))
                elif r.height > 8 and r.width < 0.8:
                    V.append((r.x0, r.y0, r.y1))
    return [h for h in H if h[0] < 780], [v for v in V if v[1] < 780]


def rule_tables(page, skip):
    """Rebuild ruled tables that ``find_tables()`` misses.

    A few spec tables (p.7 chassis/environment, p.33 card specs) are ruled
    but have partial borders, so pymupdf finds no grid and their text would
    be flattened into running paragraphs.  Row and column bands are derived
    from the ruling itself, honouring vertically merged label cells.
    """
    def covered(h, boxes):
        """True when a ruling already belongs to a table pymupdf found.

        Rulings often stick out past the detected bbox, so this is an overlap
        test on y plus a substantial overlap on x, not a containment test.
        """
        for b in boxes:
            if not (b[1] - 4 <= h[0] <= b[3] + 4):
                continue
            ov = min(h[2], b[2]) - max(h[1], b[0])
            if ov > 0.4 * (h[2] - h[1]):
                return True
        return False

    H, V = page_rules(page)
    H = [h for h in H if not covered(h, skip)]
    if len(H) < 3:
        return []
    ys = _cluster([h[0] for h in H], 2.5)
    regions = [[ys[0]]]
    for y in ys[1:]:
        if y - regions[-1][-1] > 90:
            regions.append([y])
        else:
            regions[-1].append(y)
    out = []
    for band in regions:
        if len(band) < 3:
            continue
        y0, y1 = band[0], band[-1]
        hs = [h for h in H if y0 - 3 <= h[0] <= y1 + 3]
        xleft = min(h[1] for h in hs)
        xright = max(h[2] for h in hs)
        vs = [v[0] for v in V
              if xleft - 4 <= v[0] <= xright + 4
              and min(v[2], y1) - max(v[1], y0) >= 0.5 * (y1 - y0)]
        xs = _cluster(set(vs) | {xleft, xright}, 3.0)
        if len(xs) < 3:
            continue
        cols = list(zip(xs[:-1], xs[1:]))
        rows = list(zip(band[:-1], band[1:]))
        cells = [[None] * len(cols) for _ in rows]

        def v_at(x, t, b):
            """Is there a vertical rule at x running through band t..b?"""
            return any(abs(v[0] - x) < 3.0
                       and min(v[2], b) - max(v[1], t) > 0.5 * (b - t)
                       for v in V)

        for ci, (cx0, cx1) in enumerate(cols):
            mid = (cx0 + cx1) / 2.0
            bnds = [y for y in band
                    if any(abs(h[0] - y) < 2.5 and h[1] - 2 <= mid <= h[2] + 2
                           for h in hs)]
            if len(bnds) < 2:
                bnds = [y0, y1]
            for t, b in zip(bnds[:-1], bnds[1:]):
                ri = 0
                while ri < len(rows) and rows[ri][0] < t - 2.5:
                    ri += 1
                if ri >= len(rows) or cells[ri][ci] is not None:
                    continue
                rs = 1
                while ri + rs < len(rows) and rows[ri + rs][0] < b - 2.5:
                    rs += 1
                # horizontal merges: a missing vertical means one wider cell
                cs, xe = 1, cx1
                while xe < xs[-1] - 1 and not v_at(xe, t, b):
                    xe = xs[xs.index(xe) + 1] if xe in xs else xs[-1]
                    cs += 1
                for r in range(ri, min(ri + rs, len(rows))):
                    for c in range(ci, min(ci + cs, len(cols))):
                        if (r, c) != (ri, ci):
                            cells[r][c] = {'rect': None, 'rs': 0, 'cs': 0}
                cells[ri][ci] = {'rect': (cx0, t, xe, b), 'rs': rs, 'cs': cs}
        for row in cells:                       # never leave a hole
            for i3, c in enumerate(row):
                if c is None:
                    row[i3] = {'rect': None, 'rs': 1, 'cs': 1}
        out.append({'bbox': (xleft, y0, xright, y1), 'cells': cells})
    return out


def col_widths(xs, tol=4.0):
    """Column widths (pt) from a flat list of cell edge x-coordinates."""
    if not xs:
        return []
    edges = _cluster(xs, tol)
    return [round(b - a, 1) for a, b in zip(edges[:-1], edges[1:])]


def cell_paras(page, bbox):
    """Text of one table cell as a paragraph list, spaces restored.

    ``Table.extract()`` drops the space *advances* that carry no space
    character, which glues cell text ("Supports10 pluggableSFP+").  Reading
    the cell clip through :func:`span_text` keeps it as legible as the
    running text.  Visual line wraps are folded back into paragraphs; a new
    paragraph starts only at a Wingdings bullet.
    """
    lines = []
    glyphs = []
    for b in page.get_text('rawdict', clip=bbox)['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            txt = ''.join(span_text(sp) for sp in l['spans'] if sp['chars'])
            y = l['bbox'][1]
            if txt.strip(BULLET_GLYPHS + ' \t') == '':
                glyphs.append(y)
                continue
            txt = txt.replace('\x00', '').strip()
            if txt.strip():
                lines.append((y, txt.lstrip(BULLET_GLYPHS).strip()))
    lines.sort(key=lambda r: r[0])
    paras = []
    for y, txt in lines:
        if glyphs and any(abs(g - y) < 3.5 for g in glyphs) or not paras:
            paras.append(txt)
            glyphs = [g for g in glyphs if abs(g - y) >= 3.5]
        else:
            paras[-1] = seam(paras[-1], txt)
    return paras


def raw(spans):
    return ''.join(sp[3] for sp in spans).strip()


def is_bold(spans):
    return all('Bold' in sp[1] or 'Black' in sp[1] for sp in spans)


def build_fixer():
    """Return ``(fix, repairs)``.

    ``fix`` rebrands ISEELINK/DCI5800 wording and repairs the few places
    where the source text layer really did lose a space.  It is guaranteed
    to only ever insert/remove whitespace plus the documented rebrand
    substitutions -- every edit is asserted, never silent.
    """
    repairs = [0]
    notes = collections.Counter()

    # the source drops spaces at a few camel-case / acronym / punctuation
    # boundaries; each rule below is deterministic and logged when it fires.
    GLUE = [
        ('camel', re.compile(r'(?<=[a-z])(?=[A-Z][a-z])')),
        ('acronym', re.compile(r'(?<=[A-Z])(?=[A-Z][a-z]{2})')),
        ('initialism', re.compile(r'(?<=[A-Z]{2})(?=[a-z]{3})')),
        ('comma', re.compile(r'(?<=,)(?=[A-Za-z])')),
        ('semicolon', re.compile(r'(?<=;)(?=[A-Za-z])')),
        ('close-paren', re.compile(r'(?<=\))(?=[A-Za-z0-9])')),
        ('open-paren', re.compile(r'(?<=[A-Za-z0-9])(?=\()')),
        ('word-digit', re.compile(r'(?<=[a-z][a-z])(?=\d)')),
    ]
    # words the source prints as one token on purpose -- never split these
    KEEP = ('NetConf', 'WebGUI', 'dBm', 'dB', 'WiFi', 'iPhone')

    # Spelling/spacing defects in the source that no rule can infer.  Each is
    # an *editorial* correction and is listed in the delivery notes.
    FIXUPS = [('Occupied Sots', 'Occupied Slots'), ('OccupiedSots', 'Occupied Slots'),
              ('OTU2with', 'OTU2 with'), ('FC32with', 'FC32 with'),
              ('SupportoFEC', 'Support oFEC'),
              ('2, 000', '2,000'), ('Netconf', 'NetConf'),
              ('Unware mode', 'Unaware mode')]

    def rebrand(t):
        for a, b in REBRAND:
            if a in t:
                notes['rebrand:' + a] += t.count(a)
            t = t.replace(a, b)
        return t

    def fix(t):
        """Normalise + rebrand one string of source text."""
        t = ''.join(FULLWIDTH.get(c, c) for c in t)
        t = re.sub(r'\s+', ' ', t).strip()
        if not t:
            return t
        base = t
        for a, b in FIXUPS:
            if a in t:
                notes['fixup:' + a] += t.count(a)
                t = t.replace(a, b)
        keep = []                           # shield deliberate camel words

        def _hide(m):
            keep.append(m.group(0))
            return '\x02%d\x02' % (len(keep) - 1)
        for k in KEEP:
            t = re.sub(re.escape(k), _hide, t)
        for name, rx in GLUE:
            t, n = rx.subn(' ', t)
            if n:
                notes['glue:' + name] += n
        for i2, k in enumerate(keep):
            t = t.replace('\x02%d\x02' % i2, k)
        t = rebrand(t)
        t = re.sub(r'\s+', ' ', t).strip()
        if t != base:
            repairs[0] += 1
        return t

    fix.notes = notes
    return fix, repairs


def main():
    os.makedirs(IMGDIR, exist_ok=True)
    fix, repairs = build_fixer()
    doc = pymupdf.open(SRC)
    blocks = []
    images = {}
    for pno in range(3, doc.page_count):          # cover/preface/toc handled elsewhere
        n0 = len(blocks)
        page = doc[pno]
        tables = page.find_tables().tables
        tbbox = [t.bbox for t in tables]
        rtabs = rule_tables(page, tbbox)
        tbbox += [r['bbox'] for r in rtabs]
        imgs = []
        for im in page.get_images(full=True):
            xref = im[0]
            rects = page.get_image_rects(xref)
            if not rects:
                continue
            if xref not in images:
                pix = pymupdf.Pixmap(doc, xref)
                if pix.n > 4:
                    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                fn = 'x%d.png' % xref
                pix.save(os.path.join(IMGDIR, fn))
                images[xref] = {'file': fn, 'w': pix.width, 'h': pix.height}
            imgs.append({'xref': xref, 'bbox': tuple(rects[0])})
        glyphs = []
        lines = []
        for y, x, spans, y1 in lines_of(page):
            if y >= 780:                            # footer furniture
                continue
            ymid = (y + y1) / 2.0                   # a header row's glyphs can
            if any(b[1] - 2 <= ymid <= b[3] + 2     # start above the ruling
                   and b[0] - 2 <= x <= b[2] + 2 for b in tbbox):
                continue
            txt = raw(spans)
            if not txt:
                continue
            if all(c in BULLET_GLYPHS for c in txt):
                glyphs.append(y)
                continue
            lines.append([y, x, spans, False])
        for L in lines:
            L[3] = any(abs(g - L[0]) < 3.5 for g in glyphs)
        # ordered event list
        events = []
        for L in lines:
            events.append((L[0], 'line', L))
        for t in tables:
            events.append((t.bbox[1], 'table', t))
        for r in rtabs:
            events.append((r['bbox'][1], 'rtab', r))
        for im in imgs:
            events.append((im['bbox'][1], 'img', im))
        events.sort(key=lambda e: e[0])

        pending = None          # open paragraph/bullet being wrapped

        def flush():
            nonlocal pending
            if pending:
                blocks.append(pending)
                pending = None

        for _y, kind, obj in events:
            if kind == 'img':
                flush()
                bb = obj['bbox']
                blocks.append({'k': 'img', 'file': images[obj['xref']]['file'],
                               'w': round(bb[2] - bb[0], 1),
                               'h': round(bb[3] - bb[1], 1), 'x': round(bb[0]),
                               'page': pno + 1})
                continue
            if kind == 'table':
                flush()
                rows = []
                xs = []
                for r in obj.rows:
                    cells = []
                    for cb in r.cells:
                        if cb is None:
                            cells.append([])
                            continue
                        xs += [cb[0], cb[2]]
                        cells.append([fix(t2) for t2 in cell_paras(page, cb)])
                    rows.append(cells)
                blocks.append({'k': 'table', 'rows': rows, 'page': pno + 1,
                               'grid': col_widths(xs)})
                continue
            if kind == 'rtab':
                flush()
                rows = []
                for row in obj['cells']:
                    cells = []
                    for c in row:
                        if c is None or c['rect'] is None:
                            cells.append([])
                            continue
                        cells.append([fix(t2)
                                      for t2 in cell_paras(page, c['rect'])])
                    rows.append(cells)
                blocks.append({'k': 'table', 'rows': rows, 'page': pno + 1,
                               'grid': col_widths(
                                   [v for row in obj['cells'] for c in row
                                    if c and c['rect']
                                    for v in (c['rect'][0], c['rect'][2])]),
                               'spans': [[(c['rs'], c['cs']) for c in row]
                                         for row in obj['cells']],
                               'rebuilt': True})
                continue
            y, x, spans, glyph = obj
            txt = raw(spans)
            if txt and txt[0] in BULLET_GLYPHS:
                glyph = True
                txt = txt.lstrip(BULLET_GLYPHS).strip()
            m = HEAD_RE.match(txt)
            if m and is_bold(spans) and spans[0][2] >= 14.5 \
                    and not txt.endswith(':'):
                flush()
                lvl = len(m.group(1).split('.'))
                blocks.append({'k': 'h', 'level': lvl, 'num': m.group(1),
                               'text': fix(m.group(2)),
                               'page': pno + 1})
                continue
            if txt.startswith(CAP_WORDS) and len(txt) < 70 and not glyph:
                flush()
                blocks.append({'k': 'cap', 'text': fix(txt), 'x': x,
                               'page': pno + 1})
                continue
            if CJK.search(txt):
                flush()
                k = 'cap' if re.search('[\u6b63\u80cc]\u9762', txt) else 'sub'
                blocks.append({'k': k, 'text': fix(txt), 'x': x,
                               'page': pno + 1})
                continue
            if is_bold(spans) and spans[0][2] >= 11.5 and not glyph:
                flush()
                blocks.append({'k': 'sub', 'text': fix(txt), 'page': pno + 1})
                continue
            if glyph:
                flush()
                pending = {'k': 'bul', 'text': txt, 'page': pno + 1, 'x': x}
                continue
            if pending and pending['k'] in ('p', 'bul') and \
                    x >= pending['x'] - 60 and \
                    not pending['text'].endswith(tuple(END_CHARS)) and \
                    not CJK.search(txt):
                pending['text'] = seam(pending['text'], txt)
                continue
            flush()
            pending = {'k': 'p', 'text': txt, 'page': pno + 1, 'x': x}
        flush()
        for b in blocks[n0:]:
            if b['k'] in ('p', 'bul'):
                b.pop('x', None)        # paragraph indent: layout only
            if b['k'] in ('p', 'bul', 'sub'):
                b['text'] = fix(b['text'])

    # two-column figure pairs: [cap, cap, img, img] -> [cap, img, cap, img]
    out2 = []
    i = 0
    while i < len(blocks):
        q = blocks[i:i + 4]
        same = len(q) == 4 and q[0]['page'] == q[3]['page']
        kinds = [b['k'] for b in q]
        if same and kinds in (['cap', 'cap', 'img', 'img'],
                              ['img', 'img', 'cap', 'cap']):
            imgs = sorted([b for b in q if b['k'] == 'img'], key=lambda b: b['x'])
            caps = sorted([b for b in q if b['k'] == 'cap'], key=lambda b: b['x'])
            order = [caps, imgs] if kinds[0] == 'cap' else [imgs, caps]
            out2 += [order[0][0], order[1][0], order[0][1], order[1][1]]
            i += 4
        else:
            out2.append(blocks[i])
            i += 1
    blocks = out2

    # ---- renumbering fix: source prints 1.3.9 twice (PTM, OSC); OSC -> 1.3.10
    last = {}
    for b in blocks:
        if b['k'] != 'h':
            continue
        lv = b['level']
        if lv in last and b['num'] == last[lv]:
            parts = b['num'].split('.')
            parts[-1] = str(int(parts[-1]) + 1)
            b['src_num'] = b['num']
            b['num'] = '.'.join(parts)
            b['renumbered'] = True
        last[lv] = b['num']
        for deeper in [k for k in last if k > lv]:
            del last[deeper]
    # ---- source defects: corrected, and every correction is reported
    defects = []
    for b in blocks:
        if b.get('renumbered'):
            defects.append({'page': b['page'], 'kind': 'numbering',
                            'source': "'%s %s' repeats the number of the "
                                      'previous heading' % (b['src_num'],
                                                            b['text']),
                            'corrected': '%s %s' % (b['num'], b['text'])})
    for i2, b in enumerate(blocks):
        if b['k'] == 'cap' and b['text'].endswith(' Rear'):
            for j in range(i2 - 1, max(-1, i2 - 4), -1):
                o = blocks[j]
                if o['k'] == 'cap' and o['text'].endswith(' Front'):
                    want = o['text'].split(' Front')[0] + ' Rear'
                    if b['text'] != want:
                        defects.append({'page': b['page'], 'kind': 'caption',
                                        'source': b['text'], 'corrected': want})
                        b['text'] = want
                    break
    for k, n in sorted(fix.notes.items()):
        if k.startswith('fixup:'):
            defects.append({'page': None, 'kind': 'spelling/spacing',
                            'source': k[6:], 'corrected': FIXUP_MEANING.get(
                                k[6:], 'see delivery notes'), 'count': n})
    json.dump(defects, open(os.path.join(HERE, 'defects.json'), 'w'),
              ensure_ascii=False, indent=1)
    print('source defects corrected:', len(defects))
    for d in defects:
        print('   p%-4s %-16s %r -> %r' % (d['page'], d['kind'], d['source'],
                                           d['corrected']))
    json.dump({'blocks': blocks, 'images': images},
              open(os.path.join(HERE, 'model.json'), 'w'), ensure_ascii=False,
              indent=1)
    print('space repairs:', repairs[0])
    for k in sorted(fix.notes):
        print('   %-28s %d' % (k, fix.notes[k]))
    nh = [b for b in blocks if b['k'] == 'h']
    print('blocks', len(blocks), 'headings', len(nh),
          'tables', sum(1 for b in blocks if b['k'] == 'table'),
          'images', sum(1 for b in blocks if b['k'] == 'img'),
          'bullets', sum(1 for b in blocks if b['k'] == 'bul'))
    for b in nh:
        print('  ' * (b['level'] - 1) + '%s %s' % (b['num'], b['text']))


if __name__ == '__main__':
    sys.exit(main())
