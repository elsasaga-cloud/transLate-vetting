# -*- coding: utf-8 -*-
"""dump_para.py -- inspection helper.

usage: python3 tools/v1_fix/dump_para.py <regex> [<regex> ...]
Prints every paragraph of $V1DIR/stage1.docx matching a pattern,
with its style, fields, hyperlinks, drawings and bookmarks."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
V1 = os.environ.get('V1DIR', '/tmp/v1')
sys.path.insert(0, HERE)
os.chdir(REPO)
import zipfile, re
from lxml import etree
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
F=os.environ.get('DOCX', V1+'/stage1.docx')
z=zipfile.ZipFile(F); d=etree.fromstring(z.read('word/document.xml'))
body=d.find(W+'body')
kids=list(body)
def ptext(p): return ''.join((t.text or '') for t in p.iter(W+'t'))
allp=[p for p in d.iter(W+'p')]
pidx={id(p):i for i,p in enumerate(allp)}
def feats(p):
    f=[]
    if p.find('.//'+W+'fldChar') is not None: f.append('FLD')
    if p.find('.//'+W+'instrText') is not None: f.append('INSTR')
    if p.find('.//'+W+'hyperlink') is not None: f.append('LINK')
    if p.find('.//'+W+'drawing') is not None: f.append('DRAW')
    if p.find('.//'+W+'bookmarkStart') is not None:
        f.append('BM:'+','.join(b.get(W+'name') for b in p.findall('.//'+W+'bookmarkStart'))[:40])
    st=p.find(W+'pPr/'+W+'pStyle')
    if st is not None: f.append('st='+st.get(W+'val'))
    return ' '.join(f)
pats=sys.argv[1:]
for pat in pats:
    print('='*110); print('PATTERN %r' % pat)
    n=0
    for i,p in enumerate(allp):
        t=ptext(p)
        if re.search(pat,t):
            n+=1
            if n>6: continue
            print('  p[%d] %s\n     %r' % (i, feats(p), t[:300]))
    print('  total matches:', n)
