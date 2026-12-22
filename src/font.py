import struct
B=0x8006000
class Font:
    def __init__(s,b,o):
        s.o=o;s.lh,s.bl=struct.unpack_from('<hh',b,o+8)
        s.D=struct.unpack_from('<I',b,o+16)[0]-B
        s.bm,s.gd,s.cm,s.kd=[x-B for x in struct.unpack_from('<4I',b,s.D)]
        s.n=struct.unpack_from('<H',b,s.D+18)[0]&511
        s.map={};s.cms=[]
        for i in range(s.n):
            C=s.cm+i*20;rs,rl,g,ul,ol,ll,ty=struct.unpack_from('<IHHIIHB',b,C);s.cms.append((C,rs,rl,g,ul-B,ll,ty))
            if ty==2:
                for k in range(rl):s.map[rs+k]=g+k
            else:
                for k in range(ll):s.map[rs+struct.unpack_from('<H',b,ul-B+2*k)[0]]=g+k
        s.kl,s.kr=[x-B for x in struct.unpack_from('<4I',b,s.kd)[1:3]];s.kv=struct.unpack_from('<I',b,s.kd)[0]-B
        s.b=b
    def raw(s,g):
        a,=struct.unpack_from('<I',s.b,s.gd+8*g);w,h,x,y=struct.unpack_from('<BBbb',s.b,s.gd+8*g+4);return a&0xfffff,a>>20,w,h,x,y
    def glyph(s,ch):
        i,adv,w,h,x,y=s.raw(s.map[ord(ch)] if isinstance(ch,str) else ch);P=set()
        for k in range(w*h):
            if s.b[s.bm+i+k//8]>>(7-k%8)&1:P.add((x+k%w,y+h-1-k//w))   # y up from baseline
        return adv,P
def pack(P):
    x0=min(x for x,y in P);x1=max(x for x,y in P);y0=min(y for x,y in P);y1=max(y for x,y in P);w=x1-x0+1;h=y1-y0+1
    o=bytearray((w*h+7)//8);k=0
    for y in range(y1,y0-1,-1):
        for x in range(x0,x1+1):
            if (x,y) in P:o[k//8]|=0x80>>k%8
            k+=1
    return bytes(o),w,h,x0,y0
def show(gs,hi=20,lo=-6):
    L=[]
    for y in range(hi,lo,-1):
        r='%3d '%y
        for adv,P in gs:r+=''.join('#' if (x,y) in P else ('_' if y==0 else '.') for x in range(-1,max(adv//16+2,2)))+' '
        L.append(r)
    print('\n'.join(L))
