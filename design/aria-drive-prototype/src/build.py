"""ประกอบหน้าขับลงใน ../index.html (หน้าหลักอยู่ใน iframe srcdoc จึงต้อง escape) · รันซ้ำได้: python3 src/build.py
หน้าขับ = HTML/CSS/JS เดิมจาก 11_pi5_vision/src/static ชุดเดียวกับที่ใช้บนหุ่น แค่ใส่ Pi จำลอง"""
import base64, html, re
from pathlib import Path

here = Path(__file__).parent
static = here.parents[2] / "11_pi5_vision/src/static"
page = here.parent / "index.html"
text = page.read_text(encoding="utf-8")
esc = lambda s: html.escape(s, quote=True)
own = lambda n: (here / n).read_text(encoding="utf-8")
live = lambda n: (static / n).read_text(encoding="utf-8")


def drive_page():
    mark = "data:image/png;base64," + base64.b64encode((static / "aria-mark-light.png").read_bytes()).decode()
    css = "\n".join([live("drive.css"), live("drive-vr.css"), live("review.css"), live("drive-lux.css")])
    d = live("drive.html")
    d = re.sub(r'<link rel="[^>]*>\n?', "", d)
    d = re.sub(r'<!-- ฉากต่อจาก.*?-->\n|<div class="curtain".*?</div>\n|<script src="/static/(aria-loader|drive-intro|drive-lux)\.js[^\n]*\n', "", d)
    d = d.replace("/static/aria-logo-reference.png", "data:,").replace('<a href="/">', "<a>")
    d = d.replace("</head>", "<style>/*FONTS*/\n" + css.replace("/static/aria-mark-light.png", mark) + "</style>\n</head>")
    sim = "".join(f"<script>{own(n)}</script>\n" for n in ("arena.js", "sim-pi.js")) + f"<script>{live('drive-lux.js')}</script>\n"
    first = True
    for name in ("drive-state.js", "drive.js", "review.js"):
        tag = re.search(rf'<script src="/static/{re.escape(name)}[^>]*></script>', d).group(0)
        d = d.replace(tag, (sim if first else "") + f"<script>{live(name)}</script>")
        first = False
    left = re.findall(r'(?:src|href)="/[^"]*|url\(/[^)]*', d)
    assert not left, left
    return d




def put(name, code, anchor):
    """แทนที่บล็อกเดิม หรือแทรกก่อน anchor ตัวสุดท้ายในครั้งแรก"""
    global text
    a, b = f"/*{name}:start*/", f"/*{name}:end*/"
    block = f"{a}\n{esc(code)}\n{b}"
    if a in text:
        i, j = text.index(a), text.index(b) + len(b)
        text = text[:i] + block + text[j:]
    else:
        i = text.rindex(anchor)
        text = text[:i] + block + "\n" + text[i:]


def swap(old, new):
    global text
    old, new = esc(old), esc(new)
    if new in text:
        return
    assert text.count(old) == 1, (text.count(old), old)
    text = text.replace(old, new)


code = own("enter.js").replace("__DRIVE__", base64.b64encode(drive_page().encode()).decode())
put("cab-css", live("aria-loader.css") + own("pages.css") + own("enter.css"), esc('</style></head><body class="wait">'))
put("cab-js", ";" + live("aria-loader.js") + own("notch.js") + own("pages.js") + code, esc("</script></body></html>"))
swap(" btn.focus({preventScroll:true});\n}\nlet slide=null", " btn.focus({preventScroll:true});\n if(on)cab.enter();\n}\nlet slide=null")
swap("ลองเปลี่ยนจาก P เป็น D เพื่อดูไฟหน้าและเส้นนำทาง โดยหุ่นจริงจะอยู่ที่เดิม", "เปลี่ยนจาก P เป็น D เพื่อเปิดหน้าขับจำลอง โดยหุ่นจริงจะอยู่ที่เดิม")
# แถบเลื่อน: แทนตัวจับลากเดิมทั้งชุดด้วย slide.js
if "/*slide-js:start*/" not in text:
    i = text.index(esc("document.addEventListener('pointerdown',e=>{\n const btn=e.target.closest('.shifter:enabled')"))
    j = text.index(esc("document.addEventListener('click',e=>{\n if(e.target.tagName==='DIALOG'"), i)
    text = text[:i] + "/*slide-js:start*/\n/*slide-js:end*/\n" + text[j:]
put("slide-js", own("slide.js"), "")
swap("""
   <div class="statusline" role="status"><i></i><span class="readyword">พร้อมขับ</span></div>""", "<!-- สถานะอยู่ใต้แถบเลื่อน -->")
swap("""<div class="gear" aria-live="polite"><b>P</b>""", """<div class="gear" aria-live="polite"><em class="statusline" role="status"><i></i><strong class="readyword">พร้อมขับ</strong></em> <i></i> <b>P</b>""")
swap("รอยืนยัน ${q.length} ค่า · เรียง ยังไม่ผูก → ถ่ายซ้ำ → ต่ำกว่าค่าก่อน → อ่านไม่ออก → ไม่มั่นใจ → เวลาไม่ยืนยัน → ปกติ", "รอยืนยัน ${q.length} ค่า เรื่องที่ต้องดูก่อนอยู่บนสุด")
swap("""   <h1>ARIA</h1>""", """   <h1 class="sr">ARIA</h1>${archway()}""")
swap("view.style.setProperty('--frame','url('+a.src+')');", "view.style.setProperty('--frame','url('+a.src+')');view.closest('.deck')?.style.setProperty('--turn',turn.toFixed(1)+'deg');")
# จอแคบ: คิวกับห้องเป็นแถบแนวนอนเหนือรายละเอียดแล้ว ไม่ต้องเลื่อนหน้าหนีแถบ
swap("""    if (rd.closest('.queue-list') && matchMedia('(max-width: 1000px)').matches) $('.review-detail')?.scrollIntoView({ behavior: 'smooth', block: 'start' });\n""", "    /*strip*/\n")
swap("""    if (room.classList.contains('rm-item') && matchMedia('(max-width: 1000px)').matches) $('.rm-detail')?.scrollIntoView({ behavior: 'smooth', block: 'start' });\n""", "    /*strip-room*/\n")
page.write_text(text, encoding="utf-8")
print(f"{page.name}: {len(text.encode()):,} bytes")
