# -*- coding: utf-8 -*-
import sys, docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

doc = docx.Document(sys.argv[1])
body = doc.element.body
blocks = []
for child in body.iterchildren():
    if child.tag == qn("w:p"):
        blocks.append(Paragraph(child, doc))
    elif child.tag == qn("w:tbl"):
        blocks.append(Table(child, doc))

print("sections:", len(doc.sections))
for s in doc.sections:
    print("  pgNumType start:", s._sectPr.find(qn('w:pgNumType')).get(qn('w:start'))
          if s._sectPr.find(qn('w:pgNumType')) is not None else None,
          "footer linked:", s.footer.is_linked_to_previous)
print("paras:", sum(1 for b in blocks if isinstance(b, Paragraph)),
      "tables:", sum(1 for b in blocks if isinstance(b, Table)))
imgs = doc.element.body.findall('.//' + qn('a:blip'))
print("images:", len(imgs))
total = 0
bad = []
for i, b in enumerate(blocks, 1):
    if isinstance(b, Paragraph):
        t = b.text
        total += len(t)
        if "**" in t or "\\n" in t.replace("\\n\\n", "").replace("\\n", ""):
            bad.append((i, t[:50]))
    else:
        for row in b.rows:
            for c in row.cells:
                total += len(c.text)
print("total chars:", total)
print("paragraphs with stray markup/backslash-n:", bad)
cap = [b.text for b in blocks if isinstance(b, Paragraph)
       and (b.text.startswith("图") or b.text.startswith("表"))]
print("\ncaptions:")
for c in cap:
    print("  ", c)
