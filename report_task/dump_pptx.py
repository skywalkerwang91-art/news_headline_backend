# -*- coding: utf-8 -*-
import sys
from pptx import Presentation
from pptx.util import Emu

prs = Presentation(sys.argv[1])
print("slide size", prs.slide_width, prs.slide_height)
for idx, slide in enumerate(prs.slides, 1):
    print(f"\n===== SLIDE {idx} =====")
    for shape in slide.shapes:
        t = shape.shape_type
        name = shape.name
        info = f"  - [{name}] type={t}"
        if shape.has_text_frame:
            txt = "\n".join(p.text for p in shape.text_frame.paragraphs)
            if txt.strip():
                info += f"\n      TEXT: {txt}"
        if shape.has_table if hasattr(shape, 'has_table') else False:
            pass
        print(info)
        if getattr(shape, "has_table", False):
            for row in shape.table.rows:
                print("      ROW:", [c.text.replace("\n", " / ") for c in row.cells])
    if slide.has_notes_slide:
        nt = slide.notes_slide.notes_text_frame.text
        if nt.strip():
            print("  NOTES:", nt)
