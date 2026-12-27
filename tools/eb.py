"""eb.py: 실행파일 고치기 → out/eboot.bin"""
import struct,sys,os; sys.path.insert(0,'tools')
import mkself
def rd(v): return v-0x81000000+0xe0 if v<0x818d5e44 else v-0x818d6000+0x8d5f40
def make():
    d=bytearray(open('orig/eboot.elf','rb').read()); T=0x818d8724
    # 아카이브 찾는 순서: 006(한글) → 005 → 004 → 000 … 표의 주소는 재배치 대상이라 번호와 접두사 글만 바꾼다
    for i,n in ((0,6),(1,5),(2,5),(3,4),(4,4),(5,0)): struct.pack_into('<h',d,rd(T+8*i+4),n)
    for a,s in ((0x817e98c4,b'GP/collision/'),(0x817e98d4,b'GP/csv/')):
        o=rd(a); assert d[o:o+len(s)]==s; d[o+3]=0
    for l in open('text/ko/eboot.txt',encoding='utf8'):
        a,j,k=l.rstrip('\n').split('|'); a=int(a,16); j=j.encode(); k=k.encode()
        assert d[a:a+len(j)+1]==j+b'\0',l; e=a+len(j)
        while d[e]==0 and e%4!=3 : e+=1
        assert len(k)<=max(len(j),e-a),l; d[a:a+max(len(j),len(k))]=k.ljust(max(len(j),len(k)),b'\0')
    return d
if __name__=='__main__':
    os.makedirs('out',exist_ok=True); b=mkself.make(bytes(make()),open('base/PCSG00412/eboot.bin','rb').read()); open('out/eboot.bin','wb').write(b); print(len(b))
