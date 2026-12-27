"""tdt.py: 2dt 표(0x2c1cf0e2) 풀기·다시 싸기. 표 = u32 칸수, u32 줄수, 줄마다 {u32 자료, u8 칸수, u24 칸표}; 칸 = u16 (종류<<12 | 자료 안 위치). 종류 0 = 글(끝 0), 7 = 없음"""
import struct,zlib
def parse(d):
    nf,n=struct.unpack_from('<2I',d); R=[]
    for i in range(n):
        o,s=struct.unpack_from('<2I',d,8+8*i); k=s&255; s>>=8
        R.append([o,k,s,list(struct.unpack_from('<%dH'%k,d,s))])
    return nf,R
def rows(d):
    """[(줄, 칸, 글)]"""
    nf,R=parse(d); out=[]
    for i,(o,k,s,F) in enumerate(R):
        for j,f in enumerate(F):
            if f>>12==0:
                p=o+(f&4095); e=d.index(b'\0',p); out.append((i,j,d[p:e]))
    return out
def build(d,ch):
    """ch {(줄,칸): bytes} → 새 표"""
    nf,R=parse(d); n=len(R)
    if not n: return d
    base=R[0][0]; head=bytearray(d[:base]); blob=bytearray(); done={}
    ends=sorted({r[0] for r in R}|{len(d)}); nxt={a:b for a,b in zip(ends,ends[1:])}
    grp={}
    for i,r in enumerate(R): grp.setdefault(r[0],[]).append(i)
    assert min(grp)==base
    for o in ends:
        if o==len(d) and o not in grp: break
        z=nxt.get(o,o); body=d[o:z]; no=base+len(blob); 
        act=[i for i in grp[o] if R[i][1]]
        cs={}
        for i in act:
            for j,f in enumerate(R[i][3]):
                if (i,j) in ch: cs[f&4095]=ch[(i,j)]
        if cs:
            nb=bytearray(); p=0; mp=[]
            for a in sorted(cs):
                e=body.index(b'\0',a); nb+=body[p:a]+cs[a]; mp.append((a,len(cs[a])-(e-a))); p=e
            nb+=body[p:]
            for i in act:
                for j,f in enumerate(R[i][3]):
                    if f>>12==7: continue
                    a=f&4095; b=a+sum(x for q,x in mp if q<a); assert b<4096,(i,j,b)
                    struct.pack_into('<H',head,R[i][2]+2*j,(f&0xf000)|b)
            body=bytes(nb)
        blob+=body
        for i in grp[o]: struct.pack_into('<I',head,8+8*i,no)
    return bytes(head+blob)
def wrap(raw,new):
    """원본 항목 머리 + BILZ"""
    c=zlib.compress(new,9); return raw[:0x80]+b'BILZ'+struct.pack('>3I',len(new),len(c),7)+c
