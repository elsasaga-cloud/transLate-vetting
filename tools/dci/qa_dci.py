# -*- coding: utf-8 -*-
"""QA gate for the OM5800 product-specification deliverables.

    python3 tools/dci/qa_dci.py

Checks, against ``model.json`` (the vetted source of truth):
  1. completeness   -- every normalized source-PDF text line is present in
                       the model (0 uncovered lines);
  2. PDF            -- heading outline, every paragraph / bullet / caption /
                       table cell string present, branding and CJK clean;
  3. DOCX           -- same coverage, 40 outlined headings, table and image
                       counts, catalog field intact, single section with the
                       template header/footer, updateFields on.
Exit code 0 = all checks pass.
"""
import json
import os
import re
import sys
import unicodedata

import io
import zipfile

import numpy as np
import pymupdf
from PIL import Image
from docx import Document
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PDF = os.path.join(ROOT, 'OM5800_DCI-BOX_DWDM_Product-Specification_EN.pdf')
DOCX = os.path.join(ROOT,
                    'OM5800_DCI-BOX_DWDM_Product-Specification_EN.docx')
SRC = os.path.join(ROOT,
                   'ISEELINK-DCI5800_Product Specifications A3 261210.pdf')

FAILS = []
COUNT = [0]


def check(name, ok, detail=''):
    COUNT[0] += 1
    print('%-4s %s%s' % ('PASS' if ok else 'FAIL', name,
                         (' -- ' + detail) if detail else ''))
    if not ok:
        FAILS.append(name)


def norm(t):
    t = unicodedata.normalize('NFKC', t)
    return re.sub(r'[^0-9a-z]', '', t.lower())


def model_strings(model):
    out = []
    for b in model['blocks']:
        if b['k'] == 'table':
            for row in b['rows']:
                for cell in row:
                    out += [c for c in cell if c.strip()]
        elif b.get('text'):
            out.append(b['text'])
    return out


def main():
    model = json.load(open(os.path.join(HERE, 'model.json')))
    blocks = model['blocks']
    strings = model_strings(model)

    # ---------------------------------------------- 1. model completeness
    sys.path.insert(0, HERE)
    import extract as EX
    fix, _ = EX.build_fixer()
    doc = pymupdf.open(SRC)
    missing = []
    blob = norm(' '.join(strings))
    for pno in range(3, doc.page_count):
        for y, x, spans, y1 in EX.lines_of(doc[pno]):
            raw = ''.join(sp[3] for sp in spans).strip()
            if not raw or y >= 780:
                continue
            raw = raw.lstrip(EX.BULLET_GLYPHS).strip()
            m = EX.HEAD_RE.match(raw)
            if m and m.group(2):
                raw = m.group(2)
            t = norm(fix(raw))
            if t and t not in blob:
                missing.append((pno + 1, raw))
    check('completeness: every source line inside model.json',
          not missing, '%d uncovered' % len(missing))
    for pno, raw in missing[:10]:
        print('        p%d %r' % (pno, raw))

    # ---------------------------------------------------------- 2. the PDF
    pdf = pymupdf.open(PDF)
    hf = ('Professional Fiber Optic', 'Shenzhen Olycom Technology',
          'Web:', 'E-mail:', 'VR Link:')

    def page_body(i):
        out = []
        for ln in pdf[i].get_text().splitlines():
            t = ln.strip()
            if not t or t == str(i + 1) or t.startswith(hf):
                continue
            out.append(t)
        return ' '.join(out)

    ptext = norm(' '.join(page_body(i) for i in range(pdf.page_count)))
    miss = [s for s in strings if norm(s) and norm(s) not in ptext]
    check('PDF: all %d model strings present' % len(strings), not miss,
          '%d missing' % len(miss))
    for s in miss[:8]:
        print('        missing %r' % s)
    toc = pdf.get_toc()
    heads = [b for b in blocks if b['k'] == 'h']
    check('PDF: %d bookmarked headings' % len(heads), len(toc) == len(heads),
          'got %d' % len(toc))
    check('PDF: bookmark texts match model',
          [t[1] for t in toc] == ['%s %s' % (b['num'] + ('.' if b['level'] == 1
                                                        else ''), b['text'])
                                  for b in heads])
    raw_pdf = ' '.join(page_body(i) for i in range(pdf.page_count))
    check('PDF: no source branding left',
          not re.search(r'ISEELINK|DCI\s?5800', raw_pdf, re.I))
    check('PDF: no CJK left',
          not re.search(r'[\u4e00-\u9fff]', raw_pdf))
    check('PDF: A4 portrait throughout',
          all(abs(p.rect.width - 595.28) < 1 and abs(p.rect.height - 841.89) < 1
              for p in pdf))
    check('PDF: header/footer on every page',
          all('Shenzhen Olycom Technology Co., Ltd.' in pdf[i].get_text()
              and 'www.olycom.com.cn' in pdf[i].get_text()
              for i in range(pdf.page_count)))
    check('PDF: page count sane', 60 <= pdf.page_count <= 100,
          '%d pages' % pdf.page_count)

    # --------------------------------------------------------- 3. the DOCX
    d = Document(DOCX)
    body = list(d.element.body)
    dtext = norm(' '.join(n.text or ''
                          for n in d.element.body.iter(qn('w:t'))))
    miss = [s for s in strings if norm(s) and norm(s) not in dtext]
    check('DOCX: all %d model strings present' % len(strings), not miss,
          '%d missing' % len(miss))
    for s in miss[:8]:
        print('        missing %r' % s)
    outlined = [el for el in body
                if el.tag == qn('w:p')
                and el.find(qn('w:pPr') + '/' + qn('w:outlineLvl')) is not None]
    check('DOCX: %d outlined headings' % len(heads),
          len(outlined) == len(heads), 'got %d' % len(outlined))
    n_tbl = sum(1 for el in body if el.tag == qn('w:tbl'))
    pairs = 0
    i = 0
    while i < len(blocks):
        q = blocks[i:i + 4]
        if (len(q) == 4 and [x['k'] for x in q] == ['img', 'cap', 'img', 'cap']
                and q[0]['page'] == q[3]['page']):
            pairs += 1
            i += 4
            continue
        i += 1
    front_tbl = sum(1 for el in body[:body.index(outlined[0])]
                    if el.tag == qn('w:tbl'))
    check('DOCX: table count = 79 model + %d pairs + %d front matter'
          % (pairs, front_tbl),
          n_tbl == len([b for b in blocks if b['k'] == 'table']) + pairs
          + front_tbl, 'got %d' % n_tbl)
    n_img = sum(1 for _ in d.element.body.iter(qn('w:drawing')))
    front_img = sum(1 for el in body[:body.index(outlined[0])]
                    for _ in el.iter(qn('w:drawing')))
    check('DOCX: image count = 83 model + %d front matter' % front_img,
          n_img == len([b for b in blocks if b['k'] == 'img']) + front_img,
          'got %d' % n_img)
    raw_docx = ' '.join(n.text or ''
                        for n in d.element.body.iter(qn('w:t')))
    check('DOCX: no source branding left',
          not re.search(r'ISEELINK|DCI\s?5800', raw_docx, re.I))
    check('DOCX: no CJK left', not re.search(r'[\u4e00-\u9fff]', raw_docx))
    seq = []
    for el in body:
        for fc in el.iter(qn('w:fldChar')):
            seq.append(fc.get(qn('w:fldCharType')))
    check('DOCX: catalog field intact (begin/separate ... end)',
          seq[:2] == ['begin', 'separate'] and seq[-1] == 'end',
          str(seq[:3]) + '...' + str(seq[-2:]))
    check('DOCX: updateFields on',
          d.settings.element.find(qn('w:updateFields')) is not None)
    check('DOCX: single section with template header+footer',
          len(d.sections) == 1 and
          len(d.sections[0]._sectPr.findall(qn('w:headerReference'))) == 1 and
          len(d.sections[0]._sectPr.findall(qn('w:footerReference'))) == 1)
    check('DOCX: issue date updated',
          'Issue Date: 2026-12' in raw_docx)

    # --------------------------------------- 4. raster brand audit (images)
    def plate_clean(im, thr=14):
        """0 = the Iseelink/光派通信 name-plate area carries no ink ghost."""
        a = np.asarray(im.convert('RGB')).astype(int)
        h, w, _ = a.shape
        sx, sy = w / 1941.0, h / 649.0
        x0, y0 = int(90 * sx) + 4, int(316 * sy) + 4
        x1, y1 = int(515 * sx) - 4, int(448 * sy) - 4
        chk = a[y0:y1, x0:x1].sum(axis=2) / 3.0
        med = np.median(chk, axis=1, keepdims=True)
        return int((np.abs(chk - med) > thr).sum())

    check('images: x141 name plate blank in tools/dci/img',
          plate_clean(Image.open(os.path.join(HERE, 'img', 'x141.png'))) == 0)
    z = zipfile.ZipFile(DOCX)
    worst, seen = None, 0
    for n in z.namelist():
        if n.startswith('word/media/') and n.lower().endswith(
                ('.png', '.jpg', '.jpeg')):
            im = Image.open(io.BytesIO(z.read(n)))
            if im.size[0] > 800 and abs(im.size[0] / im.size[1]
                                        - 1941 / 649.0) < 0.02:
                seen += 1
                worst = max(worst or 0, plate_clean(im))
    check('images: x141 name plate blank inside DOCX package',
          seen == 1 and worst == 0, 'copies=%d worst=%s' % (seen, worst))

    print('\n%d checks, %d failed' % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
