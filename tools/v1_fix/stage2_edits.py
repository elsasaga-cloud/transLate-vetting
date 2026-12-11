# -*- coding: utf-8 -*-
"""
stage2_edits.py -- every item of OLYCOM_Manual_Audit_2026-12-05.md that can be
fixed in the document itself.

Input  : $V1DIR/stage1.docx   (word-glue repair, audit P0-09)
Output : $V1DIR/stage2.docx   + $V1DIR/stage2_log.json

Handled here, by audit id:
  P0-01  third-party brand residue (5 places + the external hyperlink object)
  P0-05  chapter numbers 4-11 -> 3-10
  P0-06  TOC: extra digit column, bogus "Contents" entry, stale chapter numbers,
         field marked dirty + <w:updateFields> so Word rebuilds it
  P0-07  7 chapter headings -> Heading 1, visible colour, trailing digits dropped
  P0-08  33 hard-coded "on page N" references -> page number dropped
  P0-10  upload / download direction (chapter list + both sections)
  P1-01  214 table captions renumbered in document order, continuations marked
  P1-02  6 chapter-open lists matched to the chapter's real Heading 2 set
  P1-03  Device View is not a Java applet
  P1-04  port speed description unified on SFP+
  P1-05  Saving the Configuration: missing step word + contradictory conclusion
  P1-06  product / manual name unified
  P1-07  stray "AppendixCAcronyms and Abbreviations" after the TOC deleted
  P1-08  Table 1: Logout, new Save row, Apply qualified
  P1-09  SDM template preference promoted to Heading 2
  P2-01  OUI default list restored verbatim
  P2-03  document properties

Items that are not document-fixable (screenshot content, the real menu tree,
firmware values, R&D behaviour) are logged as "report only"; see the disposition
note that accompanies the deliverable.

All edits work on element references captured before any insertion or deletion,
so body indices never shift under us.  Text surgery goes through xreplace(),
which edits across w:t boundaries and keeps run formatting everywhere else.
"""
import os, re, json, copy, shutil, zipfile, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
V1 = os.environ.get('V1DIR', '/tmp/v1')
IN = os.path.join(V1, 'stage1.docx')
OUT = os.path.join(V1, 'stage2.docx')
LOG = os.path.join(V1, 'stage2_log.json')

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
XML = '{http://www.w3.org/XML/1998/namespace}'
WNS = W[1:-1]

ROWS = []
COUNT = collections.Counter()


def log(item, where, before, after):
    ROWS.append({'item': item, 'where': where, 'before': before, 'after': after})
    COUNT[item] += 1


# --------------------------------------------------------------------- helpers
def ptext(e):
    return ''.join((t.text or '') for t in e.iter(W + 't'))


def fix_space(t):
    v = t.text or ''
    if v != v.strip():
        t.set(XML + 'space', 'preserve')
    elif t.get(XML + 'space'):
        del t.attrib[XML + 'space']


def text_nodes(elem):
    """(preferred nodes, all nodes).  A w:t inside a w:hyperlink carries the
    Hyperlink character style, so a whole paragraph must not be poured into it."""
    ts = list(elem.iter(W + 't'))
    plain = [t for t in ts if etree.QName(t.getparent()).localname == 'r'
             and t.getparent().getparent() is elem]
    return (plain or ts), ts


def set_text(elem, text):
    plain, allts = text_nodes(elem)
    assert plain, 'no w:t in element'
    plain[0].text = text
    fix_space(plain[0])
    for t in allts:
        if t is not plain[0]:
            t.text = ''
            fix_space(t)


def xreplace(elem, pattern, repl, item, where, expect=None):
    """Regex-replace inside the concatenated w:t text of *elem*.

    The replacement lands in the first w:t the match touches, so the run
    formatting of every other node survives.  Returns the replacement count.
    """
    rx = re.compile(pattern) if not hasattr(pattern, 'search') else pattern
    total = 0
    while total < 50:
        ts = list(elem.iter(W + 't'))
        s = ''.join(t.text or '' for t in ts)
        m = rx.search(s)
        if m is None:
            break
        spans, k = [], 0
        for t in ts:
            n = len(t.text or '')
            spans.append((k, k + n))
            k += n
        a, b = m.span()
        if callable(repl):
            new = repl(m)
        elif isinstance(repl, str):
            new = m.expand(repl)
        else:
            new = repl
        placed = False
        for t, (x, y) in zip(ts, spans):
            if y <= a or x >= b:
                continue
            v = t.text or ''
            lo, hi = max(a - x, 0), min(b - x, len(v))
            t.text = (v[:lo] + new + v[hi:]) if not placed else (v[:lo] + v[hi:])
            placed = True
            fix_space(t)
        assert placed, (rx.pattern, s[:120])
        total += 1
        if expect is not None and total >= expect:
            break
    if expect is not None:
        assert total == expect, ('xreplace', where, rx.pattern, total, expect)
    if total:
        log(item, where, rx.pattern[:70], '%d replacement(s)' % total)
    return total


def rewrite(elem, text, item, where):
    assert elem.find('.//' + W + 'fldChar') is None, 'element contains a field'
    before = ptext(elem)
    set_text(elem, text)
    log(item, where, before, text)
    return before


def pstyle(p):
    s = p.find(W + 'pPr/' + W + 'pStyle')
    return s.get(W + 'val') if s is not None else None


PPR_ORDER = ['pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr',
             'widowControl', 'numPr', 'suppressLineNumbers', 'pBdr', 'shd', 'tabs',
             'suppressAutoHyphens', 'kinsoku', 'wordWrap', 'overflowPunct',
             'topLinePunct', 'autoSpaceDE', 'autoSpaceDN', 'bidi', 'adjustRightInd',
             'snapToGrid', 'spacing', 'ind', 'contextualSpacing', 'mirrorIndents',
             'suppressOverlap', 'jc', 'textDirection', 'textAlignment',
             'textboxTightWrap', 'outlineLvl', 'divId', 'cnfStyle', 'rPr', 'sectPr']
RPR_ORDER = ['rStyle', 'rFonts', 'b', 'bCs', 'i', 'iCs', 'caps', 'smallCaps',
             'strike', 'dstrike', 'outline', 'shadow', 'emboss', 'imprint',
             'noProof', 'snapToGrid', 'vanish', 'webHidden', 'color', 'spacing',
             'w', 'kern', 'position', 'sz', 'szCs', 'highlight', 'u', 'effect',
             'bdr', 'shd', 'fitText', 'vertAlign', 'rtl', 'cs', 'em', 'lang',
             'eastAsianLayout', 'specVanish', 'oMath']


def ordered_insert(parent, child, order):
    want = order.index(etree.QName(child).localname)
    for c in parent:
        ln = etree.QName(c).localname
        if ln in order and order.index(ln) > want:
            c.addprevious(child)
            return child
    parent.append(child)
    return child


def ppr_insert(p, child):
    ppr = p.find(W + 'pPr')
    if ppr is None:
        ppr = etree.Element(W + 'pPr')
        p.insert(0, ppr)
    return ordered_insert(ppr, child, PPR_ORDER)


def set_pstyle(p, val):
    s = p.find(W + 'pPr/' + W + 'pStyle')
    if s is None:
        s = ppr_insert(p, etree.Element(W + 'pStyle'))
    old = s.get(W + 'val')
    s.set(W + 'val', val)
    return old


def rpr_set(run, tag, **attrs):
    rpr = run.find(W + 'rPr')
    if rpr is None:
        rpr = etree.Element(W + 'rPr')
        run.insert(0, rpr)
    if rpr.find(W + tag) is None:
        ordered_insert(rpr, etree.Element(W + tag), RPR_ORDER)
    e = rpr.find(W + tag)
    for k, v in attrs.items():
        e.set(W + k, v)
    return e


def rpr_del(run, tag):
    rpr = run.find(W + 'rPr')
    if rpr is not None:
        e = rpr.find(W + tag)
        if e is not None:
            rpr.remove(e)


def detach_bookmarks(p):
    """Move a paragraph's bookmarks to the next sibling before deleting it, so
    no link or TOC entry loses its target."""
    nxt = p.getnext()
    moved = []
    for b in list(p):
        if etree.QName(b).localname in ('bookmarkStart', 'bookmarkEnd'):
            p.remove(b)
            moved.append(b.get(W + 'name') or etree.QName(b).localname)
            if nxt is not None:
                nxt.insert(0, b)
    return moved


def el(tag, **attrs):
    e = etree.Element(W + tag)
    for k, v in attrs.items():
        e.set(W + k, v)
    return e


# ------------------------------------------------------------------------ load
zin = zipfile.ZipFile(IN)
doc = etree.fromstring(zin.read('word/document.xml'))
body = doc.find(W + 'body')
kids = list(body)                                     # captured once, by element

sdt_toc = kids[63]
assert etree.QName(sdt_toc).localname == 'sdt', 'body[63] is not the TOC block'
TOC = list(sdt_toc.find(W + 'sdtContent').iter(W + 'p'))


def K(i, tag='p', contains=None):
    e = kids[i]
    assert etree.QName(e).localname == tag, (i, etree.QName(e).localname, tag)
    if contains is not None:
        assert contains in ptext(e), (i, ptext(e)[:150], contains)
    return e


# ============================== MAC / time literals broken by spacing (P2-01)
# The translation round put a space after many colons, which shreds MAC
# addresses and time formats: "01:80: C2:00:00:00", "01:02:1 A:BC:DE:EF",
# "00:00:00: 00:00:00", "x:: x", "(hh: mm: ss)".  The Chinese source has all
# of them closed up, so the space is never meaningful.
#
# The patterns are deliberately tolerant (they also match a literal that is
# already correct); the guard is the "contains a space" test below.  Each
# spaced literal is then replaced through its own escaped pattern with
# expect=1, which cannot loop.
HEXC = '[0-9A-Fa-fxX]'
MACRUN = re.compile(r'(?<![0-9A-Za-z])'
                    r'(?:' + HEXC + r'{1,4}(?: ' + HEXC + r'{1,4})? ?::?[ ]?){2,}'
                    + HEXC + r'{1,4}(?![0-9A-Za-z:])')
TIMERUN = re.compile(r'\b(?:dd|hh|mm|ss)(?::\s*(?:dd|hh|mm|ss)){2,}\b')
WS = re.compile(r'\s')


def close_literals(elem, item, where):
    """Close every spaced MAC / IPv6 / time literal in one element."""
    n = 0
    for rx in (MACRUN, TIMERUN):
        for lit in [m.group(0) for m in rx.finditer(ptext(elem))]:
            if not WS.search(lit):
                continue
            n += xreplace(elem, re.compile(re.escape(lit)),
                          lambda m: WS.sub('', m.group(0)), item, where, expect=1)
    return n


n_lit = 0
for i, e in enumerate(kids):
    if etree.QName(e).localname == 'p' and ':' in ptext(e):
        n_lit += close_literals(e, 'P2-01', 'body[%d]' % i)
for e in kids:                                   # table cells too
    if etree.QName(e).localname == 'tbl' and ':' in ptext(e):
        n_lit += close_literals(e, 'P2-01', 'table')
log('P2-01', 'whole document',
    'spaces inside MAC addresses, IPv6 formats and hh:mm:ss times',
    '%d literals closed up' % n_lit)

# a page reference split across two paragraphs: "... (See Configure MAC Binding
# on" / "page 654.)"
for i in range(len(kids) - 1):
    a, b = kids[i], kids[i + 1]
    if etree.QName(a).localname != 'p' or etree.QName(b).localname != 'p':
        continue
    if re.search(r'\bon\s*$', ptext(a)) and re.match(r'^\s*page\s+\d', ptext(b)):
        xreplace(a, r'\s+on\s*$', '', 'P0-08', 'body[%d] split reference' % i, expect=1)
        xreplace(b, r'^\s*page\s+\d{1,4}\s*', '', 'P0-08',
                 'body[%d] split reference' % (i + 1), expect=1)

# ===================== P0-09 residual glue the splitter could not judge
# Stage 1 only re-split a paragraph when the new reading scored strictly
# better, so a handful of short welds survived.  Each one below is listed with
# the evidence that makes the repair certain: either the same sentence occurs
# elsewhere in this manual in its correct form, or the paragraph itself spells
# the word correctly a few words later.  Nothing here is a guess.
RESIDUAL = [
    # (pattern, replacement, expected hits, evidence)
    (r'\bofthe\b',    'of the',       9, 'function-word weld'),
    (r'\bnexthop\b',  'next hop',     4, 'the manual writes "next hop" 9x and "Next Hop" 18x'),
    (r'\bbythe\b',    'by the',       2, 'function-word weld'),
    (r'\bfromthe\b',  'from the',     2, 'function-word weld'),
    (r'\bnotwant\b',  'not want',     1, 'function-word weld'),
    (r'\bthelink\b',  'the link',     1, 'function-word weld'),
    (r'\bagedout\b',  'aged out',     1, 'the manual writes "age-out" / "aged out" elsewhere'),
    (r'\bthetwo\b',   'the two',      1, 'function-word weld'),
    (r'\bknownas\b',  'known as',     1, 'function-word weld'),
    (r'\batthe\b',    'at the',       1, 'function-word weld'),
    (r'\bperport\b',  'per port',     1, 'function-word weld'),
    (r'\bI Dis\b',    'ID is',        7, '"An area ID is a 32-bit integer" occurs 5x correctly'),
    (r'\b32 bit\b',   '32-bit',       1, '"32-bit" occurs 35x; "32 bit" once'),
    (r'\blik ID\b',   'link ID',      1, 'OSPF "link ID"; the D was dropped by the OCR round'),
    (r'eesti nation', 'destination',  1, 'same paragraph: "the IPv6 destination unreachables mode"'),
    (r'\bhroup\b',    'group',        2, 'same paragraph: "Click Group IP from the Search list"'),
    (r'\bmseconds\b', 'milliseconds', 2, '"milliseconds" occurs 8x; 100 packets/s = 1000 ms'),
    (r'MST I and IST', 'MST ID and IST', 1, '"MST ID" occurs 10x'),
    (r'50μmfiber',    '50 μm fiber',  1, 'fibre core diameter; unit separated from the number'),
    (r'62,5μmfiber',  '62.5 μm fiber', 1, 'source used a decimal comma: 62,5 μm = 62.5 μm'),
]
res_total = 0
for pat, rep, want, why in RESIDUAL:
    rx = re.compile(pat)
    n = 0
    for e in doc.iter(W + 'p'):
        if rx.search(ptext(e)):
            n += xreplace(e, rx, rep, 'P0-09 residual', pat)
    assert n == want, ('residual', pat, n, want)
    log('P0-09 residual', pat, '%d occurrence(s)' % want, '%s  [%s]' % (rep, why))
    res_total += n
log('P0-09 residual', 'whole document', '%d residual welds listed' % len(RESIDUAL),
    '%d occurrences repaired' % res_total)

# Second batch.  These are the same class of damage but they need a wider net:
# (a) welds that wordfreq's 300k list happens to contain, so both the splitter
#     and the QA scanner treated them as real words ("forexample");
# (b) the inverse defect -- a space inserted INSIDE a word by the conversion
#     that produced the source ("class i fier", "reena ble", "802.11W ire less").
# Every entry below is confirmed by the same sentence or by the spelling the
# rest of this manual uses.
RESIDUAL2 = [
    (r'\bforexample\b', 'for example', 12,
     'in wordfreq\'s tail, so the splitter kept it; the manual writes "for example" 29x'),
    (r'\bforexample(?=\d)', 'for example ', 2, 'same weld glued to the example value'),
    (r'\bfor example,(?=\S)', 'for example, ', 8,
     'space after the comma (1 pre-existing + 7 freed above)'),
    (r'\bseta\b', 'set a', 2, '"to set a default for the metric"'),
    (r'\bthatis\b', 'that is', 1, '"no delay; that is, two SPF calculations"'),
    (r'\bornot\b', 'or not', 1, '"redistributed (Enable) or not (Disable)"'),
    (r'\bthatthe\b', 'that the', 1, 'function-word weld'),
    (r'\bbya\b', 'by a', 1, '"queries sent by a querier"'),
    (r'\byoucan\b', 'you can', 1, 'function-word weld'),
    (r'\btobe\b', 'to be', 1, '"to force Switch 1 to be the root bridge"'),
    (r'\bonan\b', 'on an', 1, '"suppression on an interface"'),
    (r'\bandso on\b', 'and so on', 2, 'function-word weld'),
    (r'\bamore\b', 'a more', 1, '"do not match a more specific route"'),
    (r'\bisar outer\b', 'is a router', 2,
     'same sentence continues "If the neighbor is not a router, the value is False"'),
    (r'\bsubnet ted\b', 'subnetted', 1, 'space inserted inside the word'),
    (r'\breena ble\b', 'reenable', 3, 'the manual writes "reenable" 5x'),
    (r'\bret ran smit\b(?!s)', 'retransmit', 1, 'the manual writes "retransmit" 12x'),
    (r'\bret ran smits\b', 'retransmits', 1, 'same word, third person'),
    (r'\bI Diss eton the\b', 'ID is set on the', 1,
     'same paragraph: "To change the router ID you must first disable OSPFv3"'),
    (r'\bclass i fier\b', 'classifier', 1, '"the classifier of the policy instance itself"'),
    (r'\bresta blis he sad jac enc ies\b', 're-establishes adjacencies', 2,
     'standard OSPF DR wording; "adjacency/adjacencies" is used throughout the chapter'),
    (r'802\.11W ire less\b', '802.11 Wireless', 1, '"IEEE 802.11 Wireless LANs"'),
    (r'\bex it\b', 'exit', 1, '"If you enter an exit overflow interval of 0"'),
    (r'\bDisabl\.', 'Disable.', 1, '"select Enable or Disable." -- the e was dropped'),
    (r'HMAC-MD 5\b', 'HMAC-MD5', 1, 'space inserted inside the algorithm name'),
    (r'\bISDP v2\b', 'ISDPv2', 6, 'the manual writes "ISDPv1" 6x in the same tables'),
]
res2_total = 0
for pat, rep, want, why in RESIDUAL2:
    rx = re.compile(pat)
    n = 0
    for e in doc.iter(W + 'p'):
        if rx.search(ptext(e)):
            n += xreplace(e, rx, rep, 'P0-09 residual', pat)
    assert n == want, ('residual2', pat, n, want)
    log('P0-09 residual', pat, '%d occurrence(s)' % want, '%s  [%s]' % (rep, why))
    res2_total += n
log('P0-09 residual', 'whole document', '%d further defects listed' % len(RESIDUAL2),
    '%d occurrences repaired' % res2_total)

# Third batch: punctuation spacing the conversion lost.  A minus sign written
# with an en dash lost its surrounding spaces ("the default value is\u20131"), and
# the appendix B configuration samples lost the space after the label colon
# ("Source IP Address:192.168.187.0") while the rest of the manual has it.
RESIDUAL3 = [
    (r'\bis\u2013(?=\d)', 'is \u2013', 5, '"the default value is \u20131" -- en dash used as a minus sign'),
    (r'\bof\u2013(?=\d)', 'of \u2013', 1, '"A value of \u20131 implies there is no limit"'),
    (r'\bvariable\u2013(?=\d)', 'variable \u2013 ', 2,
     '"robust to robustness variable \u2013 1 packet losses" (RFC 2236 wording)'),
    (r'\b(Address|Mask|MAC|Join|CoS|Rate|Size|Digest|Priority):(?=[0-9A-Za-z])',
     r'\1: ', 14,
     'appendix B samples: the manual writes "VLAN ID: 2", "Assign Queue ID: 0"'),
]
res3_total = 0
for pat, rep, want, why in RESIDUAL3:
    rx = re.compile(pat)
    n = 0
    for e in doc.iter(W + 'p'):
        if rx.search(ptext(e)):
            n += xreplace(e, rx, rep, 'P0-09 residual', pat)
    assert n == want, ('residual3', pat, n, want)
    log('P0-09 residual', pat, '%d occurrence(s)' % want, '%s  [%s]' % (rep, why))
    res3_total += n
log('P0-09 residual', 'whole document', '%d punctuation defects listed' % len(RESIDUAL3),
    '%d occurrences repaired' % res3_total)

# =========================================================== P0-01 brand residue
p91 = K(91, contains='support.netgear.com')
rewrite(p91, 'Note: For more information about the topics covered in this manual, '
             'contact your OLYCOM service provider.', 'P0-01', 'body[91]')
DROP_RELS = set()
for h in list(p91.findall(W + 'hyperlink')):
    rid = h.get(R + 'id')
    p91.remove(h)
    log('P0-01', 'body[91]', 'hyperlink r:id=%s -> http://support.netgear.com/' % rid,
        'hyperlink object removed')
    if rid:
        DROP_RELS.add(rid)

rewrite(K(145, contains='netgear.com'),
        'You can contact your OLYCOM service provider for online support when you '
        'are logged into the switch.', 'P0-01', 'body[145]')

xreplace(K(2871, contains='NETGEAR switch'), r'the NETGEAR switch', 'the switch',
         'P0-01', 'body[2871]', expect=1)

# Multicast Overview: the whole opening is third-party product prose, not a name
p3881 = K(3881, contains='NETGEAR Pro Safe')
xreplace(p3881,
         r'The NETGEAR Pro Safe Managed Multicast component is best suited for '
         r'video and audio traffic requiring multicast packet control for optimal '
         r'operation\.',
         'The multicast component of the switch is best suited for video and audio '
         'traffic that requires multicast packet control for optimal operation.',
         'P0-01', 'body[3881] sentence 1', expect=1)
xreplace(p3881, r'The Multicast component includes support for',
         'The multicast component supports', 'P0-01', 'body[3881] sentence 2', expect=1)
# the same paragraph carries the conversion artefacts multi point / multi casting
xreplace(p3881, r'multi casting', 'multicasting', 'P0-09', 'body[3881]', expect=2)
xreplace(p3881, r'multi point', 'multipoint', 'P0-09', 'body[3881]', expect=2)

# Appendix C: UPoE cannot apply to an 8x SFP+ switch with no PoE hardware
upoe_row = upoe_tbl = None
for e in kids:
    if etree.QName(e).localname == 'tbl' and 'Universal Power over Ethernet' in ptext(e):
        for tr in e.findall(W + 'tr'):
            cells = tr.findall(W + 'tc')
            if cells and ptext(cells[0]).strip() == 'UPoE':
                upoe_row, upoe_tbl = tr, e
assert upoe_row is not None, 'UPoE row not found'
log('P0-01', 'Appendix C abbreviations table', ptext(upoe_row)[:150], 'row deleted')
upoe_row.getparent().remove(upoe_row)
for tr in upoe_tbl.findall(W + 'tr'):
    c = tr.findall(W + 'tc')
    if c and ptext(c[0]).strip() in ('PoE', 'PoE+'):
        log('P0-01 (report only)', 'Appendix C', ptext(c[0]).strip(),
            'PoE-family row kept -- needs a product decision')

# ================================================== P0-05 / P0-07 chapter heads
HEADINGS = [(79, '1. Getting Started'),
            (174, '2. Configuring System Information'),
            (1373, '3. Configuring Switching Information'),
            (2480, '4. Routing'),
            (3200, '5. OSPF and OSPFv3'),
            (3872, '6. Multicast Routing'),
            (4528, '7. Configure Quality of Service'),
            (4874, '8. Device Security Management'),
            (6436, '9. System Monitoring'),
            (6847, '10. Maintenance'),
            (7277, 'A. Default Settings'),
            (7294, 'B. Configuration Example Reference'),
            (7601, 'C. Abbreviations')]
# 662D8D / 24 pt / underlined is what the decorative runs of all 13 headings
# already carry.  FAFBFB is 98 % white: the PDF->Word conversion kept the
# banner's white title text but lost the banner, so 7 titles were invisible.
COLOR, SZ = '662D8D', '48'
for idx, new_text in HEADINGS:
    p = kids[idx]
    assert etree.QName(p).localname == 'p', idx
    old, old_style = ptext(p).strip(), pstyle(p)
    set_text(p, new_text)
    runs = [r for r in p.findall(W + 'r') if r.find(W + 't') is not None]
    for j, r in enumerate(runs):
        rpr_set(r, 'color', val=COLOR)
        rpr_del(r, 'b')
        rpr_del(r, 'bCs')
        if j == 0:
            rpr_set(r, 'sz', val=SZ)
            rpr_set(r, 'szCs', val=SZ)
            rpr_set(r, 'u', val='single', color=COLOR)
    set_pstyle(p, '1')
    if p.find(W + 'pPr/' + W + 'outlineLvl') is None:
        ppr_insert(p, el('outlineLvl', val='0'))
    log('P0-05/P0-07', 'body[%d]' % idx, '%r (style %s)' % (old, old_style),
        '%r (Heading 1, visible, no trailing digit)' % new_text)

# ============================================== P1-07 stray line after the TOC
p65 = K(65, contains='crony')
log('P1-07', 'body[65]', ptext(p65), 'paragraph deleted')
detach_bookmarks(p65)
p65.getparent().remove(p65)

# ================================================ P0-08 hard-coded page numbers
ONPAGE = re.compile(r'\s*\bon\s*page\s*\d{1,4}|\s*\bonpage\s*\d{1,4}')
n_par = n_ref = 0
for i, e in enumerate(kids):
    if etree.QName(e).localname != 'p' or sdt_toc in e.iterancestors():
        continue
    if not ONPAGE.search(ptext(e)):
        continue
    n_par += 1
    # every one of these numbers comes from a previous edition and points to the
    # wrong page; no page number can be recomputed outside Word, so the
    # reference keeps its title and loses its number (audit remedy 2)
    n_ref += xreplace(e, ONPAGE, '', 'P0-08', 'body[%d]' % i)
    for pat, rep in ((r'\s+\)', ')'), (r'\s+\.', '.'), (r'\(\s+', '('),
                     (r'\s+,', ','), (r'\s+;', ';')):
        xreplace(e, pat, rep, 'P0-08', 'body[%d] spacing' % i)
assert n_par >= 30 and n_ref >= 30, (n_par, n_ref)

# =================================================== P0-10 upload / download
# convention: switch -> PC / TFTP / USB = download from the switch;
#             PC / TFTP / USB -> switch = upload to the switch
rewrite(K(6853, contains='Uploading Files from the Switch'),
        'Downloading Files from the Switch', 'P0-10', 'body[6853] chapter list')
rewrite(K(6854, contains='Downloading Files to the Switch'),
        'Uploading Files to the Switch', 'P0-10', 'body[6854] chapter list')

# [6907] is a Heading 3 that only repeats the step lead-in below it, while its
# two sibling subsections do have real titles: give it the TFTP subsection title
rewrite(K(6907, contains='To copy files from the switch to a TFTP server'),
        'Downloading Files from the Switch Using TFTP', 'P0-10',
        'body[6907] was a lead-in sentence styled as Heading 3')

FIXUPS = [(6947, r'^HTTP File Upload$', 'HTTP File Download'),
          (6948, r'To use HTTP file upload,', 'To use HTTP file download,'),
          (6965, r'To upload files from the switch to a USB device,',
                 'To save files from the switch to a USB device,'),
          (6969, r'the type of file to be uploaded:', 'the type of file to be saved:'),
          (6973, r'Select image 1 to upload image 1\.', 'Select image 1 to save image 1.'),
          (6974, r'Select image 2 to upload image 2\.', 'Select image 2 to save image 2.'),
          (6975, r'the path of the file to be uploaded\.',
                 'the path of the file to be saved.'),
          (6977, r'the name and path of the file to be uploaded\.',
                 'the name and path of the file to be saved.'),
          (6983, r'using TFTP or HTTP to download system files',
                 'using TFTP or HTTP to transfer system files'),
          (6985, r'^To download files, perform the following steps:$',
                 'To upload files, perform the following steps:'),
          (7037, r'^Downloading Files to the Switch Using HTTP$',
                 'Uploading Files to the Switch Using HTTP'),
          (7038, r'to download various types of files to the switch',
                 'to upload various types of files to the switch'),
          (7040, r'To download files to the switch using HTTP,',
                 'To upload files to the switch using HTTP,'),
          (7059, r'To download SSH key files,', 'To upload SSH key files,'),
          (7063, r'To download SSL PEM files,', 'To upload SSL PEM files,'),
          (7066, r'the name and path of the file to be downloaded\.',
                 'the name and path of the file to be uploaded.'),
          (7070, r'to start the download\.', 'to start the upload.'),
          (7077, r'^Downloading Files from a USB Device$',
                 'Uploading Files from a USB Device'),
          (7078, r'To download files from a USB device,',
                 'To upload files from a USB device,'),
          (7087, r'Click image 1 to download to image 1\.',
                 'Click image 1 to upload to image 1.'),
          (7088, r'Click image 2 to download to image 2\.',
                 'Click image 2 to upload to image 2.')]
for idx, pat, new in FIXUPS:
    p = kids[idx]
    if pat.startswith('^') and pat.endswith('$'):
        assert re.match(pat[1:-1] + r'\s*$', ptext(p).strip()), (idx, ptext(p))
        rewrite(p, new, 'P0-10', 'body[%d]' % idx)
    else:
        assert xreplace(p, pat, new, 'P0-10', 'body[%d]' % idx, expect=1), (idx, pat)
xreplace(K(7082, contains='8. Use File Type'), r'^8\.\s*', '', 'P0-10',
         'body[7082] hard-coded number in an auto-numbered list')

# ==================================================== P1-05 saving the config
# the Chinese source reads 单击勾选  复选框 -- the check-box name is missing there
# too, so it cannot be recovered; use the wording this document already uses in
# "Resetting All User Passwords to Their Default Settings".
rewrite(K(6864, contains='Click and select the check box'), 'Select the check box.',
        'P1-05', 'body[6864]')
rewrite(K(6866, contains='saved when the system restarts'),
        'The saved configuration is retained across a system restart. The switch '
        'keeps all changes committed since the last save.', 'P1-05', 'body[6866]')

# ================================================ P1-03 Device View / Java applet
xreplace(K(148, contains='Java'),
         r'The Device View is a Java®\s*app\s*let that displays the ports on the '
         r'switch\. This graphic provides an alternate way to navigate to '
         r'configuration and monitoring options\.',
         'Device View is a graphical front-panel display of the switch ports. It '
         'provides an alternate way to navigate to configuration and monitoring '
         'pages.', 'P1-03', 'body[148]', expect=1)

# ============================================== P1-04 port speed contradiction
xreplace(K(137, contains='Physical ports are Gigabit interfaces'),
         r'Physical ports are Gigabit interfaces,',
         'Physical ports are SFP+ interfaces (1G or 10G, depending on the '
         'installed module),', 'P1-04', 'body[137]', expect=1)
xreplace(K(141, 'tbl', 'Gigabit and 10-Gigabit Ethernet interfaces'),
         r'Physical ports are Gigabit and 10-Gigabit Ethernet interfaces, '
         r'numbered sequentially starting from a number\.',
         'Physical ports are SFP+ interfaces (1G or 10G, depending on the '
         'installed module), numbered sequentially starting from 1.',
         'P1-04', 'body[141] Table 2, Physical port row', expect=1)

# ============================================= P1-08 Table 1 command buttons
tbl131 = K(131, 'tbl', 'Logout')
rows = tbl131.findall(W + 'tr')
assert ptext(rows[6].findall(W + 'tc')[0]).strip() == 'Logout', ptext(rows[6])
xreplace(rows[6], r'the Log out button', 'the Logout button', 'P1-08',
         'Table 1, Logout row', expect=1)
xreplace(rows[2], r'the configuration change takes effect immediately\.',
         'the configuration change takes effect immediately. Changes are not '
         'retained after a restart unless you save the configuration.',
         'P1-08', 'Table 1, Apply row', expect=1)
save_row = copy.deepcopy(rows[5])                     # clone the Refresh row
cells = save_row.findall(W + 'tc')
rewrite(cells[0].find(W + 'p'), 'Save', 'P1-08', 'Table 1, new Save row (button)')
rewrite(cells[1].find(W + 'p'),
        'Clicking the Save button writes the current configuration to the startup '
        'configuration, so it is retained after the switch restarts.',
        'P1-08', 'Table 1, new Save row (function)')
rows[6].addprevious(save_row)

# ============================================ P1-09 SDM section is not DNS
p653 = K(653, contains='Switch Database Management Template Preference')
assert pstyle(p653) == '3', pstyle(p653)
set_pstyle(p653, '2')
if p653.find(W + 'pPr/' + W + 'outlineLvl') is None:
    ppr_insert(p653, el('outlineLvl', val='1'))
log('P1-09', 'body[653]', 'Heading 3 buried inside "Configuring DNS Settings"',
    'Heading 2 -- sibling of the DNS section, so it is navigable and reaches the TOC')

# ================================================ P1-06 product / manual name
# cover, running head and file name already say "Series"; the publications list
# and the chapter lead-in drop it, and the body lower-cases it
xreplace(K(82, contains='10G 8-SFP managed switch'), r'10G 8-SFP managed switch',
         '10G 8-SFP Series Managed Switch', 'P1-06', 'body[82]', expect=1)
MODEL_OLD = re.compile(r'10G 8-SFP(?! Series)\s+[Mm]anaged')
for i, e in enumerate(kids):
    if etree.QName(e).localname == 'p' and MODEL_OLD.search(ptext(e)):
        xreplace(e, MODEL_OLD, '10G 8-SFP Series Managed', 'P1-06', 'body[%d]' % i)
rewrite(K(71, contains='(this document)'),
        '10G 8-SFP Series Managed Switch User Manual (this document).',
        'P1-06', 'body[71] publications list')

# ============================================ P2-01 OUI default list verbatim
OUI = ['00:01:E3-SIEMENS', '00:03:6B-CISCO1', '00:12:43-CISCO2', '00:0F:E2-H3C',
       '00:60:B9-NITSUKO', '00:D0:1E-PINTEL', '00:E0:75-VERILINK', '00:E0:BB-3COM',
       '00:04:0D-AVAYA1', '00:1B:4F-AVAYA2', '00:04:13 - SNOM']
for j, i in enumerate(range(1701, 1712)):
    p = kids[i]
    assert ptext(p).strip().replace(' ', '') == OUI[j].replace(' ', ''), (i, ptext(p))
    if ptext(p).strip() != OUI[j]:
        rewrite(p, OUI[j], 'P2-01', 'body[%d] OUI default list' % i)

# ============================================= P2-03 revision history (report)
log('P2-03 (report only)', 'body[60] revision history',
    'looks glued as plain text: "Release Date2026-1109-01November 2026Remarks"',
    'left alone -- it is a three-shape VML text box whose columns are laid out '
    'with real tabs, so it reads correctly on the page. The release-number rule '
    '(year-monthday-sequence) still needs an author decision.')

# ===================================================== P1-02 chapter-open lists
def toc_bookmark(p):
    for b in p.findall('.//' + W + 'bookmarkStart'):
        if (b.get(W + 'name') or '').startswith('_Toc'):
            return b.get(W + 'name')
    return None


def list_item(template, text, anchor):
    """Clone a chapter-open bullet, retitle it and re-point its bookmark link."""
    new = copy.deepcopy(template)
    for h in new.findall('.//' + W + 'hyperlink'):
        if anchor:
            h.set(W + 'anchor', anchor)
    set_text(new, text)
    return new


# chapter 1: two listed sections do not exist, one title does not match
p85 = K(85, contains='Understanding the user management interface')
rewrite(p85, 'Understanding the User Interface', 'P1-02', 'body[85] chapter 1 list')
# this is the only bullet in the list that is not a link to its section
h2ui = None
for p in doc.iter(W + 'p'):
    if pstyle(p) == '2' and ptext(p).strip() == 'Understanding the User Interface':
        h2ui = p
        break
assert h2ui is not None, 'Heading 2 "Understanding the User Interface"'
anch = next((b.get(W + 'name') for b in h2ui.findall('.//' + W + 'bookmarkStart')
             if (b.get(W + 'name') or '').startswith('_bookmark')), None)
assert anch, 'section bookmark'
hl = copy.deepcopy(kids[86].find(W + 'hyperlink'))     # same list, same format
assert hl is not None
hl.set(W + 'anchor', anch)
set_text(hl, 'Understanding the User Interface')
ppr = p85.find(W + 'pPr')
for c in list(p85):
    if etree.QName(c).localname in ('r', 'hyperlink'):
        p85.remove(c)
if ppr is not None:
    ppr.addnext(hl)
else:
    p85.insert(0, hl)
log('P1-02', 'body[85] chapter 1 list', 'the only bullet with no link',
    'hyperlink to %s added' % anch)
for idx in (84, 83):
    p = kids[idx]
    log('P1-02', 'body[%d] chapter 1 list' % idx, ptext(p).strip(),
        'bullet deleted -- chapter 1 has no such Heading 2')
    detach_bookmarks(p)
    p.getparent().remove(p)

# chapter 2: four sections missing, PoE does not exist, one title is the UI tab
TPL2 = K(176, contains='Initial Settings')
rewrite(K(182, contains='Timer Schedule'), 'Scheduled Task Table',
        'P1-02', 'body[182] chapter 2 list')
p178 = K(178, contains='Configuring Basic PoE')
log('P0-05/P1-02', 'body[178] chapter 2 list', ptext(p178).strip(),
    'bullet deleted -- the switch has no PoE and chapter 2 has no such section')
detach_bookmarks(p178)
p178.getparent().remove(p178)
p177 = K(177, contains='Configuring DHCP Server Settings')
anchor = toc_bookmark(kids[791])
assert anchor, 'DHCP L2 Relay bookmark'
p177.addnext(list_item(p177, 'DHCP L2 Relay', anchor))
log('P1-02', 'chapter 2 list', '(missing)', 'DHCP L2 Relay -> %s' % anchor)
# addnext() puts each item directly after the template, so insert in reverse
for h2idx, label in ((594, 'Configuring DNS Settings'), (439, 'Time'),
                     (377, 'IPv4 Management VLAN Overview')):
    anchor = toc_bookmark(kids[h2idx])
    assert anchor, (h2idx, label)
    TPL2.addnext(list_item(TPL2, label, anchor))
    log('P1-02', 'chapter 2 list', '(missing)', '%s -> %s' % (label, anchor))

# chapters 4 / 8 and appendix B: titles that contradict the Heading 2
for idx, new in ((1376, 'Auto-VoIP'),
                 (1378, 'Multicast'),
                 (1379, 'MVR'),
                 (1383, 'Multiple Registration Protocol Overview'),
                 (4880, 'Flow Control'),
                 (7296, 'Virtual LANs (VLANs)')):
    p = kids[idx]
    assert ptext(p).strip() != new, (idx, ptext(p))
    rewrite(p, new, 'P1-02', 'body[%d] chapter-open list' % idx)

# ============================================== P1-01 table caption renumbering
CAP_RX = re.compile(r'^\s*Table\s*(\d+)\s*[\.:]?\s*(.*?)\s*$')
HEAD_STYLES = {'1', '2', '3', '4', '5'}
captions = []
for i, e in enumerate(kids):
    if etree.QName(e).localname != 'p' or sdt_toc in e.iterancestors():
        continue
    t = ptext(e)
    m = CAP_RX.match(t)
    if m and len(t.strip()) < 160:
        captions.append({'where': 'body[%d]' % i, 'e': e, 'num': int(m.group(1)),
                         'title': m.group(2).strip()})
assert len(captions) == 214, len(captions)

# the first half of the ARP Cache table lost its caption: it is welded to the
# end of the lead-in paragraph, and only "(continued)" survives on its own
p2931 = K(2931, contains='Table 77. ARP Cache')
xreplace(p2931, r'\s*Table\s*77\.\s*ARP Cache\s*$', '', 'P1-01',
         'body[2931] caption detached from the lead-in paragraph', expect=1)
arp_cap = copy.deepcopy(K(2933, contains='ARP Cache (continued)'))
rewrite(arp_cap, 'Table 0. ARP Cache', 'P1-01', 'new caption before body[2932]')
kids[2932].addprevious(arp_cap)
captions.append({'where': 'new caption before body[2932]', 'e': arp_cap,
                 'num': 77, 'title': 'ARP Cache'})

order = {id(e): n for n, e in enumerate(body)}
captions.sort(key=lambda c: order[id(c['e'])])
assert len(captions) == 215, len(captions)

next_num = 0
prev = None
for c in captions:
    e, num = c['e'], c['num']
    base = re.sub(r'\s*\(continued\)\s*$', '', c['title']).strip()
    declared = bool(re.search(r'\(continued\)\s*$', c['title']))
    heading_between = False
    if prev is not None:
        for j in range(order[id(prev['e'])] + 1, order[id(e)]):
            n = body[j]
            if etree.QName(n).localname == 'p' and pstyle(n) in HEAD_STYLES \
               and ptext(n).strip():
                heading_between = True
                break
    # A continuation is one the document declares, or a repeat of the same title
    # or the same number with no section heading in between -- that is how the
    # Default Settings table got "Table 183" three times and the Abbreviations
    # table got 184/185/186/187.  Same titles in different sections (three
    # "Multicast PIM Neighbor" tables) stay separate.
    if prev is not None and not heading_between and (
            declared or base == prev['base'] or num == prev['num']):
        c['assign'], c['kind'] = prev['assign'], 'continuation'
    else:
        next_num += 1
        c['assign'], c['kind'] = next_num, 'new'
    c['base'] = base
    new_text = 'Table %d. %s%s' % (c['assign'], base,
                                   ' (continued)' if c['kind'] == 'continuation' else '')
    if ptext(e).strip() != new_text:
        rewrite(e, new_text, 'P1-01', c['where'])
    prev = c
log('P1-01', 'whole document',
    '214 hand-typed captions, 25 duplicated numbers, gaps at 97 and 116',
    'renumbered 1..%d in document order; %d continuations keep their number'
    % (next_num, sum(1 for c in captions if c['kind'] == 'continuation')))

# ============ P0-01 the brand was replaced by "managed switch" too literally
# The source says "managedswitchswitchessupport..." in three places: whoever
# scrubbed the brand replaced it with "managed switch" and left the plural
# "switches" behind.  Read as English that is "managed switch switches".
n_brand = 0
for e in doc.iter(W + 'p'):
    t = ptext(e)
    if 'managed switch switches' not in t:
        continue
    n_brand += xreplace(e, r'\bmanaged switch switches\b', 'managed switches',
                        'P0-01', 'brand residue', expect=None)
    if ptext(e).startswith('managed switches'):
        xreplace(e, r'^managed switches\b', 'The managed switches',
                 'P0-01', 'brand residue, sentence lost its article', expect=1)
assert n_brand == 3, n_brand
log('P0-01', 'whole document', '"managed switch switches" (3x)',
    '"managed switches"; two sentences also got their leading "The" back')

# ================================================== P2-02 alternative text
# None of the 376 pictures has any alternative text.  The two topology
# diagrams get a hand-written description; the 373 screen shots get one
# derived from the section they sit in, which is factual and can be refined
# later by the documentation team.
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
VML = '{urn:schemas-microsoft-com:vml}'
FIGDESC = {
    'image452.jpeg': ('Figure 1. 802.1X Authentication Roles',
                      'Diagram of the three 802.1X roles: the supplicant on the attached '
                      'device, the authenticator PAE on the managed switch port, and the '
                      'authentication server that checks the supplicant credentials on '
                      'behalf of the authenticator.'),
    'image453.jpeg': ('Figure 2. MSTP sample configuration',
                      'Diagram of the sample MSTP network: three switches carrying VLANs '
                      '300 and 500, with Switch 1 forced to be the root bridge by its '
                      'bridge priority of 4096.'),
}
heading = ''
n_fig = n_shot = n_vml = 0
for e in doc.iter(W + 'p'):
    if pstyle(e) in ('1', '2', '3', '4', '5'):
        h = re.sub(r'\s+', ' ', ptext(e)).strip()
        if h:
            heading = h
    dps = list(e.iter(WP + 'docPr'))
    for k, dp in enumerate(dps):
        name = dp.get('name') or ''
        if name in FIGDESC:
            title, descr = FIGDESC[name]
            dp.set('title', title)
            dp.set('descr', descr)
            log('P2-02', title, 'no alternative text', descr)
            n_fig += 1
            continue
        descr = 'Screen shot from the section "%s".' % (heading or 'this manual')
        if len(dps) > 1:
            descr += ' Image %d of %d in this paragraph.' % (k + 1, len(dps))
        dp.set('descr', descr)
        n_shot += 1
    for sh in e.iter(VML + 'shape'):
        if sh.find('.//' + VML + 'imagedata') is not None and not sh.get('alt'):
            sh.set('alt', 'Screen shot from the section "%s".'
                        % (heading or 'this manual'))
            n_vml += 1
log('P2-02', 'whole document', '%d pictures with no alternative text'
    % (n_fig + n_shot + n_vml),
    '%d topology figures described by hand, %d screen shots described from '
    'their section heading, %d legacy VML picture' % (n_fig, n_shot, n_vml))

# ================================ internal links that point nowhere (extra)
# 39 chapter-open list links still carry the bookmark numbers of the *source*
# document; the conversion renumbered the bookmarks, so the anchors are dead.
# Re-point every one whose text matches a heading in this document.
head_bm = {}
for p in doc.iter(W + 'p'):
    if pstyle(p) not in ('1', '2', '3', '4', '5'):
        continue
    t = re.sub(r'\s+', ' ', ptext(p)).strip().lower()
    t = re.sub(r'\s+\d{1,4}$', '', t).strip()        # trailing page number
    if not t:
        continue
    bm = None
    for b in p.findall('.//' + W + 'bookmarkStart'):
        n = b.get(W + 'name') or ''
        if n.startswith('_Toc'):
            bm = n
            break
    if bm is None:
        for b in p.findall('.//' + W + 'bookmarkStart'):
            bm = b.get(W + 'name')
            break
    if bm:
        head_bm.setdefault(t, bm)
names = set(b.get(W + 'name') for b in doc.iter(W + 'bookmarkStart'))
names_ci = {}
for n in names:
    if n:
        names_ci.setdefault(n.lower(), n)
fixed = unresolved = 0
for h in list(doc.iter(W + 'hyperlink')):
    a = h.get(W + 'anchor')
    if not a or a in names:
        continue
    key = re.sub(r'\s+', ' ', ptext(h)).strip().lower()
    key = re.sub(r'\s*on\s*page\s*\d*\s*\.?\s*$', '', key).strip()
    key2 = re.sub(r'[^0-9A-Za-z]+', '_', key).strip('_')
    tgt = head_bm.get(key)
    if tgt is None:            # the bookmark name is the link text, case aside
        tgt = names_ci.get(key2)
    if tgt:
        h.set(W + 'anchor', tgt)
        log('extra (dead link)', ptext(h).strip()[:60], a, tgt)
        fixed += 1
    else:
        log('extra (report only)', ptext(h).strip()[:60] or '(empty)', a,
            'anchor does not exist and no heading matches -- left alone')
        unresolved += 1
log('extra (dead link)', 'whole document', '%d dead internal anchors' % (fixed + unresolved),
    '%d re-pointed at the matching heading bookmark, %d left' % (fixed, unresolved))

# ============================================== P0-06 table of contents
# (a) the bogus self-referencing "Contents 3" entry.  The TOC field itself
#     begins in this paragraph, so only its result content may be removed.
tp1 = TOC[1]
assert any('TOC' in (i.text or '') for i in tp1.iter(W + 'instrText'))
for h in list(tp1.findall(W + 'hyperlink')):
    log('P0-06', 'TOC entry 1', ptext(h), 'bogus "Contents" entry removed')
    tp1.remove(h)
# (b) chapters 5-8 carry an extra digit column: "5. Routing <tab> 5 <tab> 165"
for ti, digit in ((28, '5'), (38, '6'), (41, '7'), (48, '8')):
    hl = TOC[ti].find(W + 'hyperlink')
    assert hl is not None, ti
    victim = None
    for r in hl.findall(W + 'r'):
        t = r.find(W + 't')
        if t is not None and (t.text or '').strip() == digit:
            victim = r
            break
    assert victim is not None, (ti, digit, ptext(TOC[ti]))
    nxt = victim.getnext()
    hl.remove(victim)
    if nxt is not None and nxt.find(W + 'tab') is not None and not ptext(nxt):
        hl.remove(nxt)
    log('P0-06', 'TOC entry %d' % ti, 'extra chapter-number column "%s"' % digit,
        'column removed')
# (c) stale chapter numbers, and the one entry whose title the body contradicts
for ti, old, new in [
        (18, '4. Configuring Switching Information', '3. Configuring Switching Information'),
        (28, '5. Routing', '4. Routing'),
        (38, '6. OSPF and OSPFv3', '5. OSPF and OSPFv3'),
        (41, '7. Multicast Routing', '6. Multicast Routing'),
        (48, '8. Configure Quality of Service', '7. Configure Quality of Service'),
        (52, '9. Device Security Management', '8. Device Security Management'),
        (57, 'Traffic Control', 'Flow Control'),
        (61, '10. System Monitoring', '9. System Monitoring'),
        (67, '11. Maintenance', '10. Maintenance')]:
    assert xreplace(TOC[ti], re.escape(old), new, 'P0-06',
                    'TOC entry %d' % ti, expect=1), (ti, old, ptext(TOC[ti]))
# (d) page numbers cannot be recomputed outside Word: mark the field dirty
for fc in sdt_toc.iter(W + 'fldChar'):
    if fc.get(W + 'fldCharType') == 'begin':
        fc.set(W + 'dirty', 'true')
        log('P0-06', 'TOC field', 'static cached result',
            'w:dirty="true" -- Word rebuilds every entry and page number')
        break
for i, p in enumerate(TOC):
    if p.find('.//' + W + 'instrText') is not None \
       and not re.search(r'\d\s*$', ptext(p).strip()):
        log('P0-06 (report only)', 'TOC entry %d' % i, ptext(p).strip(),
            'no cached page number -- filled in when Word updates the field')

# (e) entry 1 is now empty, but it carries the TOC field itself (begin,
#     instrText, separate).  Word keeps those runs in the FIRST entry
#     paragraph, so move them there and drop the empty line.
runs = [c for c in tp1 if etree.QName(c).localname == 'r']
assert runs and tp1.find('.//' + W + 'instrText') is not None
nxt = tp1.getnext()
assert nxt is not None and etree.QName(nxt).localname == 'p'
first = None
for c in nxt:
    if etree.QName(c).localname in ('r', 'hyperlink', 'bookmarkStart',
                                    'bookmarkEnd', 'sdt', 'smartTag'):
        first = c
        break
for r in runs:
    if first is not None:
        first.addprevious(r)
    else:
        nxt.append(r)
tp1.getparent().remove(tp1)
log('P0-06', 'TOC entry 1', 'empty paragraph left behind by (a)',
    'TOC field runs moved into the first entry, empty paragraph removed')

# ================================================================ write output
settings = etree.fromstring(zin.read('word/settings.xml'))
if settings.find(W + 'updateFields') is None:
    uf = el('updateFields', val='true')
    anchor = None
    for tag in ('compat', 'rsids', 'hdrShapeDefaults', 'footnotePr', 'endnotePr'):
        anchor = settings.find(W + tag)
        if anchor is not None:
            break
    if anchor is not None:
        anchor.addprevious(uf)
    else:
        settings.append(uf)
    log('P0-06/P0-08', 'word/settings.xml', '(absent)',
        '<w:updateFields w:val="true"/> -- Word refreshes the TOC on open')

rels = etree.fromstring(zin.read('word/_rels/document.xml.rels'))
for rel in list(rels):
    if rel.get('Id') in DROP_RELS:
        log('P0-01', 'word/_rels/document.xml.rels',
            '%s -> %s (External)' % (rel.get('Id'), rel.get('Target')),
            'relationship removed')
        rels.remove(rel)

TITLE = '10G 8-SFP Series Managed Switch User Manual'
core = etree.fromstring((
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/'
    'metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" '
    'xmlns:dcterms="http://purl.org/dc/terms/" '
    'xmlns:dcmitype="http://purl.org/dc/dcmitype/" '
    'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    '<dc:title>%s</dc:title>'
    '<dc:subject>Software Web Configuration Guide, Version 1.0</dc:subject>'
    '<dc:creator>OLYCOM</dc:creator>'
    '<cp:keywords>OLYCOM; 10G 8-SFP Series Managed Switch; web configuration</cp:keywords>'
    '<cp:lastModifiedBy>OLYCOM</cp:lastModifiedBy>'
    '<cp:revision>1</cp:revision>'
    '<dcterms:created xsi:type="dcterms:W3CDTF">2026-11-09T00:00:00Z</dcterms:created>'
    '<dcterms:modified xsi:type="dcterms:W3CDTF">2026-11-27T06:43:00Z</dcterms:modified>'
    '</cp:coreProperties>' % TITLE).encode('utf-8'))
log('P2-03', 'docProps/core.xml',
    'no title, subject or author; created 2021-08-14 by the old template',
    'title / subject / creator=OLYCOM set, created = release date 2026-11-09')

ser = lambda e: etree.tostring(e, xml_declaration=True, encoding='UTF-8',
                               standalone=True)
parts = {'word/document.xml': ser(doc), 'word/settings.xml': ser(settings),
         'word/_rels/document.xml.rels': ser(rels), 'docProps/core.xml': ser(core)}
shutil.copy(IN, OUT)
zout = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED)
for item in zin.infolist():
    zout.writestr(item, parts.get(item.filename, zin.read(item.filename)))
zout.close()
zin.close()

json.dump({'counts': dict(COUNT), 'edits': ROWS,
           'tables': [{'where': c['where'], 'old': c['num'], 'new': c['assign'],
                       'kind': c['kind'], 'title': c['base']} for c in captions]},
          open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('edits by audit item:')
for k in sorted(COUNT):
    print('  %-26s %d' % (k, COUNT[k]))
print('total logged edits:', len(ROWS), '->', LOG)
print('table captions:', len(captions), '-> 1..%d' % next_num)
print('written:', OUT)
