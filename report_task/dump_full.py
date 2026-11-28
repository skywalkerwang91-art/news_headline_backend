# -*- coding: utf-8 -*-
import sys, docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

doc = docx.Document(sys.argv[1])
blocks = []
for child in doc.element.body.iterchildren():
    if child.tag == qn("w:p"):
        blocks.append(Paragraph(child, doc))
    elif child.tag == qn("w:tbl"):
        blocks.append(Table(child, doc))
for i, b in enumerate(blocks, 1):
    if isinstance(b, Paragraph):
        szs = set()
        for r in b.runs:
            if r.font.size:
                szs.add(r.font.size.pt)
        dirs = len(b._p.findall('.//' + qn('a:blip')))
        print("[P%d] ind=%s align=%s sz=%s img=%d | %s" % (
            i, b.paragraph_format.first_line_indent, b.alignment,
            sorted(szs), dirs, b.text))
    else:
        print("[T%d] TABLE %dx%d" % (i, len(b.rows), len(b.columns)))
        for row in b.rows:
            print("    ", [c.text.replace("\n", " / ") for c in row.cells])
