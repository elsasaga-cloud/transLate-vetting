# -*- coding: utf-8 -*-
"""Render the English CLI Command Reference to PDF in the house style of
``RTL软件CLI说明.pdf`` (ICOS Software User Manual / CLI Command Reference).

    python3 tools/cli_en/build_pdf.py [out.pdf]

Two-pass build: the first pass lays the document out with placeholder page
numbers, the second pass writes the real numbers into the table of contents,
the per-section command lists, and Appendix A.  The loop repeats until the
page map is a fixed point.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import matplotlib                                              # noqa: E402
from reportlab.lib import colors                               # noqa: E402
from reportlab.lib.enums import TA_CENTER, TA_LEFT             # noqa: E402
from reportlab.lib.styles import ParagraphStyle                # noqa: E402
from reportlab.lib.utils import simpleSplit                    # noqa: E402
from reportlab.pdfbase import pdfmetrics                       # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont                   # noqa: E402
from reportlab.platypus import (BaseDocTemplate, Frame, HRFlowable, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)  # noqa: E402
from reportlab.pdfbase.pdfmetrics import stringWidth           # noqa: E402

import content as C                                            # noqa: E402
from model import *                                            # noqa: E402
from model import mono_rich, rich

FONTDIR = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data',
                       'fonts', 'ttf')

# --------------------------------------------------------------- geometry
FRAME_TOP = PAGE_H - TOP                 # 729
FRAME_BOTTOM = 84.0                      # body text may reach y=708 top-down
FRAME = (LEFT, FRAME_BOTTOM, COLW, FRAME_TOP - FRAME_BOTTOM)

NAVY_C = colors.Color(*NAVY)
BLACK_C = colors.Color(*BLACK)
GREY_C = colors.Color(*GREY_HDR)
BLUE_C = colors.Color(*BLUE)
COVER_GREY = colors.Color(*GREY_BAR)

DOT = '.'

# (text, size, box top measured downwards from the top edge)
COVER_LAYOUT = [
    ('Software User Manual', 12.0, 41.9),
    ('RTL9301', 22.5, 62.7),
    ('CLI Command Reference', 20.0, 194.3),
    ('ICOS CLI Command Reference', 14.0, 224.6),
    ('SOFTWARE VERSION 3.3.2', 14.0, 246.0),
    ('Revision A', 12.0, 272.0),
]


def register_fonts():
    for name, fn in [(PDF_MONO, 'DejaVuSansMono.ttf'),
                     (PDF_MONO_B, 'DejaVuSansMono-Bold.ttf'),
                     (PDF_MONO_I, 'DejaVuSansMono-Oblique.ttf'),
                     ('DJVM-BI', 'DejaVuSansMono-BoldOblique.ttf')]:
        pdfmetrics.registerFont(TTFont(name, os.path.join(FONTDIR, fn)))
    pdfmetrics.registerFontFamily(PDF_MONO, normal=PDF_MONO, bold=PDF_MONO_B,
                                  italic=PDF_MONO_I, boldItalic='DJVM-BI')


# ------------------------------------------------------------------ styles
def styles():
    s = {}
    s['body'] = ParagraphStyle('body', fontName=PDF_SANS, fontSize=SZ_BODY,
                               leading=LEAD_BODY, alignment=TA_LEFT,
                               spaceAfter=8.0, textColor=BLACK_C)
    s['bullet'] = ParagraphStyle('bullet', parent=s['body'],
                                 leftIndent=BULLET_TEXT_X - LEFT,
                                 bulletIndent=BULLET_X - LEFT, spaceAfter=3.0)
    s['bullet2'] = ParagraphStyle('bullet2', parent=s['bullet'],
                                  leftIndent=BULLET_TEXT_X - LEFT + 14.4,
                                  bulletIndent=BULLET_X - LEFT + 14.4)
    s['note'] = ParagraphStyle('note', parent=s['body'],
                               leftIndent=NOTE_X - LEFT, spaceBefore=2.0,
                               spaceAfter=9.0)
    s['h2'] = ParagraphStyle('h2', fontName=PDF_SANS_B, fontSize=SZ_H2,
                             leading=SZ_H2, textColor=NAVY_C,
                             spaceBefore=0.0, spaceAfter=8.0,
                             keepWithNext=1)
    s['h3'] = ParagraphStyle('h3', fontName=PDF_SANS_B, fontSize=SZ_H3,
                             leading=SZ_H3 * 1.2, textColor=NAVY_C,
                             spaceBefore=14.0, spaceAfter=6.0,
                             keepWithNext=1)
    s['h4'] = ParagraphStyle('h4', fontName=PDF_SANS_B, fontSize=SZ_H4,
                             leading=SZ_H4 * 1.2, textColor=NAVY_C,
                             spaceBefore=11.0, spaceAfter=5.0,
                             keepWithNext=1)
    s['sec'] = ParagraphStyle('sec', fontName=PDF_SANS_B, fontSize=SZ_SECTION,
                              leading=SZ_SECTION * 1.15, alignment=TA_CENTER,
                              textColor=BLACK_C, spaceBefore=0.0,
                              spaceAfter=24.0)
    s['secnavy'] = ParagraphStyle('secnavy', parent=s['sec'],
                                  textColor=NAVY_C)
    s['mono'] = ParagraphStyle('mono', fontName=PDF_MONO, fontSize=SZ_MONO,
                               leading=11.0, spaceAfter=0.0,
                               textColor=BLACK_C)
    s['mono_pad'] = ParagraphStyle('mono_pad', parent=s['mono'], spaceAfter=8.0)
    s['exlabel'] = ParagraphStyle('exlabel', fontName=PDF_SANS_BI,
                                  fontSize=SZ_BODY, leading=LEAD_BODY,
                                  leftIndent=BULLET_TEXT_X - LEFT,
                                  spaceBefore=8.0, spaceAfter=4.0,
                                  keepWithNext=1)
    s['cell'] = ParagraphStyle('cell', fontName=PDF_SANS, fontSize=SZ_BODY,
                               leading=11.5, spaceAfter=0.0)
    s['cellb'] = ParagraphStyle('cellb', parent=s['cell'],
                                fontName=PDF_SANS_B)
    s['cellbi'] = ParagraphStyle('cellbi', parent=s['cell'],
                                 fontName=PDF_SANS_BI)
    s['cellm'] = ParagraphStyle('cellm', fontName=PDF_MONO, fontSize=SZ_MONO,
                                leading=11.0, spaceAfter=0.0)
    s['caption'] = ParagraphStyle('caption', fontName=PDF_SANS_BI,
                                  fontSize=SZ_BODY, leading=LEAD_BODY,
                                  alignment=TA_CENTER, spaceBefore=10.0,
                                  spaceAfter=6.0, keepWithNext=1)
    s['toctitle'] = ParagraphStyle('toctitle', fontName=PDF_SANS_B,
                                   fontSize=17.5, leading=17.5,
                                   alignment=TA_CENTER, textColor=NAVY_C,
                                   spaceAfter=32.0)
    s['toc1'] = ParagraphStyle('toc1', fontName=PDF_SANS_B, fontSize=12.0,
                               leading=17.0, spaceAfter=1.0)
    s['toc2'] = ParagraphStyle('toc2', fontName=PDF_SANS_B, fontSize=SZ_BODY,
                               leading=15.5, spaceAfter=0.5)
    s['toc3'] = ParagraphStyle('toc3', fontName=PDF_SANS, fontSize=SZ_BODY,
                               leading=15.5, spaceAfter=0.5)
    s['idxgrp'] = ParagraphStyle('idxgrp', fontName=PDF_SANS_B, fontSize=SZ_H3,
                                 leading=SZ_H3 * 1.3, spaceBefore=12.0,
                                 spaceAfter=6.0, keepWithNext=1)
    s['body_t'] = ParagraphStyle('body_t', parent=s['body'], spaceAfter=3.0)
    s['idx'] = ParagraphStyle('idx', fontName=PDF_SANS, fontSize=SZ_BODY,
                              leading=12.0, spaceAfter=0.0)
    s['label'] = ParagraphStyle('label', fontName=PDF_SANS_B, fontSize=SZ_LABEL,
                                leading=12.4, spaceAfter=0.0)
    s['value'] = ParagraphStyle('value', fontName=PDF_SANS, fontSize=SZ_BODY,
                                leading=12.4, spaceAfter=0.0)
    s['valuem'] = ParagraphStyle('valuem', fontName=PDF_MONO, fontSize=SZ_MONO,
                                 leading=12.0, spaceAfter=0.0)
    return s


S = styles()

# gap between the navy rule and the top of the H2 glyphs, tuned against the
# template (rule 78.4..81.4, glyph top 81.6)
H2_RULE_GAP = 2.9

# anchor -> PDF outline level, filled in by build_story() before the headings
# are emitted: a PDF bookmark tree may not skip a level, so in a section that
# has no sub-section headings the commands are bookmarked at level 2.
OUTLINE = {}


# ---------------------------------------------------------------- markup
def _esc(t):
    return (t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def markup(text, mono_face=PDF_MONO, mono_i_face=PDF_MONO_I):
    """Prose with `mono`, *mono italic* and **bold** markup -> reportlab XML."""
    out = []
    for kind, chunk in rich(text):
        e = _esc(chunk)
        if kind == 'mono':
            out.append('<font name="%s" size="%.1f">%s</font>'
                       % (mono_face, SZ_MONO, e))
        elif kind == 'mono_i':
            out.append('<font name="%s" size="%.1f">%s</font>'
                       % (mono_i_face, SZ_MONO, e))
        elif kind == 'sans_b':
            out.append('<b>%s</b>' % e)
        else:
            out.append(e)
    return ''.join(out)


def syntax(text):
    """A command-syntax string: <variables> in the monospace italic face."""
    out = []
    for kind, chunk in mono_rich(text):
        face = PDF_MONO_I if kind == 'mono_i' else PDF_MONO
        out.append('<font name="%s">%s</font>' % (face, _esc(chunk)))
    return ('<font size="%.1f">%s</font>' % (SZ_MONO, ''.join(out)))


def para(text, style='body', bullet=None, anchor=None, outline=None):
    p = Paragraph(markup(text), S[style])
    if bullet is not None:
        p = Paragraph(markup(text), S[style], bulletText=bullet)
    if anchor:
        p._anchor = anchor
    if outline:
        p._outline = outline
    return p


# ------------------------------------------------------------- page furniture
class Doc(BaseDocTemplate):
    def __init__(self, path, pages):
        BaseDocTemplate.__init__(self, path, pagesize=(PAGE_W, PAGE_H),
                                 title=C.TITLE, author='OLYCOM',
                                 subject=C.SUBJECT,
                                 creator='tools/cli_en/build_pdf.py')
        self.pages = dict(pages)      # never alias the caller's map
        self.running = 'Table of Contents'
        # the cover is drawn by cover_page(); the frame only carries the
        # page break that moves the story on to the table of contents
        cover = Frame(LEFT, FRAME_BOTTOM, COLW, 1.0, id='cover',
                      leftPadding=0, rightPadding=0, topPadding=0,
                      bottomPadding=0)
        body = Frame(*FRAME, id='body', leftPadding=0, rightPadding=0,
                     topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id='cover', frames=[cover], onPageEnd=self.cover_page),
            PageTemplate(id='body', frames=[body], onPageEnd=self.furniture),
        ])

    # -- recording ------------------------------------------------------
    def afterFlowable(self, f):
        a = getattr(f, '_anchor', None)
        if a:
            self.pages[a] = self.page
            lv, title = getattr(f, '_outline', (None, None))
            if lv is not None:
                key = 'bm_' + a
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(title, key, level=lv - 1, closed=0)
        r = getattr(f, '_running', None)
        if r:
            self.running = r

    # -- header / footer ------------------------------------------------
    def furniture(self, canv, doc):
        canv.saveState()
        # header rule  (top-down 49.0 .. 50.0)
        canv.setFillColor(BLACK_C)
        canv.rect(LEFT, PAGE_H - HEADER_RULE[1], COLW,
                  HEADER_RULE[1] - HEADER_RULE[0], stroke=0, fill=1)
        canv.setFont(PDF_SANS, SZ_HEADER)
        canv.drawString(LEFT, PAGE_H - 42.8, C.HEADER_LEFT)
        canv.drawRightString(RIGHT, PAGE_H - 42.8, self.running)
        # footer rule (top-down 725.8 .. 726.5) -- the template has no folio
        canv.rect(LEFT + 0.4, PAGE_H - FOOTER_RULE[1], COLW - 0.4,
                  FOOTER_RULE[1] - FOOTER_RULE[0], stroke=0, fill=1)
        canv.restoreState()

    def cover_page(self, canv, doc):
        """Cover page, drawn at the coordinates measured off the template.

        A Helvetica bbox top sits 1.078 em above the baseline, so a line whose
        box top must land at T (measured downwards from the top edge) gets its
        baseline at PAGE_H - T - 1.078 * size.
        """
        canv.saveState()
        for text, size, top in COVER_LAYOUT:
            canv.setFont(PDF_SANS_B, size)
            canv.drawRightString(RIGHT, PAGE_H - top - 1.078 * size, text)
        canv.setFillColor(COVER_GREY)
        canv.rect(LEFT, PAGE_H - 96.1, COLW + 1.0, 2.0, stroke=0, fill=1)
        canv.restoreState()


# ------------------------------------------------------------------ blocks
def anchor_para(text, style, anchor, outline=None, running=None):
    p = Paragraph(markup(text), S[style])
    p._anchor = anchor
    if outline:
        p._outline = outline
    if running:
        p._running = running
    return p


def h2_rule():
    return HRFlowable(width=116.0, thickness=3.0, color=NAVY_C,
                      spaceBefore=16.0, spaceAfter=H2_RULE_GAP, hAlign='LEFT',
                      lineCap='butt')


def rows_flowable(pairs):
    """Default / Format / Mode rows: frameless two-column table."""
    data = []
    for label, value, face in pairs:
        lab = Paragraph(_esc(label), S['label'])
        if face == 'mono':
            val = Paragraph(syntax(value), S['valuem'])
        else:
            val = Paragraph(markup(value), S['value'])
        data.append([lab, val])
    t = Table(data, colWidths=[VALUE_X - LEFT, RIGHT - VALUE_X],
              hAlign='LEFT')
    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        # 1 pt of cell padding puts the label on x=64 and the value on
        # x=132.5, exactly where the template has them
        ('LEFTPADDING', (0, 0), (-1, -1), CELL_PAD),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 1.9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.9),
    ]))
    return t


def code_flowables(lines):
    out = mono_block(lines)
    if len(lines) <= 15:
        return [KeepTogether(out)]
    return out


def mono_block(lines, space_after=8.0):
    out = []
    for i, ln in enumerate(lines):
        st = S['mono'] if i < len(lines) - 1 else S['mono_pad']
        out.append(Paragraph(syntax(ln) if '<' in ln else _esc(ln), st))
    if space_after != 8.0:
        out.append(Spacer(1, space_after))
    return out


def example_flowables(lines):
    out = [Paragraph('Example:', S['exlabel'])]
    out.extend(mono_block(lines))
    if len(lines) <= 15:
        return [KeepTogether(out)]
    return out


def table_flowables(idx, title, headers, body, widths, aligns):
    out = []
    cap = 'Table %d:\xa0 %s' % (idx, title) if title else 'Table %d:' % idx
    out.append(Paragraph(_esc(cap), S['caption']))
    cw = [w * COLW for w in widths]
    data = []
    hdr = [Paragraph(_esc(h), S['cellbi']) for h in headers]
    data.append(hdr)
    for row in body:
        cells = []
        for val, al in zip(row, aligns):
            if al == 'mono':
                cells.append(Paragraph(syntax(val), S['cellm']))
            elif al == 'sans_b':
                cells.append(Paragraph(_esc(val), S['cellb']))
            else:
                cells.append(Paragraph(markup(val), S['cell']))
        data.append(cells)
    t = Table(data, colWidths=cw, hAlign='LEFT', repeatRows=1)
    t.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), CELL_PAD),
        ('RIGHTPADDING', (0, 0), (-1, -1), CELL_PAD),
        ('TOPPADDING', (0, 0), (-1, -1), 2.2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.2),
        # the template's header row is 19.0 pt tall, its body rows 15.0
        ('TOPPADDING', (0, 0), (-1, 0), 3.7),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 3.7),
        ('BACKGROUND', (0, 0), (-1, 0), GREY_C),
        # horizontal rules only, at every row boundary, full width
        ('LINEABOVE', (0, 0), (-1, -1), 0.24, BLACK_C),
        ('LINEBELOW', (0, -1), (-1, -1), 0.24, BLACK_C),
    ]))
    out.append(t)
    out.append(Spacer(1, 10.0))
    return out


def toc_line(title, page, style, indent):
    """One table-of-contents line with a hand-computed dot leader."""
    st = S[style]
    font = st.fontName
    size = st.fontSize
    avail = COLW - indent
    pw = stringWidth(str(page), font, size)
    tw = stringWidth(title, font, size)
    sw = stringWidth(' ', font, size)
    dw = stringWidth(DOT, font, size)
    # the leader runs from the title to the page number, which ends flush with
    # the right margin (x = 549), exactly as in the template
    ndots = max(3, int((avail - tw - pw - sw) / dw))
    dots = DOT * ndots
    while ndots > 3 and tw + stringWidth(dots, font, size) + pw + sw > avail:
        ndots -= 1
        dots = DOT * ndots
    txt = '%s%s<font color="#000000"> %s</font>' % (_esc(title), _esc(dots),
                                                    page)
    p = Paragraph(txt, ParagraphStyle('t_' + style, parent=st,
                                      leftIndent=indent))
    return p


def index_entry(title, page):
    txt = '%s <font color="#0000ff">%s</font>' % (_esc(title), page)
    return Paragraph(txt, S['idx'])


# ------------------------------------------------------------------- story
def build_story(pages):
    story = []
    tbl = [0]

    def next_table():
        tbl[0] += 1
        return tbl[0]

    # ---- cover (drawn by Doc.cover_page)
    story.append(NextPageTemplate('body'))
    story.append(PageBreak())

    # ---- table of contents
    hs = C.all_headings()
    story.append(Spacer(1, 12.0))
    p = Paragraph('Table of Contents', S['toctitle'])
    p._running = 'Table of Contents'
    story.append(p)
    for anchor, level, olevel, title in hs:
        OUTLINE[anchor] = olevel
        indent = {1: 0.0, 2: 12.0, 3: 32.0}[level]
        story.append(toc_line(title, pages.get(anchor, 0),
                              'toc%d' % level, indent))
    story.append(PageBreak())

    # ---- body sections
    for si, s in enumerate(C.SECTIONS):
        title = C.section_title(s)
        st = 'secnavy' if s['num'].startswith('Appendix') else 'sec'
        story.append(Spacer(1, 15.7))
        story.append(anchor_para(title, st, 's%d' % si,
                                 outline=(OUTLINE['s%d' % si], title),
                                 running=s['running']))
        blocks = list(s['blocks'])
        inserted = False
        for bi, b in enumerate(blocks):
            kind = b[0]
            if kind == 'skip':
                continue
            if kind == 'h2':
                grp = [h2_rule(),
                       anchor_para(b[1], 'h2', 'h2_%d_%d' % (si, bi),
                                   outline=(OUTLINE['h2_%d_%d' % (si, bi)],
                                            b[1]))]
                # keep the heading with its lead-in paragraph and, when the
                # heading introduces a diagram or listing, with that listing
                j = bi + 1
                while j < len(blocks) and blocks[j][0] == 'p' and \
                        j <= bi + 2:
                    grp.append(para(blocks[j][1], 'body_t'))
                    j += 1
                if j < len(blocks) and blocks[j][0] == 'code':
                    grp.extend(mono_block(blocks[j][1]))
                    story.append(KeepTogether(grp))
                    # the blocks consumed here are skipped below
                    blocks[j] = ('skip',)
                    for k in range(bi + 1, j):
                        blocks[k] = ('skip',)
                    continue
                story.extend(grp)
            elif kind == 'h3':
                story.append(anchor_para(
                    b[1], 'h3', 'h3_%d_%d' % (si, bi),
                    outline=(OUTLINE['h3_%d_%d' % (si, bi)], b[1])))
            elif kind == 'h4':
                story.append(para(b[1], 'h4'))
            elif kind == 'p':
                np = para(b[1], 'body')
                if bi + 1 < len(blocks) and blocks[bi + 1][0] == 'table':
                    np.style = ParagraphStyle('kw', parent=np.style,
                                              keepWithNext=1)
                story.append(np)
            elif kind == 'p_indent':
                story.append(para(b[1], 'note'))
            elif kind == 'bul':
                for it in b[1]:
                    story.append(para(it, 'bullet', bullet='\u2022'))
            elif kind == 'note':
                story.append(para('**Note:** ' + b[1], 'note'))
            elif kind == 'rows':
                story.append(rows_flowable(b[1]))
                story.append(Spacer(1, 4.0))
            elif kind == 'ex':
                story.extend(example_flowables(b[2]))
            elif kind == 'code':
                story.extend(code_flowables(b[1]))
            elif kind == 'table':
                story.extend(table_flowables(next_table(), b[1], b[2], b[3],
                                             b[4], b[5]))
            else:
                raise AssertionError('unknown block %r' % (kind,))
            # the section's opening page lists the commands it contains
            if (not inserted and kind == 'p' and si > 0
                    and s['num'].startswith('Section')):
                cmds = C.command_list(s)
                if cmds:
                    lv = 3 if cmds[0] and any(x[0] == 'h3'
                                              for x in s['blocks']) else 2
                    story.append(para('This section describes the following '
                                      'commands:', 'body'))
                    for bj, t in cmds:
                        txt = '\u201c%s\u201d on page %d' % (
                            t, pages.get('h%d_%d_%d' % (lv, si, bj), 0))
                        story.append(Paragraph(
                            '<font color="#0000ff">%s</font>' % _esc(txt),
                            S['bullet'], bulletText='\u2022'))
                    story.append(Spacer(1, 6.0))
                inserted = True
        story.append(PageBreak())

    # ---- Appendix A: Command Index
    story.append(Spacer(1, 14.3))
    story.append(anchor_para('Appendix A: Command Index', 'secnavy',
                             'appendix_index',
                             outline=(1, 'Appendix A: Command Index'),
                             running='Command Index'))
    story.append(para('This index lists every command documented in this '
                      'manual in alphabetical order, with the page on which '
                      'the command is described.'))
    for grp, items in C.command_index():
        story.append(Paragraph(_esc(grp), S['idxgrp']))
        for title, anchor in items:
            story.append(index_entry(title, pages.get(anchor, 0)))
    return story, tbl[0]


def build(path):
    register_fonts()
    pages = {}
    tables = 0
    for i in range(5):
        story, tables = build_story(pages)
        doc = Doc(path, pages)
        doc.build(story)
        if doc.pages == pages:
            break
        pages = doc.pages
    return doc, pages, tables


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cli/stage.pdf'
    if os.path.dirname(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
    doc, pages, tables = build(out)
    print('written:', out)
    print('pages: %d   tables: %d   anchors: %d' % (doc.page, tables,
                                                    len(pages)))
    import json
    json.dump(pages, open(os.path.join(os.path.dirname(out), 'pages.json'),
                          'w'), indent=0, sort_keys=True)
