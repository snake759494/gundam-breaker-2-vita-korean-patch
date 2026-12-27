"""점검용: 셋업의 스크래치·웨폰 빌드 잠금을 실행 중 메모리에서만 푼다"""
import sys;sys.path.insert(0,'tools')
import mem,emu
h=mem.open_proc(int(open(emu.PIDFILE).read()))
b=b''.join((mem.read(h,0x481000000+i,4096) or bytes(4096)) for i in range(0,0x760000,4096)); print(hex(len(b)))
E=open('orig/eboot.elf','rb').read()
for v in (0x811f930a,0x811f9374):
    o=v-0x81000000+0xe0; p=E[o-8:o+8]; i=b.find(p); print(hex(i+8),b.count(p))
    if i>=0:
        a=0x481000000+i+8; print(mem.write(h,a,b'\x23\xe0'),mem.read(h,a,2).hex())
