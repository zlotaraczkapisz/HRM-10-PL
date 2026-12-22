# Etap 2: kolory, ekran startowy, REL, gotowe progi M1-M8
import sys,struct,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import tlumaczenie as B1
from tlumaczenie import *
from keystone import *
from capstone import *
from PIL import Image,ImageDraw,ImageFont
ks=Ks(KS_ARCH_ARM,KS_MODE_THUMB|KS_MODE_V8)
def asm(s,a):
    try:return bytes(ks.asm(s,a)[0])
    except KsError as x:print(s);raise
V=(150,230,60);RC=(255,150,40)
F=os.environ.get('INTER_DIR','/usr/share/fonts/opentype/inter')+'/'
# M1..M8: Vmax,Vmin,Rmax,Rmin
PRE=[(4.25,3.0,.025,.0001),(4.25,3.0,.060,.0001),(4.25,3.0,.030,.0001),(3.65,2.5,.030,.0001),(3.65,2.5,.001,.0001),(4.25,3.0,.010,.0001),(1.45,1.15,.040,.0001),(13.2,12.4,.010,.0001)]
# 5 miejsc po przecinku w historii i progach (adres, bylo, jest); pomysl: nieznany autor wersji V0.4b
PREC=[(18031, 52, 53), (27532, 6, 7), (27696, 6, 7), (27906, 7, 8), (28289, 136, 106), (28290, 195, 248), (28314, 55, 56), (28316, 52, 53), (28323, 52, 53), (32863, 52, 53)]
def splash():
    S=4;W,H=256,96;m=Image.new('RGB',(W*S,H*S),(0,0,0));d=ImageDraw.Draw(m)
    f=lambda n,s:ImageFont.truetype(F+n,s*S)
    r=lambda x:[v*S for v in x]
    d.rounded_rectangle(r((0,0,255,95)),8*S,fill=(38,38,38),outline=(80,80,80),width=S)
    d.rounded_rectangle(r((16,24,66,72)),7*S,outline=V,width=4*S);d.rounded_rectangle(r((67,38,73,58)),2*S,fill=V)
    for i in range(3):d.rounded_rectangle(r((24+i*12,32,32+i*12,64)),2*S,fill=V if i<2 else RC)
    d.text((88*S,18*S),'HRM-10',font=f('Inter-Bold.otf',36),fill=(255,255,255))
    d.text((89*S,62*S),'Miernik baterii i ogniw',font=f('Inter-Medium.otf',13),fill=RC)
    return m.resize((W,H),Image.LANCZOS)
def build2(ver='Wersja:V0.4 PL2'):
    b0,reg=B1.build(ver=ver);b=bytearray(b0);R=[]
    def put(o,new,old=None):
        if old is not None:assert bytes(b[o:o+len(old)])==old and len(old)==len(new),(hex(o),bytes(b[o:o+len(old)]).hex())
        b[o:o+len(new)]=new;R.append((o,o+len(new)))
    h=bytes.fromhex
    # 1 precyzja (bez zmiany UART)
    src=open(B1.SRC,'rb').read()
    for i,x,y in PREC:put(i,bytes([y]),bytes([x]))
    # 2 ekran startowy
    im=splash().quantize(256,dither=Image.Dither.NONE);p=(im.getpalette()+[0]*768)[:768]
    data=b''.join(bytes((p[3*i+2],p[3*i+1],p[3*i],255)) for i in range(256))+im.tobytes()
    assert len(data)==25600;put(0x2d2dc,data)
    # 2 kolory
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);md.skipdata=True
    ins=list(md.disasm(src[0x270:0x28000],0x8006270));cnt={}
    for k,i in enumerate(ins):
        if i.mnemonic=='bl' and i.op_str in('#0x801eeb2','#0x801ee52','#0x801ee82'):
            v={}
            for q in reversed(ins[max(0,k-7):k]):
                o=q.op_str.split(', ')
                if o[0] in('r0','r1','r2') and o[0] not in v:v[o[0]]=q
            t=tuple(int(v[r].op_str.split('#')[1],0) if r in v and v[r].mnemonic=='movs' and '#' in v[r].op_str else None for r in('r0','r1','r2'))
            n={(253,208,27):V,(51,208,255):RC}.get(t)
            if n:
                cnt[t]=cnt.get(t,0)+1
                for r,c in zip(('r0','r1','r2'),n):
                    a=v[r].address-0x8006000;assert v[r].size==2 and src[a+1]==0x20+int(r[1]);put(a,bytes([c]))
    for pat,n in((h('1b22d021fd20'),V),(h('ff22d0213320'),RC)):
        k=src.find(pat)
        while k>=0:
            assert k<0x28000 and k%2==0
            for j,c in((0,n[2]),(2,n[1]),(4,n[0])):put(k+j,bytes([c]))
            k=src.find(pat,k+1)
    for o in(0x33c24,0x3411c,0x34798,0x34d5c,0x353a4,0x3592c):
        p0=struct.unpack_from('<I',src,o+8)[0]-B
        for i in range(256):
            bl_,g,r,a=src[p0+4*i:p0+4*i+4]
            if a:
                n=RC if bl_>r else V
                put(p0+4*i,bytes((n[2],n[1],n[0],a)))
    print('kolory',cnt)
    # pasek OK/ZLE: zielony -> czerwony (RGB565)
    px=bytearray(b[0x295bc:0x295bc+13640])
    for i in range(0,13640,2):
        c,=struct.unpack_from('<H',px,i);r,g,bl=c>>11,c>>5&63,c&31
        r2=r;g2=max(g,min(63,int(bl*1.25)));b2=bl//5
        if bl>4:struct.pack_into('<H',px,i,r2<<11|g2<<5|b2)
    put(0x295bc,bytes(px))
    # 3 + 5 kod
    q=struct.unpack_from('<I',b,0x3e470)[0]-B
    e=dec(bytes(b),q,0x4c0)[1];q=e+7&~7;end=0x37658;start=q
    assert not any(b[q:end])
    RAM=0x20013268;SY=0x200004c0
    def emit(s):
        nonlocal q
        c=asm(s,B+q);a=q;put(q,c);q+=len(c)+3&~3;assert q<=end;return B+a
    def data_(d):
        nonlocal q
        a=q;put(q,d);q+=len(d)+3&~3;return B+a
    rel=data_(b'R: REL\0\0')
    tbl=data_(b''.join(struct.pack('<4f',*x) for x in PRE));stock=data_(struct.pack('<4I',0x40900000,0x40400000,0x3dcccccd,0x3c23d70a))
    mv=lambda r,v:f'movw {r}, #{v&0xffff}; movt {r}, #{v>>16};'
    fill=emit('push {r4,r5,r6,r7,lr};'+mv('r0',SY+0xc)+mv('r1',tbl)+mv('r2',stock)+'''movs r3, #8;
     g: ldrd r4, r5, [r0]; ldrd r6, r7, [r2]; cmp r4, r6; bne n; cmp r5, r7; bne n;
     ldrd r4, r5, [r0, #8]; ldrd r6, r7, [r2, #8]; cmp r4, r6; bne n; cmp r5, r7; bne n;
     ldrd r4, r5, [r1]; strd r4, r5, [r0]; ldrd r4, r5, [r1, #8]; strd r4, r5, [r0, #8];
     n: adds r0, #16; adds r1, #16; subs r3, #1; bne g; pop {r4,r5,r6,r7,pc}''')
    hload=emit(f'push {{r4,lr}}; bl #{0x80149b0}; bl #{fill}; pop {{r4,pc}}')
    hsave=emit(f'push {{r4,lr}}; bl #{fill}; pop.w {{r4,lr}}; b.w #{0x80149d0}')
    hmeas=emit('ldr.w r1, [r4, #0x184];'+mv('r3',RAM)+'str r1, [r3, #4];'+mv('r2',SY)+'ldr.w r0, [r2, #0x110];'+mv('r2',0x447a0000)+'''
     cmp r0, #4; beq d; cmp r1, r2; bgt d; ldr r0, [r3]; cmp r0, #0; beq d;
     vmov s0, r1; vmov s1, r0; vsub.f32 s0, s0, s1; vmov r1, s0; bic.w r1, r1, r1, asr #31; str.w r1, [r4, #0x184];
     d: bx lr''')
    hlab=emit(mv('r3',RAM)+'str r0, [r3, #8]; ldr r2, [r3]; cmp r2, #0; beq d;'+mv('r1',rel)+f'd: b.w #{0x8024000}')
    hkey=emit('ldr.w r0, [r4, #0x110]; cmp r0, #1; beq go; bx lr; go: push {r4,r5,r6,lr};'+mv('r5',RAM)+'''ldr r1, [r5]; cmp r1, #0; bne off;
     ldr r1, [r5, #4]; cmp r1, #0; ble x;'''+mv('r2',0x447a0000)+'cmp r1, r2; bge x; str r1, [r5];'+mv('r1',rel)+'''b s;
     off: movs r1, #0; str r1, [r5]; ldr.w r1, [r4, #0x100];'''+mv('r2',0x2000015c)+f'''ldr.w r1, [r2, r1, lsl #3];
     s: ldr r0, [r5, #8]; bl #{0x8024000}; x: movs r0, #1; pop {{r4,r5,r6,pc}}''')
    def bl(a,t,old,nop=0):put(a-B,asm(f'bl #{t}',a)+h('00bf')*nop,old)
    bl(0x8029832,hload,asm(f'bl #{0x80149b0}',0x8029832));bl(0x800b54a,hsave,asm(f'bl #{0x80149d0}',0x800b54a))
    bl(0x800a24e,hmeas,src[0x424e:0x4254],1)
    bl(0x800d3c0,hlab,asm(f'bl #{0x8024000}',0x800d3c0));bl(0x800db84,hlab,asm(f'bl #{0x8024000}',0x800db84))
    bl(0x8009792,hkey,src[0x3792:0x3796])
    put(0x3e488,struct.pack('<I',0x12db8),struct.pack('<I',0x12da8))
    print('kod',q-start,'B, wolne',end-q);assert len(b)==len(src)
    for i in range(len(b)):
        if b[i]!=b0[i]:assert any(x<=i<y for x,y in R),hex(i)
    return bytes(b),dict(tbl=tbl,fill=fill,hload=hload,hsave=hsave,hmeas=hmeas,hlab=hlab,hkey=hkey)
