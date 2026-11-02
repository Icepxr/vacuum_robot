from pathlib import Path
from math import ceil

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path("/Users/daiyazwaehama/Documents/vacuum_project")
OUT_DIR = ROOT / "media" / "output"           # ย้าย 13 ต.ค. 2026 (จัด repo)
ASSET_DIR = ROOT / "media" / "proposal_assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
ASSET_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "Proposal_Robotic_Project_Revised_TH.docx"
ARCH_PATH = ASSET_DIR / "system_architecture.png"

FONT = "Tahoma"
FONT_EN = "Arial"
BLACK = "000000"
NAVY = "17365D"
BLUE = "2F5597"
MID_BLUE = "D9EAF7"
PALE_BLUE = "EEF5FB"
LIGHT_GRAY = "D9D9D9"
PALE_GRAY = "F5F7F9"
MID_GRAY = "666666"
WHITE = "FFFFFF"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color=LIGHT_GRAY, size=6):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), str(size))
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_cell_width(cell, width_cm):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(int(width_cm * 567)))
    tc_w.set(qn("w:type"), "dxa")


def set_run_font(run, size=None, bold=None, color=BLACK, italic=None, latin=False):
    name = FONT_EN if latin else FONT
    run.font.name = name
    run._element.get_or_add_rPr()
    rfonts = run._element.rPr.get_or_add_rFonts()
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)
    rfonts.set(qn("w:eastAsia"), name)
    rfonts.set(qn("w:cs"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def set_paragraph_spacing(paragraph, before=0, after=6, line=1.15):
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.line_spacing = line


def keep_with_next(paragraph):
    paragraph.paragraph_format.keep_with_next = True


def add_text(paragraph, text, bold=False, italic=False, color=BLACK, size=None, latin=False):
    run = paragraph.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color, latin=latin)
    return run


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    rid = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rid)
    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), BLUE)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(color)
    r_pr.append(underline)
    new_run.append(r_pr)
    text_node = OxmlElement("w:t")
    text_node.text = text
    new_run.append(text_node)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return hyperlink


def add_body(doc, text, first_line=True, after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph(style="Body Thai")
    p.alignment = align
    if first_line:
        p.paragraph_format.first_line_indent = Cm(0.75)
    set_paragraph_spacing(p, after=after, line=1.18)
    add_text(p, text, size=11)
    return p


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="Bullet Thai")
    p.paragraph_format.left_indent = Cm(0.65 + 0.55 * level)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    set_paragraph_spacing(p, after=3, line=1.12)
    add_text(p, "• ", bold=True, color=NAVY, size=11)
    add_text(p, text, size=11)
    return p


def add_numbered_item(doc, number, text):
    p = doc.add_paragraph(style="Body Thai")
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.first_line_indent = Cm(-0.7)
    set_paragraph_spacing(p, after=4, line=1.15)
    add_text(p, f"{number} ", bold=True, color=NAVY, size=11)
    add_text(p, text, size=11)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(text, style=f"Heading {level}")
    keep_with_next(p)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph(style="Caption Thai")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_text(p, text, size=9.5, color=MID_GRAY)
    return p


def add_table(doc, headers, rows, widths=None, aligns=None, font_size=9.5, header_fill=NAVY):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, header in enumerate(headers):
        cell = hdr.cells[i]
        if widths:
            set_cell_width(cell, widths[i])
        set_cell_shading(cell, header_fill)
        set_cell_margins(cell, 120, 120, 120, 120)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = aligns[i] if aligns else WD_ALIGN_PARAGRAPH.CENTER
        set_paragraph_spacing(p, after=0, line=1.05)
        add_text(p, header, bold=True, color=WHITE, size=font_size)
    for r_idx, row_data in enumerate(rows):
        row = table.add_row()
        prevent_row_split(row)
        for i, value in enumerate(row_data):
            cell = row.cells[i]
            if widths:
                set_cell_width(cell, widths[i])
            if r_idx % 2 == 1:
                set_cell_shading(cell, PALE_BLUE)
            set_cell_margins(cell, 105, 120, 105, 120)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.alignment = aligns[i] if aligns else WD_ALIGN_PARAGRAPH.LEFT
            set_paragraph_spacing(p, after=0, line=1.08)
            add_text(p, str(value), size=font_size)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_page_field(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    set_run_font(run, size=8.5, color=MID_GRAY)
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)


def make_architecture_diagram(path):
    width, height = 1800, 940
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)
    font_reg_path = "/Users/daiyazwaehama/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/libreoffice-headless/libreoffice/LibreOfficeDev.app/Contents/Resources/fonts/truetype/DejaVuSans.ttf"
    font_bold_path = "/Users/daiyazwaehama/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/libreoffice-headless/libreoffice/LibreOfficeDev.app/Contents/Resources/fonts/truetype/DejaVuSans-Bold.ttf"
    title_font = ImageFont.truetype(font_bold_path, 48)
    box_font = ImageFont.truetype(font_bold_path, 34)
    small_font = ImageFont.truetype(font_reg_path, 27)
    d.text((80, 35), "PROPOSED SYSTEM ARCHITECTURE", font=title_font, fill=(23, 54, 93))

    def box(x1, y1, x2, y2, title, lines, fill):
        d.rounded_rectangle((x1, y1, x2, y2), radius=24, fill=fill, outline=(180, 190, 205), width=4)
        bb = d.textbbox((0, 0), title, font=box_font)
        d.text(((x1+x2-(bb[2]-bb[0]))/2, y1+28), title, font=box_font, fill=(0, 0, 0))
        yy = y1 + 90
        for line in lines:
            bb = d.textbbox((0, 0), line, font=small_font)
            d.text(((x1+x2-(bb[2]-bb[0]))/2, yy), line, font=small_font, fill=(50, 50, 50))
            yy += 42

    def arrow(x1, y1, x2, y2, label=None, two_way=False):
        d.line((x1, y1, x2, y2), fill=(47, 85, 151), width=7)
        import math
        angle = math.atan2(y2-y1, x2-x1)
        for px, py, ang in [(x2, y2, angle)] + ([(x1, y1, angle+math.pi)] if two_way else []):
            size = 23
            pts = [(px, py), (px-size*math.cos(ang-0.5), py-size*math.sin(ang-0.5)), (px-size*math.cos(ang+0.5), py-size*math.sin(ang+0.5))]
            d.polygon(pts, fill=(47, 85, 151))
        if label:
            bb = d.textbbox((0, 0), label, font=small_font)
            mx, my = (x1+x2)/2, (y1+y2)/2
            d.rectangle((mx-(bb[2]-bb[0])/2-10, my-28, mx+(bb[2]-bb[0])/2+10, my+20), fill="white")
            d.text((mx-(bb[2]-bb[0])/2, my-24), label, font=small_font, fill=(47, 85, 151))

    box(80, 190, 430, 400, "CAMERA", ["Floor targets", "Meter display"], (238, 245, 251))
    box(610, 155, 1190, 435, "RASPBERRY PI 5", ["Object detection", "Meter ROI and OCR", "Decision and data logging"], (217, 234, 247))
    box(1370, 190, 1720, 400, "DATA OUTPUT", ["Image evidence", "Meter reading", "Performance log"], (238, 245, 251))
    box(80, 590, 430, 800, "JOYSTICK", ["Operator command", "Emergency stop"], (245, 247, 249))
    box(610, 555, 1190, 835, "ESP32 CONTROLLER", ["Motor control", "Collector control", "Watchdog and safety"], (226, 234, 243))
    box(1370, 590, 1720, 800, "ACTUATORS", ["Drive motors", "Collection module", "Status indicators"], (245, 247, 249))
    arrow(430, 295, 610, 295, "video")
    arrow(1190, 295, 1370, 295, "records")
    arrow(430, 695, 610, 695, "commands")
    arrow(1190, 695, 1370, 695, "PWM / control")
    arrow(900, 435, 900, 555, "serial + heartbeat", two_way=True)
    d.text((80, 875), "Safety principle: the ESP32 stops the actuators when commands or heartbeat messages time out.", font=small_font, fill=(70, 70, 70))
    img.save(path, quality=95)


doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.0)
section.bottom_margin = Cm(1.8)
section.left_margin = Cm(2.2)
section.right_margin = Cm(2.0)
section.header_distance = Cm(0.8)
section.footer_distance = Cm(0.8)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(11)
normal.font.color.rgb = RGBColor.from_string(BLACK)
normal._element.rPr.rFonts.set(qn("w:ascii"), FONT)
normal._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal._element.rPr.rFonts.set(qn("w:cs"), FONT)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15

if "Body Thai" not in styles:
    body_style = styles.add_style("Body Thai", WD_STYLE_TYPE.PARAGRAPH)
else:
    body_style = styles["Body Thai"]
body_style.base_style = normal

if "Bullet Thai" not in styles:
    bullet_style = styles.add_style("Bullet Thai", WD_STYLE_TYPE.PARAGRAPH)
else:
    bullet_style = styles["Bullet Thai"]
bullet_style.base_style = normal

if "Caption Thai" not in styles:
    cap_style = styles.add_style("Caption Thai", WD_STYLE_TYPE.PARAGRAPH)
else:
    cap_style = styles["Caption Thai"]
cap_style.base_style = normal

title_style = styles["Title"]
title_style.font.name = FONT
title_style.font.size = Pt(23)
title_style.font.bold = True
title_style.font.color.rgb = RGBColor.from_string(BLACK)
title_style._element.rPr.rFonts.set(qn("w:ascii"), FONT)
title_style._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
title_style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
title_style.paragraph_format.space_after = Pt(16)
title_ppr = title_style._element.get_or_add_pPr()
title_border = title_ppr.find(qn("w:pBdr"))
if title_border is not None:
    title_ppr.remove(title_border)

for level, size, before, after in [(1, 16, 16, 7), (2, 13, 12, 5), (3, 11.5, 9, 4)]:
    st = styles[f"Heading {level}"]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string(BLACK)
    st._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    st._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    st._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True

header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
set_paragraph_spacing(hp, after=0)
add_text(hp, "ข้อเสนอโครงงานหุ่นยนต์อเนกประสงค์", size=8.5, color=MID_GRAY)
footer = section.footer
add_page_field(footer.paragraphs[0])
section.different_first_page_header_footer = True
first_header = section.first_page_header
first_header.paragraphs[0].text = ""
first_footer = section.first_page_footer
first_footer.paragraphs[0].text = ""

# Cover
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(54)
p.paragraph_format.space_after = Pt(18)
add_text(p, "ข้อเสนอโครงงาน", bold=True, color=NAVY, size=13)

p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.line_spacing = 1.18
add_text(p, "การพัฒนาหุ่นยนต์เคลื่อนที่อเนกประสงค์สำหรับเก็บขยะขนาดเล็กและอ่านค่ามิเตอร์น้ำและไฟฟ้าด้วยการประมวลผลภาพ", bold=True, size=23)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(14)
add_text(p, "Development of a Multi Purpose Mobile Robot for Small Waste Collection and Water and Electricity Meter Reading Using Computer Vision", size=12, color=MID_GRAY, italic=True, latin=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(35)
add_text(p, "โครงงานหุ่นยนต์ระดับชั้นปีที่ 3", bold=True, size=14)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(6)
add_text(p, "ฉบับปรับปรุงสำหรับการออกแบบ สร้าง และประเมินต้นแบบ", size=11, color=MID_GRAY)

doc.add_paragraph().paragraph_format.space_after = Pt(90)

summary_rows = [
    ("ลักษณะโครงการ", "การวิจัยและพัฒนาต้นแบบเชิงวิศวกรรม"),
    ("รูปแบบการควบคุม", "กึ่งอัตโนมัติ ผู้ควบคุมนำทางด้วย Joystick และระบบภาพช่วยตรวจจับ เก็บขยะ และอ่านมิเตอร์"),
    ("พื้นที่ประเมิน", "สนามจำลองพื้นราบขนาด 100 × 250 เซนติเมตร"),
    ("ระยะเวลาดำเนินงาน", "16 สัปดาห์"),
    ("ผลส่งมอบหลัก", "หุ่นยนต์ต้นแบบ ซอฟต์แวร์ ชุดข้อมูลทดสอบ บันทึกผล และรายงานผลการประเมิน"),
]
add_table(doc, ["รายการ", "รายละเอียด"], summary_rows, widths=[4.2, 11.3], aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT], font_size=10)

doc.add_page_break()

add_heading(doc, "บทคัดย่อ", 1)
add_body(doc, "โครงการนี้เสนอการพัฒนาหุ่นยนต์เคลื่อนที่อเนกประสงค์ต้นแบบสำหรับภารกิจสองประเภทในพื้นที่จำลอง ได้แก่ การตรวจจับและเก็บขยะขนาดเล็ก และการถ่ายภาพเพื่ออ่านค่ามิเตอร์น้ำและมิเตอร์ไฟฟ้า ระบบใช้ Raspberry Pi 5 สำหรับประมวลผลภาพ ตรวจจับเป้าหมาย อ่านตัวเลข และบันทึกข้อมูล ขณะที่ ESP32 รับผิดชอบการควบคุมมอเตอร์ กลไกเก็บขยะ และฟังก์ชันความปลอดภัยระดับล่าง ผู้ควบคุมนำทางหุ่นยนต์ด้วย Joystick เพื่อให้เหมาะกับข้อจำกัดด้านเวลา ส่วนระบบภาพทำงานอัตโนมัติเมื่อเข้าสู่ตำแหน่งเป้าหมาย")
add_body(doc, "การประเมินจะดำเนินการในสนามพื้นราบขนาด 100 × 250 เซนติเมตร ภายในเวลา 180 วินาทีต่อรอบ โดยมีขยะขนาดประมาณ 5 × 5 × 5 มิลลิเมตร จำนวน 30 ชิ้น มิเตอร์น้ำ 3 จุด และมิเตอร์ไฟฟ้า 1 จุด เกณฑ์ประเมินครอบคลุมความแม่นยำของการตรวจจับ ความถูกต้องแบบอ่านค่าครบทั้งชุดของระบบ OCR อัตราเก็บขยะสำเร็จ เวลาตอบสนองของระบบควบคุม อัตราเฟรมของการประมวลผล และอัตราสำเร็จของภารกิจทั้งหมด การทดลองจะใช้ข้อมูลทดสอบที่แยกจากข้อมูลฝึกและทำซ้ำอย่างน้อย 15 รอบ เพื่อให้ผลสะท้อนความสามารถของต้นแบบมากกว่าความสำเร็จเฉพาะครั้ง")
add_body(doc, "ผลลัพธ์ที่คาดหวังคือได้ต้นแบบที่แสดงความเป็นไปได้ของการรวมงานทางกายภาพและงานเก็บข้อมูลไว้บนแพลตฟอร์มเดียว พร้อมข้อมูลเชิงปริมาณสำหรับตัดสินใจว่าระบบควรได้รับการพัฒนาต่อในด้านใด โครงการนี้เป็นการพิสูจน์แนวคิดในสภาพแวดล้อมควบคุม จึงยังไม่อ้างว่าสามารถทดแทนแรงงานหรือใช้จัดทำใบแจ้งหนี้จริงได้โดยไม่ผ่านการทวนสอบจากผู้ปฏิบัติงาน")
p = doc.add_paragraph(style="Body Thai")
set_paragraph_spacing(p, before=5, after=10)
add_text(p, "คำสำคัญ  ", bold=True, size=11)
add_text(p, "หุ่นยนต์เคลื่อนที่อเนกประสงค์ การตรวจจับขยะ การอ่านค่ามิเตอร์อัตโนมัติ การประมวลผลภาพ OCR Raspberry Pi 5 ESP32", size=11)

add_heading(doc, "สรุปสาระสำคัญของข้อเสนอ", 1)
key_rows = [
    ("ปัญหาที่แก้", "งานเก็บขยะและจดค่ามิเตอร์เป็นงานซ้ำที่ใช้เวลาและมีโอกาสบันทึกผิด"),
    ("แนวทาง", "ใช้หุ่นยนต์กึ่งอัตโนมัติที่แยกงานประมวลผลภาพออกจากงานควบคุมมอเตอร์"),
    ("สิ่งที่ต้องพิสูจน์", "ระบบตรวจจับ เก็บ อ่านค่า และตอบสนองได้ตามเกณฑ์ภายใน 180 วินาที"),
    ("ขอบเขตการอ้างผล", "ต้นแบบในสนามจำลองและมิเตอร์ชนิดแสดงผลเป็นตัวเลข ไม่ครอบคลุมการใช้งานอาคารจริงเต็มรูปแบบ"),
]
add_table(doc, ["ประเด็น", "ข้อเสนอ"], key_rows, widths=[4.0, 11.5], font_size=10)

add_heading(doc, "1 ที่มาและความสำคัญ", 1)
add_body(doc, "ผู้ประกอบการหอพักและอพาร์ตเมนต์ต้องดูแลความสะอาดของพื้นที่ส่วนกลางและบันทึกค่ามิเตอร์ของแต่ละห้องเป็นประจำ งานทั้งสองประเภทมีลักษณะซ้ำ ใช้เวลา และเกิดความคลาดเคลื่อนได้หากอ่านหรือบันทึกตัวเลขผิด อย่างไรก็ตาม การนำระบบอัตโนมัติมาใช้ต้องพิจารณาต้นทุน ความซับซ้อนในการบำรุงรักษา และความเหมาะสมกับพื้นที่จริง ไม่ใช่พิจารณาเพียงความสามารถทางเทคนิค")
add_body(doc, "โครงการนี้จึงมุ่งสร้างต้นแบบขนาดเล็กเพื่อศึกษาความเป็นไปได้ก่อนการนำไปใช้จริง หุ่นยนต์จะรวมภารกิจเก็บขยะขนาดเล็กกับการอ่านค่ามิเตอร์ไว้บนแพลตฟอร์มเดียว และใช้การควบคุมกึ่งอัตโนมัติเพื่อลดภาระของระบบนำทางในช่วงต้นของการพัฒนา แนวทางดังกล่าวทำให้ทีมสามารถเน้นการทดสอบส่วนที่เป็นสาระสำคัญ ได้แก่ การรับรู้ด้วยภาพ กลไกเก็บขยะ การบันทึกข้อมูล และการสื่อสารระหว่างหน่วยประมวลผล")
add_body(doc, "ความสำเร็จของโครงการจะพิจารณาจากข้อมูลที่วัดได้ ไม่ใช่จากการสาธิตเพียงครั้งเดียว ผลการทดลองต้องแสดงทั้งกรณีที่ทำได้และกรณีที่ล้มเหลว เพื่อระบุข้อจำกัดของต้นแบบอย่างตรงไปตรงมาและใช้วางแผนการพัฒนารุ่นถัดไป")

add_heading(doc, "2 ปัญหาวิจัยและช่องว่างของงาน", 1)
add_body(doc, "งานวิจัยด้านการตรวจจับขยะและการอ่านค่ามิเตอร์แสดงให้เห็นว่าแต่ละภารกิจสามารถใช้การประมวลผลภาพช่วยลดงานด้วยคนได้ แต่ทั้งสองภารกิจมีความท้าทายต่างกัน ขยะขนาดเล็กกินพื้นที่เพียงไม่กี่พิกเซลเมื่อกล้องอยู่สูงหรือหุ่นยนต์เคลื่อนที่เร็ว ส่วนการอ่านมิเตอร์ไวต่อมุมกล้อง แสงสะท้อน ฝุ่น และตัวเลขที่อยู่ระหว่างการเปลี่ยนค่า ระบบที่รวมสองภารกิจจึงต้องจัดสรรทรัพยากรประมวลผลและเวลาอย่างระมัดระวัง")
add_body(doc, "ต้นฉบับเดิมระบุสถาปัตยกรรม Raspberry Pi 5 และ ESP32 แต่ยังไม่กำหนดวิธีวัดความแม่นยำ ความหน่วง เงื่อนไขการทดลอง และเกณฑ์ผ่าน โครงการฉบับนี้เติมรายละเอียดดังกล่าวและจำกัดขอบเขตให้เหมาะกับโครงงานชั้นปีที่ 3 โดยไม่รวมระบบนำทางอัตโนมัติเต็มรูปแบบ การทำแผนที่ SLAM และการเชื่อมต่อระบบคิดค่าใช้จ่ายจริง")

add_heading(doc, "3 วัตถุประสงค์", 1)
objectives = [
    "ออกแบบและสร้างหุ่นยนต์เคลื่อนที่ต้นแบบหนึ่งชุดที่ควบคุมด้วย Joystick และรองรับกลไกเก็บขยะขนาดเล็ก",
    "พัฒนาระบบตรวจจับขยะและระบบอ่านค่ามิเตอร์ชนิดแสดงผลเป็นตัวเลขด้วยการประมวลผลภาพและแบบจำลองปัญญาประดิษฐ์",
    "ออกแบบการสื่อสารระหว่าง Raspberry Pi 5 และ ESP32 ให้มีการยืนยันสถานะ การตรวจจับการขาดการเชื่อมต่อ และการหยุดระบบอย่างปลอดภัย",
    "ประเมินความแม่นยำ ความเร็ว ความหน่วง อัตราเก็บขยะ และอัตราสำเร็จของภารกิจด้วยวิธีทดลองที่ทำซ้ำได้",
    "วิเคราะห์ข้อจำกัด ต้นทุน และความเสี่ยง เพื่อเสนอแนวทางพัฒนาต้นแบบรุ่นถัดไปสำหรับการทดสอบในอาคารจริง",
]
for i, item in enumerate(objectives, 1):
    add_numbered_item(doc, f"3.{i}", item)

add_heading(doc, "4 คำถามวิจัยและสมมติฐาน", 1)
questions = [
    ("RQ1", "ระบบภาพสามารถตรวจจับขยะขนาดประมาณ 5 × 5 × 5 มิลลิเมตรภายใต้พื้นหลังและแสงที่กำหนดได้แม่นยำเพียงใด"),
    ("RQ2", "ระบบสามารถอ่านค่ามิเตอร์น้ำและมิเตอร์ไฟฟ้าได้ถูกต้องทั้งชุดภายใต้มุมและระยะใช้งานที่กำหนดหรือไม่"),
    ("RQ3", "สถาปัตยกรรมแยกการประมวลผลระหว่าง Raspberry Pi 5 และ ESP32 ตอบสนองต่อคำสั่งควบคุมได้ตามเกณฑ์ความหน่วงหรือไม่"),
    ("RQ4", "ระบบรวมสามารถเก็บขยะตามเป้าหมายและบันทึกค่ามิเตอร์ครบภายใน 180 วินาทีได้สม่ำเสมอเพียงใด"),
]
add_table(doc, ["รหัส", "คำถามวิจัย"], questions, widths=[2.0, 13.5], aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT], font_size=10)

hypotheses = [
    ("H1", "แบบจำลองตรวจจับขยะบนชุดทดสอบที่แยกจากชุดฝึกมี Precision และ Recall ไม่น้อยกว่า 0.85 ที่ค่า confidence threshold ซึ่งกำหนดไว้ก่อนการทดสอบขั้นสุดท้าย"),
    ("H2", "ระบบอ่านมิเตอร์มี Exact reading accuracy ไม่น้อยกว่าร้อยละ 90 จากความพยายามอ่านทั้งหมด และไม่น้อยกว่าร้อยละ 85 สำหรับมิเตอร์แต่ละประเภท"),
    ("H3", "เวลาตั้งแต่ ESP32 รับคำสั่งจนส่งสถานะยืนยันมีค่าเปอร์เซ็นไทล์ที่ 95 ไม่เกิน 100 มิลลิวินาทีในการทดสอบอย่างน้อย 1,000 คำสั่ง"),
    ("H4", "อย่างน้อย 11 จาก 15 รอบทดลองสามารถเก็บขยะได้ไม่น้อยกว่า 24 จาก 30 ชิ้น อ่านมิเตอร์ครบ 4 จุดอย่างถูกต้อง และเสร็จภายใน 180 วินาที"),
]
add_table(doc, ["รหัส", "สมมติฐานที่ตรวจสอบได้"], hypotheses, widths=[2.0, 13.5], aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT], font_size=9.8)

add_heading(doc, "5 ขอบเขตและข้อจำกัด", 1)
scope_items = [
    "พัฒนาหุ่นยนต์ต้นแบบ 1 ชุดสำหรับพื้นเรียบในอาคาร และทดสอบในสนามจำลองขนาด 100 × 250 เซนติเมตร",
    "ใช้ขยะจำลองแห้งที่ไม่เป็นอันตราย ขนาดประมาณ 5 × 5 × 5 มิลลิเมตร จำนวน 30 ชิ้น โดยกำหนดชนิด สี และน้ำหนักให้คงที่ก่อนการทดลองขั้นสุดท้าย",
    "ทดสอบกับมิเตอร์น้ำ 3 จุดและมิเตอร์ไฟฟ้า 1 จุดที่แสดงค่าเป็นตัวเลขอารบิก ไม่ครอบคลุมหน้าปัดเข็มหรือการอ่านหน่วยย่อยที่ไม่ใช่ตัวเลข",
    "ผู้ควบคุมรับผิดชอบการนำทางด้วย Joystick ส่วนระบบตรวจจับ การจัดแนวระยะสั้น การสั่งกลไกเก็บ และการอ่านค่ามิเตอร์ทำงานอัตโนมัติหรือกึ่งอัตโนมัติตามสถานะของระบบ",
    "ข้อมูลมิเตอร์ใช้เพื่อประเมินความถูกต้องเท่านั้น ยังไม่เชื่อมต่อฐานข้อมูลผู้เช่าหรือระบบออกใบแจ้งหนี้",
    "ไม่ประเมินบันได พื้นต่างระดับ ของเหลว ฝุ่นละเอียด วัตถุมีคม พื้นที่เปียก หรือการทำงานร่วมกับคนในพื้นที่จริง",
]
for item in scope_items:
    add_bullet(doc, item)

add_heading(doc, "6 การทบทวนวรรณกรรม", 1)
add_heading(doc, "6.1 การตรวจจับและเก็บขยะ", 2)
add_body(doc, "ชุดข้อมูล TACO รวบรวมภาพขยะในสภาพแวดล้อมจริง 1,500 ภาพและคำกำกับ 4,784 รายการ งานดังกล่าวชี้ว่าการตรวจจับขยะเป็นปัญหาที่มีความหลากหลายสูงและต้องใช้ข้อมูลจากสภาพแวดล้อมเป้าหมายเพิ่มเติมก่อนใช้งานจริง (Proença & Simões, 2020) สำหรับโครงการนี้ ขนาดเป้าหมายเล็กกว่าขยะทั่วไปอย่างมาก จึงต้องเก็บภาพในสนามจำลองโดยตรงและประเมินผลบนข้อมูลที่มาจากคนละรอบการถ่ายกับชุดฝึก")
add_body(doc, "Páez-Ubieta และคณะเสนอระบบหุ่นยนต์ที่ใช้ภาพและการสัมผัสเพื่อหยิบขยะกลางแจ้ง และรายงานผลแยกระหว่างการตรวจจับกับการหยิบสำเร็จ (Páez-Ubieta et al., 2024) วิธีรายงานแบบแยกขั้นตอนมีความสำคัญต่อโครงการนี้ เพราะการตรวจจับถูกไม่รับประกันว่ากลไกจะเก็บขยะสำเร็จ จึงต้องบันทึกผลทั้งสองส่วนแยกกัน")

add_heading(doc, "6.2 การอ่านค่ามิเตอร์จากภาพ", 2)
add_body(doc, "Laroca และคณะพัฒนากระบวนการสองขั้นที่ตรวจหาช่องตัวเลขก่อนจำแนกค่ามิเตอร์ และเผยแพร่ชุดข้อมูล UFPR AMR จำนวน 2,000 ภาพ พร้อมประเมินสมดุลระหว่างความเร็วและความแม่นยำ (Laroca et al., 2019) แนวคิดนี้เหมาะกับต้นแบบที่มีทรัพยากรจำกัด เพราะสามารถแยกการค้นหาบริเวณมิเตอร์ออกจากการอ่านตัวเลข")
add_body(doc, "Hong และคณะรายงานว่าการอ่านมิเตอร์น้ำจากภาพได้รับผลกระทบจากแสง ความละเอียด พื้นหลัง มุมหมุน และฝุ่น จึงออกแบบขั้นตอนตรวจหามิเตอร์ ปรับแนว และอ่านค่าแยกกัน (Hong et al., 2021) โครงการนี้จึงไม่ใช้ OCR กับภาพเต็มโดยตรง แต่กำหนดให้ตรวจหาบริเวณแสดงผล แก้ความเอียง ปรับภาพ และตรวจสอบความเชื่อมั่นก่อนบันทึกผล")

add_heading(doc, "6.3 สถาปัตยกรรมประมวลผลแบบแยกส่วน", 2)
add_body(doc, "Raspberry Pi 5 ใช้หน่วยประมวลผล Arm Cortex A76 แบบสี่แกนที่ความถี่ 2.4 GHz และมีช่องเชื่อมต่อกล้องกับอุปกรณ์ภายนอก จึงเหมาะกับการทดลองงานประมวลผลภาพระดับต้นแบบ ขณะที่ ESP32 รองรับไมโครโพรเซสเซอร์สูงสุด 240 MHz และมี UART SPI และ I2C สำหรับเชื่อมต่ออุปกรณ์ควบคุม (Raspberry Pi Ltd, n.d.; Espressif Systems, n.d.) การแยกหน้าที่ช่วยให้วงจรควบคุมมอเตอร์และระบบหยุดฉุกเฉินไม่ต้องรอการประมวลผลภาพ แต่ประสิทธิภาพจริงยังต้องยืนยันด้วยการวัดบนซอฟต์แวร์และอุปกรณ์ที่ติดตั้ง")

add_heading(doc, "6.4 ช่องว่างที่โครงการนี้ตอบ", 2)
add_body(doc, "งานที่เกี่ยวข้องยืนยันความเป็นไปได้ขององค์ประกอบแต่ละส่วน แต่ไม่ได้ยืนยันว่าการตรวจจับขยะขนาด 5 มิลลิเมตร การเก็บขยะ และการอ่านมิเตอร์สี่จุดจะสำเร็จพร้อมกันในสนามขนาดเล็กภายใน 180 วินาที โครงการนี้จึงเน้นการบูรณาการและการประเมินระบบรวม โดยกำหนดเกณฑ์ผ่านล่วงหน้าและรายงานความล้มเหลวเป็นข้อมูลสำหรับปรับปรุงต้นแบบ")

add_heading(doc, "7 กรอบแนวคิดและสถาปัตยกรรมระบบ", 1)
make_architecture_diagram(ARCH_PATH)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.keep_with_next = True
architecture_shape = p.add_run().add_picture(str(ARCH_PATH), width=Cm(16.2))
architecture_shape._inline.docPr.set("name", "สถาปัตยกรรมระบบหุ่นยนต์")
architecture_shape._inline.docPr.set("descr", "แผนภาพแสดงกล้องและ Joystick ส่งข้อมูลไปยัง Raspberry Pi 5 และ ESP32 เพื่อประมวลผลภาพ ควบคุมมอเตอร์ กลไกเก็บขยะ และบันทึกผล โดยมี heartbeat สำหรับหยุดระบบเมื่อขาดการเชื่อมต่อ")
add_caption(doc, "รูปที่ 1 สถาปัตยกรรมระบบที่เสนอ โดยแยกการรับรู้และบันทึกข้อมูลออกจากการควบคุมอุปกรณ์ระดับล่าง")

framework_rows = [
    ("ข้อมูลนำเข้า", "ภาพจากกล้อง คำสั่ง Joystick สถานะเซนเซอร์ และสถานะแบตเตอรี่"),
    ("การประมวลผลระดับสูง", "ตรวจจับขยะ ตรวจหาช่องมิเตอร์ ปรับภาพ OCR ตรวจสอบความเชื่อมั่น และบันทึกหลักฐาน"),
    ("การควบคุมระดับล่าง", "ควบคุมความเร็วมอเตอร์ กลไกเก็บขยะ watchdog bumper และการหยุดเมื่อขาดสัญญาณ"),
    ("ผลลัพธ์", "จำนวนขยะที่เก็บได้ ค่ามิเตอร์พร้อมภาพหลักฐาน เวลาในแต่ละสถานะ และบันทึกข้อผิดพลาด"),
    ("การประเมิน", "ความแม่นยำ อัตราสำเร็จ ความหน่วง อัตราเฟรม เวลาเสร็จภารกิจ และเหตุการณ์ด้านความปลอดภัย"),
]
add_table(doc, ["องค์ประกอบ", "รายละเอียด"], framework_rows, widths=[4.0, 11.5], font_size=9.8)

add_heading(doc, "8 การออกแบบระบบ", 1)
add_heading(doc, "8.1 โครงสร้างกลและระบบขับเคลื่อน", 2)
add_body(doc, "ใช้ฐานขับเคลื่อนแบบ differential drive เพื่อควบคุมทิศทางด้วยความเร็วล้อซ้ายและขวา โครงสร้างต้องวางแบตเตอรี่ไว้ต่ำเพื่อลดจุดศูนย์ถ่วง มีกันชนหรือสวิตช์สัมผัสด้านหน้า และมีพื้นที่สำหรับกล้องกับชุดเก็บขยะ การเลือกกลไกเก็บขยะจะตัดสินจากการทดสอบต้นแบบย่อยระหว่างชุดแปรงหมุนป้อนเข้าถังกับชุดดูดขนาดเล็ก โดยใช้เกณฑ์อัตราเก็บสำเร็จ การใช้พลังงาน การติดขัด และน้ำหนักรวม จากนั้นตรึงแบบก่อนเริ่มการทดลองระบบรวม")

add_heading(doc, "8.2 ระบบไฟฟ้าและความปลอดภัย", 2)
add_body(doc, "แยกแหล่งจ่ายมอเตอร์ออกจากรางจ่ายไฟ 5 โวลต์ของ Raspberry Pi 5 โดยใช้ตัวแปลงแรงดันที่รองรับกระแสสูงสุดพร้อมส่วนเผื่อ ติดตั้งฟิวส์ สวิตช์หลัก และปุ่มหยุดฉุกเฉินที่ตัดกำลังของชุดขับเคลื่อนและกลไกเก็บขยะ ESP32 ต้องหยุดมอเตอร์เมื่อไม่ได้รับ heartbeat หรือคำสั่งที่ถูกต้องภายใน 500 มิลลิวินาที และต้องเริ่มระบบในสถานะหยุดเสมอ")

add_heading(doc, "8.3 ระบบประมวลผลและการสื่อสาร", 2)
add_body(doc, "Raspberry Pi 5 รับภาพ ประมวลผลแบบจำลอง จัดการสถานะภารกิจ และบันทึกไฟล์ ส่วน ESP32 อ่าน Joystick สั่งมอเตอร์ และตรวจเซนเซอร์ด้านความปลอดภัย การสื่อสารหลักใช้ USB Serial หรือ UART ที่กำหนดรูปแบบแพ็กเก็ตชัดเจน ประกอบด้วยส่วนเริ่มต้น ชนิดข้อความ ลำดับข้อความ ความยาวข้อมูล payload และ checksum หรือ CRC ทุกคำสั่งสำคัญต้องมีเลขลำดับและสถานะยืนยันเพื่อให้วัดความหน่วงและตรวจจับข้อความสูญหายได้")

add_heading(doc, "8.4 ระบบตรวจจับขยะ", 2)
add_body(doc, "ระบบจะเปรียบเทียบแบบจำลองตรวจจับน้ำหนักเบาอย่างน้อยสองแบบภายใต้ความละเอียดภาพเดียวกัน แล้วเลือกแบบที่ให้สมดุลระหว่าง Recall และความเร็วบน Raspberry Pi 5 การฝึกใช้ transfer learning และเพิ่มข้อมูลเฉพาะที่จำเป็น เช่น การเปลี่ยนความสว่าง ความเบลอ และมุมมอง โดยไม่เพิ่มการแปลงที่ทำให้ขนาดหรือรูปร่างของเป้าหมายผิดจากการใช้งานจริง")

add_heading(doc, "8.5 ระบบอ่านค่ามิเตอร์", 2)
add_body(doc, "กระบวนการอ่านมิเตอร์แบ่งเป็น 5 ขั้น ได้แก่ ตรวจหาตำแหน่งมิเตอร์ ตรวจหาช่องแสดงตัวเลข แก้ perspective และปรับคุณภาพภาพ อ่านตัวเลข และตรวจสอบผลตามรูปแบบที่อนุญาต ระบบบันทึกค่าก็ต่อเมื่อความเชื่อมั่นผ่านเกณฑ์และผลจากหลายเฟรมสอดคล้องกัน หากไม่ผ่าน ระบบจะแจ้งให้ผู้ควบคุมปรับตำแหน่งและถ่ายซ้ำ ไม่บันทึกค่าที่มีความเชื่อมั่นต่ำเป็นค่าจริง")

add_heading(doc, "8.6 ลำดับสถานะการทำงาน", 2)
state_rows = [
    ("IDLE", "รอคำสั่ง ตรวจการเชื่อมต่อ และยืนยันว่ามอเตอร์หยุด"),
    ("MANUAL NAVIGATION", "ผู้ควบคุมเคลื่อนหุ่นยนต์เข้าสู่บริเวณเป้าหมาย"),
    ("TARGET ALIGN", "ระบบภาพระบุเป้าหมายและแนะนำหรือปรับแนวระยะสั้น"),
    ("COLLECT", "ESP32 สั่งกลไกเก็บขยะและบันทึกผลสำเร็จหรือติดขัด"),
    ("METER CAPTURE", "หยุดรถ ถ่ายหลายเฟรม ปรับภาพ อ่านค่า และตรวจความสอดคล้อง"),
    ("VERIFY AND LOG", "บันทึกค่า เวลา ความเชื่อมั่น และภาพหลักฐาน"),
    ("FAULT", "หยุด actuator เมื่อ heartbeat ขาด เซนเซอร์ผิดปกติ หรือกดหยุดฉุกเฉิน"),
    ("COMPLETE", "สิ้นสุดภารกิจและสรุปผลรอบทดลอง"),
]
add_table(doc, ["สถานะ", "การทำงาน"], state_rows, widths=[4.2, 11.3], font_size=9.5)

add_heading(doc, "9 วิธีดำเนินการ", 1)
methods = [
    ("ระยะที่ 1 กำหนดความต้องการ", "ยืนยันชนิดขยะ มิเตอร์ ระยะกล้อง ความเร็วสูงสุด รูปแบบการเก็บข้อมูล และเกณฑ์ความปลอดภัย จัดทำแบบร่างระบบและรายการอุปกรณ์"),
    ("ระยะที่ 2 สร้างต้นแบบย่อย", "ทดสอบฐานขับเคลื่อน วงจรจ่ายไฟ กลไกเก็บขยะ กล้อง และการสื่อสาร Pi ESP32 แยกกันก่อนประกอบ"),
    ("ระยะที่ 3 จัดทำชุดข้อมูล", "ถ่ายภาพขยะและมิเตอร์ในหลายตำแหน่ง ระยะ มุม และสภาพแสง กำกับข้อมูล ตรวจคุณภาพ และแบ่งชุดข้อมูลตามรอบการถ่าย"),
    ("ระยะที่ 4 พัฒนาแบบจำลอง", "ฝึกและเปรียบเทียบแบบจำลอง ตรวจสอบ error cases กำหนด confidence threshold และแปลงโมเดลให้เหมาะกับการทำงานบนอุปกรณ์"),
    ("ระยะที่ 5 บูรณาการ", "เชื่อม state machine การสื่อสาร กลไก และระบบบันทึกข้อมูล ทดสอบ timeout และการหยุดฉุกเฉิน"),
    ("ระยะที่ 6 ทดลองนำร่อง", "ทำ pilot run เพื่อแก้ปัญหาขั้นตอนและยืนยันว่าเครื่องมือวัดทำงาน โดยไม่ใช้ข้อมูลนำร่องเปลี่ยนเกณฑ์หลังเห็นผลการทดสอบจริง"),
    ("ระยะที่ 7 ประเมินขั้นสุดท้าย", "ตรึงฮาร์ดแวร์ ซอฟต์แวร์ แบบจำลอง และ protocol จากนั้นทดลองอย่างน้อย 15 รอบ วิเคราะห์ผล และจัดทำรายงาน"),
]
add_table(doc, ["ระยะ", "กิจกรรม"], methods, widths=[4.2, 11.3], font_size=9.5)

add_heading(doc, "9.1 การจัดทำและแบ่งชุดข้อมูล", 2)
data_rows = [
    ("ภาพขยะ", "ไม่น้อยกว่า 1,200 เฟรมที่มีคำกำกับ bounding box ครอบคลุมพื้นหลังอย่างน้อย 4 แบบ แสงอย่างน้อย 3 สภาพ และหลายตำแหน่งในเฟรม"),
    ("ภาพมิเตอร์", "ไม่น้อยกว่า 800 ภาพ แบ่งเป็นมิเตอร์น้ำและไฟฟ้า ครอบคลุมระยะ 20 ถึง 60 เซนติเมตร มุมเอียง และแสงสะท้อนที่พบในสนาม"),
    ("การแบ่งข้อมูล", "แบ่ง train validation test ประมาณ 70 15 15 โดยแยกตามรอบหรือวิดีโอที่ถ่าย ไม่สุ่มเฟรมติดกันข้ามชุด เพื่อลดข้อมูลรั่วไหล"),
    ("ข้อมูลตัวเลข", "หากค่ามิเตอร์จริงเปลี่ยนไม่เพียงพอ ให้ใช้ภาพสังเคราะห์หรือแผ่นตัวเลขเพื่อฝึกเบื้องต้น แต่ต้องประเมินขั้นสุดท้ายด้วยภาพจากมิเตอร์จริงที่ไม่อยู่ในชุดฝึก"),
]
add_table(doc, ["รายการ", "ข้อกำหนด"], data_rows, widths=[4.0, 11.5], font_size=9.5)

add_heading(doc, "9.2 การควบคุมคุณภาพข้อมูล", 2)
for item in [
    "กำหนดคู่มือการทำ annotation และตรวจทานตัวอย่างอย่างน้อยร้อยละ 10 โดยสมาชิกอีกคน",
    "บันทึก metadata ที่จำเป็น ได้แก่ รอบการถ่าย ประเภทพื้น สภาพแสง ระยะ และชนิดมิเตอร์",
    "เก็บชุดทดสอบไว้จนกว่าจะตรึงแบบจำลองและ confidence threshold เพื่อป้องกันการปรับโมเดลตามข้อมูลทดสอบ",
    "ตรวจภาพซ้ำ ภาพเบลอ และป้ายกำกับผิดก่อนเริ่มการฝึก",
]:
    add_bullet(doc, item)

add_heading(doc, "10 แผนการทดลองและการประเมิน", 1)
add_heading(doc, "10.1 การทดสอบระดับโมดูล", 2)
module_rows = [
    ("ตรวจจับขยะ", "ชุดทดสอบที่กันไว้", "Precision Recall mAP50 และเวลา inference ต่อเฟรม"),
    ("OCR มิเตอร์", "ภาพมิเตอร์ที่กันไว้", "Exact reading accuracy Character accuracy และอัตราปฏิเสธผลความเชื่อมั่นต่ำ"),
    ("การสื่อสาร", "คำสั่งอย่างน้อย 1,000 ครั้ง", "Median P95 packet loss checksum error และ timeout response"),
    ("กลไกเก็บ", "ขยะ 30 ชิ้นต่อรอบอย่างน้อย 10 รอบ", "Collection success rate จำนวนครั้งติดขัด และเวลาต่อชิ้น"),
    ("พลังงาน", "ทำงานต่อเนื่องภายใต้โหลดจริง", "ระยะเวลาทำงาน แรงดันต่ำสุด และเหตุการณ์ brownout"),
]
add_table(doc, ["โมดูล", "วิธีทดสอบ", "ตัวชี้วัด"], module_rows, widths=[3.2, 5.2, 7.1], font_size=9.2)

add_heading(doc, "10.2 การทดสอบระบบรวม", 2)
add_body(doc, "จัดวางขยะ 30 ชิ้นแบบสุ่มจากชุดตำแหน่งที่เตรียมไว้ และสลับลำดับชุดตำแหน่งในแต่ละรอบ ตำแหน่งมิเตอร์คงที่ตามแบบสนามเพื่อให้เปรียบเทียบรอบได้ ผู้ควบคุมคนเดิมใช้เวลาฝึกตาม protocol ก่อนเก็บข้อมูลจริง และไม่เปลี่ยนผู้ควบคุมระหว่างชุดทดลองหากไม่วิเคราะห์ผลของผู้ควบคุมเป็นปัจจัย")
add_body(doc, "ทำการทดลองขั้นสุดท้ายอย่างน้อย 15 รอบ แต่ละรอบจำกัดเวลา 180 วินาที บันทึกวิดีโอ ภาพจากกล้อง log คำสั่ง เวลาในแต่ละสถานะ จำนวนขยะที่เก็บได้ ค่ามิเตอร์ที่ระบบอ่าน และค่าจริงที่ผู้ประเมินบันทึกแยกไว้ หากระบบขัดข้องต้องนับเป็นรอบทดลองและระบุสาเหตุ ไม่ยกเลิกรอบโดยไม่มีเกณฑ์ที่กำหนดไว้ล่วงหน้า")

add_heading(doc, "10.3 ตัวชี้วัดและเกณฑ์ยอมรับ", 2)
criteria_rows = [
    ("การตรวจจับขยะ", "Precision ≥ 0.85 และ Recall ≥ 0.85", "ชุดทดสอบที่แยกจากชุดฝึก"),
    ("ความเร็วระบบภาพ", "ค่ามัธยฐาน ≥ 8 เฟรมต่อวินาที", "วัดบน Raspberry Pi 5 ที่ความละเอียดใช้งานจริง"),
    ("การเก็บขยะ", "ค่ามัธยฐานไม่น้อยกว่า 24 จาก 30 ชิ้น", "รายงานการติดขัดและตรวจจับแล้วเก็บไม่สำเร็จแยกกัน"),
    ("การอ่านมิเตอร์", "Exact reading accuracy รวม ≥ 90% และแต่ละประเภท ≥ 85%", "อย่างน้อย 60 ความพยายามอ่านจาก 15 รอบ"),
    ("ความหน่วงควบคุม", "P95 ≤ 100 มิลลิวินาที", "ตั้งแต่รับคำสั่งถึงส่งสถานะยืนยัน"),
    ("การหยุดเมื่อขาดสัญญาณ", "หยุด actuator ภายใน 500 มิลลิวินาที", "ทดสอบตัด heartbeat อย่างน้อย 20 ครั้ง"),
    ("ภารกิจระบบรวม", "สำเร็จอย่างน้อย 11 จาก 15 รอบ", "เก็บ ≥ 24 ชิ้น อ่านครบ 4 จุดถูกต้อง และเสร็จ ≤ 180 วินาที"),
]
add_table(doc, ["ตัวชี้วัด", "เกณฑ์ยอมรับ", "เงื่อนไข"], criteria_rows, widths=[3.7, 4.5, 7.3], font_size=9.1)
p = doc.add_paragraph(style="Body Thai")
set_paragraph_spacing(p, before=2, after=8)
add_text(p, "หมายเหตุ  ", bold=True, size=10, color=NAVY)
add_text(p, "เกณฑ์ข้างต้นเป็นเป้าหมายการออกแบบสำหรับต้นแบบ ไม่ใช่ผลการทดลอง และต้องตรึงก่อนเริ่มการประเมินขั้นสุดท้าย", size=10, color=MID_GRAY)

add_heading(doc, "10.4 การวิเคราะห์ข้อมูล", 2)
for item in [
    "รายงานจำนวน ค่าเฉลี่ย ค่ามัธยฐาน ส่วนเบี่ยงเบนมาตรฐาน และช่วงค่าตามความเหมาะสม โดยใช้ค่ามัธยฐานกับข้อมูลเวลาที่มี outlier",
    "รายงานช่วงความเชื่อมั่นร้อยละ 95 แบบ Wilson สำหรับสัดส่วน เช่น อัตราอ่านถูกและอัตราสำเร็จของภารกิจ",
    "แยกผลตามประเภทมิเตอร์ สภาพแสง และพื้นหลัง เพื่อระบุเงื่อนไขที่ทำให้ประสิทธิภาพลดลง",
    "จัดหมวดความล้มเหลวเป็นตรวจไม่พบ ระบุตำแหน่งผิด กลไกพลาด OCR ผิด การสื่อสารล้มเหลว และหมดเวลา",
    "ไม่ตัดข้อมูลรอบที่ล้มเหลวออกจากผลรวม เว้นแต่มีหลักฐานว่าเครื่องมือวัดภายนอกเสียและมีเกณฑ์ตัดข้อมูลกำหนดไว้ก่อน",
]:
    add_bullet(doc, item)

add_heading(doc, "11 แผนการดำเนินงาน 16 สัปดาห์", 1)
timeline_rows = [
    ("1 ถึง 2", "ยืนยันขอบเขต เกณฑ์ความปลอดภัย แบบสถาปัตยกรรม และรายการอุปกรณ์", "ข้อกำหนดระบบและแบบร่างที่อนุมัติ"),
    ("3 ถึง 4", "สร้างฐานขับเคลื่อน วงจรจ่ายไฟ และทดสอบกลไกเก็บขยะสองทางเลือก", "ต้นแบบกลและผลเลือกกลไก"),
    ("5 ถึง 6", "ประกอบกล้อง ESP32 ระบบสื่อสาร และเก็บข้อมูลรอบแรก", "ระบบควบคุมพื้นฐานและชุดข้อมูลฉบับที่ 1"),
    ("7 ถึง 8", "กำกับข้อมูล ฝึกแบบจำลองตรวจจับและ OCR เปรียบเทียบความเร็ว", "แบบจำลองผู้สมัครและผล validation"),
    ("9 ถึง 10", "พัฒนา state machine watchdog ระบบบันทึก และรวมกลไก", "ต้นแบบระบบรวมรุ่นแรก"),
    ("11 ถึง 12", "ทดสอบระดับโมดูล ปรับกล้อง กลไก และแก้ความเสถียรของพลังงาน", "รายงานผลโมดูลและรายการแก้ไข"),
    ("13", "ทดลองนำร่องและตรึง protocol เกณฑ์ แบบจำลอง และซอฟต์แวร์", "แผนทดสอบฉบับตรึง"),
    ("14 ถึง 15", "ทดลองขั้นสุดท้ายอย่างน้อย 15 รอบและตรวจความครบถ้วนของข้อมูล", "ชุดผลทดลองและบันทึกความล้มเหลว"),
    ("16", "วิเคราะห์ผล จัดทำรายงาน คู่มือ และสาธิต", "รายงานฉบับสมบูรณ์และต้นแบบพร้อมสาธิต"),
]
add_table(doc, ["สัปดาห์", "กิจกรรม", "ผลส่งมอบ"], timeline_rows, widths=[2.4, 7.2, 5.9], font_size=9.1)

add_heading(doc, "12 งบประมาณโดยประมาณ", 1)
budget_rows = [
    ("1", "Raspberry Pi 5 รุ่นหน่วยความจำ 8 GB", "1", "4,200", "4,200"),
    ("2", "อะแดปเตอร์ 27 W และชุดระบายความร้อน", "1 ชุด", "900", "900"),
    ("3", "กล้องสำหรับ Raspberry Pi หรือ USB Camera", "1", "1,400", "1,400"),
    ("4", "microSD และอุปกรณ์จัดเก็บข้อมูล", "1 ชุด", "500", "500"),
    ("5", "ESP32 Development Board", "1", "350", "350"),
    ("6", "มอเตอร์เกียร์พร้อม encoder", "2", "600", "1,200"),
    ("7", "Motor driver และอุปกรณ์ป้องกัน", "1 ชุด", "600", "600"),
    ("8", "โครงรถ ล้อ และลูกล้ออิสระ", "1 ชุด", "1,500", "1,500"),
    ("9", "กลไกเก็บขยะ มอเตอร์ แปรงหรือชุดดูด และถังรับ", "1 ชุด", "1,500", "1,500"),
    ("10", "แบตเตอรี่ BMS ตัวแปลงแรงดัน ฟิวส์ และสวิตช์", "1 ชุด", "1,800", "1,800"),
    ("11", "เซนเซอร์ระยะ กันชน และเซนเซอร์สถานะ", "1 ชุด", "900", "900"),
    ("12", "Joystick และโมดูลสื่อสาร", "1 ชุด", "600", "600"),
    ("13", "ชิ้นส่วนพิมพ์สามมิติ อะคริลิก และงานประกอบ", "1 ชุด", "1,500", "1,500"),
    ("14", "สายไฟ คอนเนกเตอร์ น็อต และวัสดุสิ้นเปลือง", "1 ชุด", "800", "800"),
    ("", "รวมก่อนสำรอง", "", "", "17,750"),
    ("", "เงินสำรองประมาณร้อยละ 10", "", "", "1,775"),
    ("", "วงเงินโดยประมาณ", "", "", "19,525"),
]
add_table(doc, ["ลำดับ", "รายการ", "จำนวน", "ราคาต่อหน่วย", "รวม บาท"], budget_rows, widths=[1.3, 7.1, 1.8, 2.6, 2.7], aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.RIGHT], font_size=8.7)
p = doc.add_paragraph(style="Body Thai")
set_paragraph_spacing(p, after=8)
add_text(p, "หมายเหตุ  ", bold=True, size=10, color=NAVY)
add_text(p, "งบประมาณเป็นค่าประมาณสำหรับวางแผน ต้องขอใบเสนอราคาจริงก่อนจัดซื้อ และสามารถลดลงได้หากมีอุปกรณ์เดิมให้ใช้ซ้ำ", size=10, color=MID_GRAY)

add_heading(doc, "13 ความเสี่ยงและแนวทางลดความเสี่ยง", 1)
risk_rows = [
    ("ขยะมีขนาดเล็กเกินไปในภาพ", "สูง", "กำหนดความสูงกล้องและความเร็วรถ ทดสอบความละเอียดหลายค่า เพิ่มภาพระยะใกล้ และใช้พื้นหลังที่เป็นตัวแทนสนามจริง"),
    ("กลไกตรวจพบแต่เก็บไม่สำเร็จ", "สูง", "ทดสอบกลไกย่อยก่อนรวมระบบ เพิ่มช่องนำขยะ ตรวจการติดขัด และรายงาน detection กับ collection แยกกัน"),
    ("OCR ผิดจากแสงสะท้อนหรือมุมเอียง", "สูง", "หยุดรถก่อนถ่าย ใช้หลายเฟรม แก้ perspective ควบคุมแสง และปฏิเสธผลความเชื่อมั่นต่ำ"),
    ("ค่าเลขกลิ้งค้างระหว่างสองหลัก", "กลาง", "เก็บตัวอย่างกรณีเปลี่ยนค่า แสดงสถานะไม่แน่ใจ และให้ผู้ควบคุมถ่ายซ้ำแทนการเดาค่า"),
    ("Raspberry Pi เกิดความร้อนหรือทำงานช้า", "กลาง", "ใช้ active cooling วัดอุณหภูมิ ลดความละเอียดหรือปรับโมเดล และตรึงอัตราเฟรมเป้าหมายจากผล benchmark"),
    ("สัญญาณรบกวนจากมอเตอร์ทำให้รีเซต", "สูง", "แยกรางไฟ ใส่ decoupling ป้องกันแรงดันย้อน จัดสาย และทดสอบภายใต้โหลดสูงสุด"),
    ("การสื่อสารขาดหาย", "กลาง", "ใช้เลขลำดับ checksum heartbeat acknowledgement และ fail safe timeout"),
    ("งานล่าช้าจากการรวมระบบ", "สูง", "ทดสอบโมดูลคู่ขนาน ตรึง interface ตั้งแต่สัปดาห์ที่ 2 และสำรองสัปดาห์ 11 ถึง 12 สำหรับแก้ integration"),
]
add_table(doc, ["ความเสี่ยง", "ระดับ", "แนวทางลดความเสี่ยง"], risk_rows, widths=[4.2, 1.8, 9.5], aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT], font_size=9)

add_heading(doc, "14 ความปลอดภัย จริยธรรม และการจัดการข้อมูล", 1)
for item in [
    "ทดสอบในพื้นที่ปิดและกำหนดเขตปลอดคนขณะกลไกหมุน มีผู้ควบคุมที่เข้าถึงปุ่มหยุดฉุกเฉินตลอดเวลา",
    "ป้องกันขั้วแบตเตอรี่ ใช้ฟิวส์ตามกระแสที่ออกแบบ ไม่ชาร์จแบตเตอรี่โดยไม่มีผู้ดูแล และตรวจอุณหภูมิของมอเตอร์กับตัวแปลงแรงดัน",
    "หลีกเลี่ยงการบันทึกภาพบุคคล ป้ายห้อง หรือข้อมูลผู้เช่าจริง หากมีภาพบุคคลติดมาโดยไม่ตั้งใจต้องคัดออกหรือปกปิดก่อนใช้",
    "ข้อมูลค่ามิเตอร์ในการทดลองเป็นข้อมูลจำลองหรือข้อมูลที่ได้รับอนุญาต และไม่ใช้ตัดสินค่าใช้จ่ายจริง",
    "เก็บรุ่นซอฟต์แวร์ แบบจำลอง และ configuration ที่ใช้ในแต่ละรอบ เพื่อให้ตรวจสอบผลย้อนหลังได้",
]:
    add_bullet(doc, item)

add_heading(doc, "15 ผลที่คาดว่าจะได้รับ", 1)
expected = [
    "หุ่นยนต์เคลื่อนที่ต้นแบบที่ปฏิบัติภารกิจเก็บขยะขนาดเล็กและอ่านมิเตอร์ในสนามจำลองได้ตามลำดับสถานะที่กำหนด",
    "ซอฟต์แวร์ตรวจจับขยะ ระบบอ่านค่ามิเตอร์ โปรแกรมควบคุม ESP32 และ protocol การสื่อสารที่มีเอกสารประกอบ",
    "ชุดข้อมูลที่กำกับแล้วและชุดทดสอบที่แยกจากข้อมูลฝึก พร้อมหลักฐานการควบคุมคุณภาพข้อมูล",
    "ผลการประเมินเชิงปริมาณที่รายงานทั้งความสำเร็จ ความล้มเหลว ความหน่วง และข้อจำกัดของต้นแบบ",
    "ข้อเสนอสำหรับการพัฒนารุ่นถัดไป เช่น ระบบนำทางอัตโนมัติ การเชื่อมฐานข้อมูล การปรับปรุงกลไก และการทดสอบในอาคารจริง",
]
for i, item in enumerate(expected, 1):
    add_numbered_item(doc, f"15.{i}", item)

add_heading(doc, "16 ผลส่งมอบและเกณฑ์ปิดโครงการ", 1)
deliver_rows = [
    ("ต้นแบบฮาร์ดแวร์", "เคลื่อนที่ รับคำสั่ง หยุดฉุกเฉิน และใช้กลไกเก็บขยะได้", "สาธิตและ checklist ความปลอดภัย"),
    ("ซอฟต์แวร์", "โค้ด Pi ESP32 model configuration และคู่มือติดตั้ง", "เปิดใช้งานจากสภาวะปิดเครื่องตามคู่มือได้"),
    ("ระบบข้อมูล", "บันทึกเวลา ค่ามิเตอร์ ภาพหลักฐาน และสถานะความผิดพลาด", "ตรวจความครบถ้วนจากอย่างน้อย 15 รอบ"),
    ("รายงานผล", "วิธีทดลอง ผลเชิงปริมาณ error analysis ต้นทุน และข้อจำกัด", "ผลทุกตัวชี้วัดสอดคล้องกับ log และหลักฐาน"),
    ("การสาธิต", "ปฏิบัติภารกิจตามสนามและเวลาเดียวกับ protocol", "สาธิตโดยไม่เปลี่ยนเกณฑ์หรือข้อมูลหลังเริ่มรอบ"),
]
add_table(doc, ["ผลส่งมอบ", "ขอบเขต", "หลักฐานการยอมรับ"], deliver_rows, widths=[3.5, 6.3, 5.7], font_size=9.2)

add_heading(doc, "17 ข้อสรุปความเป็นไปได้", 1)
add_body(doc, "ข้อเสนอนี้มีความเป็นไปได้ในระดับต้นแบบ หากจำกัดการใช้งานไว้ที่พื้นเรียบ แสงควบคุม ขยะจำลองที่กำหนดลักษณะ และมิเตอร์ที่แสดงผลเป็นตัวเลข การใช้ Joystick ลดความเสี่ยงจากการพัฒนาระบบนำทางเต็มรูปแบบ ส่วนการแยก Raspberry Pi 5 และ ESP32 เหมาะกับการแบ่งงานภาพออกจากงานควบคุม อย่างไรก็ตาม ความท้าทายสูงสุดคือการมองเห็นและเก็บขยะขนาด 5 มิลลิเมตร รวมถึงการอ่านเลขมิเตอร์ที่มีแสงสะท้อนหรืออยู่ระหว่างเปลี่ยนหลัก ความสำเร็จจึงขึ้นกับการออกแบบกล้อง กลไก ชุดข้อมูล และ protocol ทดลองมากกว่าการเลือกแบบจำลองเพียงอย่างเดียว")
add_body(doc, "หากระบบไม่ผ่านเกณฑ์บางรายการ ผลดังกล่าวยังมีคุณค่าเมื่อทีมบันทึกสาเหตุและแยกข้อจำกัดของการรับรู้ กลไก พลังงาน และการควบคุมอย่างชัดเจน รายงานที่โปร่งใสจะช่วยให้ตัดสินใจได้ว่าควรปรับขนาดเป้าหมาย เพิ่มฮาร์ดแวร์เร่งความเร็ว เปลี่ยนกลไก หรือขยายเวลาภารกิจในรุ่นถัดไป")

doc.add_page_break()
add_heading(doc, "เอกสารอ้างอิง", 1)

references = [
    ("Espressif Systems. (n.d.). ESP32 Series Datasheet Version 5.3. ", "https://documentation.espressif.com/esp32_datasheet_en.pdf"),
    ("Hong, Q., Ding, Y., Lin, J., Wang, M., Wei, Q., Wang, X., & Zeng, M. (2021). Image-Based Automatic Watermeter Reading under Challenging Environments. Sensors, 21(2), 434. ", "https://doi.org/10.3390/s21020434"),
    ("Laroca, R., Barroso, V., Diniz, M. A., Gonçalves, G. R., Schwartz, W. R., & Menotti, D. (2019). Convolutional Neural Networks for Automatic Meter Reading. Journal of Electronic Imaging, 28(1), 013023. ", "https://doi.org/10.1117/1.JEI.28.1.013023"),
    ("Páez-Ubieta, I. L., Castaño-Amorós, J., Puente, S. T., & Gil, P. (2024). Vision and Tactile Robotic System to Grasp Litter in Outdoor Environments. ", "https://arxiv.org/abs/2407.08575"),
    ("Proença, P. F., & Simões, P. (2020). TACO: Trash Annotations in Context for Litter Detection. ", "https://doi.org/10.48550/arXiv.2003.06975"),
    ("Raspberry Pi Ltd. (n.d.). Raspberry Pi 5 Product Brief. ", "https://pip-assets.raspberrypi.com/categories/892-raspberry-pi-5/documents/RP-008348-DS/raspberry-pi-5-product-brief.pdf"),
]
for lead, url in references:
    p = doc.add_paragraph(style="Body Thai")
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)
    set_paragraph_spacing(p, after=8, line=1.12)
    add_text(p, lead, size=10)
    add_hyperlink(p, url, url)

add_heading(doc, "ภาคผนวก ก นิยามตัวชี้วัด", 1)
definitions = [
    ("Precision", "จำนวนการตรวจจับขยะที่ถูกต้อง หารด้วยจำนวนการตรวจจับที่ระบบรายงานทั้งหมด"),
    ("Recall", "จำนวนขยะจริงที่ระบบตรวจพบ หารด้วยจำนวนขยะจริงทั้งหมด"),
    ("mAP50", "ค่า mean Average Precision เมื่อกำหนดเกณฑ์ Intersection over Union เท่ากับ 0.50"),
    ("Exact reading accuracy", "สัดส่วนครั้งที่ตัวเลขทั้งชุดตรงกับค่าจริงทุกหลัก การผิดหนึ่งหลักถือว่าผิดทั้งชุด"),
    ("Character accuracy", "สัดส่วนตัวอักษรหรือตัวเลขรายหลักที่อ่านถูก ใช้ช่วยวิเคราะห์ แต่ไม่แทน Exact reading accuracy"),
    ("Collection success rate", "จำนวนชิ้นที่เข้าสู่ภาชนะรับอย่างสมบูรณ์ หารด้วยจำนวนชิ้นเป้าหมาย"),
    ("Mission success", "รอบที่ผ่านเงื่อนไขขยะ มิเตอร์ และเวลา พร้อมกันโดยไม่มีเหตุการณ์หยุดฉุกเฉินจากความผิดปกติ"),
    ("P95 latency", "ค่าความหน่วงที่ร้อยละ 95 ของตัวอย่างมีค่าน้อยกว่าหรือเท่ากับค่านี้ ใช้สะท้อนกรณีช้ากว่าปกติโดยไม่ถูก outlier เพียงจุดเดียวครอบงำ"),
]
add_table(doc, ["ตัวชี้วัด", "นิยามที่ใช้ในโครงการ"], definitions, widths=[4.0, 11.5], font_size=9.4)

add_heading(doc, "ภาคผนวก ข รายการตรวจสอบก่อนทดลอง", 1)
checklist = [
    "ยืนยันว่าพื้นที่ทดลองไม่มีบุคคลหรือสิ่งกีดขวางที่ไม่เกี่ยวข้อง",
    "ตรวจฟิวส์ ขั้วแบตเตอรี่ สายไฟ ล้อ กลไก และฝาครอบส่วนหมุน",
    "ทดสอบปุ่มหยุดฉุกเฉิน watchdog และการหยุดเมื่อขาด heartbeat",
    "ตรวจพื้นที่จัดเก็บข้อมูล เวลาในระบบ หมายเลขรุ่นซอฟต์แวร์ และ configuration",
    "ถ่ายภาพอ้างอิงตำแหน่งขยะและบันทึกค่าจริงของมิเตอร์ก่อนเริ่มรอบ",
    "ยืนยันว่า model และ confidence threshold เป็นรุ่นที่ตรึงสำหรับการทดลองขั้นสุดท้าย",
    "เริ่มบันทึกวิดีโอและ log ก่อนเริ่มจับเวลา",
    "หลังจบรอบ ตรวจความครบถ้วนของภาพ log เวลา จำนวนขยะ และค่ามิเตอร์ก่อนจัดสนามรอบถัดไป",
]
for i, item in enumerate(checklist, 1):
    add_numbered_item(doc, f"{i}.", item)

# Core properties
doc.core_properties.title = "ข้อเสนอโครงงานหุ่นยนต์อเนกประสงค์สำหรับเก็บขยะและอ่านค่ามิเตอร์"
doc.core_properties.subject = "ข้อเสนอโครงงานหุ่นยนต์ระดับชั้นปีที่ 3"
doc.core_properties.keywords = "robot, waste collection, meter reading, OCR, computer vision, Raspberry Pi 5, ESP32"
doc.core_properties.comments = "Rewritten and expanded proposal"

doc.save(OUT_PATH)
print(OUT_PATH)
