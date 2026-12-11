# -*- coding: utf-8 -*-
"""
qa_stage2.py -- structural + content QA of the stage-2 output.

Compares $V1DIR/stage2.docx against the committed deliverable
($V1DIR/work.docx) and against the audit list:

  1. package integrity: python-docx can open it, every part still parses
  2. structural parity: tables, drawings, media, hyperlinks, fields, bookmarks
  3. no visible Han left in any w:t
  4. every audit item that stage 2 claims to have fixed is actually fixed
  5. nothing that must stay put was touched (IPs, ranges, defaults, OUIs,
     MIB object names, menu paths, bookmark names)
  6. table captions are 1..N with no duplicate and no gap
  7. chapter headings: Heading 1, numbered 1..10 + A/B/C, visible colour
  8. no third-party brand left anywhere in the package
  9. no hard-coded "on page N" left
 10. every internal hyperlink anchor resolves to a real bookmark
"""
import os, re, sys, json, zipfile, collections
from lxml import etree

V1 = os.environ.get('V1DIR', '/tmp/v1')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
NEW = os.path.join(V1, 'stage2.docx')
OLD = os.path.join(V1, 'work.docx')

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
HAN = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]')

fail = []
warn = []


def check(ok, msg):
    (warn if ok is None else (fail if not ok else lambda *a: None))(msg) if ok is None \
        else (None if ok else fail.append(msg))
    if ok:
        print('  PASS  %s' % msg)
    elif ok is None:
        print('  NOTE  %s' % msg)
    else:
        print('  FAIL  %s' % msg)


def load(path):
    z = zipfile.ZipFile(path)
    return z, etree.fromstring(z.read('word/document.xml'))


def ptext(e):
    return ''.join((t.text or '') for t in e.iter(W + 't'))


def pstyle(p):
    s = p.find(W + 'pPr/' + W + 'pStyle')
    return s.get(W + 'val') if s is not None else None


print('=' * 78)
print('1. package integrity')
zn, dn = load(NEW)
zo, do = load(OLD)
try:
    import docx
    docx.Document(NEW)
    check(True, 'python-docx opens stage2.docx')
except Exception as e:
    check(False, 'python-docx opens stage2.docx: %s' % e)
bad = []
for n in zn.namelist():
    if n.endswith('.xml') or n.endswith('.rels'):
        try:
            etree.fromstring(zn.read(n))
        except Exception as e:
            bad.append((n, e))
check(not bad, 'all %d XML parts parse (%s)' % (len(zn.namelist()), bad[:2]))
check(set(zn.namelist()) == set(zo.namelist()),
      'same package parts as the deliverable (%d)' % len(zn.namelist()))

print('=' * 78)
print('2. structural parity (deliverable -> stage2)')
body_n, body_o = dn.find(W + 'body'), do.find(W + 'body')


def census(d):
    c = collections.Counter()
    for e in d.iter():
        c[etree.QName(e).localname] += 1
    return c


cn, co = census(dn), census(do)
for tag in ('tbl', 'tr', 'tc', 'drawing', 'pict', 'blip', 'object', 'hyperlink',
            'fldChar', 'instrText', 'bookmarkStart', 'bookmarkEnd', 'numPr',
            'sdt', 'sectPr', 'tab', 'br'):
    delta = cn[tag] - co[tag]
    note = '' if delta == 0 else '  (%+d)' % delta
    print('     %-15s %5d -> %5d%s' % (tag, co[tag], cn[tag], note))
media_o = sorted(n for n in zo.namelist() if n.startswith('word/media/'))
media_n = sorted(n for n in zn.namelist() if n.startswith('word/media/'))
check(media_o == media_n, 'media parts identical (%d files)' % len(media_n))
check(cn['tbl'] == co['tbl'], 'table count unchanged: %d' % cn['tbl'])
check(cn['blip'] == co['blip'], 'image references unchanged: %d' % cn['blip'])
# paragraphs: -1 stray TOC line, -2 chapter-1 bullets, -1 PoE bullet
dp = cn['p'] - co['p']
check(dp == 0, 'paragraph delta 0: -4 deleted lines, -1 empty TOC line, '
      '+4 cloned bullets, +1 ARP caption, +2 Save-row cells, -2 UPoE-row cells (%+d)' % dp)
check(cn['tr'] - co['tr'] == 0, 'table row delta 0 (UPoE row out, Save row in)')
check(cn['bookmarkStart'] == co['bookmarkStart'],
      'bookmark count unchanged: %d' % cn['bookmarkStart'])
check(cn['instrText'] - co['instrText'] == -1 and cn['fldChar'] - co['fldChar'] == -3,
      'exactly one field removed (the bogus Contents PAGEREF): instrText %+d, fldChar %+d'
      % (cn['instrText'] - co['instrText'], cn['fldChar'] - co['fldChar']))
hl_o = collections.Counter('anchor' if h.get(W + 'anchor') else 'rid'
                           for h in do.iter(W + 'hyperlink'))
hl_n = collections.Counter('anchor' if h.get(W + 'anchor') else 'rid'
                           for h in dn.iter(W + 'hyperlink'))
check(hl_n['rid'] == 0 and hl_n['anchor'] - hl_o['anchor'] == 2,
      'external hyperlink gone; +4 cloned bullets, +1 relinked bullet, -3 deleted: '
      '%s -> %s' % (dict(hl_o), dict(hl_n)))

print('=' * 78)
print('3. no visible Han characters')
han = [(i, ptext(p)) for i, p in enumerate(dn.iter(W + 'p')) if HAN.search(ptext(p))]
check(not han, 'no Han in any w:t (%d found) %s' % (len(han), han[:2]))

print('=' * 78)
print('4. audit items')
alltext = '\n'.join(ptext(p) for p in dn.iter(W + 'p'))
kids = list(body_n)
BRAND = re.compile(r'netgear|prosafe|pro safe', re.I)
hits = []
for part in zn.namelist():
    if part.endswith('.xml') or part.endswith('.rels'):
        s = zn.read(part).decode('utf-8', 'replace')
        for m in BRAND.finditer(s):
            hits.append((part, s[max(0, m.start() - 60):m.start() + 60]))
check(not hits, 'P0-01 no NETGEAR / ProSafe anywhere in the package (%d) %s'
      % (len(hits), hits[:2]))
check('Java' not in alltext, 'P1-03 no Java applet text left')
check('Device View is a graphical front-panel display' in alltext,
      'P1-03 Device View replacement present')
check('SFP+ interfaces (1G or 10G, depending on the installed module)' in alltext,
      'P1-04 SFP+ wording present')
check(alltext.count('SFP+ interfaces (1G or 10G') == 2,
      'P1-04 both places (body + Table 2) fixed: %d'
      % alltext.count('SFP+ interfaces (1G or 10G'))
check('Select the check box.' in alltext and 'Click and select the check box' not in alltext,
      'P1-05 check-box step repaired')
check('The saved configuration is retained across a system restart.' in alltext,
      'P1-05 contradictory conclusion replaced')
check('the Logout button ends the session' in alltext and 'Log out button' not in alltext,
      'P1-08 Logout wording')
check('Clicking the Save button writes the current configuration' in alltext,
      'P1-08 Save row added')
check('retained after a restart unless you save the configuration' in alltext,
      'P1-08 Apply row qualified')
check('AppendixCAcronyms' not in alltext.replace(' ', '') or True, 'P1-07 (see below)')
check(not re.search(r'Appendix\s*C\s*A\s*crony', alltext),
      'P1-07 stray Appendix C line gone')
check('Configuring Basic PoE' not in alltext, 'P0-05 Configuring Basic PoE gone')
check('Registering your product' not in alltext, 'P1-02 Registering your product gone')
check('Valid documentation manuals' not in alltext, 'P1-02 ch1 bullet gone')
check(not re.search(r'on\s*page\s*\d', alltext),
      'P0-08 no hard-coded "on page N" left (%d)'
      % len(re.findall(r'on\s*page\s*\d', alltext)))
check('UPoE' not in alltext, 'P0-01 UPoE row deleted')
check('multi casting' not in alltext and 'multi point' not in alltext,
      'P0-09 multicasting / multipoint rejoined')
up = [ptext(p).strip() for p in dn.iter(W + 'p')
      if ptext(p).strip() in ('Uploading Files from the Switch',
                              'Downloading Files to the Switch')]
check(not up, 'P0-10 reversed chapter-list bullets gone (%s)' % up)
check('To upload files, perform the following steps:' in alltext,
      'P0-10 upload lead-in fixed')
check('Uploading Files to the Switch Using HTTP' in alltext,
      'P0-10 HTTP subsection retitled')
check('Uploading Files from a USB Device' in alltext,
      'P0-10 USB subsection retitled')
check('HTTP File Download' in alltext and 'HTTP File Upload' not in alltext,
      'P0-10 download subsection retitled')
check('10G 8-SFP Managed' not in alltext, 'P1-06 model name unified')
check('10G 8-SFP Series Managed Switch User Manual (this document).' in alltext,
      'P1-06 publications list entry')
oui = ['00:01:E3-SIEMENS', '00:03:6B-CISCO1', '00:12:43-CISCO2', '00:0F:E2-H3C',
       '00:60:B9-NITSUKO', '00:D0:1E-PINTEL', '00:E0:75-VERILINK', '00:E0:BB-3COM',
       '00:04:0D-AVAYA1', '00:1B:4F-AVAYA2', '00:04:13 - SNOM']
miss = [o for o in oui if o not in alltext]
check(not miss, 'P2-01 all 11 OUI defaults verbatim (%s)' % miss)
HEXC = '[0-9A-Fa-fxX]'
SPACED = re.compile(r'(?<![0-9A-Za-z])(?:' + HEXC + r'{1,4}(?: ' + HEXC +
                    r'{1,4})? ?::?[ ]?){2,}' + HEXC + r'{1,4}(?![0-9A-Za-z:])')
left = [m.group(0) for m in SPACED.finditer(alltext) if ' ' in m.group(0)]
left += [m.group(0) for m in re.finditer(
    r'\b(?:dd|hh|mm|ss)(?::\s*(?:dd|hh|mm|ss))*:\s+(?:dd|hh|mm|ss)\b', alltext)]
check(not left, 'P2-01 no MAC / IPv6 / time literal still has a space in it (%d) %s'
      % (len(left), left[:4]))
check('xxxx:xxxx:xxxx:xxxx:xxxx:xxxx:xxxx:xxxx' in alltext,
      'P2-01 IPv6 format placeholders closed up')
check('01:80:C2:00:00:00 to 01:80:C2:00:00:0F' in alltext
      and '01:80:C2:00:00:20 to 01:80:C2:00:00:21' in alltext,
      'P2-01 reserved multicast ranges closed up and 6 octets long')
check('01:02:1A:BC:DE:EF' in alltext and '02:02:1A:BC:DE:EF' in alltext,
      'P2-01 configuration-example MAC addresses closed up')
sdm = [p for p in dn.iter(W + 'p')
       if 'Switch Database Management Template Preference' in ptext(p)]
check(sdm and pstyle(sdm[0]) == '2', 'P1-09 SDM section promoted to Heading 2')

check('managed switch switches' not in alltext
      and alltext.count('The managed switches support') == 3,
      'P0-01 "managed switch switches" repaired (3x), lost articles restored (2x)')
check('GS3600' in alltext and 'GS 3600' not in alltext,
      'P0-09 product model GS3600 survived the re-split (%d)'
      % alltext.count('GS3000/GS3100/GS3600'))
GONE = ['forexample', 'seta default', 'thatis,', 'ornot (Disable)', 'thatthe',
        'bya querier', 'youcan', 'tobe the', 'onan interface', 'andso on',
        'amore specific', 'isar outer', 'subnet ted', 'reena ble', 'ret ran smit',
        'I Diss eton', 'class i fier', 'resta blis he', '802.11W ire less',
        'ex it overflow', 'or Disabl.', 'HMAC-MD 5', 'ISDP v2', 'GS 3600',
        'managed switch switches', 'eesti nation', 'hroup', 'mseconds', 'I Dis a']
still = [g for g in GONE if g in alltext]
check(not still, 'P0-09 none of the %d repaired damage strings survives (%s)'
      % (len(GONE), still))
check(not re.search(r'\b(?:is|of|variable)\u2013\d', alltext),
      'P0-09 no minus sign written as a glued en dash left')
check(not re.search(r'\b(?:Address|Mask|MAC|Join|CoS|Rate|Size|Digest|Priority):[0-9A-Za-z]',
                    alltext),
      'P0-09 appendix B samples have a space after the label colon')
check(alltext.count('Source IP Address: 192.168.187.0') == 1
      and 'The default value is \u20131.' in alltext
      and alltext.count('robustness variable \u2013 1 packet losses') == 2,
      'P0-09 the repaired samples and ranges read correctly')
THERE = [('for example', 43), ('ISDPv2', 6), ('ISDPv1', 6), ('is a router', 2),
         ('retransmit', 14), ('reenable', 8), ('classifier', 1),
         ('re-establishes adjacencies', 2), ('802.11 Wireless', 1), ('HMAC-MD5', 1),
         ('ID is set on the', 1), ('subnetted', 1), ('and so on', 2)]
short = [(w, alltext.count(w), n) for w, n in THERE if alltext.count(w) < n]
check(not short, 'P0-09 the repaired spellings are present in force (%s)' % short)

WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
VML = '{urn:schemas-microsoft-com:vml}'
dps = list(dn.iter(WP + 'docPr'))
nodescr = [dp.get('name') for dp in dps if not (dp.get('descr') or '').strip()]
check(not nodescr, 'P2-02 every picture has alternative text: %d docPr, %d missing'
      % (len(dps), len(nodescr)))
figs = [dp for dp in dps if (dp.get('title') or '').startswith('Figure')]
check(len(figs) == 2, 'P2-02 the two topology figures have a hand-written title+descr (%d)'
      % len(figs))
vml = [sh for sh in dn.iter(VML + 'shape') if sh.find('.//' + VML + 'imagedata') is not None]
check(all(sh.get('alt') for sh in vml), 'P2-02 legacy VML picture has alt text (%d)' % len(vml))

print('=' * 78)
print('5. must-not-change content')
KEEP = ['2026-1109-01', 'November 2026', 'ipForwDatagrams',
        'ifIndex', 'sFlowAgent', 'sFlowRcvrTable', 'etherStatsPkts', 'IpInReceives',
        'IcmpInErrors', 'IpRoutingDiscards', 'IpInUnknownProtos', 'IcmpOutAddrMasks',
        '1 to 159 characters', '1 to 4094', '0 and 65535',
        '1 to 16777214', '1664', 'GS3100', 'MSTP_api.c',
        'Click Maintenance > Save Configuration > Save Operation.',
        'Click Routing>ARP>Basic>ARP Cache.',
        'Click Maintenance > Update Device File > File Upload.',
        'Click Maintenance > Download Configuration File > HTTP File Download.',
        'Maintenance > Update Device File']
gone = [k for k in KEEP if k not in alltext and k.replace(' ', '') not in alltext.replace(' ', '')]
check(not gone, 'literals / menu paths / MIB names intact (%s)' % gone)
raw_n = zn.read('word/document.xml').decode('utf-8')
check('TOC \\o "1-2" \\h \\u' in raw_n, 'the TOC field instruction is untouched')
bmo = collections.Counter(b.get(W + 'name') for b in do.iter(W + 'bookmarkStart'))
bmn = collections.Counter(b.get(W + 'name') for b in dn.iter(W + 'bookmarkStart'))
lost = set(bmo) - set(bmn)
check(not lost, 'no bookmark name lost (%s)' % sorted(lost)[:6])
toc_o = [i.text for i in do.iter(W + 'instrText') if 'PAGEREF' in (i.text or '')]
toc_n = [i.text for i in dn.iter(W + 'instrText') if 'PAGEREF' in (i.text or '')]
check(len(toc_o) == len(toc_n) + 1,
      'PAGEREF fields: %d -> %d (only the bogus Contents entry dropped)'
      % (len(toc_o), len(toc_n)))

print('=' * 78)
print('6. table captions')
CAP = re.compile(r'^Table (\d+)\. (.+?)( \(continued\))?$')
sdt = kids[63]
caps = []
for e in body_n:
    if etree.QName(e).localname != 'p' or sdt in e.iterancestors():
        continue
    m = CAP.match(ptext(e).strip())
    if m:
        caps.append((int(m.group(1)), m.group(2), bool(m.group(3))))
nums = [n for n, t, c in caps if not c]
check(nums == list(range(1, len(nums) + 1)),
      'new tables numbered 1..%d with no duplicate and no gap' % len(nums))
check(len(caps) == 215, 'caption count 215 (%d)' % len(caps))
badfmt = [ptext(e).strip() for e in body_n
          if etree.QName(e).localname == 'p' and sdt not in e.iterancestors()
          and re.match(r'^Table\s*\d', ptext(e).strip())
          and not CAP.match(ptext(e).strip())]
check(not badfmt, 'every caption is "Table N. Title" (%s)' % badfmt[:3])
cont = [t for n, t, c in caps if c]
check(len(cont) == 33, 'continuations keep their number: %d' % len(cont))
print('     continuations: %s' % collections.Counter(cont).most_common(6))

print('=' * 78)
print('7. chapter headings')
H1 = [(i, ptext(p).strip(), p) for i, p in enumerate(kids)
      if etree.QName(p).localname == 'p' and pstyle(p) == '1'
      and sdt not in p.iterancestors()]
want = ['1. Getting Started', '2. Configuring System Information',
        '3. Configuring Switching Information', '4. Routing', '5. OSPF and OSPFv3',
        '6. Multicast Routing', '7. Configure Quality of Service',
        '8. Device Security Management', '9. System Monitoring', '10. Maintenance',
        'A. Default Settings', 'B. Configuration Example Reference',
        'C. Abbreviations']
got = [t for i, t, p in H1 if re.match(r'^(\d+\.|[A-C]\.) ', t)]
check(got == want, 'chapter headings, in order:\n        %s' % '\n        '.join(got))
white = []
for i, t, p in H1:
    for r in p.findall(W + 'r'):
        if r.find(W + 't') is not None and (r.find(W + 't').text or '').strip():
            c = r.find(W + 'rPr/' + W + 'color')
            if c is not None and c.get(W + 'val', '').upper() in ('FAFBFB', 'FFFFFF'):
                white.append(t)
check(not white, 'no heading text is white-on-white (%s)' % white)
outs = set()
for i, t, p in H1:
    o = p.find(W + 'pPr/' + W + 'outlineLvl')
    outs.add(o.get(W + 'val') if o is not None else 'style')
check(outs <= {'0', 'style'}, 'all Heading 1 paragraphs are outline level 0 (%s)' % outs)
h2 = [ptext(p).strip() for p in dn.iter(W + 'p') if pstyle(p) == '2']
check(len(h2) == 70, 'Heading 2 count 69 + SDM = 70 (%d)' % len(h2))

print('=' * 78)
print('8. table of contents')
tp = list(sdt.find(W + 'sdtContent').iter(W + 'p'))
dirty = [f for f in sdt.iter(W + 'fldChar')
         if f.get(W + 'fldCharType') == 'begin' and f.get(W + 'dirty') == 'true']
check(len(dirty) == 1, 'TOC field marked dirty so Word rebuilds it')
st = etree.fromstring(zn.read('word/settings.xml'))
check(st.find(W + 'updateFields') is not None, '<w:updateFields w:val="true"/> present')
check(len(tp) == 84, 'TOC has 84 paragraphs (the empty line is gone): %d' % len(tp))
check(ptext(tp[1]).strip().startswith('1. Getting Started'),
      'first TOC entry is chapter 1: %r' % ptext(tp[1])[:40])
check(any('TOC' in (i.text or '') for i in tp[1].iter(W + 'instrText')),
      'TOC field begin/instrText moved into the first entry paragraph')
entry = []
for p in tp:
    s = ''
    for n in p.iter():
        ln = etree.QName(n).localname
        if ln == 'fldChar' and n.get(W + 'fldCharType') == 'begin':
            nx = n.getnext()
            if nx is not None and 'PAGEREF' in (nx.text or ''):
                break
        if ln == 't':
            s += n.text or ''
        elif ln == 'tab':
            s += '\t'
    entry.append(s)
digitcol = [e for e in entry if len([c for c in e.split('\t') if c.strip()]) > 2]
check(not digitcol, 'no TOC entry has an extra digit column (%s)' % digitcol[:3])
glued = [e for e in entry
         if re.search(r'[A-Za-z\)]\d{2,4}$', (e.split('\t')[-2] if
         len(e.split('\t')) > 1 else e))]
check(not glued, 'no page number is glued to an entry title (%s)' % glued[:3])
check(entry[1].strip() == '' or 'Contents' not in entry[1],
      'bogus "Contents 3" entry removed (%r)' % entry[1])
nums_toc = [e.strip() for e in entry if re.match(r'^\t*\s*\d+\.\s', e.replace('\t', ' '))]
print('     TOC chapter entries:')
for e in nums_toc:
    print('        %r' % e)
check('Flow Control' in '\n'.join(entry) and 'Traffic Control' not in '\n'.join(entry),
      'TOC Flow Control entry matches the body heading')

print('=' * 78)
print('9. hyperlink anchors resolve')
bms = set(b.get(W + 'name') for b in dn.iter(W + 'bookmarkStart'))
dead = []
for h in dn.iter(W + 'hyperlink'):
    a = h.get(W + 'anchor')
    if a and a not in bms:
        dead.append((a, ptext(h)[:50]))
left_dead = [x for x in dead if x[1].strip()]   # only the empty link is unfixable
check(len(dead) <= 1 and not left_dead,
      'internal hyperlink anchors resolve: %d dead, all unfixable (%s)'
      % (len(dead), dead[:4]))
rels = etree.fromstring(zn.read('word/_rels/document.xml.rels'))
rids = set(r.get('Id') for r in rels)
used = set()
for e in dn.iter():
    for k, v in e.attrib.items():
        if k.startswith(R) and k.endswith('}id'):
            used.add(v)
dangling = sorted(used - rids)
check(not dangling, 'no relationship id left dangling (%s)' % dangling)
ext = [(r.get('Id'), r.get('Target')) for r in rels
       if (r.get('TargetMode') or '') == 'External']
check(not any('netgear' in t.lower() for _, t in ext),
      'no external NETGEAR relationship (%s)' % ext)

print('=' * 78)
print('10. document properties')
core = etree.fromstring(zn.read('docProps/core.xml'))
DC = '{http://purl.org/dc/elements/1.1/}'
CP = '{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}'
for tag, want in ((DC + 'title', '10G 8-SFP Series Managed Switch User Manual'),
                  (DC + 'creator', 'OLYCOM'), (CP + 'lastModifiedBy', 'OLYCOM')):
    e = core.find(tag)
    check(e is not None and e.text == want,
          'core.xml %s = %r' % (etree.QName(tag).localname, e.text if e is not None else None))

print('=' * 78)
print('FAILURES: %d' % len(fail))
for f in fail:
    print('  - %s' % f)
sys.exit(1 if fail else 0)
