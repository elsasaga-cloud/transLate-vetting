# -*- coding: utf-8 -*-
"""qa_welds.py -- residual glued-word scan for any stage output.

    python3 tools/v1_fix/qa_welds.py [docx ...]

Reports letter runs that still look welded.  A run is a suspect when it is
5+ letters, is not a dictionary word or a known identifier, is not camelCase
(those are real MIB / API names) and is not the lower-case tail of a Title
Case word ("anagement" from "Management").  Defaults to stage2.docx.
"""
import os, re, sys, collections, zipfile
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
V1 = os.environ.get('V1DIR', '/tmp/v1')
sys.path.insert(0, HERE)
import splitter                                                  # noqa: E402

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
RE = re.compile(r'(?<![A-Za-z])([A-Za-z]{5,})(?![A-Za-z])')


def paras(path):
    z = zipfile.ZipFile(path)
    d = etree.fromstring(z.read('word/document.xml'))
    return [''.join((t.text or '') for t in p.iter(W + 't')) for p in d.iter(W + 'p')]


def scan(path, S, known):
    out = collections.Counter()
    where = {}
    for i, t in enumerate(paras(path)):
        for m in RE.finditer(t):
            w = m.group(1)
            a = m.start()
            if w in known or w.lower() in S.D:
                continue
            if any(c.isupper() for c in w[1:]):        # camelCase identifier
                continue
            if a and t[a - 1].isupper():               # Title Case tail
                continue
            if not w.islower():                        # ALL CAPS / mixed acronym
                continue
            out[w] += 1
            where.setdefault(w, (i, t[max(0, a - 50):a + len(w) + 30]))
    return out, where


paths = sys.argv[1:] or [os.path.join(V1, 'stage2.docx')]
SRC = paras(os.path.join(REPO, 'RTL_olycom-\u8f6f\u4ef6web\u914d\u7f6e\u8bf4\u660e-v1.0.docx'))
base = paras(os.path.join(V1, 'work.docx'))
S = splitter.Splitter(src_texts=SRC, doc_texts=base)
known = set(S.known) | set(S.D)
for p in paths:
    c, where = scan(p, S, known)
    print('=' * 78)
    print('%s -- %d distinct suspects, %d occurrences' % (os.path.basename(p), len(c), sum(c.values())))
    for w, n in c.most_common(60):
        i, ctx = where[w]
        print('  %-26s x%-4d p[%5d] ...%s' % (w, n, i, ctx.replace('\n', ' ')[:96]))
    if len(c) > 60:
        print('  ... and %d more' % (len(c) - 60))
