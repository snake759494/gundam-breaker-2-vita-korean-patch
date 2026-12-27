"""텍스처(0xfc397bb3) ↔ RGBA. 머리 12바이트: w,h,(형식 4),(기타 4); 뒤에 모튼 순서 BC 자료(밉맵 있으면 이어짐)"""
import sys,struct; sys.path.insert(0,'tools')
import gxt,numpy as np
F={0x1d004112:0x85000000,0x1d204112:0x87000000}
def wrapg(d,f=None):
    w,h,k=struct.unpack_from('<2HI',d); f=f or F[k]
    return b'GXT\0'+bytes(28)+struct.pack('<6I4H',64,len(d)-12,0,0,0,f,w,h,1,0)+d[12:]
def dec(d,f=None): return gxt.dec(wrapg(d,f))
def enc(d,img): return d[:12]+gxt.enc(wrapg(d),img)[64:]
