# -*- coding: utf-8 -*-
"""Render the English CLI Command Reference to .docx in the same house style.

    python3 tools/cli_en/build_docx.py [out.docx] [pages.json]

Layout mirrors ``build_pdf.py``: US Letter, 63 pt side margins, the running
header ("ICOS Software User Manual" left / section title right) above a 1 pt
rule and a 0.78 pt rule as the footer, exactly as in the template.  Each manual
section is its own Word section so that the running title can change; the
table of contents and the command index are hand-built paragraphs with right
tab stops and dot leaders plus PAGEREF fields to the heading bookmarks, so
Word recomputes every page number on open (``<w:updateFields>`` is set) or
with Ctrl+A / F9.  The cached numbers written into the fields come from the
PDF layout pass, so the document is usable before the first field update too.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from docx import Document                                    # noqa: E402
from docx.enum.section import WD_SECTION                     # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT               # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, \
    WD_TAB_LEADER                                             # noqa: E402
from docx.oxml import OxmlElement                            # noqa: E402
from docx.oxml.ns import qn                                  # noqa: E402
from docx.shared import Cm, Inches, Pt, RGBColor, Twips      # noqa: E402

import content as C                                          # noqa: E402
from model import *                                          # noqa: E402
from model import mono_rich, rich

TW = 20                                    # twips per point
NAVY_RGB = RGBColor(0x00, 0x00, 0x33)
BLACK_RGB = RGBColor(0, 0, 0)
BLUE_RGB = RGBColor(0, 0, 0xFF)
GREY_HEX = 'E6E6E6'

MARGIN = Inches(0.875)                     # 63 pt
BOTTOM = Twips(int(65.5 * TW))
RIGHT_TAB = COLW                           # 486 pt


# ---------------------------------------------------------------- low level
def set_run(run, text, face, size, bold=False, italic=False, color=None):
    run.text = text
    f = run.font
    f.name = face
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    if color is not None:
        f.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.insert(0, rf)
    rf.set(qn('w:ascii'), face)
    rf.set(qn('w:hAnsi'), face)
    rf.set(qn('w:cs'), face)
    rf.set(qn('w:eastAsia'), DOCX_MONO_EA)
    return run


def add_runs(p, text, size, base_face=DOCX_SANS):
    """Prose with `mono`, *mono italic*, **bold** markup."""
    for kind, chunk in rich(text):
        if kind == 'mono':
            set_run(p.add_run(), chunk, DOCX_MONO, SZ_MONO)
        elif kind == 'mono_i':
            set_run(p.add_run(), chunk, DOCX_MONO, SZ_MONO, italic=True)
        elif kind == 'sans_b':
            set_run(p.add_run(), chunk, base_face, size, bold=True)
        else:
            set_run(p.add_run(), chunk, base_face, size)
    return p


def add_syntax(p, text, size=SZ_MONO):
    for kind, chunk in mono_rich(text):
        set_run(p.add_run(), chunk, DOCX_MONO, size,
                italic=(kind == 'mono_i'))
    return p


def bm(p, name):
    """Bookmark a paragraph so PAGEREF fields can point at it."""
    st = p._p.get_or_add_pPr()
    s = OxmlElement('w:bookmarkStart')
    s.set(qn('w:id'), str(abs(hash(name)) % 100000))
    s.set(qn('w:name'), name)
    e = OxmlElement('w:bookmarkEnd')
    e.set(qn('w:id'), str(abs(hash(name)) % 100000))
    p._p.insert(list(p._p).index(st) + 1, s)
    p._p.append(e)


def pborder(p, edge, size_twips, color='000000'):
    ppr = p._p.get_or_add_pPr()
    pbdr = ppr.find(qn('w:pBdr'))
    if pbdr is None:
        pbdr = OxmlElement('w:pBdr')
        ppr.append(pbdr)
    el = OxmlElement('w:' + edge)
    el.set(qn('w:val'), 'single')
    el.set(qn('w:sz'), str(size_twips))     # eighths of a point
    el.set(qn('w:space'), '4')
    el.set(qn('w:color'), color)
    pbdr.append(el)


def pageref(par, anchor, cached):
    """A PAGEREF field with a cached result."""
    r1 = par.add_run()
    fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'begin')
    r1._r.append(fc)
    r2 = par.add_run()
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve')
    it.text = ' PAGEREF %s \\h ' % anchor
    r2._r.append(it)
    r3 = par.add_run()
    fs = OxmlElement('w:fldChar'); fs.set(qn('w:fldCharType'), 'separate')
    r3._r.append(fs)
    set_run(par.add_run(), str(cached), DOCX_SANS, 10.0)
    r4 = par.add_run()
    fe = OxmlElement('w:fldChar'); fe.set(qn('w:fldCharType'), 'end')
    r4._r.append(fe)


def shade(cell, hexcolor):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:fill'), hexcolor)
    tcpr.append(sh)


def table_borders(tbl):
    """Horizontal rules only, 0.24 pt, at every row boundary."""
    tblpr = tbl._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'insideH', 'bottom'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), '2')              # 0.25 pt
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), '000000')
        borders.append(el)
    for edge in ('left', 'insideV', 'right'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'none')
        el.set(qn('w:sz'), '0')
        borders.append(el)
    tblpr.append(borders)


def setup_section(sec):
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin = MARGIN
    sec.right_margin = MARGIN
    sec.top_margin = MARGIN
    sec.bottom_margin = BOTTOM
    sec.header_distance = Twips(int(33 * TW))
    sec.footer_distance = Twips(int(66 * TW))
    return sec


def style_heading(doc, name, size, color, space_before, space_after,
                  outline, center=False):
    st = doc.styles[name]
    st.font.name = DOCX_SANS
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = color
    st.paragraph_format.space_before = Pt(space_before)
    st.paragraph_format.space_after = Pt(space_after)
    st.paragraph_format.keep_with_next = True
    if center:
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rf.set(qn(a), DOCX_SANS)
    pf = st.element.get_or_add_pPr()
    ol = OxmlElement('w:outlineLvl'); ol.set(qn('w:val'), str(outline))
    pf.append(ol)
    return st


def running_header(sec, title, with_furniture=True):
    hdr = sec.header
    hdr.is_linked_to_previous = False
    p = hdr.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    pf = p.paragraph_format
    pf.tab_stops.add_tab_stop(Twips(int(RIGHT_TAB * TW)),
                              WD_TAB_ALIGNMENT.RIGHT)
    pf.space_after = Pt(2)
    set_run(p.add_run(), C.HEADER_LEFT, DOCX_SANS, SZ_HEADER)
    set_run(p.add_run(), '\t', DOCX_SANS, SZ_HEADER)
    set_run(p.add_run(), title, DOCX_SANS, SZ_HEADER)
    if with_furniture:
        pborder(p, 'bottom', 8)              # 1 pt rule under the header
    ftr = sec.footer
    ftr.is_linked_to_previous = False
    fp = ftr.paragraphs[0]
    fp.paragraph_format.space_before = Pt(0)
    pborder(fp, 'top', 6)                    # 0.75 pt rule above the footer


# -------------------------------------------------------------------- build
def build(path, pages):
    doc = Document()
    setup_section(doc.sections[-1])

    style_heading(doc, 'Heading 1', SZ_SECTION, BLACK_RGB, 16, 24, 0, True)
    style_heading(doc, 'Heading 2', SZ_H2, NAVY_RGB, 16, 8, 1)
    style_heading(doc, 'Heading 3', SZ_H3, NAVY_RGB, 14, 6, 2)
    normal = doc.styles['Normal']
    normal.font.name = DOCX_SANS
    normal.font.size = Pt(SZ_BODY)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.0
    rpr = normal.element.get_or_add_rPr()
    rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rf.set(qn(a), DOCX_SANS)
    rf.set(qn('w:eastAsia'), DOCX_MONO_EA)

    tbl_n = [0]

    def body_p(text, anchor=None, style=None, indent=None, keep=False,
               space_after=None):
        p = doc.add_paragraph(style=style)
        add_runs(p, text, SZ_BODY)
        if indent:
            p.paragraph_format.left_indent = Pt(indent)
        if keep:
            p.paragraph_format.keep_with_next = True
        if space_after is not None:
            p.paragraph_format.space_after = Pt(space_after)
        if anchor:
            bm(p, anchor)
        return p

    def bullet(text, indent=15.8, color=None):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(indent)
        p.paragraph_format.first_line_indent = Pt(-11.4)
        p.paragraph_format.space_after = Pt(3)
        r = set_run(p.add_run(), '\u2022\t', DOCX_SANS, SZ_BODY)
        if color:
            r.font.color.rgb = color
        add_runs(p, text, SZ_BODY)
        if color:
            for run in p.runs[1:]:
                run.font.color.rgb = color
        return p

    def note_p(text):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(NOTE_X - LEFT)
        p.paragraph_format.space_after = Pt(9)
        set_run(p.add_run(), 'Note: ', DOCX_SANS, SZ_BODY, bold=True)
        add_runs(p, text, SZ_BODY)
        return p

    def mono_lines(lines, keep=False):
        out = []
        for ln in lines:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = Pt(11.0)
            if keep:
                p.paragraph_format.keep_with_next = True
            add_syntax(p, ln)
            out.append(p)
        if out:
            out[-1].paragraph_format.space_after = Pt(8)
            out[-1].paragraph_format.keep_with_next = False
        return out

    def rows_block(pairs):
        t = doc.add_table(rows=len(pairs), cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        t.autofit = False
        for i, (label, value, face) in enumerate(pairs):
            c0, c1 = t.rows[i].cells
            c0.width = Pt(VALUE_X - LEFT)
            c1.width = Pt(RIGHT - VALUE_X)
            p0 = c0.paragraphs[0]
            p0.paragraph_format.space_after = Pt(2)
            set_run(p0.add_run(), label, DOCX_SANS, SZ_LABEL, bold=True)
            p1 = c1.paragraphs[0]
            p1.paragraph_format.space_after = Pt(2)
            if face == 'mono':
                add_syntax(p1, value)
            else:
                add_runs(p1, value, SZ_BODY)
        for row in t.rows:
            for c in row.cells:
                c.paragraphs[0].paragraph_format.line_spacing = Pt(12.4)
        # no borders at all, tight cells
        tblpr = t._tbl.tblPr
        b = OxmlElement('w:tblBorders')
        for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            el = OxmlElement('w:' + edge)
            el.set(qn('w:val'), 'none')
            b.append(el)
        tblpr.append(b)
        return t

    def table_block(title, headers, body, widths, aligns):
        tbl_n[0] += 1
        cap = doc.add_paragraph()
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(10)
        cap.paragraph_format.space_after = Pt(6)
        cap.paragraph_format.keep_with_next = True
        set_run(cap.add_run(), 'Table %d:\xa0 %s' % (tbl_n[0], title),
                DOCX_SANS, SZ_BODY, bold=True, italic=True)
        t = doc.add_table(rows=1 + len(body), cols=len(headers))
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        t.autofit = False
        table_borders(t)
        for j, h in enumerate(headers):
            c = t.rows[0].cells[j]
            c.width = Pt(widths[j] * COLW)
            shade(c, GREY_HEX)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            set_run(p.add_run(), h, DOCX_SANS, SZ_BODY, bold=True, italic=True)
        for i, row in enumerate(body):
            for j, val in enumerate(row):
                c = t.rows[i + 1].cells[j]
                c.width = Pt(widths[j] * COLW)
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(2)
                al = aligns[j]
                if al == 'mono':
                    add_syntax(p, val)
                elif al == 'sans_b':
                    set_run(p.add_run(), val, DOCX_SANS, SZ_BODY, bold=True)
                else:
                    add_runs(p, val, SZ_BODY)
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return t

    def h2_with_rule(title, anchor=None):
        p = doc.add_paragraph(style='Heading 2')
        add_runs(p, title, SZ_H2, DOCX_SANS)
        for r in p.runs:
            r.font.size = Pt(SZ_H2)
            r.font.color.rgb = NAVY_RGB
        pborder(p, 'top', 24, '000033')     # 3 pt navy rule above
        if anchor:
            bm(p, anchor)
        return p

    def heading(text, level, anchor, olevel=None):
        st = 'Heading %d' % level
        p = doc.add_paragraph(style=st)
        add_runs(p, text, {1: SZ_SECTION, 2: SZ_H2, 3: SZ_H3}[level], DOCX_SANS)
        if level == 1:
            for r in p.runs:
                r.font.color.rgb = BLACK_RGB
        if olevel is not None and olevel != level:
            # a section without H2 sub-headings keeps its commands at outline
            # level 2, exactly like the PDF bookmark tree
            pf = p._p.get_or_add_pPr()
            ol = OxmlElement('w:outlineLvl'); ol.set(qn('w:val'), str(olevel - 1))
            pf.append(ol)
        bm(p, anchor)
        return p

    # ------------------------------------------------------------- cover
    cover = doc.sections[-1]
    running_header(cover, '', with_furniture=False)
    for _ in range(2):
        doc.add_paragraph()
    for text, size, space_before in [('Software User Manual', 12.0, 30),
                                     ('RTL9301', 22.5, 6),
                                     ('', 2.0, 26),
                                     ('CLI Command Reference', 20.0, 84),
                                     ('ICOS CLI Command Reference', 14.0, 10),
                                     ('SOFTWARE VERSION 3.3.2', 14.0, 8),
                                     ('Revision A', 12.0, 12)]:
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(4)
        if text == '':
            pborder(p, 'bottom', 16, '808080')
            continue
        set_run(p.add_run(), text, DOCX_SANS, size, bold=True)

    # --------------------------------------------------------- TOC section
    toc_sec = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(toc_sec)
    running_header(toc_sec, 'Table of Contents')
    p = doc.add_paragraph(style='Heading 1')
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    set_run(p.add_run(), 'Table of Contents', DOCX_SANS, 17.5, bold=True)
    p.runs[0].font.color.rgb = NAVY_RGB
    p.paragraph_format.space_after = Pt(32)
    _ol = OxmlElement('w:outlineLvl')
    _ol.set(qn('w:val'), '9')               # front matter: no outline entry
    p._p.get_or_add_pPr().append(_ol)
    bm(p, 'toc_title')
    hs = C.all_headings()
    for anchor, level, olevel, title in hs:
        p = doc.add_paragraph()
        st = {1: ('toc1', 12.0, 0.0, True), 2: ('toc2', 10.0, 12.0, True),
              3: ('toc3', 10.0, 32.0, False)}[level]
        _, size, indent, bold = st
        p.paragraph_format.left_indent = Pt(indent)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = Pt(16.0 if level > 1 else 18.0)
        p.paragraph_format.tab_stops.add_tab_stop(
            Twips(int((RIGHT_TAB - indent) * TW)), WD_TAB_ALIGNMENT.RIGHT,
            WD_TAB_LEADER.DOTS)
        set_run(p.add_run(), title, DOCX_SANS, size, bold=bold)
        set_run(p.add_run('\t'), '', DOCX_SANS, size, bold=bold)
        pageref(p, anchor, pages.get(anchor, 0))

    # -------------------------------------------------------- body sections
    for si, s in enumerate(C.SECTIONS):
        sec = doc.add_section(WD_SECTION.NEW_PAGE)
        setup_section(sec)
        running_header(sec, s['running'])
        title = C.section_title(s)
        has_h2 = any(b[0] == 'h2' for b in s['blocks'])
        p = heading(title, 1, 's%d' % si)
        p.runs[0].font.color.rgb = (NAVY_RGB if s['num'].startswith('Appendix')
                                    else BLACK_RGB)
        blocks = list(s['blocks'])
        inserted = False
        for bi, b in enumerate(blocks):
            kind = b[0]
            if kind == 'h2':
                h2_with_rule(b[1], 'h2_%d_%d' % (si, bi))
            elif kind == 'h3':
                heading(b[1], 3, 'h3_%d_%d' % (si, bi),
                        olevel=3 if has_h2 else 2)
            elif kind == 'h4':
                heading(b[1], 3, 'h4_%d_%d' % (si, bi))
            elif kind == 'p':
                keep = bi + 1 < len(blocks) and blocks[bi + 1][0] == 'table'
                body_p(b[1], keep=keep)
            elif kind == 'p_indent':
                body_p(b[1], indent=NOTE_X - LEFT)
            elif kind == 'bul':
                for it in b[1]:
                    bullet(it)
            elif kind == 'note':
                note_p(b[1])
            elif kind == 'rows':
                rows_block(b[1])
                doc.add_paragraph().paragraph_format.space_after = Pt(2)
            elif kind == 'ex':
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Pt(BULLET_TEXT_X - LEFT)
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.keep_with_next = True
                set_run(p.add_run(), 'Example:', DOCX_SANS, SZ_BODY,
                        bold=True, italic=True)
                mono_lines(b[2])
            elif kind == 'code':
                mono_lines(b[1])
            elif kind == 'table':
                table_block(b[1], b[2], b[3], b[4], b[5])
            else:
                raise AssertionError('unknown block %r' % (kind,))
            if (not inserted and kind == 'p' and si > 0
                    and s['num'].startswith('Section')):
                cmds = C.command_list(s)
                if cmds:
                    lv = 3 if any(x[0] == 'h3' for x in blocks) else 2
                    body_p('This section describes the following commands:',
                           space_after=3)
                    for bj, t in cmds:
                        bullet('\u201c%s\u201d on page ' % t, color=BLUE_RGB)
                        pp = doc.paragraphs[-1]
                        pageref(pp, 'h%d_%d_%d' % (lv, si, bj),
                                pages.get('h%d_%d_%d' % (lv, si, bj), 0))
                inserted = True

    # ---------------------------------------------------------- cmd index
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(sec)
    running_header(sec, 'Command Index')
    p = heading('Appendix A: Command Index', 1, 'appendix_index')
    p.runs[0].font.color.rgb = NAVY_RGB
    body_p('This index lists every command documented in this manual in '
           'alphabetical order, with the page on which the command is '
           'described.')
    for grp, items in C.command_index():
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        set_run(p.add_run(), grp, DOCX_SANS, SZ_H3, bold=True)
        for title, anchor in items:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = Pt(12.0)
            set_run(p.add_run(), title + ' ', DOCX_SANS, SZ_BODY)
            r = set_run(p.add_run(), str(pages.get(anchor, 0)), DOCX_SANS,
                        SZ_BODY)
            r.font.color.rgb = BLUE_RGB

    # ----------------------------------------------------------- doc props
    cp = doc.core_properties
    cp.title = 'RTL9301 CLI Command Reference'
    cp.subject = C.SUBJECT
    cp.author = 'OLYCOM'
    cp.last_modified_by = 'OLYCOM'
    cp.comments = ('English translation of the simplified, corrected ICOS '
                   'CLI Command Reference 3.3.2 (Revision A), laid out in '
                   'the house style of the ICOS Software User Manual.')

    # refresh PAGEREF fields on open
    settings = doc.settings.element
    uf = OxmlElement('w:updateFields')
    uf.set(qn('w:val'), 'true')
    settings.append(uf)

    doc.save(path)
    return doc, tbl_n[0]


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cli/stage.docx'
    pj = sys.argv[2] if len(sys.argv) > 2 else '/tmp/cli/pages.json'
    pages = json.load(open(pj))
    doc, n = build(out, pages)
    print('written:', out, ' tables:', n)
