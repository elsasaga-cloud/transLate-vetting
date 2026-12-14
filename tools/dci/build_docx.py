# -*- coding: utf-8 -*-
"""Build the OM5800 product-specification DOCX from ``tools/dci/model.json``.

    python3 tools/dci/build_docx.py

The client template ``OM5800 DCI-BOX DWDM SYSTEM.docx`` is the layout source:
its cover, preface, symbols table, catalog field, styles, numbering, headers
and footers are kept verbatim; everything from the first content heading on
is replaced by the vetted model content.  Headings carry explicit outline
levels and _Toc bookmarks, and ``w:updateFields`` is switched on so Word
refreshes the catalog page numbers on open.
"""
import json
import os
import re
import tempfile

from lxml import etree

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Pt, Twips

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MODEL = os.path.join(HERE, 'model.json')
TOCJSON = os.path.join(HERE, 'toc.json')
IMGDIR = os.path.join(HERE, 'img')
TEMPLATE = os.path.join(ROOT, 'OM5800 DCI-BOX DWDM SYSTEM.docx')
OUT = os.path.join(ROOT, 'OM5800_DCI-BOX_DWDM_Product-Specification_EN.docx')

TEXT_DXA = 9429                    # template body width in twips
NAVY = '1F497D'
BODY_FONT = 'Arial Narrow'
CAP_WORDS = ('Product Diagram', 'Technical Specifications',
             'Working Principle', 'Application Diagram', 'Function Illustration')
BODY_START = 81                    # template body index of the first h1


# ------------------------------------------------------------- low level ----
def run_fmt(run, size=12, bold=False, color=None, font=BODY_FONT):
    rPr = run._r.get_or_add_rPr()
    rf = rPr.find(qn('w:rFonts'))
    if rf is None:
        rf = parse_xml('<w:rFonts %s/>' % nsdecls('w'))
        rPr.insert(0, rf)
    rf.set(qn('w:ascii'), font)
    rf.set(qn('w:hAnsi'), font)
    rf.set(qn('w:cs'), font)
    b = rPr.find(qn('w:b'))
    if b is None:
        b = parse_xml('<w:b %s/>' % nsdecls('w'))
        rPr.append(b)
    b.set(qn('w:val'), '1' if bold else '0')
    sz = rPr.find(qn('w:sz'))
    if sz is None:
        sz = parse_xml('<w:sz %s/>' % nsdecls('w'))
        rPr.append(sz)
    sz.set(qn('w:val'), str(int(size * 2)))
    if color:
        c = parse_xml('<w:color %s w:val="%s"/>' % (nsdecls('w'), color))
        rPr.append(c)


def para(doc, text='', style=None, align=None, size=12, bold=False,
         before=None, after=None, outline=None, keep=False):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    if align is not None:
        p.alignment = align
    if before is not None or after is not None:
        sp = parse_xml('<w:spacing %s/>' % nsdecls('w'))
        if before is not None:
            sp.set(qn('w:before'), str(before))
        if after is not None:
            sp.set(qn('w:after'), str(after))
        pPr.append(sp)
    if outline is not None:
        pPr.append(parse_xml('<w:outlineLvl %s w:val="%d"/>'
                             % (nsdecls('w'), outline)))
    if keep:
        pPr.append(parse_xml('<w:keepNext %s/>' % nsdecls('w')))
    if text:
        run_fmt(p.add_run(text), size=size, bold=bold)
    return p


_bm = [0]


def bookmark(p, text):
    _bm[0] += 1
    name = '_Toc%d' % (90000 + _bm[0])
    sid = str(90000 + _bm[0])
    p._p.insert(0, parse_xml('<w:bookmarkStart %s w:id="%s" w:name="%s"/>'
                             % (nsdecls('w'), sid, name)))
    p._p.append(parse_xml('<w:bookmarkEnd %s w:id="%s"/>'
                          % (nsdecls('w'), sid)))
    return name


def set_cell_width(cell, dxa):
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn('w:tcW'))
    if tcW is None:
        tcW = parse_xml('<w:tcW %s/>' % nsdecls('w'))
        tcPr.append(tcW)
    tcW.set(qn('w:w'), str(int(dxa)))
    tcW.set(qn('w:type'), 'dxa')


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml('<w:shd %s w:val="clear" w:color="auto" '
                          'w:fill="%s"/>' % (nsdecls('w'), fill)))


def table_props(tbl, grid):
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        '<w:tblBorders %s>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
        '</w:tblBorders>' % nsdecls('w')))
    tblPr.append(parse_xml('<w:tblLayout %s w:type="fixed"/>' % nsdecls('w')))
    tblPr.append(parse_xml('<w:tblInd %s w:w="122" w:type="dxa"/>'
                           % nsdecls('w')))
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl.autofit = False
    tot = float(sum(grid)) or 1.0
    widths = [max(500, int(TEXT_DXA * g / tot)) for g in grid]
    scale = TEXT_DXA / float(sum(widths))
    widths = [int(w * scale) for w in widths]
    for row in tbl.rows:
        for ci, cell in enumerate(row.cells):
            if ci < len(widths):
                set_cell_width(cell, widths[ci])
    return widths


def cell_text(cell, paras, size=9, bold=False, color=None):
    old_p = cell._tc.find(qn('w:p'))
    if old_p is not None:
        cell._tc.remove(old_p)
    for t in (paras or ['']):
        p = cell.add_paragraph()
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml('<w:spacing %s w:before="40" w:after="40" '
                             'w:line="246" w:lineRule="exact"/>' % nsdecls('w')))
        run_fmt(p.add_run(t), size=size, bold=bold, color=color)


def looks_header(row):
    cells = [c[0].strip() for c in row if c and c[0].strip()]
    if not cells:
        return False
    return all(len(t) <= 34 and not re.search(r'\d', t) for t in cells)


_FIT = {}


def fit_image(path):
    """Cache a delivery-sized copy: alpha flattened, long side <= 1600 px,
    photographs as JPEG, line art as PNG (keeps the package small)."""
    if path in _FIT:
        return _FIT[path]
    from PIL import Image as PILImage
    cache = os.path.join(tempfile.gettempdir(), 'dci_fit')
    os.makedirs(cache, exist_ok=True)
    im = PILImage.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = PILImage.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg.convert('RGB')
    else:
        im = im.convert('RGB')
    if max(im.size) > 1600:
        f = 1600.0 / max(im.size)
        im = im.resize((int(im.size[0] * f), int(im.size[1] * f)),
                       PILImage.LANCZOS)
    probe = im.resize((96, 96))
    cols = probe.getcolors(96 * 96)
    line_art = cols is not None and len(cols) <= 24
    out = os.path.join(cache, '%s_%d%s' % (
        os.path.basename(path)[:-4], int(os.path.getmtime(path)),
        '.png' if line_art else '.jpg'))
    if not os.path.exists(out):
        if line_art:
            im.save(out, optimize=True)
        else:
            im.save(out, quality=88)
    _FIT[path] = out
    return out


# ------------------------------------------------------------------ main ----
def build():
    model = json.load(open(MODEL))
    blocks = model['blocks']
    toc = json.load(open(TOCJSON))
    doc = Document(TEMPLATE)
    body = doc.element.body

    # ---- drop the template's stale body content, keep front matter + sectPr
    kids = list(body)
    sect = kids[-1]
    assert sect.tag == qn('w:sectPr')
    for el in kids[BODY_START:len(kids) - 1]:
        body.remove(el)

    # ---- fresh issue date on the cover
    for el in list(body)[:BODY_START]:
        if el.tag == qn('w:p'):
            txt = ''.join(n.text or '' for n in el.iter(qn('w:t')))
            if txt.strip().startswith('Issue Date:'):
                for n in el.iter(qn('w:t')):
                    if n.text and 'Issue Date' in n.text:
                        n.text = 'Issue Date: 2026-12'

    # ---- rebuild the cached catalog entries inside the kept TOC field
    pages = {e['text']: e['page'] for e in toc}
    entries = [e for e in toc if e['level'] <= 2]
    anchor = None
    for el in list(body)[:BODY_START]:
        if el.tag != qn('w:p'):
            continue
        has_toc = any(ins.text and ins.text.strip().startswith('TOC')
                      for ins in el.iter(qn('w:instrText')))
        st = el.find(qn('w:pPr') + '/' + qn('w:pStyle'))
        is_entry = st is not None and st.get(qn('w:val')) in ('15', '16', '17')
        if has_toc:
            anchor = el
        elif is_entry:
            body.remove(el)
    if anchor is not None:
        # keep pPr + field begin/instr/separate, drop the stale cached entry
        keep = True
        for ch in list(anchor):
            if ch.tag == qn('w:pPr'):
                continue
            if keep:
                for fc in ch.iter(qn('w:fldChar')):
                    if fc.get(qn('w:fldCharType')) == 'separate':
                        keep = False
                continue
            anchor.remove(ch)
        idx = list(body).index(anchor)
        made = []
        for e in entries:
            p = doc.add_paragraph()
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml('<w:pStyle %s w:val="%s"/>'
                                 % (nsdecls('w'), ['15', '16', '17'][e['level']])))
            pPr.append(parse_xml(
                '<w:tabs %s><w:tab w:val="right" w:leader="dot" w:pos="%d"/>'
                '</w:tabs>' % (nsdecls('w'), TEXT_DXA)))
            r1 = p.add_run(e['text'])
            run_fmt(r1, size=10.5)
            r2 = p.add_run('\t%d' % pages.get(e['text'], 1))
            run_fmt(r2, size=10.5)
            made.append(p._p)
            body.remove(p._p)
        for i, p in enumerate(made):
            body.insert(idx + 1 + i, p)

    # ---- Word: refresh fields (catalog page numbers) when the file opens
    settings = doc.settings.element
    if settings.find(qn('w:updateFields')) is None:
        settings.append(parse_xml('<w:updateFields %s w:val="true"/>'
                                  % nsdecls('w')))

    # ---------------------------------------------------------------- content
    H = {1: (16, 0, 240, 120), 2: (14, 1, 200, 100),
         3: (13, 2, 180, 80), 4: (12, 3, 160, 60)}
    i = 0
    while i < len(blocks):
        b = blocks[i]
        q = blocks[i:i + 4]
        if (len(q) == 4 and [x['k'] for x in q] == ['img', 'cap', 'img', 'cap']
                and q[0]['page'] == q[3]['page']):
            tbl = doc.add_table(rows=2, cols=2)
            tblPr = tbl._tbl.tblPr
            tblPr.append(parse_xml('<w:tblLayout %s w:type="fixed"/>'
                                   % nsdecls('w')))
            tbl.autofit = False
            w0 = max(q[0]['w'], 60.0)
            w1 = max(q[2]['w'], 60.0)
            tot = w0 + w1
            cw = [TEXT_DXA * w0 / tot, TEXT_DXA * w1 / tot]
            for ci in (0, 1):
                img, cap = q[ci * 2], q[ci * 2 + 1]
                set_cell_width(tbl.cell(0, ci), cw[ci])
                set_cell_width(tbl.cell(1, ci), cw[ci])
                cell = tbl.cell(0, ci)
                cell._tc.remove(cell._tc.find(qn('w:p')))
                p = cell.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(fit_image(os.path.join(
                    IMGDIR, img['file'])), width=Pt(cw[ci] / 20.0 - 6))
                cp = tbl.cell(1, ci).paragraphs[0]
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run_fmt(cp.add_run(cap['text']), size=9)
            i += 4
            continue
        k = b['k']
        if k == 'h':
            size, lvl, before, after = H[min(b['level'], 4)]
            num = b['num'] + ('.' if b['level'] == 1 else '')
            p = para(doc, '%s %s' % (num, b['text']),
                     size=size, bold=True, before=before, after=after,
                     outline=lvl, keep=True)
            bookmark(p, b['text'])
        elif k == 'sub' or (k == 'cap' and b['text'].startswith(CAP_WORDS)):
            para(doc, b['text'], size=12, bold=True, before=140, after=60,
                 keep=True)
        elif k == 'cap':
            para(doc, b['text'], size=9, align=WD_ALIGN_PARAGRAPH.CENTER,
                 before=40, after=120)
        elif k == 'p':
            para(doc, b['text'], size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                 after=60)
        elif k == 'bul':
            p = doc.add_paragraph()
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml('<w:pStyle %s w:val="27"/>' % nsdecls('w')))
            pPr.append(parse_xml('<w:numPr %s><w:ilvl w:val="0"/>'
                                 '<w:numId w:val="8"/></w:numPr>'
                                 % nsdecls('w')))
            run_fmt(p.add_run(b['text']), size=12)
        elif k == 'img':
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            w = min(b['w'], TEXT_DXA / 20.0)
            p.add_run().add_picture(fit_image(os.path.join(IMGDIR,
                                                           b['file'])),
                                    width=Pt(w))
        elif k == 'table':
            grid = b.get('grid') or [1] * max(len(r) for r in b['rows'])
            ncols = max(len(r) for r in b['rows'])
            if len(grid) != ncols:
                grid = [1] * ncols
            tbl = doc.add_table(rows=len(b['rows']), cols=ncols)
            widths = table_props(tbl, grid)
            spans = b.get('spans')
            if spans:
                for ri, row in enumerate(spans):
                    for ci, sp in enumerate(row):
                        rs, cs = sp
                        if rs > 1 or cs > 1:
                            a = tbl.cell(ri, ci)
                            c = tbl.cell(min(ri + rs - 1, len(b['rows']) - 1),
                                         min(ci + cs - 1, ncols - 1))
                            a.merge(c)
            hdr = looks_header(b['rows'][0]) if b['rows'] else False
            covered = set()
            if spans:
                for ri, row in enumerate(spans):
                    for ci, sp in enumerate(row):
                        rs, cs = sp
                        for dr in range(rs):
                            for dc in range(cs):
                                if dr or dc:
                                    covered.add((ri + dr, ci + dc))
            for ri, row in enumerate(b['rows']):
                for ci in range(ncols):
                    if (ri, ci) in covered:
                        continue          # swallowed by a merge above/left
                    cell = tbl.cell(ri, ci)
                    paras_ = row[ci] if ci < len(row) else []
                    if hdr and ri == 0:
                        shade(cell, NAVY)
                        cell_text(cell, paras_, size=9, bold=True,
                                  color='FFFFFF')
                    else:
                        cell_text(cell, paras_, size=9)
            para(doc, '', size=6, after=60)
        i += 1

    cp = doc.core_properties
    cp.title = 'OM5800 Product Specification'
    cp.author = 'Shenzhen Olycom Technology Co., Ltd.'
    cp.subject = 'OM5800 DCI-BOX DWDM System'
    doc.save(OUT)
    prune_media(OUT)
    print('wrote', os.path.relpath(OUT, ROOT))


def prune_media(path):
    """Drop template media the rebuilt body no longer references."""
    import zipfile
    import shutil
    zin = zipfile.ZipFile(path)
    names = zin.namelist()
    refs = set()
    holders = [n for n in names if n.endswith('.rels')]
    rels = {}
    for h in holders:
        root = etree.fromstring(zin.read(h))
        keep = []
        for rel in root:
            tgt = rel.get('Target')
            used = True
            if tgt.startswith('media/'):
                used = False          # decided below, per referencing part
            keep.append((rel, tgt, used))
        rels[h] = keep
    # which media does each part reference?
    users = {'word/document.xml': 'word/_rels/document.xml.rels'}
    for n in names:
        if re.match(r'word/(header|footer)\d+\.xml$', n):
            users[n] = 'word/_rels/%s.rels' % os.path.basename(n)
    referenced = set()
    for part, relfile in users.items():
        if part not in names or relfile not in rels:
            continue
        root = etree.fromstring(zin.read(part))
        ids = set()
        for el in root.iter():
            for attr in ('embed', 'id', 'link'):
                v = el.get('{http://schemas.openxmlformats.org/officeDocument/'
                           '2006/relationships}%s' % attr)
                if v:
                    ids.add(v)
        for rel, tgt, used in rels[relfile]:
            if rel.get('Id') in ids and tgt.startswith('media/'):
                referenced.add('word/' + tgt)
    dropped = 0
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for n in names:
            if n.startswith('word/media/') and n not in referenced:
                dropped += 1
                continue
            data = zin.read(n)
            if n in rels:
                drop_ids = [rel.get('Id') for rel, tgt, used in rels[n]
                            if tgt.startswith('media/')
                            and 'word/' + tgt not in referenced]
                if drop_ids:
                    root = etree.fromstring(data)
                    for rel in list(root):
                        if rel.get('Id') in drop_ids:
                            root.remove(rel)
                    data = etree.tostring(root, xml_declaration=True,
                                          encoding='UTF-8', standalone=True)
            zout.writestr(n, data)
    zin.close()
    shutil.move(tmp, path)
    print('pruned %d unreferenced media parts' % dropped)


if __name__ == '__main__':
    build()
