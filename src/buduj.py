# Etap 3: tryby pomiaru (modes.c) i gotowy plik
import sys,struct,json,subprocess,os,hashlib
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import funkcje as B2
from funkcje import asm,splash,B
from PIL import Image
def build3():
    b0,S=B2.build2('Wersja:V0.4 PL9');src=open(B2.B1.SRC,'rb').read();b=bytearray(b0);R=[]
    def put(o,new,old):
        assert bytes(b[o:o+len(old)])==old,(hex(o),bytes(b[o:o+len(old)]).hex());b[o:o+len(new)]=new;R.append((o,o+max(len(new),len(old))))
    im=splash().quantize(16,dither=Image.Dither.NONE);p=(im.getpalette()+[0]*48)[:48];px=im.tobytes()
    d=b''.join(bytes((p[3*i+2],p[3*i+1],p[3*i],255)) for i in range(16))+bytes(px[i]<<4|px[i+1] for i in range(0,len(px),2))
    assert len(d)==12352
    r=subprocess.run(['bash',os.path.join(HERE,'mk.sh'),hex(S['hmeas'])],capture_output=True,text=True);print(r.stdout[-400:]);
    if r.returncode or 'Trace' in r.stderr:print(r.stderr[-2000:]);raise SystemExit
    code=open(os.path.join(HERE,'m.bin'),'rb').read();y=json.load(open(os.path.join(HERE,'sym.json')))
    base=0x2d2dc+12352;off=0x30320-base;assert off>=0
    blk=d+b'\0'*off+code;assert len(blk)<=25600,len(blk);blk+=b'\0'*(25600-len(blk))
    put(0x2d2dc,blk,bytes(b[0x2d2dc:0x2d2dc+25600]))
    put(0x336dc,struct.pack('<II',0x0c040009,12352),struct.pack('<II',0x0c04000a,25600))
    bl=lambda a,t:asm(f'bl #{t&~1}',a)
    put(0x2398c,bl(0x802998c,y['h_loop']),bl(0x802998c,0x8010928))
    put(0x424e,bl(0x800a24e,y['h_meas']),bl(0x800a24e,S['hmeas']))
    put(0x36e6,bl(0x80096e6,y['h_key']),src[0x36e6:0x36ea])
    put(0xa122,bl(0x8010122,y['h_date']),bl(0x8010122,0x8024074))
    put(0x747e,bl(0x800d47e,y['h_vunit']),bl(0x800d47e,0x80233ba))
    put(0x73b0,bl(0x800d3b0,y['h_vlab']),bl(0x800d3b0,0x8024000))
    put(0x77fa,bl(0x800d7fa,y['h_dig']),src[0x77fa:0x77fe])
    put(0x3e488,struct.pack('<I',0x13800),struct.pack('<I',0x12db8))
    assert len(b)==len(src)==255556
    for i in range(len(b)):
        if b[i]!=b0[i]:assert any(x<=i<z for x,z in R),hex(i)
    print('kod trybow',len(code),'wolne',25600-12352-off-len(code))
    return bytes(b),S,y
if __name__=='__main__':
    want='1f4626477f69fc822602971de306bcff3f52b122296ef78bd1e8e9725885935c'
    assert hashlib.sha256(open(B2.B1.SRC,'rb').read()).hexdigest()==want,'to nie jest oryginalny V0.4'
    b,_,_=build3();out=sys.argv[1] if len(sys.argv)>1 else 'HRM-10_V0.4_PL9.bin'
    open(out,'wb').write(b);print(out,hashlib.sha256(b).hexdigest())
