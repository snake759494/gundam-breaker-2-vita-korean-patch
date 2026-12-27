import struct,sys,zlib,mmap,os
class G:
    def __init__(s,p):
        s.f=open(p,'rb'); assert s.f.read(4)==b'GDAT'; n=struct.unpack('>I',s.f.read(4))[0]
        r=s.f.read(16*n); s.e=[struct.unpack_from('>4I',r,16*i) for i in range(n)]; s.d={(a,b):(o,z) for a,b,o,z in s.e}
    def raw(s,k): o,z=s.d[k]; s.f.seek(o); return s.f.read(z)
    def get(s,k):
        r=s.raw(k)
        if r[0x80:0x84]!=b'BILZ': return r
        u,c,l=struct.unpack_from('>3I',r,0x84); return zlib.decompress(r[0x90:0x90+c]) if l else r[0x90:0x90+c]
