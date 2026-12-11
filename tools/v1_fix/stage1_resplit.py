# -*- coding: utf-8 -*-
"""
stage1_resplit.py -- audit P0-09 (word gluing) + repair of the bad splits that
the previous repair round introduced.

For every paragraph:
  * "space-only" paragraphs (the previous round only inserted spaces into an
    untranslated paragraph) are reset to the source text and re-split with the
    new splitter; the better of {old, new} is kept, scored objectively.
  * every other paragraph is passed through the new splitter as it stands.
All edits happen per w:t node and are space-only (asserted).
Paragraphs of the TOC field are skipped: the TOC is rebuilt in stage4.
"""
import sys, os, re, json, zipfile, shutil, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
import splitter

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
REPO = '/home/user/transLate-vetting'
SRC = os.path.join(REPO, 'RTL_olycom-软件web配置说明-v1.0.docx')
IN = sys.argv[1] if len(sys.argv) > 1 else '/tmp/v1/work.docx'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/v1/stage1.docx'
LOG = sys.argv[3] if len(sys.argv) > 3 else '/tmp/v1/stage1_log.json'


def ptext(p):
    return ''.join((t.text or '') for t in p.iter(W + 't'))


def set_t(t, val):
    t.text = val
    if val != val.strip():
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    elif t.get('{http://www.w3.org/XML/1998/namespace}space'):
        del t.attrib['{http://www.w3.org/XML/1998/namespace}space']


CAMEL = [re.compile(r'(?<=[a-z])(?=[A-Z])'),
         re.compile(r'(?<=[A-Z]{2})(?=[A-Z][a-z])')]

# RFC1213-style object names (IpInReceives, IcmpOutAddrMasks).  They are single
# identifiers: their internal capital humps are NOT missing spaces, and the
# deliverable's "Ip In Receives" is the damage, not the fix.
MIB_TOKEN_RE = re.compile(r'(?<![A-Za-z0-9])(?:Ip|Icmp)[A-Z][A-Za-z0-9]*(?![A-Za-z0-9])')


_CAMEL_KNOWN = None


def camel_known(S):
    """Genuine camelCase identifiers harvested from the source (sFlow, ifIndex,
    dot1dStpPort, NetBIOS).  Spacing them out is damage, so they are masked
    before the camel-junction counter runs."""
    global _CAMEL_KNOWN
    if _CAMEL_KNOWN is None:
        _CAMEL_KNOWN = sorted((w for w in S.known
                               if len(w) >= 5 and re.search(r'[a-z][A-Z]', w)),
                              key=len, reverse=True)
    return _CAMEL_KNOWN


def mask_literals(text, S):
    """Hide every literal the splitter protects, so that the defect counters
    only ever see prose."""
    masked, _pieces = splitter.protect(text)
    for w in S.digit_known:
        masked = masked.replace(w, splitter.MASK)
    masked = splitter.PORT_RE.sub(splitter.MASK, masked)
    masked = splitter.LAYER_RE.sub(splitter.MASK, masked)
    masked = MIB_TOKEN_RE.sub(splitter.MASK, masked)
    for w in camel_known(S):
        if w in masked:
            masked = masked.replace(w, splitter.MASK)
    return masked


def broken_identifiers(text, S):
    """Identifiers the deliverable blew apart with spaces: the space-free form
    contains IpInReceives / sFlowAgent, the text does not."""
    flat = text.replace(' ', '')
    if flat == text:
        return 0
    n = 0
    for m in MIB_TOKEN_RE.finditer(flat):
        if m.group(0) not in text:
            n += 1
    for w in camel_known(S):
        if w in flat and w not in text:
            n += 1
    return n


def defects(text, S):
    """Objective defect count of one paragraph.  Two candidate texts always
    contain exactly the same letters, so every counter is a fair comparison.

    welded    letter runs of 8+ that are no known token and no dictionary word
    camel     lower->Upper and ABBrev->Word junctions (LSAAck, ifOSPFv3)
    digits    letter<->digit junctions (Routes166, Table67, 0toFFFF)
    punct     missing space after , . ; : and around brackets
    fragments short tokens that are no word at all (fig, ers, oping)
    """
    masked = mask_literals(text, S)
    welded = sum(1 for m in re.finditer(r'[A-Za-z]{8,}', masked)
                 if m.group(0) not in S.known and m.group(0).lower() not in S.D)
    camel = sum(len(rx.findall(masked)) for rx in CAMEL)
    # a word welded straight onto a masked literal: TheOSPFv3, 802.1xAuthentication
    camel += len(re.findall(r'(?<=[A-Za-z])(?=' + splitter.MASK + r')', masked))
    camel += len(re.findall(r'(?<=' + splitter.MASK + r')(?=[A-Za-z])', masked))
    digits = len(re.findall(r'(?<=[A-Za-z])(?=\d)', masked)) \
        + len(re.findall(r'(?<=\d)(?=[A-Za-z])', masked))
    punct = len(re.findall(r'(?<=[,.;:])(?=[A-Za-z])', masked)) \
        + len(re.findall(r'(?<=[A-Za-z0-9])(?=\()', masked)) \
        + len(re.findall(r'(?<=\))(?=[A-Za-z0-9])', masked))
    frag = 0
    for tok in re.findall(r'[A-Za-z]+', masked):
        if tok in S.known or tok.lower() in S.D or tok.lower() in splitter.SHORT_OK:
            continue
        if tok.isupper() and len(tok) <= 12:
            continue
        if len(tok) <= 4:
            frag += 1
    # one weighted number, so a 13-letter weld outweighs a missing space and a
    # tie keeps the text the deliverable already had
    return (10 * welded + 3 * camel + 2 * digits + 2 * punct + 3 * frag
            + 6 * broken_identifiers(text, S))


def score(text, S):
    return (defects(text, S),)


# Document-specific space-only touch-ups for runs the generic splitter cannot
# resolve: an all-caps citation, and the Telnet legend where a single lowercase
# letter is welded to the next word (kTestattempt, mTestSuccess).
EXTRA_SPACE = [
    (re.compile(r'IEEEDRAFTP(?=\d)'), 'IEEE DRAFT P'),
    # Telnet legend: Hop Count=jLastTTL=kTestattempt=mTestSuccess=n.
    (re.compile(r'(=)([a-z])(?=[A-Z])'), r'\1\2 '),
]


def extra_space(t):
    for rx, sub in EXTRA_SPACE:
        t = rx.sub(sub, t)
    return t


def main():
    zs = zipfile.ZipFile(SRC)
    sdoc = etree.fromstring(zs.read('word/document.xml'))
    z = zipfile.ZipFile(IN)
    ddoc = etree.fromstring(z.read('word/document.xml'))

    sdt = ddoc.find('.//' + W + 'sdt')
    toc_paras = set(id(p) for p in sdt.iter(W + 'p')) if sdt is not None else set()

    sp = [p for p in sdoc.iter(W + 'p')]
    dp = [p for p in ddoc.iter(W + 'p')]
    assert len(sp) == len(dp), (len(sp), len(dp))

    src_texts = [ptext(p) for p in sp]
    out_texts = [ptext(p) for p in dp]
    S = splitter.Splitter(src_texts=src_texts, doc_texts=out_texts)
    sys.stderr.write('dict: trusted=%d doc=%d known=%d\n' % (len(S.trusted), len(S.D), len(S.known)))

    stats = collections.Counter()
    changes = []

    def redistribute(nodes, orig, new):
        """new == orig with spaces inserted: hand each character (and each
        inserted space) back to the node it came from."""
        if new == orig:
            return [n for n in nodes]
        out = [[] for _ in nodes]
        bounds = []
        k = 0
        for n in nodes:
            bounds.append((k, k + len(n)))
            k += len(n)
        assert k == len(orig), (k, len(orig))

        def node_of(j):
            for idx, (a, b) in enumerate(bounds):
                if a <= j < b:
                    return idx
            return len(nodes) - 1

        j = 0
        for ch in new:
            if j < len(orig) and ch == orig[j]:
                out[node_of(j)].append(ch)
                j += 1
            else:
                assert ch == ' ', (ch, orig[j:j + 12], new[:40])
                out[node_of(max(j - 1, 0))].append(' ')
        assert j == len(orig), (j, len(orig))
        res = [''.join(x) for x in out]
        assert ''.join(res) == new
        for r, n in zip(res, nodes):
            assert r.replace(' ', '') == n.replace(' ', ''), (n, r)
        return res

    for pi, (sp_, dp_) in enumerate(zip(sp, dp)):
        if id(dp_) in toc_paras:
            stats['toc_skipped'] += 1
            continue
        st = [t for t in sp_.iter(W + 't')]
        dt = [t for t in dp_.iter(W + 't')]
        if len(st) != len(dt):
            stats['node_mismatch'] += 1
            continue
        s_nodes = [t.text or '' for t in st]
        d_nodes = [t.text or '' for t in dt]
        s_txt, d_txt = ''.join(s_nodes), ''.join(d_nodes)
        if not d_txt.strip():
            stats['empty'] += 1
            continue
        reset = (s_txt.replace(' ', '').replace('\u00a0', '') ==
                 d_txt.replace(' ', '').replace('\u00a0', '') and s_txt != d_txt)
        kind = 'reset_ab' if reset else 'split'
        base_nodes = s_nodes if reset else d_nodes
        base_txt = ''.join(base_nodes)
        base_txt = extra_space(base_txt)
        node_log = []
        new_txt = S.repair(base_txt, node_log)
        if kind == 'reset_ab':
            old_score, new_score = score(d_txt, S), score(new_txt, S)
            if new_score < old_score:       # tuple compare; a tie keeps the
                                            # text the deliverable already had
                chosen, stats['ab_new'] = new_txt, stats['ab_new'] + 1
            else:
                chosen = d_txt
                base_nodes = d_nodes
                stats['ab_old_kept'] += 1
                changes.append({'para': pi, 'kind': 'AB_KEPT_OLD', 'score_old': old_score,
                                'score_new': new_score, 'src': s_txt[:300],
                                'old': d_txt[:300], 'new': new_txt[:300]})
        else:
            chosen = new_txt
        if chosen == d_txt:
            stats['unchanged'] += 1
            continue
        chosen_nodes = redistribute(base_nodes, ''.join(base_nodes), chosen)
        for t, val in zip(dt, chosen_nodes):
            if (t.text or '') != val:
                set_t(t, val)
                stats['nodes_written'] += 1
        stats['paras_changed'] += 1
        changes.append({'para': pi, 'kind': kind, 'src': s_txt[:400],
                        'old': d_txt[:400], 'new': chosen[:400],
                        'nodes': node_log[:60]})

    # write out
    shutil.copy(IN, OUT)
    zin = zipfile.ZipFile(IN)
    zout = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED)
    newdoc = etree.tostring(ddoc, xml_declaration=True, encoding='UTF-8', standalone=True)
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == 'word/document.xml':
            data = newdoc
        zout.writestr(item, data)
    zout.close()
    json.dump({'stats': dict(stats), 'changes': changes}, open(LOG, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print(json.dumps(dict(stats), indent=1))
    print('changes logged:', len(changes), '->', LOG)


main()
