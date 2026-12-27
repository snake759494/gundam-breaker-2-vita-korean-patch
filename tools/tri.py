"""두 곳에서 본 지도 표시 방향으로 목표 자리 계산 → (x,z). tri.py go : 가 보기"""
import sys,time; sys.path.insert(0,'tools')
import bot,emu,numpy as np
me=lambda:next((u for u in bot.units() if u['who']==0),None)
def ic(n=8):
    for _ in range(n):
        im=emu.shot('shots/x.png'); d=im and bot.icon(im)
        if d: return d
        time.sleep(.3)
def look():
    m=me(); d=ic()
    return (m['p'],d) if m and d else None
def tri(P):
    A=[];B=[]
    for p,d in P: n=np.array([-d[1],d[0]])/np.hypot(*d); A.append(n); B.append(n@[p[0],p[2]])
    x,*_=np.linalg.lstsq(np.array(A),np.array(B),rcond=None); return x
if __name__=='__main__':
    a=look(); print(a)
    if a and np.hypot(*a[1])>42:
        m=me(); d=np.array(a[1])/np.hypot(*a[1]); s=np.array([-d[1],d[0]])
        bot.goto(m,m['p'][0]+s[0]*14,m['p'][1]+2,m['p'][2]+s[1]*14); time.sleep(1.2); b=look(); print(b); t=tri([a,b]) if b else None
    elif a: t=np.array([a[0][0]+a[1][0],a[0][2]+a[1][1]])
    print('목표',t)
    if len(sys.argv)>1 and t is not None:
        y=a[0][1]
        for q in range(4):
            m=me(); bot.goto(m,float(t[0]),y+1+q*3,float(t[1])); time.sleep(1); m=me(); print(m and m['p'])
            if m and abs(m['p'][1]-y)<12: break
        bot.tap('square',2)
    emu.shot('shots/x1.png')
