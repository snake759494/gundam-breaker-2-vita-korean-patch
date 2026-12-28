"""cfgtry.py 출력 키=값… : 새 에뮬 설정을 바꿔 켜고 행거까지 가서 찍기"""
import sys,re,time; sys.path.insert(0,'tools')
import emu; C='tools/'+emu.VD.replace(chr(92),'/')+'/config.yml'
emu.kill(); s=open(C,encoding='utf8').read()
for a in sys.argv[2:]: k,v=a.split('=',1); s,n=re.subn(rf'(?m)^{k}: .*$',f'{k}: {v}',s); assert n==1,k
open(C,'w',encoding='utf8').write(s); emu.launch(); t=time.time(); time.sleep(18)
from PIL import Image; import numpy as np
while time.time()-t<85:
    im=emu.shot('shots/c.png')
    if im:
        a=np.asarray(im.resize((960,544))).astype(int)
        q=a[258:278,125:280]
        if ((q[...,2]>200)&(q[...,0]<170)).mean()>.08: break
    emu.key('circle' if 1 else '',gap=.1); time.sleep(.5)
time.sleep(2); im=emu.shot(sys.argv[1]); print(round(time.time()-t),im and im.size)
