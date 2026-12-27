"""도움말 삽화 72장: 상자 안 글자를 재어 지우고 같은 자리·높이·색으로 한글을 씀. 좌표는 원그림(512x160) 기준"""
import sys,pickle,re,os; sys.path.insert(0,'tools')
from draw import *
import build
_K=build.ko(); D={}
for n,j,_ in pickle.load(open('text/src.pkl','rb')):
    if n in _K: D.setdefault(j.replace(' ','').replace('・',''),_K[n])
G='''クライフォーザムーン=크라이 포 더 문
アセンブル=어셈블
スクラッチ=스크래치
ウェポンビルド=웨폰 빌드
ペイント=페인트
機体ネーム編集=기체 이름 편집
フォトグラフ=포토그래프
プレイスタイル=플레이 스타일
パスワード=비밀번호
ハンガーコメント=행거 코멘트
お気に入り=즐겨찾기
武器カテゴリ=무기 카테고리
ウェザリングメニュー=웨더링 메뉴
グローカラー=글로 컬러
色相=색상
彩度=채도
明度=명도
テキスト=텍스트
ボイス=음성
ムービー=동영상
アップロード=업로드
ダウンロード=다운로드
総キャパシティ=총 커패시티
フライトユニット装備型=플라이트 유닛 장비형
ガンダムMk-ⅡCADチップ=건담 Mk-Ⅱ CAD칩
高純度ポリエチレン=고순도 폴리에틸렌
アルミニウム合金=알루미늄 합금
モジュールスロット=모듈 슬롯
格闘攻撃力=격투 공격력
パーツ外し補正=파츠 분리 보정
近接攻撃力=근접 공격력
射撃攻撃力=사격 공격력
総コスト=총 코스트'''
D.update(l.split('=') for l in G.split('\n'))
MISS=[]
def tr(t):
    if '|' in t: return t.split('|')[1]
    m=re.match(r'(.*?)((?: x\d+| \+\d+%?)?)$',t); k=m[1].replace(' ','').replace('・','')
    if k in D and '\n' not in D[k]: return re.sub(r'<.*?>','',D[k])+m[2]
    MISS.append(t); return t
def one(a,x0,y0,x1,y1,t,o=''):
    """o: d=밝은 바탕 어두운 글자, c=가운데, r=오른쪽, hN=높이 고정, wN=폭 한계 오른쪽 끝"""
    t=tr(t).replace('ν','v'); S=a[y0:y1,x0:x1,:3].astype(np.float32); L=S.mean(2)
    bg=cv2.medianBlur(np.pad(L,20,'reflect').astype(np.uint8),2*max(7,(y1-y0)//2)+1)[20:-20,20:-20].astype(np.float32)
    bg=np.median(L,1,keepdims=True) if 'm' in o else bg; E=(bg-L) if 'd' in o else (L-bg); E=E.clip(0)
    q=np.percentile(E,98.5); m=E>q*.42
    if q<8: print('흐림',t,q)
    # 외톨이 점 빼고 잉크 상자
    ys=np.flatnonzero(m.sum(1)>=2); xs=np.flatnonzero(m.sum(0)>=1); iy0,iy1,ix0,ix1=ys[0],ys[-1]+1,xs[0],xs[-1]+1
    M=cv2.dilate((E>q*.16).astype(np.uint8),np.ones((3,3),np.uint8)); C=np.median(S[E>q*.72],0)
    pad=5; X0,Y0,X1,Y1=max(0,x0-pad),max(0,y0-pad),min(512,x1+pad),min(160,y1+pad); Q=a[Y0:Y1,X0:X1,:3].copy(); MM=np.zeros(Q.shape[:2],np.uint8); MM[y0-Y0:y1-Y0,x0-X0:x1-X0]=M
    Q=cv2.inpaint(Q,MM,3,cv2.INPAINT_TELEA)
    if 'g' in o or 'd' not in o:   # 지운 자리만 살짝 고름
        B=cv2.GaussianBlur(Q,(0,0),1.6); Q=np.where(MM[:,:,None]>0,B,Q)
    S=Q[y0-Y0:y1-Y0,x0-X0:x1-X0].astype(np.float32)
    h=re.search(r'h([\d.]+)',o); h=float(h[1]) if h else iy1-iy0; w=re.search(r'w(\d+)',o); lim=(int(w[1])-x0-ix0) if w else max(ix1-ix0,(x1-x0-ix0-1) if 'c' not in o and 'r' not in o else x1-x0-2)
    al='c' if 'c' in o else 'r' if 'r' in o else 'l'; px={'l':ix0,'c':(ix0+ix1)/2,'r':ix1}[al]
    A=cover(t,'H' if 'H' in o else 'B' if h>9 else 'E',h*.95,lim); F=np.clip(ds(place(S.shape[:2],*A,px,iy0,iy1 if 't' not in o else iy0+h,al))*1.12,0,1)[:,:,None]
    if 'k' in o:  # 어두운 둘레
        H=cv2.GaussianBlur(F[:,:,0].astype(np.float32),(0,0),1.5)[:,:,None]*1.6; S=S*(1-np.clip(H,0,.75))
    S=S*(1-F)+C*F; a[y0:y1,x0:x1,:3]=np.clip(S,0,255).round()
# 표: 번호 → [(x0,y0,x1,y1,'일본어' 또는 '일본어|한국어',옵션)] ; 좌표는 모아 보기(w*.png) 기준이라 뒤에서 옮김
from howspec import SP,SAME
def make():
    O={}
    for n,L in SP.items():
        a=np.array(Image.open(f'img/how/{n:02d}.png').convert('RGBA')); ox=(n%18%2)*520; oy=(n%18//2)*176+14
        for r in L:
            x0,y0,x1,y1,t=r[:5]; o=r[5] if len(r)>5 else ''; ox_,oy_=(0,0) if 'n' in o else (ox,oy)
            try: one(a,max(0,x0-ox_),max(0,y0-oy_),min(512,x1-ox_),min(160,y1-oy_),t,o)
            except Exception as e: print('실패',n,t,type(e).__name__,e)
        O[n]=a
    for n,m in SAME.items(): O[n]=O[m]
    return O
if __name__=='__main__':
    O=make(); os.makedirs('img/howko',exist_ok=True); [Image.fromarray(a).save(f'img/howko/{n:02d}.png') for n,a in O.items()]
    print(len(O),'장. 사전에 없는 말:',MISS)
    ns=[int(x) for x in sys.argv[1:]] or sorted(SP)
    for i in range(0,len(ns),10):
        Q=Image.new('RGB',(1552,5*326),(70,70,70)); d=ImageDraw.Draw(Q)
        for j,n in enumerate(ns[i:i+10]):
            x,y=(j%2)*776,(j//2)*326; 
            Q.paste(Image.open(f'img/how/{n:02d}.png').convert('RGB').resize((768,160*768//512*1)).crop((0,0,768,240)).resize((512,160)).resize((256,80)),(x,y+242)); Q.paste(Image.fromarray(O[n]).convert('RGB').resize((768,240),Image.LANCZOS),(x,y)); d.text((x+260,y+244),str(n),fill='yellow')
        Q.save(f'shots/v{i//10}.png')
