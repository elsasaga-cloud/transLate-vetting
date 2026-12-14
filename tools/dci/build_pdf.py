# -*- coding: utf-8 -*-
"""Render ``tools/dci/model.json`` as the OM5800 product-specification PDF.

    python3 tools/dci/build_pdf.py

The layout follows the client template ``OM5800 DCI-BOX DWDM SYSTEM.docx``:
A4 portrait with the same page margins, the Olycom logo header (slogan +
company line), the Web / E-mail / VR Link footer with the page number, flat
sans-serif body text, navy table header rows, centred figure captions and a
"Catalog" built from the heading outline.  Front matter (cover, preface,
symbols table) is read straight out of the template so that the PDF and the
DOCX agree word for word.

Also writes ``tools/dci/toc.json`` -- heading outline with page numbers --
which ``build_docx.py`` uses for the cached Word TOC entries.
"""
import json
import os
import re
import tempfile

from docx import Document
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MODEL = os.path.join(HERE, 'model.json')
IMGDIR = os.path.join(HERE, 'img')
TEMPLATE = os.path.join(ROOT, 'OM5800 DCI-BOX DWDM SYSTEM.docx')
OUT = os.path.join(ROOT, 'OM5800_DCI-BOX_DWDM_Product-Specification_EN.pdf')
TOCJSON = os.path.join(HERE, 'toc.json')

PAGE_W, PAGE_H = A4
MARGIN = 61.7                      # template: 782955 EMU
TOP_INSET, BOTTOM_INSET = 74.0, 80.0
TEXT_W = PAGE_W - 2 * MARGIN       # 471.9 pt, matches the template's grid
NAVY = colors.HexColor('#1F497D')
LINK = colors.HexColor('#0000FF')

CAP_WORDS = ('Product Diagram', 'Technical Specifications',
             'Working Principle', 'Application Diagram', 'Function Illustration')
BULLET = '\u25c6'                  # Wingdings 0x6C, the template's bullet
FONT_DIR = '/usr/share/fonts/truetype/dejavu'


# ----------------------------------------------------------------- fonts ----
def register_fonts():
    """DejaVu Sans stands in for Arial Narrow (absent from this sandbox) and
    covers the technical characters the source uses: <=, >=, degC, x, +/-."""
    # this sandbox ships no oblique cut, so italic falls back to upright
    for name, fn in (('Body', 'DejaVuSans.ttf'),
                     ('Body-Bold', 'DejaVuSans-Bold.ttf'),
                     ('Body-It', 'DejaVuSans.ttf'),
                     ('Body-BoldIt', 'DejaVuSans-Bold.ttf')):
        pdfmetrics.registerFont(TTFont(name, os.path.join(FONT_DIR, fn)))
    pdfmetrics.registerFontFamily('Body', normal='Body', bold='Body-Bold',
                                  italic='Body-It', boldItalic='Body-BoldIt')


def styles():
    def st(name, **kw):
        base = dict(fontName='Body', fontSize=10.5, leading=13.6,
                    alignment=TA_JUSTIFY, spaceAfter=5, wordWrap=None,
                    splitLongWords=False)
        base.update(kw)
        return ParagraphStyle(name, **base)

    s = {
        'cover-title': st('cover-title', fontSize=21, leading=25, bold=False,
                          fontName='Body-Bold', spaceAfter=2,
                          alignment=TA_LEFT),
        'cover-line': st('cover-line', fontSize=10.5, leading=15,
                         alignment=TA_LEFT),
        'title': st('title', fontSize=21, leading=25, alignment=TA_CENTER,
                    spaceBefore=0, spaceAfter=14),
        'pref': st('pref', fontSize=13, leading=16, spaceBefore=14,
                   spaceAfter=7),
        'prefsub': st('prefsub', fontSize=11, leading=14, spaceBefore=10,
                      spaceAfter=5),
        'h1': st('h1', fontSize=13, leading=16, spaceBefore=14, spaceAfter=7),
        'h2': st('h2', fontSize=12, leading=15, spaceBefore=12, spaceAfter=6),
        'h3': st('h3', fontSize=11, leading=14, spaceBefore=10, spaceAfter=5),
        'h4': st('h4', fontSize=10.5, leading=13.6, spaceBefore=8, spaceAfter=4),
        'body': st('body'),
        'sub': st('sub', spaceBefore=8, spaceAfter=4),
        'caption': st('caption', alignment=TA_CENTER, spaceBefore=4,
                      spaceAfter=8),
        'bullet': st('bullet', leftIndent=20, bulletIndent=6, spaceAfter=3),
        'cell': st('cell', fontSize=9.5, leading=12.2, alignment=TA_LEFT,
                   spaceAfter=0),
        'cellh': st('cellh', fontSize=9.5, leading=12.2, alignment=TA_LEFT,
                    textColor=colors.white, spaceAfter=0),
        'toc1': st('toc1', fontSize=11, leading=16, spaceAfter=0),
        'toc2': st('toc2', fontSize=10.5, leading=15, leftIndent=16,
                   spaceAfter=0),
        'toc3': st('toc3', fontSize=10.5, leading=15, leftIndent=32,
                   spaceAfter=0),
    }
    return s


# ------------------------------------------------------- template front ----
def front_matter():
    """Cover / preface text and the symbols table, read from the template."""
    doc = Document(TEMPLATE)
    body = list(doc.element.body)
    paras = []
    for ch in body[:36]:
        if ch.tag != qn('w:p'):
            continue
        text = ''.join('\n' if n.tag == qn('w:br') else (n.text or '')
                       for n in ch.iter() if n.tag in (qn('w:t'), qn('w:br')))
        pPr = ch.find(qn('w:pPr'))
        num = pPr is not None and pPr.find(qn('w:numPr')) is not None
        jc = pPr.find(qn('w:jc')).get(qn('w:val')) if (
            pPr is not None and pPr.find(qn('w:jc')) is not None) else None
        sz = None
        r = ch.find(qn('w:r'))
        if r is not None:
            e = r.find(qn('w:rPr') + '/' + qn('w:sz'))
            sz = int(e.get(qn('w:val'))) if e is not None else None
        b = r is not None and r.find(qn('w:rPr') + '/' + qn('w:b')) is not None
        paras.append({'text': text.replace('\xa0', ' '), 'bullet': bool(num),
                      'jc': jc, 'sz': sz or 24, 'bold': bool(b)})
    # symbols table (body[25]): icon pictures + description text
    tbl = body[25]
    symbols = []
    for tr in tbl.findall(qn('w:tr')):
        row = []
        for tc in tr.findall(qn('w:tc')):
            text = ' '.join(''.join(n.text or '' for n in p.iter(qn('w:t')))
                            for p in tc.findall(qn('w:p'))).strip()
            ext = tc.find('.//{http://schemas.openxmlformats.org/drawingml/'
                          '2006/wordprocessingDrawing}extent')
            row.append({'text': text,
                        'img': (int(ext.get('cx')) / 12700.0,
                                int(ext.get('cy')) / 12700.0) if ext is not None
                        else None})
        symbols.append(row)
    return paras, symbols


# ------------------------------------------------------------- flowables ----
def esc(t):
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return t.replace('\n', '<br/>')


_RGB = {}


def rgb_image(fn):
    """Delivery-sized copy: alpha flattened (reportlab paints transparency
    black), long side capped, photographs as JPEG, line art as PNG."""
    if fn in _RGB:
        return _RGB[fn]
    from PIL import Image as PILImage
    cache = os.path.join(tempfile.gettempdir(), 'dci_fit')
    os.makedirs(cache, exist_ok=True)
    im = PILImage.open(fn)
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
        os.path.basename(fn)[:-4], int(os.path.getmtime(fn)),
        '.png' if line_art else '.jpg'))
    if not os.path.exists(out):
        if line_art:
            im.save(out, optimize=True)
        else:
            im.save(out, quality=88)
    _RGB[fn] = out
    return out


def picture(blk, max_w, max_h=560.0):
    fn = rgb_image(os.path.join(IMGDIR, blk['file']))
    w, h = blk['w'], blk['h']
    scale = min(max_w / w, max_h / h, 1.6)
    return Image(fn, width=w * scale, height=h * scale)


def looks_header(row):
    """True when the first row of a source table is a label row.  Several
    source tables (and every page-continuation piece) start with data, and
    those must not be shaded like a heading."""
    cells = [c[0].strip() for c in row if c and c[0].strip()]
    if not cells:
        return False
    return all(len(t) <= 34 and not re.search(r'\d', t) for t in cells)


def table_flow(blk, S):
    grid = blk.get('grid') or []
    ncols = max(len(r) for r in blk['rows']) if blk['rows'] else 0
    if not grid or len(grid) != ncols:
        grid = [TEXT_W / max(ncols, 1)] * ncols
    tot = float(sum(grid))
    widths = [max(26.0, TEXT_W * g / tot) for g in grid]
    over = sum(widths) - TEXT_W                     # keep the table on the frame
    if over > 0:
        widths = [w - over * w / sum(widths) for w in widths]
    spans = blk.get('spans')
    hdr = looks_header(blk['rows'][0]) if blk['rows'] else False
    data = []
    for ri, row in enumerate(blk['rows']):
        cells = []
        for ci in range(ncols):
            paras = row[ci] if ci < len(row) else []
            stl = S['cellh'] if (ri == 0 and hdr) else S['cell']
            if not paras:
                cells.append(Paragraph('', stl))
            elif len(paras) == 1:
                cells.append(Paragraph(esc(paras[0]), stl))
            else:
                cells.append([Paragraph(esc(p), stl) for p in paras])
        data.append(cells)
    t = Table(data, colWidths=widths, repeatRows=1 if hdr else 0,
              hAlign='LEFT')
    cmds = [('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 5.4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 5.4),
            ('TOPPADDING', (0, 0), (-1, -1), 3.0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3.0)]
    if hdr:
        cmds.append(('BACKGROUND', (0, 0), (-1, 0), NAVY))
    if spans:
        for ri, row in enumerate(spans):
            for ci, sp in enumerate(row):
                rs, cs = (sp if isinstance(sp, (list, tuple)) else (sp, 1))
                if rs > 1 or cs > 1:
                    cmds.append(('SPAN', (ci, ri),
                                 (min(ci + cs, ncols) - 1,
                                  min(ri + rs, len(spans)) - 1)))
    t.setStyle(TableStyle(cmds))
    return t


def pair_table(four, S):
    """[img, cap, img, cap] side by side, as the source lays them out."""
    imgs, caps = (four[0], four[2]), (four[1], four[3])
    ws = [max(imgs[0]['w'], 60.0), max(imgs[1]['w'], 60.0)]
    tot = sum(ws)
    cw = [TEXT_W * w / tot for w in ws]
    row_p = [picture(blk, w - 8) for blk, w in zip(imgs, cw)]
    row_c = [Paragraph(esc(cap['text']), S['caption']) for cap in caps]
    t = Table([row_p, row_c], colWidths=cw, hAlign='LEFT')
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                           ('LEFTPADDING', (0, 0), (-1, -1), 2),
                           ('RIGHTPADDING', (0, 0), (-1, -1), 2),
                           ('TOPPADDING', (0, 0), (-1, -1), 2),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t


class Spec(BaseDocTemplate):
    """Collects the outline so the Catalog and the PDF bookmarks agree."""

    def __init__(self, path, **kw):
        BaseDocTemplate.__init__(self, path, pagesize=A4,
                                 leftMargin=MARGIN, rightMargin=MARGIN,
                                 topMargin=TOP_INSET, bottomMargin=BOTTOM_INSET,
                                 title='OM5800 Product Specification',
                                 author='Shenzhen Olycom Technology Co., Ltd.',
                                 subject='OM5800 DCI-BOX DWDM System',
                                 creator='Olycom', **kw)
        frame = Frame(MARGIN, BOTTOM_INSET, TEXT_W,
                      PAGE_H - TOP_INSET - BOTTOM_INSET, id='body',
                      showBoundary=0)
        self.addPageTemplates([PageTemplate(id='main', frames=[frame],
                                            onPage=self.decorate)])
        self.outline = []
        self._key = 0

    def handle_documentBegin(self):
        """multiBuild runs several passes; the outline must not accumulate."""
        BaseDocTemplate.handle_documentBegin(self)
        self.outline = []
        self._key = 0

    def afterFlowable(self, flowable):
        if not isinstance(flowable, Paragraph):
            return
        name = flowable.style.name
        m = re.match(r'^h([1-4])$', name)
        if not m:
            return
        level = int(m.group(1)) - 1
        text = flowable.getPlainText()
        self._key += 1
        key = 'om%04d' % self._key
        self.canv.bookmarkPage(key)
        self.canv.addOutlineEntry(text, key, level, closed=level > 0)
        self.outline.append({'level': level, 'text': text, 'page': self.page,
                             'key': key})
        if level <= 2:
            self.notify('TOCEntry', (level, text, self.page, key))

    # -- header / footer, copied from the template's header1.xml/footer1.xml
    def decorate(self, canv, doc):
        logo = os.path.join(IMGDIR, 'logo.jpeg')
        if os.path.exists(logo):
            canv.drawImage(logo, MARGIN, PAGE_H - 44.1 - 24.9,
                           width=84.5, height=24.9, mask=None,
                           preserveAspectRatio=True)
        canv.setFont('Body', 10.5)
        canv.setFillColor(colors.black)
        canv.drawRightString(PAGE_W - MARGIN, PAGE_H - 52.0,
                             'Professional Fiber Optic Transmission '
                             'Equipment Manufacturer')
        canv.drawRightString(PAGE_W - MARGIN, PAGE_H - 66.0,
                             'Shenzhen Olycom Technology Co., Ltd.')
        y = 58.0
        canv.setFont('Body', 10.5)
        canv.drawString(MARGIN, y, 'Web:  www.olycom.com.cn')
        canv.drawString(MARGIN, y - 13.5, 'E-mail:  simon@olycom.com.cn')
        canv.drawString(MARGIN, y - 27.0, 'VR Link:  ')
        canv.setFont('Body-Bold', 10.5)
        canv.setFillColor(LINK)
        canv.drawString(MARGIN + canv.stringWidth('VR Link:  ', 'Body', 10.5),
                        y - 27.0,
                        'https://www.ecer.com/corp/uuu5b8d-industrialnetwork'
                        'switch/vr.html')
        canv.setFillColor(colors.black)
        canv.setFont('Body', 10.5)
        canv.drawRightString(PAGE_W - MARGIN, y, '%d' % canv.getPageNumber())


def build():
    register_fonts()
    S = styles()
    model = json.load(open(MODEL))
    blocks = model['blocks']
    paras, symbols = front_matter()

    doc = Spec(OUT)
    story = []

    # ---------------------------------------------------------- cover page
    for p in paras[:8]:
        t = p['text'].strip()
        if not t:
            story.append(Spacer(1, 8))
            continue
        if t.startswith('Issue Date:'):
            t = 'Issue Date: 2026-12'          # date of the source specification
        if p['sz'] >= 40:
            story.append(Paragraph(esc(t), S['cover-title']))
        else:
            story.append(Paragraph(esc(t), S['cover-line']))
    story.append(PageBreak())

    # ---------------------------------------------------------------- preface
    cut = next((i for i, q in enumerate(paras) if q['text'].strip() == 'Catalog'),
               len(paras))
    paras = paras[:cut]
    heads = ('Preface', 'Overview', 'Target Audience', 'Symbols Conventions')
    sym_icons = ['symbol1.png', 'symbol2.png', 'symbol3.png', 'symbol4.png']
    for p in paras[8:]:
        t = p['text'].strip()
        if not t:
            continue
        if t in heads:
            story.append(Paragraph(esc(t), S['pref' if t == 'Preface'
                                             else 'prefsub']))
        elif p['bullet']:
            story.append(Paragraph(esc(t), S['bullet'], bulletText=BULLET))
        else:
            story.append(Paragraph(esc(t), S['body']))
    # symbols table, after the "Symbols Conventions" lead-in
    idx = next(i for i, f in enumerate(story)
               if isinstance(f, Paragraph)
               and f.getPlainText() == 'The following symbols may appear in '
                                       'this document, with their meanings as '
                                       'follows:')
    rows = []
    icon = 0
    for ri, row in enumerate(symbols):
        cells = []
        for ci, c in enumerate(row):
            if ci == 0 and c['img'] and icon < len(sym_icons):
                w, h = c['img']
                cells.append(Image(os.path.join(IMGDIR, sym_icons[icon]),
                                   width=min(w, 40), height=min(h, 16)))
                icon += 1
            else:
                cells.append(Paragraph(esc(c['text']),
                                       S['cellh'] if ri == 0 else S['cell']))
        rows.append(cells)
    t = Table(rows, colWidths=[60.0, TEXT_W - 60.0], hAlign='LEFT')
    t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                           ('BACKGROUND', (0, 0), (-1, 0), NAVY),
                           ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                           ('LEFTPADDING', (0, 0), (-1, -1), 5.4),
                           ('RIGHTPADDING', (0, 0), (-1, -1), 5.4),
                           ('TOPPADDING', (0, 0), (-1, -1), 3),
                           ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]))
    story.insert(idx + 1, t)
    story.append(PageBreak())

    # ---------------------------------------------------------------- catalog
    story.append(Paragraph('Catalog', S['title']))
    toc = TableOfContents()
    toc.levelStyles = [S['toc1'], S['toc2'], S['toc3']]
    toc.dotsMinLevel = 0
    story.append(toc)
    story.append(PageBreak())

    # ------------------------------------------------------------------ body
    i = 0
    while i < len(blocks):
        b = blocks[i]
        q = blocks[i:i + 4]
        if (len(q) == 4 and [x['k'] for x in q] == ['img', 'cap', 'img', 'cap']
                and q[0]['page'] == q[3]['page']):
            story.append(KeepTogether([pair_table(q, S), Spacer(1, 4)]))
            i += 4
            continue
        k = b['k']
        if k == 'h':
            num = b['num'] + ('.' if b['level'] == 1 else '')
            story.append(Paragraph('%s %s' % (esc(num), esc(b['text'])),
                                   S['h%d' % min(b['level'], 4)]))
        elif k == 'sub':
            story.append(Paragraph(esc(b['text']), S['sub']))
        elif k == 'cap':
            if b['text'].startswith(CAP_WORDS):
                story.append(Paragraph(esc(b['text']), S['sub']))
            else:
                story.append(Paragraph(esc(b['text']), S['caption']))
        elif k == 'p':
            story.append(Paragraph(esc(b['text']), S['body']))
        elif k == 'bul':
            story.append(Paragraph(esc(b['text']), S['bullet'],
                                   bulletText=BULLET))
        elif k == 'img':
            story.append(KeepTogether([picture(b, TEXT_W), Spacer(1, 4)]))
        elif k == 'table':
            story.append(Spacer(1, 2))
            story.append(table_flow(b, S))
            story.append(Spacer(1, 6))
        i += 1

    doc.multiBuild(story)
    json.dump(doc.outline, open(TOCJSON, 'w'), ensure_ascii=False, indent=1)
    print('wrote %s (%d pages, %d outline entries)'
          % (os.path.relpath(OUT, ROOT), doc.page, len(doc.outline)))


if __name__ == '__main__':
    build()
