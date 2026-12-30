import json,pickle,numpy as np
R7={p['n']:p for p in json.load(open('r7_parts.json',encoding='utf-8'))}
d=pickle.load(open('../r6/asm.pkl','rb')); A=d['A']
bb={k:(np.min([v.min(0) for v,f in L],0),np.max([v.max(0) for v,f in L],0)) for k,L in A.items()}
seen=set()
for n,p in R7.items():
    b=np.array(p['b']); m=[k for k in bb if np.abs(np.r_[bb[k][0]-b[0],bb[k][1]-b[1]]).max()<.15]
    base=n.replace('_2','').replace('_3','').replace('_4','')
    if m: seen|=set(m); continue
    c=base if base in bb else None
    if c: seen.add(c)
    print('DIFF' if c else 'NEW ',n,p['b'],'| R6:',[list(np.round(x,1)) for x in bb[c]] if c else '')
print('R6 only:',[k for k in bb if k not in seen])
