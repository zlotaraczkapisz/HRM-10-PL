import os
from PIL import Image,ImageDraw,ImageFont
C=(150,230,60);F=os.environ.get('INTER_DIR','/usr/share/fonts/opentype/inter')+'/Inter-SemiBold.otf';S=4
def gl(ch,h):
    f=ImageFont.truetype(F,200);m=Image.new('L',(400,400));ImageDraw.Draw(m).text((60,40),ch,font=f,fill=255);m=m.crop(m.getbbox())
    return m.resize((max(1,round(m.width*h/m.height)),h),Image.LANCZOS)
def stack(a,ha,b,hb,gap=4):
    x=gl(a,ha) if a else None;y=gl(b,hb);w=max(x.width if x else 0,y.width);w+=w&1
    H=hb+(ha+gap if x else 0);m=Image.new('L',(w,H))
    if x:m.paste(x,((w-x.width)//2,0))
    m.paste(y,((w-y.width)//2,H-hb));return m
I={'uF':stack('µ',18,'F',22),'nF':stack('n',13,'F',22),'uH':stack('µ',18,'H',22),'mH':stack('m',13,'H',22),'mR':stack('m',13,'Ω',22),'R':stack('',0,'Ω',22),'P':stack('',0,'%',22)}
o='typedef struct{unsigned h,n;const unsigned char*d;} Img;\n'
for k,m in I.items():
    d=b''.join(bytes((C[2],C[1],C[0],i*17)) for i in range(16));p=[min(15,(v+8)//17) for v in m.tobytes()]
    d+=bytes(p[i]<<4|p[i+1] for i in range(0,len(p),2));print(k,m.size,len(d))
    o+=f'static const unsigned char D_{k}[] __attribute__((aligned(4)))={{{",".join(map(str,d))}}};\nstatic const Img I_{k}={{{9|m.width<<10|m.height<<21}u,{len(d)}u,D_{k}}};\n'
open('img.h','w').write(o)
