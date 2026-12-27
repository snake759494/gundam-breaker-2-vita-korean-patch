"""mis.py N 출력 : 행거(카운터 앞)에서 N번 임무를 받아 출격. 단계마다 찍음"""
import sys,time; sys.path.insert(0,'tools')
import emu,center,bot
from dt import *
from PIL import Image
N=int(sys.argv[1]); out=sys.argv[2]; S=[]
def s():
    im=emu.shot('shots/x.png'); im and S.append(im.resize((639,362)))
def k(x,g=.7): emu.key(x); time.sleep(g)
d=center.table(); nf,R=tdt.parse(d); mp=next(d[r[0]+(r[3][1]&4095)] for r in R[1:] if d[r[0]+(r[3][0]&4095)]==N)
center.go(N)
if bot.hang(emu.shot('shots/x.png')): k('circle',5)
# 지금 지도 = 첫 칸(SPACE)이라 가정, 아니면 인자 at=n
at=next((int(a[3:]) for a in sys.argv if a.startswith('at=')),1)
mp={6:5,5:6}.get(mp,mp)  # 표의 지도 번호 → 탭 순서
n=(mp-at)%8
for _ in range(min(n,8-n)): k('r' if n<=4 else 'l',.8)
s(); k('circle',1.2); k('circle',2); s()
for _ in range(0): k('r',.6); s()
k('circle',5); s(); k('cross',1.5); s()
bot.dn('start'); time.sleep(3); s(); bot.dn('start',False); time.sleep(3); s()
W=Image.new('RGB',(1278,(len(S)+1)//2*362)); [W.paste(x,(i%2*639,i//2*362)) for i,x in enumerate(S)]; W.save(out)
