"""talk.py 이름 출력 임무… : 진행 그림에서 인물 창이 뜬 칸·메뉴처럼 특이한 칸만 모음"""
import sys,glob
import numpy as np
from PIL import Image
n,o,*M=sys.argv[1:]; T=[]
for m in M:
    c=0
    for p in sorted(glob.glob(f'shots/{n}_{m}_[0-9]*.png')):
        I=Image.open(p).convert('RGB')
        for y in range(0,I.height-200,240):
            for x in range(0,1278,426):
                t=I.crop((x,y,x+426,y+240)); a=np.asarray(t).astype(int)
                q=a[196:206,14:78]; blue=((q[...,2]>140)&(q[...,2]-q[...,0]>50)).mean()
                hud=(a[2:30,60:115].min(-1)>200).mean()
                if a.mean()<2: continue
                if blue>.45 or hud<.03: T.append(t); c+=1
    print(m,c,end=' | ')
T=T[:int(72)] if len(T)>72 else T
W=Image.new('RGB',(1278,(len(T)+2)//3*240)); [W.paste(t,(i%3*426,i//3*240)) for i,t in enumerate(T)]; W.save(o); print(W.size)
