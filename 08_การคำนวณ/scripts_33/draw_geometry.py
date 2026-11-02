import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parent
data=json.loads((root/'values.json').read_text())
im=Image.new('RGB',(1450,880),'#f8fafc');d=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
def f(size): return ImageFont.truetype(font,size)
def label(x,y,text,size=22,fill='#17233a',anchor='mm'):
    d.text((x,y),text,font=f(size),fill=fill,anchor=anchor)
def arrow(a,b,color='#2475ba',width=3):
    d.line([a,b],fill=color,width=width)
    ang=math.atan2(b[1]-a[1],b[0]-a[0]);s=9
    pts=[b,(b[0]-s*math.cos(ang-.45),b[1]-s*math.sin(ang-.45)),(b[0]-s*math.cos(ang+.45),b[1]-s*math.sin(ang+.45))]
    d.polygon(pts,fill=color)
def dim_y(x,ya,yb,text):
    arrow((x,(ya+yb)/2),(x,ya));arrow((x,(ya+yb)/2),(x,yb))
    label(x+12,(ya+yb)/2,text,20,anchor='lm')

label(725,40,'Three-stage scissor: angles, height and lifting torque',32)
label(725,82,'2D schematic from the report model; proportions of links and gear arms are to scale',20)
scale=1.10;floor=750;p=data['p']
for cx,q in [(325,data['rows'][1]),(1020,data['rows'][3])]:
    def point(x,y): return (cx+x*scale,floor-y*scale)
    label(cx,130,f"θ = {q['th']:.2f}°",29)
    label(cx,168,f"Ideal lifting torque = {q['totalTorque']:.2f} kgf·cm",22)
    d.line([point(-110,0),point(110,0)],fill='#6b7280',width=4)
    xp=q['xPin'];h=p['L']*math.sin(math.radians(q['th']))
    for k in range(p['n']):
        low=q['yBp']+k*h;high=low+h
        for a,b in [(point(-xp,low),point(xp,high)),(point(xp,low),point(-xp,high))]:
            d.line([a,b],fill='#526f90',width=8)
        for x,y in [(-xp,low),(xp,low),(0,low+h/2),(-xp,high),(xp,high)]:
            x,y=point(x,y);d.ellipse((x-4,y-4,x+4,y+4),fill='#f8fafc',outline='#17233a',width=2)
    for sign in [-1,1]:
        for y,piny in [(p['yBot'],q['yBp']),(q['yTop'],q['yTp'])]:
            center=point(sign*p['x0'],y)
            d.line([center,point(sign*xp,piny)],fill='#d18b2c',width=7)
            r=10*scale;d.ellipse((center[0]-r,center[1]-r,center[0]+r,center[1]+r),outline='#d18b2c',width=3)
            d.ellipse((center[0]-3,center[1]-3,center[0]+3,center[1]+3),fill='#17233a')
    # The upper mass is drawn as a bracket, not as a CAD replica or a COM location.
    top=point(0,q['yTop']+p['topAbove']);gear=point(0,q['yTop'])
    d.line([gear,top],fill='#8895a5',width=5)
    d.line([(top[0]-55,top[1]),(top[0]+55,top[1])],fill='#17233a',width=4)
    label(cx-76,top[1]+24,'Upper assembly',19,anchor='rm')
    label(cx-76,top[1]+49,'m = 305.8 g',19,anchor='rm')
    # Middle joint servo operates between the two crossing links.
    mid=point(0,q['yBp']+1.5*h)
    d.ellipse((mid[0]-10,mid[1]-10,mid[0]+10,mid[1]+10),outline='#b84353',width=3)
    arrow((cx-155,mid[1]),(mid[0]-14,mid[1]),'#b84353')
    label(cx-161,mid[1]-14,'Servo joint',18,fill='#b84353',anchor='rm')
    dim_y(cx+94,point(0,p['yBot'])[1],gear[1],f"H = {q['H']:.1f} mm")
    label(cx,791,f"h_mast = {q['total']:.1f} mm",23)
    ll=point(-xp,q['yBp']);d.line([ll,(ll[0]+55,ll[1])],fill='#8895a5',width=2)
    rr=35;d.arc((ll[0]-rr,ll[1]-rr,ll[0]+rr,ll[1]+rr),start=-q['th'],end=0,fill='#2475ba',width=3)
    label(ll[0]+48,ll[1]-16,'θ',22,fill='#2475ba')
label(725,840,'H includes both end gear arms. h_mast is measured from the model base, not from the floor.',20)
out=root/'scissor_geometry.png';im.save(out)
print(out)
