# -*- coding: utf-8 -*-
import sys, os
import docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

src = sys.argv[1]
outdir = sys.argv[2]
os.makedirs(outdir, exist_ok=True)
doc = docx.Document(src)
part = doc.part
n = 0
for rid, rel in part.rels.items():
    if "image" in rel.reltype:
        n += 1
        ext = os.path.splitext(rel.target_ref)[1]
        data = rel.target_part.blob
        with open(os.path.join(outdir, f"img{n:02d}{ext}"), "wb") as f:
            f.write(data)
        print(n, rel.target_ref, len(data))
