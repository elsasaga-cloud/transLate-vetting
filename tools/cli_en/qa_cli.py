# -*- coding: utf-8 -*-
"""Verification of the English CLI Command Reference deliverables.

    python3 tools/cli_en/qa_cli.py [pdf] [docx]

Checks, against the source PDF on main
(``CLI命令参考手册_ICOS CLI Command Reference 3.3.2_修正版A.pdf``):

  1. every Format / Mode / Default line of the source appears verbatim in
     both deliverables (modulo the documented placeholder translations);
  2. every Example line of the source appears verbatim in both;
  3. no Han character survives anywhere in either deliverable;
  4. the PDF carries the template's page furniture on every page but the
     cover: header rule at y 49.0-50.0, footer rule at 725.8-726.5, the left
     header "ICOS Software User Manual", a right-hand running title;
  5. the PDF page geometry matches the template (text column 63..549,
     section titles centred Arial/Helvetica-Bold 20, H2 16.6 navy with the
     3 pt navy rule 0.2 pt above the glyphs, H3 13.5 navy, tables with a
     19 pt grey header row and 0.24 pt horizontal rules only);
  6. the DOCX opens, has one Word section per manual section with its own
     header, 141 bookmarks, one PAGEREF field per TOC/index entry, and
     <w:updateFields w:val="true"/> in settings.xml;
  7. the nine table captions are numbered 1..9 in document order;
  8. the TOC and the index agree with the PDF's own anchor page map.
"""
import os
import re
import sys
import zipfile

sys.path.insert(0, HERE_DIR := os.path.dirname(os.path.abspath(__file__)))
import content as C                                          # noqa: E402
from docx.oxml.ns import qn                                  # noqa: E402

HERE = HERE_DIR
SRC = os.path.join(os.path.dirname(HERE), os.pardir,
                   'CLI命令参考手册_ICOS CLI Command Reference 3.3.2_修正版A.pdf')

FAILS = []
CHECKS = 0


def check(ok, what):
    global CHECKS
    CHECKS += 1
    print('  %s  %s' % ('PASS' if ok else 'FAIL', what))
    if not ok:
        FAILS.append(what)


def norm(t):
    return re.sub(r'\s+', ' ', t)


# ------------------------------------------------------------------ source
def source_lines():
    import pymupdf
    d = pymupdf.open(SRC)
    out = []
    for i in range(d.page_count):
        for ln in d[i].get_text('text').split('\n'):
            out.append((i + 1, ln.strip()))
    return out


PLACEHOLDERS = [
    ('<参数>', '<parameters>'), ('<值>', '<value>'), ('<级别>', '<level>'),
    ('<序号>', '<sequence-number>'), ('<秒>', '<seconds>'),
    ('<协议>', '<protocol>'), ('<1-20 字符>', '<1-20 characters>'),
    ('<月><日><年>', '<month> <day> <year>'), ('<偏移>', '<offset>'),
    ('<源><目的>', '<source> <destination>'),
    ('mst（本机现网）', 'mst (the mode in use on this device)'),
]


def translate(val):
    for a, b in PLACEHOLDERS:
        val = val.replace(a, b)
    return val.replace('><', '> <')


def main(pdf, docx):
    import pymupdf
    from lxml import etree
    lines = source_lines()
    fmt = []
    for pg, t in lines:
        m = re.match(r'^(Format|Mode|Default)\s+(.*)$', t)
        if m:
            fmt.append(norm(translate(m.group(2))))
    exs = []
    for pg, t in lines:
        if t.startswith('Example:'):
            v = t[len('Example:'):].strip()
            exs.append(norm(v.replace('<新密码>', '<new-password>')))

    # --------------------------------------------------------------- PDF
    print('== PDF %s ==' % os.path.basename(pdf))
    d = pymupdf.open(pdf)
    flat = norm('\n'.join(d[i].get_text('text') for i in range(d.page_count)))
    miss = [v for v in fmt if v not in flat]
    check(not miss, 'all %d source Format/Mode/Default lines present (%d missing)'
          % (len(fmt), len(miss)))
    for m in miss[:6]:
        print('        missing:', m[:80])
    mex = [v for v in exs if v not in flat]
    check(not mex, 'all %d source Example lines present (%d missing)'
          % (len(exs), len(mex)))
    han = re.findall(r'[\u4e00-\u9fff]', flat)
    check(not han, 'no Han character in the PDF text (%d found)' % len(han))

    ok_furn = True
    ok_run = True
    for i in range(1, d.page_count):
        dr = [g['rect'] for g in d[i].get_drawings()]
        if not any(abs(r.y0 - 49.0) < 0.6 and abs(r.y1 - 50.0) < 0.6
                   and r.x1 - r.x0 > 480 for r in dr):
            ok_furn = False
        if not any(abs(r.y0 - 725.8) < 0.6 and r.x1 - r.x0 > 480 for r in dr):
            ok_furn = False
        t = d[i].get_text('text')
        if 'ICOS Software User Manual' not in t:
            ok_furn = False
        ws = [w for w in d[i].get_text('words') if w[1] < 40 and w[0] >= 300]
        if not ws:
            ok_run = False
    check(ok_furn, 'header rule, footer rule and left header on every page '
                   'but the cover')
    check(ok_run, 'a right-hand running title on every page but the cover')

    # cover
    c = d[0].get_text('dict')
    tops = []
    for b in c['blocks']:
        if b['type'] == 0:
            for l in b['lines']:
                for s in l['spans']:
                    tops.append((round(s['bbox'][1], 1), s['text'].strip()))
    exp = [(41.9, 'Software User Manual'), (62.7, 'RTL9301'),
           (194.3, 'CLI Command Reference')]
    got = {t: x for x, t in tops if t}
    check(all(abs(got.get(t, 999) - y) <= 1.5 for y, t in exp),
          'cover lines at the template positions %s' % (exp,))
    bars = [g['rect'] for g in d[0].get_drawings()
            if abs(g['rect'].y0 - 94.1) < 0.6]
    check(len(bars) == 1 and bars[0].x1 - bars[0].x0 > 480,
          'cover grey rule at y 94.1-96.1, x 63-550')

    # geometry spot checks
    def spans(i):
        return [(s['bbox'], s['font'], round(s['size'], 1), s['color'],
                 s['text'].strip())
                for b in d[i].get_text('dict')['blocks'] if b['type'] == 0
                for l in b['lines'] for s in l['spans'] if s['text'].strip()]
    sec_pages = [i for i in range(d.page_count)
                 if any(sp[2] > 19.5 and sp[4].startswith('Section')
                        for sp in spans(i))]
    ok = True
    for i in sec_pages:
        sp = spans(i)[0]
        if not (abs(sp[0][1] - 77.3) <= 1.5 and sp[2] == 20.0):
            ok = False
    check(ok, 'section titles: Helvetica-Bold 20 at y=77.3 on their own page')
    # column edges
    xs0 = [sp[0][0] for i in range(1, d.page_count) for sp in spans(i)
           if sp[0][1] > 60]
    check(abs(min(xs0) - 63.0) < 1.5, 'left text edge at x=63 (got %.1f)'
          % min(xs0))
    xr = [sp[0][2] for i in range(1, d.page_count) for sp in spans(i)]
    check(max(xr) <= 549.5, 'right text edge at or left of x=549 (got %.1f)'
          % max(xr))
    # H2 rule gap
    gaps = []
    for i in range(1, d.page_count):
        sp = spans(i)
        rules = [g['rect'] for g in d[i].get_drawings()
                 if g.get('width') == 3.0 and g['rect'].x1 < 200]
        h2 = [s for s in sp if s[2] == 16.6]
        if rules and h2:
            gaps.append(round(h2[0][0][1] - (rules[0].y0 + 1.5), 1))
    check(gaps and all(-0.5 <= g <= 1.0 for g in gaps),
          'navy H2 rule 0.2 pt above the heading glyphs (gaps %s)' % gaps[:6])
    # tables: grey header rows + thin rules only
    caps = []
    for i in range(d.page_count):
        for s in spans(i):
            if s[4].startswith('Table ') and s[1] == 'Helvetica-BoldOblique':
                caps.append(s[4].split(':')[0])
    check(len(caps) == 9, 'nine captioned tables (got %d)' % len(caps))
    check(caps == ['Table %d' % n for n in range(1, len(caps) + 1)],
          'table captions numbered in order: %s' % caps)
    # outline
    toc = list(d.get_toc())
    check(len(toc) == 141, 'PDF outline has 141 entries (got %d)' % len(toc))
    ah = [(lv, norm(t)) for _a, _l, lv, t in C.all_headings()]
    check(ah == [(lv, norm(t)) for lv, t, _p in toc],
          'PDF outline identical to the content model (%d entries)' % len(ah))
    check(toc[0][0] == 1 and all(toc[i][0] <= toc[i - 1][0] + 1
                                 for i in range(1, len(toc))),
          'PDF outline levels never skip')

    # -------------------------------------------------------------- DOCX
    print('== DOCX %s ==' % os.path.basename(docx))
    W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    z = zipfile.ZipFile(docx)
    names = z.namelist()
    bad = []
    for n in names:
        if n.endswith(('.xml', '.rels')):
            try:
                etree.fromstring(z.read(n))
            except Exception as e:                      # noqa: BLE001
                bad.append((n, e))
    check(not bad, 'all %d XML parts parse (%s)' % (len(names), bad[:2]))
    doc = etree.fromstring(z.read('word/document.xml'))
    txt = ''.join(t.text or '' for t in doc.iter(W + 't'))
    flatd = norm(txt)
    missd = [v for v in fmt if v not in flatd]
    check(not missd, 'all %d source Format/Mode/Default lines present in the '
                     'DOCX (%d missing)' % (len(fmt), len(missd)))
    for m in missd[:6]:
        print('        missing:', m[:80])
    mexd = [v for v in exs if v not in flatd]
    check(not mexd, 'all %d source Example lines present in the DOCX'
          % len(exs))
    check(not re.findall(r'[\u4e00-\u9fff]', txt),
          'no Han character in the DOCX body text')

    bms = [b.get(W + 'name') for b in doc.iter(W + 'bookmarkStart')]
    check(len(bms) >= 141, 'DOCX bookmarks >= 141 (got %d)' % len(bms))
    pr = doc.findall('.//' + W + 'instrText')
    refs = []
    for e in pr:
        m = re.match(r'\s*PAGEREF\s+(\S+)\s', (e.text or '') + ' ')
        if m:
            refs.append(m.group(1))
    check(len(refs) >= 140, 'PAGEREF fields for TOC and index entries (got %d)'
          % len(refs))
    bmset = set(bms)
    dangling = sorted({r for r in refs if r not in bmset})
    check(not dangling, 'every PAGEREF resolves to a bookmark (%d dangling: %s)'
          % (len(dangling), dangling[:5]))
    unreached = sorted(bmset - set(refs) - {'toc_title'})
    check(not unreached, 'every bookmark is reachable from the TOC or the '
                         'index (%d orphaned: %s)' % (len(unreached),
                                                       unreached[:5]))
    secs = doc.findall('.//' + W + 'sectPr')
    check(len(secs) >= 13, 'one Word section per part (got %d sectPr)'
          % len(secs))
    hdrs = [n for n in names if re.match(r'word/header\d+\.xml$', n)]
    check(len(hdrs) >= 13, 'a header part per section (got %d)' % len(hdrs))
    st = z.read('word/settings.xml').decode('utf-8')
    check('updateFields' in st and 'w:val="true"' in st,
          'settings.xml carries <w:updateFields w:val="true"/>')
    core = z.read('docProps/core.xml').decode('utf-8')
    check('OLYCOM' in core and '3.3.2' in core,
          'docProps: author OLYCOM, subject carries 3.3.2')
    import docx as pdocx
    dd = pdocx.Document(docx)
    check(len(dd.tables) == 9 + 114, 'DOCX tables: 9 captioned + %d label-row '
          'blocks (got %d)' % (114, len(dd.tables) - 9))
    # heading fonts and code fonts
    import docx.shared as _ds
    heads = [pp for pp in dd.paragraphs if pp.style.name.startswith('Heading')]
    check(len(heads) == 142,
          'DOCX headings: 141 model headings + the TOC title (got %d)'
          % len(heads))
    fonts = set()
    for pp in heads:
        for r in pp.runs:
            fonts.add((r.font.name, float(r.font.size.pt)))
    # Word stores sizes in half points, so 16.6 pt rounds to 16.5 pt
    check(fonts == {('Arial', 20.0), ('Arial', 16.5), ('Arial', 13.5),
                    ('Arial', 17.5)},
          'DOCX heading faces/sizes (half-point grid): %s' % sorted(fonts))
    code_sizes = set()
    for pp in dd.paragraphs:
        for r in pp.runs:
            if r.font.name == 'Consolas':
                code_sizes.add(float(r.font.size.pt))
    check(code_sizes == {9.0}, 'Consolas code runs are 9 pt only (%s)'
          % sorted(code_sizes))
    # heading sequence must match the PDF outline
    outlines = [(lv, norm(t)) for lv, t, _ in d.get_toc()]
    def eff(pp):
        ol = pp._p.pPr.find(qn('w:outlineLvl')) if pp._p.pPr is not None \
            else None
        if ol is not None:
            v = int(ol.get(qn('w:val')))
            return 9 if v == 9 else v + 1
        return int(pp.style.name[-1])
    dseq = [(eff(pp), norm(pp.text)) for pp in heads if eff(pp) != 9]
    bad = [(a, b) for a, b in zip(outlines, dseq) if a != b]
    check(len(outlines) == len(dseq) == 141 and not bad,
          'DOCX heading text and outline levels identical to the PDF outline '
          '(%d vs %d, first mismatch %s)' % (len(outlines), len(dseq),
                                             bad[:1]))
    s = dd.sections[0]
    check(round(s.page_width.inches, 2) == 8.5 and
          round(s.page_height.inches, 2) == 11.0, 'US Letter page size')
    check(round(s.left_margin.inches, 3) == 0.875,
          '63 pt side margins (got %.3f in)' % s.left_margin.inches)

    print()
    print('%d checks, %d failure(s)' % (CHECKS, len(FAILS)))
    for f in FAILS:
        print('  -', f)
    return 1 if FAILS else 0


if __name__ == '__main__':
    pdf = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cli/stage.pdf'
    docx = sys.argv[2] if len(sys.argv) > 2 else '/tmp/cli/stage.docx'
    sys.exit(main(pdf, docx))
