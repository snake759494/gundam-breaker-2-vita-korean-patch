"""dxtfix.py: 전투 도색 압축 셰이더가 쓰는 r80~r82를 80칸 안으로 옮긴다(명령 수·순서·뜻은 그대로)
 최소색 r80,81,82→r76,77,78(첫 픽셀의 남는 칸) / 둘째 픽셀 r78..81→r10..13 / 좌표 r11→r79, r12→r17"""
import sys,struct;sys.path.insert(0,'tools')
from usse import *
SIG=0xe001c400e9c00300; N=341
FIX={ # 명령: [(칸,새값)...]  6비트 칸은 번호/2
0xe001c400e9c00300:[('o',10)],
0x4091000421600283:[('g',79)],0x4081000421800203:[('g',17)],
0xf02404040002004e:[('z',10)],0xf02404040002004f:[('z',11)],0xf024040400020050:[('z',12)],0xf024040400020051:[('z',13)],
0x38000d2003a00f00:[('j',38)],0x38000d1001a40f00:[('j',39)],0x2040110810f400d2:[('z',78)],0x40400d9c0f81a852:[('q',38),('w',39)],
0x5081000820202880:[('m',77)],0x5081000820402800:[('m',76)],0x38800508021c0a00:[('u',38)],0x508100082a000700:[('j',76)],0x508100082a200080:[('j',77)],
0x3880050802a00040:[('j',38)],0x08244184004411e8:[('j',38)],0x40400dbc0fd9a74a:[('q',5)],0x3880050802000a00:[('u',38)],0x3880050802a001c0:[('j',38)],
0x18a18bc40f5d0128:[('B',38)],0x18a18b840f9d1128:[('B',38)],0x40c1002020200600:[('q',8),('v',1)],0x4081002020000580:[('q',39),('v',1)]}
def fix(d):
    """d 안의 이 셰이더 코드를 찾아 고친다. (새 데이터, 바꾼 명령 수)"""
    d=bytearray(d); p=d.find(struct.pack('<Q',SIG)); assert p>0 and d.find(struct.pack('<Q',SIG),p+1)<0
    s=p-6*8+0; n=0; g=d.rfind(b'GXP\0',0,p); s=g+0x40+struct.unpack_from('<I',d,g+0x40)[0]; assert struct.unpack_from('<I',d,g+0x3c)[0]==N
    seen={}
    for i in range(N):
        v=struct.unpack_from('<Q',d,s+8*i)[0]
        if v in FIX:
            w=v
            for c,x in FIX[v]: w=setf(w,c,x)
            struct.pack_into('<Q',d,s+8*i,w); seen[v]=seen.get(v,0)+1
    assert seen=={k:1 for k in FIX},seen; return bytes(d),len(seen)
