import json, os, sys
sys.path.insert(0,'/tmp/pylibs')
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

SRC='/home/cloudygirl/Study/考研/408/2027王道大题做题本/计组/【简约竖版】27王道复习指导计算机组成原理应用题.pdf'
PH=841.89; PW=595.276
d=json.load(open('/tmp/blocks.json')); B=d['blocks']
reader=PdfReader(SRC)
os.makedirs('/tmp/blk',exist_ok=True)
paths=[]
for i,b in enumerate(B,1):
    y0=b['ytop']-1.0; y1=b['ybot']+1.0
    box=RectangleObject((28.0, PH-y1, PW-28.6, PH-y0))
    w=PdfWriter()
    page=reader.pages[b['page']-1]
    w.add_page(page)
    p=w.pages[0]
    p.mediabox=box
    out=f'/tmp/blk/b{i:03d}.pdf'
    with open(out,'wb') as f: w.write(f)
    paths.append(out)
    b['idx']=i

w=PdfWriter()
for pth in paths:
    w.append(pth)
w.compress_identical_objects()
with open('/tmp/build/blocks.pdf','wb') as f: w.write(f)
print("blocks.pdf size", os.path.getsize('/tmp/build/blocks.pdf')/1e6, "MB")
json.dump(B, open('/tmp/blocks.json','w'), ensure_ascii=False, indent=1)
