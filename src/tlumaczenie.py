# Etap 1: polskie napisy i litery w miejscu chinskich
import sys,struct,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from font import *;from lz import dec
SRC=os.environ.get('HRM10_V04',os.path.join(HERE,'HRM-10_V0.4_app_flashable.bin'))
VER='Wersja:V0.4 PL'
T={0x40:'Ustawienia',0x58:'Tryb sortowania',0x5c:'Historia pomiarów',0x60:'Kalibracja napięcia',0x64:'Kalibracja rezystancji',
0x68:'Głośność',0x6c:'Data i godzina',0x70:'Jasność ekranu',0x74:'Język',0x78:'Auto-wyłączanie',0x7c:'Ustawienia fabryczne',
0xa8:'Nigdy',0xac:'5 min',0xb0:'15 min',0xb4:'30 min',0xc8:'OK',0xcc:'Anuluj',0xd8:'Model:HRM-10',0xdc:VER,
0xe8:'Kalibracja udana',0xec:'Błąd kalibracji',0x150:'Wyłączenie za',0x158:'Zakres V',0x15c:'Zakres R',0x168:'OK',0x16c:'ZŁE',0x178:'Do:',0x17c:'Od:'}
def accents(f,small):
    G={}
    def top(P):return max(y for x,y in P)
    def acute(ch,b):
        adv,P=f.glyph(b);P=set(P);t=top(P);xs=[x for x,y in P if y>=t-1];c=(min(xs)+max(xs))//2
        cap=b.isupper()
        if small:A=[(c+1,3),(c+2,3),(c,2),(c+1,2)] if not cap else [(c+1,2),(c+2,2),(c,1),(c+1,1)]
        else:A=[(c+1,5),(c+2,5),(c+3,5),(c+1,4),(c+2,4),(c,3),(c+1,3)] if not cap else [(c+1,3),(c+2,3),(c+3,3),(c,2),(c+1,2)]
        if small and not cap:A+=[(c+1,4),(c+2,4)]
        G[ch]=(adv,P|{(x,t+y) for x,y in A})
    for ch,b in zip('ćńóśźĆŃÓŚŹ','cnoszCNOSZ'):acute(ch,b)
    for ch,b in zip('żŻ','zZ'):
        adv,P=f.glyph(b);t=top(P);xs=[x for x,y in P if y==t];c=(min(xs)+max(xs))//2
        off=(2,3) if (small or b=='Z') else (3,4)
        G[ch]=(adv,P|{(x,t+o) for x in(c,c+1) for o in off})
    for ch,b in zip('ąęĄĘ','aeAE'):
        adv,P=f.glyph(b);r=max(x for x,y in P if y==0)
        if b in'e' and small:r-=1
        A=[(r-1,-1),(r-2,-2),(r-1,-3),(r,-3)] if small else [(r-1,-1),(r-2,-1),(r-3,-2),(r-2,-2),(r-3,-3),(r-2,-3),(r-2,-4),(r-1,-4),(r,-4)]
        if small:A+=[(r-2,-3),(r,-0),(r,-1)]
        G[ch]=(adv,P|set(A))
    adv,P=f.glyph('l');x0=min(x for x,y in P)
    # przesuniecie o 1 px w prawo, miejsce na kreske
    P={(x+1,y) for x,y in P};x0+=1;m=6 if small else 7
    S={(x0-1,m-1),(x0+2,m+1),(x0-1,m-2)} if small else {(x0-1,m-1),(x0+2,m+1),(x0-1,m-2),(x0+2,m),(x0-2,m-2),(x0+3,m+1)}
    if small:S|={(x0+2,m)}
    G['ł']=(adv+(24 if small else 32),P|S)
    adv,P=f.glyph('L');x0=min(x for x,y in P if y>3);m=5 if small else 7
    S=({(x0-1,m-1),(x0+2,m+1),(x0+3,m+1),(x0+2,m)} if small else {(x0-1,m-1),(x0-1,m-2),(x0-2,m-2),(x0+2,m),(x0+2,m+1),(x0+3,m+1),(x0+3,m+2),(x0+4,m+2)})
    G['Ł']=(adv,P|S)
    return G
BASE=dict(zip('ąćęłńóśźżĄĆĘŁŃÓŚŹŻ','acelnoszzACELNOSZZ'))
def comp(d):
    o=bytearray();i=0;n=len(d)
    def best(i):
        r=(0,0)
        for off in range(1,min(i,255)+1):
            k=0
            while i+k<n and k<257 and d[i+k]==d[i+k-off]:k+=1
            if k>r[0]:r=(k,off)
        z=0
        while i+z<n and z<255 and d[i+z]==0:z+=1
        return r,z
    lit=bytearray()
    def emit(c,off=None):
        l=len(lit)+1;a=l if l<8 else 0;t=a|((c&15 if 0<c<16 else 0)<<4)|(8 if off else 0)
        o.append(t)
        if a==0:o.append(l)
        if not 0<c<16:o.append(c)
        o.extend(lit);lit.clear()
        if off:o.append(off)
    while i<n:
        (k,off),z=best(i)
        if k>=3 and k>z+1:emit(k-2,off);i+=k
        elif z>=1:emit(z);i+=z
        else:
            lit.append(d[i]);i+=1
            if len(lit)==254:emit(0)
    if lit:emit(0)
    return bytes(o)
def build(src=SRC,ver=VER):
    b0=open(src,'rb').read();b=bytearray(b0);regions=[]
    left=None
    for o in(0x368d0,0x3811c):
        f=Font(b0,o);small=o==0x368d0;C,rs,rl,g0,ul,ll,ty=f.cms[-1];G=accents(f,small)
        gl=[]
        for ch in sorted(G,key=ord):
            adv,P=G[ch];gl.append((ord(ch),adv)+pack(P)+(BASE[ch],))
        if small:
            i,adv,w,h,x,y=f.raw(f.map[0x3a9]);gl.append((0x3a9,adv,b0[f.bm+i:f.bm+i+(w*h+7)//8],w,h,x,y,None))
        p=f.raw(g0)[0];end=f.gd-f.bm
        for q in range(f.bm+p,f.gd):b[q]=0
        assert len(gl)<=ll
        for k,(cp,adv,bm,w,h,x,y,bs) in enumerate(gl):
            g=g0+k;b[f.bm+p:f.bm+p+len(bm)]=bm
            struct.pack_into('<IBBbb',b,f.gd+8*g,p|adv<<20,w,h,x,y)
            struct.pack_into('<H',b,ul+2*k,cp-0xd3)
            b[f.kl+g]=b0[f.kl+f.map[ord(bs)]] if bs else 0;b[f.kr+g]=b0[f.kr+f.map[ord(bs)]] if bs else 0
            p+=len(bm)
        assert p<=end
        for k in range(len(gl),ll):
            struct.pack_into('<IBBbb',b,f.gd+8*(g0+k),0,0,0,0,0);struct.pack_into('<H',b,ul+2*k,0)
        struct.pack_into('<IH',b,C,0xd3,gl[-1][0]-0xd3+1);struct.pack_into('<H',b,C+16,len(gl))
        regions+= [(f.bm+f.raw(g0)[0],f.gd),(f.gd+8*g0,f.gd+8*(g0+ll)),(ul,ul+2*ll),(C,C+20),(f.kl+g0,f.kl+g0+ll),(f.kr+g0,f.kr+g0+ll)]
        if not small:left=[f.bm+p+4&~3,f.gd]
        print('font',hex(o),'wolne',end-p)
    d0,e=dec(b0,0x3e490,0x4c0);d=bytearray(d0);q=left[0];seen={}
    for off,t in T.items():
        if off==0xdc:t=ver
        for ch in t:assert True
        s=t.encode()+b'\0'
        if s not in seen:
            assert q+len(s)<=left[1];b[q:q+len(s)]=s;seen[s]=q+B;q=q+len(s)+3&~3
        old=struct.unpack_from('<I',d0,off)[0]-B;olds=b0[old:b0.index(b'\0',old)].decode()
        assert any(ord(c)>0x2e80 for c in olds),(hex(off),olds)
        struct.pack_into('<I',d,off,seen[s])
    z=comp(bytes(d));print('dane',len(z),'oryg',e-0x3e490)
    assert dec(z,0,0x4c0)[0]==bytes(d)
    assert q+len(z)<=left[1]
    b[q:q+len(z)]=z;assert struct.unpack_from('<I',b,0x3e470)[0]==B+0x3e490
    struct.pack_into('<I',b,0x3e470,B+q);q+=len(z);print('zostalo',left[1]-q)
    regions.append((0x3e470,0x3e474))
    for a in(0x6b3c,0x9ae4):
        assert b0[a:a+8]=='中文'.encode()+b'\0\0';b[a:a+8]=b'Polski\0\0';regions.append((a,a+8))
    assert b0[0x8d78:0x8d84]=='(厂家)'.encode()+b'\0'*4;b[0x8d78:0x8d84]=b' (fabr.)\0\0\0\0';regions.append((0x8d78,0x8d84))
    assert len(b)==len(b0)
    for i in range(len(b)):
        if b[i]!=b0[i]:assert any(x<=i<y for x,y in regions),hex(i)
    return bytes(b),regions
