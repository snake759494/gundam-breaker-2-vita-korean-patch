"""점검용 치트: 내 기체 체력 유지, 적 체력 1. god.py 초"""
import sys,struct,time; sys.path.insert(0,'tools')
import mem
import numpy as np
h=mem.open_proc(int(open('emu.pid').read()))
def step(lo=0x481000000,hi=0x483000000,show=False):
    n=0
    for b,s in mem.regions(h):
        if b+s<=lo or b>=hi: continue
        b0=max(b,lo); d=mem.read(h,b0,min(b+s,hi)-b0) or b''; a=np.frombuffer(d[:len(d)//4*4],'<u4'); f=a.view('<f4')
        i=np.flatnonzero(a==0x818a89b4); i=i[i+16<len(a)]
        with np.errstate(invalid='ignore'): k=i[(f[i+12]>=50)&(f[i+12]<1e7)&(f[i+13]>0)&(f[i+13]<=f[i+12])&(a[i+2]==0xbf800000)]
        for j in k:
            j=int(j); me=a[j+5]<16; en=a[j+5]==0xffffffff and a[j+4]!=4096 and f[j+12]!=50000; A=b0+j*4+52
            if show: print(hex(A),hex(a[j+1]),a[j+4],hex(a[j+5]),f[j+12],f[j+13])
            if me: mem.write(h,A,struct.pack('<f',float(f[j+12])))
            elif en and f[j+13]>1: mem.write(h,A,struct.pack('<f',1.0)); n+=1
    return n
if __name__=='__main__':
    t=time.time(); T=float(sys.argv[1])
    while time.time()-t<T: step(); time.sleep(.7)
