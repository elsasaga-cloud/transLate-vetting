# -*- coding: utf-8 -*-
"""Shared model for the RTL9301 ICOS CLI Command Reference 3.3.2 (Revision A) English build.

Everything in here is measured off the house-style template
``RTL软件CLI说明.pdf`` (ICOS Software User Manual, CLI Command Reference,
SOFTWARE VERSION 3.3.1, FrameMaker 2015.2 / Acrobat Distiller 11):

    page                US Letter 612 x 792 pt
    text column         x = 63 .. 549 pt  (486 pt = 6.75 in)
    header              Arial 9, y = 33.1; left "ICOS Software User Manual",
                        right = running title of the current command section;
                        1.02 pt black rule at y = 49.0 .. 50.0, x = 63 .. 549
    footer              0.78 pt black rule at y = 725.8 .. 726.5, x = 63.4 .. 549
                        (the template carries no folio, so neither do we)
    section title       Arial Bold 20, black, centred, own page band
    H2                  Arial Bold 16.6, #000033, preceded by a 3 pt navy rule
                        x = 63 .. 179
    command heading     Arial Bold 13.5, #000033   (sub-heading "no <cmd>": 11.5)
    body                Arial 10, leading 13.0
    bullet              "bullet" glyph at x = 64.4, text at x = 78.8
    Note:               Arial Bold 10 label + Arial 10 text, block indented to
                        x = 102.6
    label rows          Default / Format / Mode -- label Arial Bold 10 at x = 64,
                        value at x = 132.5 (Consolas 9 for Format, Arial 10 else),
                        row pitch 15.9 pt
    Example             "Example: " Arial Bold Italic 10 at x = 78.8, then
                        Consolas 9 lines at x = 63, no box, no shading
    inline literals     Consolas 9; variables Consolas-Italic 9
    table               caption Arial Bold Italic 10 centred above the table,
                        header row shaded 0.902 grey, header text Arial Bold
                        Italic 10, cell text Arial 10 at cell_left + 1,
                        0.24 pt black horizontal rules only (no vertical rules)
    cross-references    "Table N" in body text is #0000ff
"""
import re

# ----------------------------------------------------------------- geometry
PAGE_W, PAGE_H = 612.0, 792.0
LEFT, RIGHT = 63.0, 549.0
COLW = RIGHT - LEFT                     # 486 pt
TOP = 63.0                              # first body baseline band
BOTTOM = 726.5                          # footer rule

HEADER_Y = 33.1
HEADER_RULE = (49.0, 50.0)
FOOTER_RULE = (725.8, 726.5)

LABEL_X = 64.0                          # Format / Mode / Default label
VALUE_X = 132.5                         # their value column
NOTE_X = 102.6                          # Note: text indent
BULLET_X, BULLET_TEXT_X = 64.4, 78.8
CELL_PAD = 1.0                          # cell text sits 1 pt inside the rule

# ------------------------------------------------------------------- colour
NAVY = (0.0, 0.0, 0.2)                  # #000033 -- headings, H2 rule
BLACK = (0.0, 0.0, 0.0)
GREY_HDR = (0.902, 0.902, 0.902)        # table header shading
GREY_BAR = (0.5, 0.5, 0.5)              # cover rule
BLUE = (0.0, 0.0, 1.0)                  # #0000ff cross-references

# --------------------------------------------------------------------- size
SZ_HEADER = 9.0
SZ_SECTION = 20.0
SZ_H2 = 16.6
SZ_H3 = 13.5
SZ_H4 = 11.5
SZ_BODY = 10.0
SZ_LABEL = 10.0
SZ_MONO = 9.0
SZ_COVER_1, SZ_COVER_2, SZ_COVER_3, SZ_COVER_4 = 12.0, 22.5, 20.0, 14.0

LEAD_BODY = 13.0                        # body leading
LEAD_MONO = 11.7                        # Consolas 9 leading in the template
ROW_PITCH = 15.9                        # label-row pitch

# Fonts: the template uses Arial + Consolas.  Neither ships with the build
# environment, so the PDF uses Helvetica (metrically identical to Arial) and
# DejaVu Sans Mono (the Consolas stand-in, and the only available face that
# carries the U+2500 box-drawing block used by the mode-transition diagram).
PDF_SANS = 'Helvetica'
PDF_SANS_B = 'Helvetica-Bold'
PDF_SANS_I = 'Helvetica-Oblique'
PDF_SANS_BI = 'Helvetica-BoldOblique'
PDF_MONO = 'DJVM'
PDF_MONO_B = 'DJVM-Bold'
PDF_MONO_I = 'DJVM-Oblique'

DOCX_SANS = 'Arial'
DOCX_MONO = 'Consolas'
DOCX_MONO_EA = 'SimSun'                 # box-drawing fallback for East Asian range

# ------------------------------------------------------------- inline markup
#   `x`    -> monospace (Consolas / DejaVu Sans Mono)
#   *x*    -> monospace italic (a variable in running text)
#   **x**  -> sans bold
_INLINE = re.compile(r'(\*\*[^*]+?\*\*|`[^`]+`|\*[^*]+?\*)', re.S)
_ANGLE = re.compile(r'(<[^<>]*>)')


def rich(text):
    """Split marked-up prose into (kind, text) segments.

    kind is one of 'sans', 'sans_b', 'sans_i', 'sans_bi', 'mono', 'mono_i'.
    """
    out = []
    for part in _INLINE.split(text):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**') and len(part) > 4:
            out.append(('sans_b', part[2:-2]))
        elif part.startswith('`') and part.endswith('`') and len(part) > 2:
            out.append(('mono', part[1:-1]))
        elif part.startswith('*') and part.endswith('*') and len(part) > 2:
            out.append(('mono_i', part[1:-1]))
        else:
            out.append(('sans', part))
    return out


def mono_rich(text):
    """Split a command-syntax line: anything inside <...> is a variable and is
    set in the monospace italic face, exactly as the template does."""
    out = []
    for part in _ANGLE.split(text):
        if not part:
            continue
        out.append(('mono_i' if part.startswith('<') else 'mono', part))
    return out


# ------------------------------------------------------------------- blocks
def sec(num, title, running, blocks):
    """A numbered section.  ``num`` is '' for unnumbered front matter."""
    return {'kind': 'section', 'num': num, 'title': title,
            'running': running, 'blocks': blocks}


def h2(t):
    return ('h2', t)


def h3(t):
    return ('h3', t)


def h4(t):
    return ('h4', t)


def p(t):
    return ('p', t)


def bul(items):
    return ('bul', list(items))


def note(t):
    return ('note', t)


def rows(pairs):
    """Default / Format / Mode rows: [(label, value, face), ...] with face in
    ('mono', 'sans')."""
    return ('rows', list(pairs))


def ex(lines, label='Example: '):
    return ('ex', label, list(lines))


def code(lines):
    return ('code', list(lines))


def table(caption, headers, body, widths, aligns=None):
    return ('table', caption, list(headers), [list(r) for r in body],
            list(widths), list(aligns or ['left'] * len(headers)))


def rule_note(t):
    """A note line that the source prints flush left under a Format block."""
    return ('p_indent', t)
