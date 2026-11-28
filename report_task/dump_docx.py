# -*- coding: utf-8 -*-
import sys
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

def iter_block_items(parent):
    from docx.oxml.ns import qn
    body = parent.element.body
    for child in body.iterchildren():
        if child.tag == qn('w:p'):
            yield Paragraph(child, parent)
        elif child.tag == qn('w:tbl'):
            yield Table(child, parent)

doc = Document(sys.argv[1])
print("=== SECTIONS ===")
for s in doc.sections:
    print("page", s.page_width, s.page_height, "margins", s.left_margin, s.right_margin, s.top_margin, s.bottom_margin)

i = 0
for block in iter_block_items(doc):
    i += 1
    if isinstance(block, Paragraph):
        style = block.style.name if block.style is not None else None
        align = block.alignment
        txt = block.text
        # count inline shapes in paragraph
        drawings = block._p.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
        imgs = len(drawings)
        print(f"[P{i}] style={style!r} align={align} imgs={imgs} text={txt!r}")
    else:
        print(f"[T{i}] TABLE rows={len(block.rows)} cols={len(block.columns)}")
        for r_i, row in enumerate(block.rows):
            cells = []
            for c in row.cells:
                cells.append(c.text.replace("\n", " | "))
            print("     row%d: %s" % (r_i, cells))
