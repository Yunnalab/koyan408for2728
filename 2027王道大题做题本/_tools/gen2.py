import json, re, os, sys

SRC = '/home/cloudygirl/Study/考研/408/2027王道大题做题本/计组/【简约竖版】27王道复习指导计算机组成原理应用题.pdf'
BOOK = '27王道复习指导计算机组成原理应用题'
d = json.load(open('/tmp/blocks.json'))
B = d['blocks'] if isinstance(d, dict) else d

PS_W, PS_H = 595.276, 841.89      # bp
BODY_TOP, BODY_BOT = 46.0, 800.0
TH = BODY_BOT - BODY_TOP           # 754 bp
TRIM_L, TRIM_R = 28.0, 28.6

SEP     = float(os.environ.get('SEP', 200))
CH_H    = 32.0
SEC_H   = 24.0
SLACK   = 8.0
OUT     = os.environ.get('OUT', '/tmp/build/main.tex')

def ch(s):
    m = re.match(r'^第\s*(\d+)\s*章\s*(.*)$', s)
    return (m.group(1), m.group(2)) if m else ('', s)

def sec(s):
    m = re.match(r'^(\d+\.\d+)\s*(.*)$', s)
    return (m.group(1), m.group(2)) if m else ('', s)

prev_c = prev_s = None
items = []
for b in B:
    c, s = ch(b['chap']), sec(b['sec'])
    nc, ns = c[0] != prev_c, s[0] != prev_s
    head = (CH_H if nc else 0) + (SEC_H if ns else 0)
    items.append(dict(b=b, c=c, s=s, head=head, nc=nc, ns=ns, himg=b['h'] + 2.0))
    prev_c, prev_s = c[0], s[0]

pages, cur, used = [], [], 0.0
for it in items:
    need = it['head'] + it['himg']
    sep = SEP if cur else 0.0
    if cur and used + sep + need > TH - SLACK:
        pages.append((cur, used)); cur, used = [], 0.0; sep = 0.0
    used += sep + need
    cur.append(it)
if cur: pages.append((cur, used))

for p, u in pages:
    left = max(0.0, TH - u - SLACK)
    w = [i['himg'] + 40.0 for i in p]
    sw = sum(w)
    for i, wi in zip(p, w):
        i['gap'] = left * wi / sw

def trim_expr(b):
    t = b['ytop'] - 1.0
    bt = PS_H - (b['ybot'] + 1.0)
    return f'{TRIM_L:.2f}bp {bt:.2f}bp {TRIM_R:.2f}bp {t:.2f}bp'

toc = []
for pno, (p, u) in enumerate(pages, 1):
    for i in p:
        if i['nc']:
            toc.append(('chap', f"第 {i['c'][0]} 章\\quad {i['c'][1]}", pno))
            toc.append(('sec', f"{i['s'][0]}\\quad {i['s'][1]}", pno))
        elif i['ns']:
            toc.append(('sec', f"{i['s'][0]}\\quad {i['s'][1]}", pno))

L = []; A = L.append
A(r"""%% !TEX program = xelatex
\documentclass[10.5pt]{ctexart}
\usepackage{geometry}
\geometry{paperwidth=595.276bp,paperheight=841.89bp,left=28bp,right=28bp,
  top=46bp,bottom=41.89bp,headheight=13bp,headsep=10bp,footskip=26bp}
\usepackage{graphicx}
\usepackage{fancyhdr}
\usepackage{lastpage}
\usepackage{pdfpages}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}
\setlength{\topskip}{0pt}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[C]{\small\leftmark}
\fancyhead[R]{\small """ + BOOK + r"""}
\fancyfoot[R]{\small 页码：\thepage/\pageref{LastPage}}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}
\usepackage{etoolbox}
\patchcmd{\chapter}{plain}{fancy}{}{}
\begin{document}
\includepdf[pages=1,fitpaper=false,noautoscale=false]{""" + SRC + r"""}
\thispagestyle{empty}
\vspace*{10bp}
\begin{center}{\bfseries\LARGE 目\quad 录}\end{center}
\vspace{24bp}
{\linespread{1.35}\selectfont
\newcommand{\tocchap}[2]{\noindent{\bfseries #1}\hfill #2\par\vspace{3bp}}
\newcommand{\tocsec}[2]{\noindent\hspace*{2.5em}#1\leaders\hbox to .55em{\hss.\hss}\hfill #2\par}
""")
for kind, txt, pno in toc:
    if kind == 'chap':
        A(r"\vspace{8bp}\tocchap{" + txt + r"}{" + str(pno) + r"}")
    else:
        A(r"\tocsec{" + txt + r"}{" + str(pno) + r"}")
A(r"}")
A(r"\clearpage")
A(r"\pagenumbering{arabic}")

for pno, (p, u) in enumerate(pages, 1):
    hd = (f"第 {p[0]['c'][0]} 章~{p[0]['c'][1]}\\quad {p[0]['s'][0]}~{p[0]['s'][1]}")
    A(r"\markboth{" + hd + r"}{}")
    A(r"\label{pg" + str(pno) + r"}")
    for k, i in enumerate(p):
        b = i['b']
        if k > 0:
            A(r"\vspace{%.1fbp}" % i['gap'])
        if i['nc']:
            A(r"\vspace*{%dbp}{\centering\bfseries\Large 第 %s 章\quad %s\par}" % (0 if k == 0 else 14, i['c'][0], i['c'][1]))
            A(r"\vspace{14bp}")
        if i['ns']:
            A(r"\vspace*{%dbp}{\bfseries\large %s\quad %s\par}" % (0 if k == 0 else 11, i['s'][0], i['s'][1]))
            A(r"\vspace{9bp}")
        A(r"\noindent\includegraphics[page=%d]{/tmp/build/blocks.pdf}\par" % b['idx'])
    A(r"\clearpage")
A(r"\end{document}")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write("\n".join(L) + "\n")
print(f"blocks={len(B)} pages={len(pages)} avg_fill={100*sum(u for _,u in pages)/len(pages)/TH:.0f}%")
for pno, (p, u) in enumerate(pages, 1):
    print(f"  p{pno:02d} used={u:6.1f} ({100*u/TH:4.0f}%)", [i['b']['label'][:9] for i in p])
