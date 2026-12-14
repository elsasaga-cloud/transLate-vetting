# -*- coding: utf-8 -*-
"""qa_stage1.py -- QA of a stage1_resplit run.

Asserts every edit was space-only, counts the welded letter runs
that remain, lists the residual tokens and dumps the paragraphs
where the A/B test kept the delivered text.
Needs $V1DIR/work.docx, $V1DIR/stage1.docx, $V1DIR/stage1_log.json."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
V1 = os.environ.get('V1DIR', '/tmp/v1')
sys.path.insert(0, HERE)
os.chdir(REPO)
import zipfile, re, collections, json
from lxml import etree
import splitter
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def paras(f):
    z=zipfile.ZipFile(f); d=etree.fromstring(z.read('word/document.xml'))
    return [''.join((t.text or '') for t in p.iter(W+'t')) for p in d.iter(W+'p')]
a=paras(V1+'/work.docx'); b=paras(V1+'/stage1.docx')
zs=zipfile.ZipFile(REPO+'/RTL_olycom-软件web配置说明-v1.0.docx')
sd=etree.fromstring(zs.read('word/document.xml'))
SRC=[''.join((t.text or '') for t in p.iter(W+'t')) for p in sd.iter(W+'p')]
S=splitter.Splitter(src_texts=SRC, doc_texts=a)
viol=[(i,x,y) for i,(x,y) in enumerate(zip(a,b)) if x.replace(' ','')!=y.replace(' ','')]
print('paras:',len(a),' space-only violations:',len(viol))
for n in (22,16,12,8):
    f=lambda ts: sum(1 for t in ts for m in re.finditer(r'[A-Za-z]{%d,}'%n,t) if m.group(0) not in S.known and m.group(0).lower() not in S.D)
    print('welded tokens >=%2d (dict-exempt): before=%4d after=%4d' % (n,f(a),f(b)))
c=collections.Counter(); ctx={}
for i,t in enumerate(b):
    for m in re.finditer(r'[A-Za-z]{8,}',t):
        tok=m.group(0)
        if tok in S.known or tok.lower() in S.D: continue
        c[tok]+=1; ctx.setdefault(tok,(i,t[max(0,m.start()-45):m.end()+35]))
print('\ndistinct residual welded tokens >=8:',len(c),' occurrences:',sum(c.values()))
for k,v in c.most_common(60):
    print('  %-34s %2d [%d] ...%s...' % (k[:34],v,ctx[k][0],ctx[k][1][:86]))
L=json.load(open(V1+'/stage1_log.json',encoding='utf-8'))
kept=[c for c in L['changes'] if c['kind']=='AB_KEPT_OLD']
print('\nAB_KEPT_OLD:',len(kept))
for c in kept:
    print('  para %-6d old=%s new=%s\n     OLD %s\n     NEW %s' % (c['para'],c['score_old'],c['score_new'],c['old'][:150],c['new'][:150]))
