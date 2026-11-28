# -*- coding: utf-8 -*-
import sys, docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

src = sys.argv[1]
doc = docx.Document(src)
i = 0
for child in doc.element.body.iterchildren():
    if child.tag == qn('w:p'):
        i += 1
        p = Paragraph(child, doc)
        sectPr = child.find('.//' + qn('w:sectPr'))
        if sectPr is not None:
            print(f"sectPr attached to P{i} text={p.text[:40]!r}")
            print(sectPr.xml)
        # first paragraph of each page break
        if 'w:br' in child.xml and 'type="page"' in child.xml:
            print(f"  page break at P{i} text={p.text[:30]!r}")
    elif child.tag == qn('w:tbl'):
        i += 1
        print(f"TABLE at {i}")
print("last sectPr (body-level):")
print(doc.element.body.find(qn('w:sectPr')).xml if doc.element.body.find(qn('w:sectPr')) is not None else "none")
# page breaks
from docx.enum.text import WD_BREAK
print("\n--- runs with page breaks ---")
for idx, p in enumerate(doc.paragraphs, 1):
    for r in p.runs:
        if r._r.findall('.//' + qn('w:br')):
            for br in r._r.findall('.//' + qn('w:br')):
                if br.get(qn('w:type')) == 'page':
                    print(f"page break in paragraph #{idx} text={p.text[:30]!r}")
