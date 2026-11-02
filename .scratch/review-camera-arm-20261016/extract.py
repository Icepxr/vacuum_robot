from zipfile import ZipFile
from pathlib import Path
from lxml import etree as E
import json, hashlib
SRC=Path('/Users/daiyazwaehama/Downloads/รายการคำนวณแขนยกกล้อง.docx')
OUT=Path(__file__).parent
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','m':'http://schemas.openxmlformats.org/officeDocument/2006/math','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
W='{'+ns['w']+'}';M='{'+ns['m']+'}'
def flatten(e):
    tag=E.QName(e).localname
    if e.tag in (W+'t',M+'t'): return e.text or ''
    if e.tag==M+'f':return '('+flatten(e.find(M+'num'))+')/('+flatten(e.find(M+'den'))+')'
    if e.tag==M+'sSup':return flatten(e.find(M+'e'))+'^{'+flatten(e.find(M+'sup'))+'}'
    if e.tag==M+'sSub':return flatten(e.find(M+'e'))+'_{'+flatten(e.find(M+'sub'))+'}'
    if e.tag==M+'sSubSup':return flatten(e.find(M+'e'))+'_{'+flatten(e.find(M+'sub'))+'}^{'+flatten(e.find(M+'sup'))+'}'
    if e.tag==W+'r':
        txt=''.join(flatten(c) for c in e if c.tag!=W+'rPr')
        va=e.find(W+'rPr/'+W+'vertAlign')
        if va is not None and txt:txt=('^{' if va.get(W+'val')=='superscript' else '_{')+txt+'}'
        return txt
    if e.tag==W+'tab':return '\t'
    if e.tag==W+'br':return '\n'
    if tag.endswith('Pr'):return ''
    return ''.join(flatten(c) for c in e)
with ZipFile(SRC) as z:
    root=E.fromstring(z.read('word/document.xml'))
    paras=[]
    for i,p in enumerate(root.xpath('//w:body//w:p',namespaces=ns)):
        images=p.xpath('.//a:blip/@r:embed',namespaces=ns)
        paras.append({'id':i,'text':flatten(p),'images':images})
    tables=[]
    for ti,t in enumerate(root.xpath('//w:body/w:tbl',namespaces=ns)):
        tables.append({'id':ti,'rows':[[ '\n'.join(flatten(p) for p in c.findall(W+'p')) for c in row.findall(W+'tc')] for row in t.findall(W+'tr')]})
    media=[]
    for name in z.namelist():
        if name.startswith('word/media/'):
            target=OUT/Path(name).name;target.write_bytes(z.read(name));media.append(str(target))
    result={'source':str(SRC),'sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'paragraphs':paras,'tables':tables,'media':media,'equations':len(root.xpath('//m:oMath',namespaces=ns))}
    (OUT/'extracted.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    (OUT/'text.txt').write_text('\n'.join(f"{p['id']:03d} | {p['text']}"+(' [IMAGE '+','.join(p['images'])+']' if p['images'] else '') for p in paras))
    (OUT/'tables.txt').write_text('\n\n'.join('TABLE '+str(t['id'])+'\n'+'\n'.join(' | '.join(r) for r in t['rows']) for t in tables))
    print(json.dumps({'paragraphs':len(paras),'tables':len(tables),'equations':result['equations'],'media':media,'app':z.read('docProps/app.xml').decode() if 'docProps/app.xml' in z.namelist() else None},ensure_ascii=False))
