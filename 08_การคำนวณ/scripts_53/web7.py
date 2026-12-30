import sys,os,json,base64,pickle,re,numpy as np,trimesh,manifold3d as mf
import fast_simplification as fs
from net import *; import elec
src=open('../r6/web.py',encoding='utf8').read(); exec(src[src.index('Z=['):src.index('# split the screw')].replace('A=P',''),globals())
P=pickle.load(open('../r6/asm.pkl','rb')); A=P['A']
Kx=dict(L=86.,XF=114.5,ZB=90.,X0=199.44119729118185,ZT=103.45336399345986,XS=142.,ZS=86.,RC=21.,P0=.06952419677868761)
DROP=lambda k:k[:2] in('X1','X2','X3','X4','X5','X6','X7','X8','X9') or k in('REF_Servo_lift','REF_Scissor_screws','Y60_Frame','Y61_Carrier')
man=lambda V,F:mf.Manifold(mf.Mesh(np.asarray(trimesh.Trimesh(V,F).vertices,np.float32),np.asarray(trimesh.Trimesh(V,F).faces,np.uint32)))
def tm(m): q=m.to_mesh(); return np.asarray(q.vert_properties)[:,:3].astype(float),np.asarray(q.tri_verts)
def box(a,b): a=np.array(a,float);b=np.array(b,float); m=trimesh.creation.box(b-a); return m.vertices+(a+b)/2,m.faces
def cyl(p,q,r):
    m=trimesh.creation.cylinder(r,segment=[p,q],sections=20); return m.vertices,m.faces
def bar(p,q,y0,y1,w):
    p=np.array(p);q=np.array(q);d=q-p;L=np.linalg.norm(d);d/=L;n=np.array([-d[1],d[0]])*w; o=[]
    for y in(y0,y1): o+= [(p[0]+n[0]-d[0]*w,y,p[1]+n[1]-d[1]*w),(q[0]+n[0]+d[0]*w,y,q[1]+n[1]+d[1]*w),(q[0]-n[0]+d[0]*w,y,q[1]-n[1]+d[1]*w),(p[0]-n[0]-d[0]*w,y,p[1]-n[1]-d[1]*w)]
    h=trimesh.convex.convex_hull(np.array(o)); return h.vertices,h.faces
def edges(a,b,t=1.6):
    o=[];lo,hi=a,b
    for ax in range(3):
        i,j=[x for x in range(3) if x!=ax]
        for u in(lo[i],hi[i]-t):
            for v in(lo[j],hi[j]-t): p=[0]*3;q=[0]*3;p[ax]=lo[ax];q[ax]=hi[ax];p[i]=u;q[i]=u+t;p[j]=v;q[j]=v+t;o.append(box(p,q))
    return o
items=[]
for k,Lm in A.items():
    if DROP(k): continue
    if k=='REF_Fuse': Lm=[(V+np.array([FS,0,0]),F) for V,F in Lm]
    if k=='T12_Power_shelf': Lm=[tm(man(V,F)-mf.Manifold.cube((30,16.5,20)).translate((204.,64.5,60.))) for V,F in Lm]
    m=motion(k); m={'tilt':'ti','pin':'pi'}.get(m,m); items.append((k,zone(k),m,Lm))
K=Kx; f=(K['XF'],K['ZB']);g=(K['X0'],K['ZT']);ft=(K['XF'],K['ZT']);gb=(K['X0'],K['ZB']); c=(K['XS'],K['ZS']);cp=(K['XS']+K['RC']*np.cos(K['P0']),K['ZS']+K['RC']*np.sin(K['P0']))
y3=lambda p,y:(p[0],y,p[1])
items+=[('Z1 ก้านกรรไกร','lift','a1',[bar(f,g,92,97,5.5),bar(f,g,163,168,5.5)]),('Z1 ก้านกรรไกร ใน','lift','a2',[bar(ft,gb,97.5,102.5,5.5),bar(ft,gb,157.5,162.5,5.5)]),
('Z2 แกนล่าง','lift','sb',[cyl(y3(gb,86.6),y3(gb,173.4),4)]),('Z2 แกนบน','lift','up',[cyl(y3(ft,101),y3(ft,159),4)]),('Z3 แกนเลื่อนบน','lift','st',[cyl(y3(g,95.5),y3(g,164.5),4)]),
('Z5 แขนเหวี่ยง','lift','cr',[bar(c,cp,143.3,148.3,5)]),('Z6 ก้านส่ง','lift','lk',[bar(cp,gb,148.7,152.6,4)]),('E51 เซอร์โวยก','lift','',[box((111.5,103,76.2),(151.5,141,95.8)),box((104.4,130,76.2),(158.9,132.5,95.8))]),
('Y70–Y71 ฐานและวงแหวน (กรอบขอบเขต)','lift','',edges((102.3,73,73),(213,187,148.4))),('Y72 แคร่ (กรอบขอบเขต)','lift','up',edges((109,95,95.4),(206,165,130.5),1.4))]
V,F=[x for x in A['Y61_Carrier']][0]; cr=man(V,F)^mf.Manifold.cube((200,200,100)).translate((50.,50.,130.5)); items.append(('Y61 กล่องเซอร์โวก้ม','head','up',[tm(cr)]))
items+=[('JB แผงเซนเซอร์ (เพิ่มใหม่)','ctl','',[box((273,239.4,73),(327,241,107)),box((285,236.2,87),(316,239.4,93))]),('JS แผงเซอร์โว (เพิ่มใหม่)','pow','',[box(np.array(JSC)-(12,10,8),np.array(JSC)+(12,10,-6)),box(np.array(JSC)-(9,9,6),np.array(JSC)+(-1,9,5)),box(np.array(JSC)-(-1,6,6),np.array(JSC)+(9,6,8))])]
for n,a,b in PLUG: items.append((n,'plug','',[box(a,b)]))
Z=[z for z in Z if z[0]!='drv']+[('drv','ขับล้อ','#8a5be0'),('plug','หัวปลั๊ก','#e8e8e8')]
out=[];buf=[];off=0; NAME={}
for p in json.load(open('r7_parts.json',encoding='utf-8')): NAME.setdefault(re.sub(r'_x\d(_\d)?$','',p['n']),p['k'].rstrip('ab')+' '+re.sub(r' (ขวา|ซ้าย)( หน้า| หลัง)?$','',p['label']) if p['n'].startswith('H1') else p['k']+' '+p['label'])
for k,z,mo,Lm in items:
    Vs=[];Fs=[];n=0
    for V,F in Lm: Vs.append(V);Fs.append(np.asarray(F)+n);n+=len(V)
    m=trimesh.Trimesh(np.vstack(Vs),np.vstack(Fs),process=True); v,ff=m.vertices,m.faces
    lim=1500 if k.startswith('REF') else 2600
    if len(ff)>lim: v,ff=fs.simplify(np.asarray(v,np.float32),np.asarray(ff,np.int32),target_reduction=1-lim/len(ff),agg=5)
    lo,hi=v.min(0),v.max(0); s=(hi-lo).max()/65535; q=np.round((v-lo)/s).astype('<u2'); idx=np.asarray(ff,'<u2')
    nm=NAME.get(re.sub(r'_x\d$','',k),k.replace('REF_','').replace('_',' '))
    b=q.tobytes()+idx.tobytes(); b+=b'\0'*(-len(b)%4); out.append(dict(n=nm,k=k,z=z,m=mo,o=[round(float(x),2) for x in lo],s=float(f'{s:.6g}'),v=len(q),f=len(idx),a=off)); buf.append(b); off+=len(b)
raw=b''.join(buf); print(len(out),'parts',round(len(raw)/1e6,2),'MB',sum(o['f'] for o in out),'tris')
W=pickle.load(open('wires.pkl','rb'))
def rdp(P,e):
    if len(P)<3: return P
    d=P[-1]-P[0]; L=np.linalg.norm(d)+1e-9; h=np.linalg.norm(np.cross(P-P[0],d/L),axis=1); i=h.argmax()
    return np.vstack([rdp(P[:i+1],e)[:-1],rdp(P[i:],e)]) if h[i]>e else P[[0,-1]]
FL=dict(P25=130,U02=125); UP=[(181,145,158),(181,148,170),(173,157,177.5),(160,176,179.5),(157,198,181),(157,210,187),(157,211.5,205),(157,211,226),(157,206,232),(157,199,232)]; TI=[(157,199,232),(150,198,240),(138,190,244),(129,168,238),(129,145,233),(133.5,131,232)]
plen=lambda P:float(np.linalg.norm(np.diff(np.array(P,float),axis=0),axis=1).sum()*1.03)
EXTRA=dict(P25=130,U02=125+plen(UP)+plen(TI)); elec.L.update({k:elec.L[k]+EXTRA[k] for k in EXTRA})
import math
cur={s:elec.cur(s)[0] for s in elec.LOAD}; tot={s:{a:round(b,2) for a,b in elec.cur(s)[1].items()} for s in elec.LOAD}
cb=[]
for c_ in N:
    i=c_['id']; o=W[i]; L=elec.L[i]; ag=[a for _,a in c_['w'] if a]
    cut=300 if i in('P24','P25') else 5*math.ceil((L*1.05+40)/5)
    cb.append(dict(id=i,g=c_['grp'],n=c_['name'],f=c_['frm'],t=c_['to'],w=[[s,a,round(AWG[a][1] if a else 2*o['r'],2)] for s,a in c_['w']],P=np.round(rdp(o['q'],.35),1).tolist(),a=[np.round(x,1).tolist() for x in c_['a'][0]],b=[np.round(x,1).tolist() for x in c_['b'][0]],r=round(float(o['r']),2),L=round(L),cut=cut,c=c_['conn'],note=c_['note'],
      I={s:round(cur[s].get(i,0 if s=='off' else c_['I']),2) for s in cur},ipk=round(cur['peak'].get(i,c_['pk']),2),dv=round(cur['peak'].get(i,c_['pk'])*elec.R(i)*1000,1) if ag else 0,cap=AWG[max(ag)][2] if ag else 0))
D=dict(parts=out,zones=Z,cables=cb,tot=tot,K=Kx,FL=FL,UP=UP,TI=TI)
json.dump(D,open('data.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')); open('mesh.b64','w').write(base64.b64encode(raw).decode()); print('data KB',os.path.getsize('data.json')/1e3, 'U02 total',round(elec.L['U02']),'P25',round(elec.L['P25']))
