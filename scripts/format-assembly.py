"""Place the actual KiCad vector assembly plot at a readable size on A4."""
from pathlib import Path
import fitz

path=Path(__file__).resolve().parents[1]/'output/fab/assembly.pdf'
source=fitz.open(path)
clip=fitz.Rect()
for item in source[0].get_drawings(): clip |= item['rect']
for item in source[0].get_text('blocks'): clip |= fitz.Rect(item[:4])
clip += (-3,-3,3,3)
result=fitz.open();page=result.new_page(width=595,height=842)
page.insert_text((40,42),'USB-C Load Cell Controller V1 — assembly top view',fontsize=14)
page.insert_text((40,63),'Actual KiCad fabrication geometry; enlarged for inspection, not a 1:1 template.',fontsize=9)
page.show_pdf_page(fitz.Rect(46,85,549,725),source,0,clip=clip)
page.insert_text((40,751),'26 populated parts on TOP. JP1 / TP1–TP7: do not place. R10 fitted for 10 SPS.',fontsize=9)
page.insert_text((40,768),'Sensor J2: 1 E+, 2 E-, 3 S+, 4 S-. U1 rotation 270 degrees. Verify pin 1 in placement preview.',fontsize=9)
page.insert_text((40,785),'CPL origin: lower-left board envelope. X=source X+12, Y=source Y+15 mm; top CCW rotations.',fontsize=9)
page.insert_text((40,802),'Small 1 marks physical pin 1. Confirm exact supplier BOM; no alternates approved.',fontsize=9)
data=result.tobytes(garbage=4,deflate=True)
source.close();path.write_bytes(data)
