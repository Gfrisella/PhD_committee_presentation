#!/usr/bin/env python3
"""Pack each animation (anim/<name>/f0.png ... fN.png) into one multi-page PDF, anim/<name>.pdf.

\\animategraphics reads a multi-page PDF directly ({anim/<name>}{}{} = all pages), so the repository
(and Overleaf) needs one file per animation instead of hundreds of frames. pdfLaTeX embeds the PNGs
with their own compression, so the PDF is as small as the frames.
"""
import os, re, shutil, subprocess, tempfile
from PIL import Image

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = r"""\documentclass{article}
\usepackage{graphicx,pgffor}
\paperwidth=%(w)dbp \paperheight=%(h)dbp \pdfpagewidth=%(w)dbp \pdfpageheight=%(h)dbp \hoffset=-1in \voffset=-1in
\begin{document}
\foreach \i in {0,...,%(last)d}{\shipout\hbox{\includegraphics[width=%(w)dbp,height=%(h)dbp]{%(dir)s/f\i.png}}}
\end{document}
"""


def pack(name):
    d = os.path.join(B, 'anim', name)
    fs = sorted((f for f in os.listdir(d) if re.fullmatch(r'f\d+\.png', f)), key=lambda x: int(x[1:-4]))
    w, h = Image.open(os.path.join(d, fs[0])).size
    with tempfile.TemporaryDirectory() as t:
        open(os.path.join(t, 'p.tex'), 'w').write(TEX % dict(w=w, h=h, last=len(fs) - 1, dir=d))
        subprocess.run(['pdflatex', '-interaction=nonstopmode', 'p.tex'], cwd=t, capture_output=True)
        out = os.path.join(B, 'anim', name + '.pdf')
        shutil.move(os.path.join(t, 'p.pdf'), out)
    pages = subprocess.run(['pdfinfo', out], capture_output=True, text=True).stdout
    n = re.search(r'Pages:\s+(\d+)', pages).group(1)
    print(f'{name}: {len(fs)} frames -> {n} pages, {os.path.getsize(out) // 1024} KB')


if __name__ == '__main__':
    for name in sorted(x for x in os.listdir(os.path.join(B, 'anim')) if not x.startswith('.') and os.path.isdir(os.path.join(B, 'anim', x))):
        pack(name)
