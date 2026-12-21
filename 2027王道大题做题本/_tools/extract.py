import re, json, xml.etree.ElementTree as ET
import numpy as np

NS={'x':'http://www.w3.org/1999/xhtml'}
root=ET.parse('/tmp/simple_bbox.xml').getroot()
pages=root.findall('.//x:page',NS)
bands=json.load(open('/tmp/bands.json'))

def page_lines(p):
    out=[]
    for l in p.findall('.//x:line',NS):
        txt=''.join(w.text or '' for w in l.findall('x:word',NS))
        out.append(dict(y0=float(l.get('yMin')),y1=float(l.get('yMax')),
                        x0=float(l.get('xMin')),x1=float(l.get('xMax')),t=txt))
    return sorted(out,key=lambda d:d['y0'])

LAB=re.compile(r'^\[P(\d+)\](\d+)\.')
blocks=[]
pageinfo=[]
for pi,p in enumerate(pages,1):
    lines=page_lines(p)
    head=[l for l in lines if l['y0']<42]
    chap=sec=''
    for l in head:
        if l['t'].startswith('第') and '章' in l['t'][:6]:
            chap=l['t']
        elif re.match(r'^\d+\.\d+',l['t']):
            sec=l['t']
    bl=[l for l in lines if 42<=l['y0']<=811]
    BT='27王道复习指导计算机组成原理应用题'
    def clean(t):
        return t.replace(BT,'').replace('27王道复习指导计算机组成原理应用题','').strip()
    chap=clean(chap); sec=clean(sec)
    labels=[l for l in bl if LAB.match(l['t'])]
    bodybands=[b for b in bands[f'/tmp/src150/pg-{pi:02d}.png'] if b[0]>40 and b[1]<812]
    # detect content above first label
    above=[l['t'] for l in bl if labels and l['y0']<labels[0]['y0']-3]
    pageinfo.append(dict(page=pi,chap=chap,sec=sec,labels=len(labels),above=above,
                         firstband=bodybands[0][0] if bodybands else None))
    if not labels:
        continue
    # map each label to its ink band
    idxs = []
    for lab in labels:
        found = None
        for bi, (t, bt) in enumerate(bodybands):
            if bt > lab['y0'] - 2 and t < lab['y1'] + 2:
                found = bi
                break
        if found is None:
            print("BAND NOT FOUND", pi, lab['t'][:30])
            continue
        idxs.append((found, lab))
    for k, (bi, lab) in enumerate(idxs):
        ytop = bodybands[bi][0]
        if k + 1 < len(idxs):
            nxt = idxs[k + 1][0]
            if nxt <= bi:
                print("BAD ORDER", pi, lab['t'][:20]); continue
            ybot = bodybands[nxt - 1][1]
        else:
            ybot = bodybands[-1][1]
        blocks.append(dict(page=pi, chap=chap, sec=sec, label=lab['t'][:12],
                           ytop=round(ytop, 2), ybot=round(ybot, 2),
                           h=round(ybot - ytop, 2), bi=bi))
    # coverage check
    used = set()
    for k, (bi, lab) in enumerate(idxs):
        end = idxs[k + 1][0] if k + 1 < len(idxs) else len(bodybands)
        used.update(range(bi, end))
    miss = [bodybands[i] for i in range(len(bodybands)) if i not in used]
    if miss:
        print("UNCOVERED bands page", pi, miss)
    # ink after last label
json.dump(dict(blocks=blocks,pages=pageinfo),open('/tmp/blocks.json','w'),ensure_ascii=False,indent=1)
print("blocks:",len(blocks))
for b in blocks: print(b['page'],b['label'],b['ytop'],b['ybot'],b['h'],b['sec'][:20])
