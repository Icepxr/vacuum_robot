import json,re,base64,glob,pickle
f=r'<ไฟล์บันทึกแชตในเครื่อง>.jsonl'
txt={}
def walk(o):
    if isinstance(o,str):
        if 'untrusted-document-' in o and 'ARIA' in o or 'untrusted-document-' in o:
            m=re.search(r'"offset":(\d+)',o); b=re.search(r'<(untrusted-document-\w+)>((?:(?!<untrusted).)*)</\1>[^{]*$',o,re.S)
            txt.setdefault('raw',[]).append(o)
    elif isinstance(o,dict):
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
for l in open(f,encoding='utf-8'):
    if '87abea9c' in l and 'untrusted-document' in l and 'tool_result' in l: walk(json.loads(l).get('message',{}))
parts=[]
for o in txt['raw']:
    for m in re.finditer(r'<(untrusted-document-\w+)>(.*?)</\1>',o,re.S):
        if len(m.group(2))>20000: parts.append(m.group(2))
print(len(parts),[ (p[:30],len(p)) for p in parts])
i=next(p for p in parts if p.startswith('<!DOCTYPE') and 'type="application/octet-stream">Z2xU' in p)
rest=[p for p in parts if not p.startswith('<!DOCTYPE') and re.fullmatch(r'[A-Za-z0-9+/=\s]+',p)]
print([p[:12] for p in rest])
s=i.split('type="application/octet-stream">')[1]
a=next(p for p in rest if p.startswith('wMDcw')); b=next(p for p in rest if p.startswith('sIm1h'))
full=s+a+b
full=full[:len(full)//4*4]
d=base64.b64decode(full); n=int.from_bytes(d[12:16],'little'); print(len(d),n)
t=d[20:].decode('utf-8','ignore')
k=t.index('"nodes":['); nodes=json.JSONDecoder().raw_decode(t[k+8:])[0]
k2=t.index('"accessors":['); acc=json.JSONDecoder().raw_decode(t[k2+12:])[0]
out=[x['extras'] for x in nodes]
json.dump(out,open('r7_parts.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(out),len(acc))
for p in out: print(p['m'],p['k'],p['n'],p['b'],p.get('j',''))
