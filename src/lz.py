def dec(b,p,n):
    out=bytearray()
    while len(out)<n:
        t=b[p];p+=1
        l=t&7
        if l==0:l=b[p];p+=1
        c=t>>4
        if c==0:c=b[p];p+=1
        out+=b[p:p+l-1];p+=l-1
        if t&8:
            o=b[p];p+=1
            s=len(out)-o
            for k in range(c+2):out.append(out[s+k])
        else: out+=bytes(c)
    assert len(out)==n,len(out)
    return bytes(out),p
