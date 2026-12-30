import pickle,json,math
from net import *
W=pickle.load(open('wires.pkl','rb')); L={k:o['L'] for k,o in W.items()}
LOAD=dict( # A at rail: pi, esp, brush, servo_lift, servo_tilt, drive(both), blower
 run =dict(pi=2.722,esp=.5,br=.5,sl=.1,st=.1,dr=1.0,bl=1.55), lift=dict(pi=4.322,esp=.5,br=0,sl=.7,st=.1,dr=0,bl=0), read=dict(pi=4.322,esp=.5,br=0,sl=.1,st=.1,dr=0,bl=0),
 peak=dict(pi=5.522,esp=.6,br=3.,sl=2.5,st=2.5,dr=5.,bl=2.4), fold=dict(pi=2.722,esp=.5,br=0,sl=.7,st=.1,dr=0,bl=0), safe=dict(pi=2.722,esp=.5,br=0,sl=0,st=0,dr=0,bl=0), off=dict(pi=0,esp=0,br=0,sl=0,st=0,dr=0,bl=0))
COIL=.08
def cur(s,V=14.):
    q=LOAD[s]; k=0 if s in('fold','safe','off') else 1; esp=q['esp']+COIL*k
    ie=esp*5/.85/V; ip=q['pi']*5/.85/V; i6=(q['br']+q['sl']+q['st'])*6/.85/V; i12=(q['dr']+q['bl'])*12/.92/V; T=ie+ip+i6+i12; sig=0 if s=='off' else .001
    c=dict(P01=T,P02=T,P03=T,P04=T,P05=T,P07=ie,P08=ip,P09=i6,P10=i12,P11=i12,P12=i12,P13=q['dr'],P14=q['dr']/2,P15=q['bl'],P16=q['bl'],P17=q['dr']/2,P18=q['dr']/2,P19=q['sl']+q['st'],P20=q['br'],P21=q['br'],P22=q['br'],P23=q['br'],P24=q['sl'],P25=q['st'],P26=q['esp'],P27=q['pi'],S01=COIL*k,S02=COIL*k)
    return c,dict(total=T,i12=i12,i6=i6,ip=ip,ie=ie,W=T*V)
def R(id):   # loop resistance of the current-carrying conductors, ohm
    c=[x for x in N if x['id']==id][0]; w=[a for n,a in c['w'] if not n.startswith('PWM')]; return sum(AWG[a][0] for a in w)*L[id]*1e-6
if __name__=='__main__':
    for s in LOAD: c,t=cur(s); print(s,{k:round(v,2) for k,v in t.items()})
    c,t=cur('peak'); cr,tr=cur('run')
    print('id  L  awg  Irun Ipk  Vdrop_pk(mV) derate')
    for x in N:
        if x['id'] in c:
            i=x['id']; a=max(g for _,g in x['w'] if g); print(i,round(L[i]),a,round(cr[i],2),round(c[i],2),round(c[i]*R(i)*1e3,1),AWG[a][2],'OVER' if cr[i]>AWG[a][2] else '', 'pk>derate' if c[i]>AWG[a][2] else '')
    main=sum(R(i) for i in('P01','P02','P03','P04','P05')); Rc=.0164
    b12=R('P10')+R('P11')+R('P12')
    for nm,q in(('run',cr),('peak',c)): 
        I=q['P01']; print(nm,'I',round(I,2),'main wire mOhm',round(main*1e3,2),'drop wire',round(I*main,3),'contact',round(I*Rc,3),'b12 branch',round(q['P10']*b12,3),'V at buck12',round(14-I*(main+Rc)-q['P10']*b12,3))
    print('brush',c['P23']*(R('P20')+R('P21')+R('P22')+R('P23')),'servo stall both',c['P19']*R('P19'),'one lead',2.5*R('P24'),'blower',c['P15']*(R('P15')+R('P16')),'pi',c['P27']*R('P27'),'drive',c['P13']*R('P13')+c['P14']*R('P14')+c['P17']*R('P17'))
    cut=lambda x:5*math.ceil((L[x['id']]*1.05+40)/5)
    from collections import defaultdict
    tot=defaultdict(float)
    for x in N:
        for n,a in x['w']:
            if a and x['id'] not in('P24','P25'): tot[a]+=cut(x)/1000
    print({k:round(v,1) for k,v in tot.items()}); print('mass g est', round(sum(v*{14:26,16:18,18:12,20:8,22:5.5,26:2.6}[k] for k,v in tot.items())))
