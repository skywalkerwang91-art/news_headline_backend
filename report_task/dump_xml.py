# -*- coding: utf-8 -*-
import sys, docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

src = sys.argv[1]
targets = [int(x) for x in sys.argv[2].split(",")]
doc = docx.Document(src)
blocks = []
for child in doc.element.body.iterchildren():
    if child.tag == qn('w:p'):
        blocks.append(Paragraph(child, doc))
    elif child.tag == qn('w:tbl'):
        blocks.append(Table(child, doc))

for t in targets:
    p = blocks[t-1]
    if not isinstance(p, Paragraph):
        continue
    print(f"\n########## P{t} text={p.text[:60]!r}")
    print(p._p.xml[:3000])
