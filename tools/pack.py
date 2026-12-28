"""pack.py [버전]: 실기용(PSVita)과 Vita3K용을 언제나 함께 만든다 — 완성 묶음과 xdelta 묶음, 되돌려 맞춰 봄 (원본은 공개 목록의 MD5로 확인)
두 버전은 Vita3K용에서 색 고친 셰이더가 든 006 묶음 하나만 다르다(tools/mkv3k.py)"""
import os,sys,shutil,hashlib,json,subprocess,glob
from concurrent.futures import ThreadPoolExecutor
W=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); G=os.path.dirname(W); sys.path.insert(0,W+'/tools')
VER=sys.argv[1] if len(sys.argv)>1 else 'v1.0'; T='PCSG00412'; XD=os.path.join(G,'xdelta.exe')
ED={'PSVita':'실기용','Vita3K':'Vita3K용'}; RP={e:f'{G}/GundamBreaker2_KR_{e}' for e in ED}; XP={e:f'{G}/GundamBreaker2_KR_{e}_xdelta' for e in ED}; TOP={'PSVita':'rePatch','Vita3K':'Vita3K_app'}
def md(p,k='md5'):
    h=hashlib.new(k)
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
EB=W+'/base/PCSG00412/eboot.bin'; M6='masterPSP2/GxArchivedFile006.dat'; L=[('app',EB,W+'/out/eboot.bin','eboot.bin','eboot.bin'),('app',EB,W+'/out/GxArchivedFile006.dat',M6,'eboot.bin','PSVita'),('app',EB,W+'/out/vita3k/GxArchivedFile006.dat',M6,'eboot.bin','Vita3K')]
assert os.path.getmtime(L[2][2])>=os.path.getmtime(L[1][2]),'mkv3k.py를 먼저 돌릴 것'
mv=W+'/v3kpref/ux0/app/PCSG00412/finalizedPSP2/GP/movie/'
for q in sorted(glob.glob(W+'/base/movie/*.usm')): n=os.path.basename(q); r='finalizedPSP2/GP/movie/'+n; L.append(('app',q,mv+n,r,r))
S=W+'/v3kpref/ux0/app/PCSG00412/sce_sys/manual/'
for q in sorted(glob.glob(W+'/img/man/*.png')): n=os.path.basename(q); L.append(('sys',S+n,q,'sce_sys/manual/'+n,'sce_sys/manual/'+n))
for q in ('livearea/contents/frame5.png','livearea/contents/frame7.png','livearea/contents/gate.png','livearea/contents/template.xml','param.sfo'): L.append(('sys',W+'/base/'+q,W+'/out/sce_sys/'+q,'sce_sys/'+q,'sce_sys/'+q))
OUT={e:{'app':TOP[e]+'/'+T,'sys':'선택_sce_sys/'+T} for e in ED}
for d in (*RP.values(),*XP.values()):
    if os.path.isdir(d): shutil.rmtree(d)   # 둘 다 이 스크립트가 만든 폴더
def one(e):
    k,o,n,q,s=e[:5]; to=e[5:] or tuple(ED)
    if md(o)==md(n): return None
    x=f'{XP[to[0]]}/delta/{k}/{q}.xdelta'; os.makedirs(os.path.dirname(x),exist_ok=True)
    subprocess.run([XD,'-e','-f','-0','-S','none','-A','-s',o,n,x],check=True,capture_output=True)
    t=x+'.chk'; subprocess.run([XD,'-d','-f','-s',o,x,t],check=True,capture_output=True)
    ok=md(t,'sha256')==md(n,'sha256'); os.remove(t); assert ok,q
    for v in to:
        r=f'{RP[v]}/{OUT[v][k]}/{q}'; os.makedirs(os.path.dirname(r),exist_ok=True); shutil.copyfile(n,r)
        if v!=to[0]: y=f'{XP[v]}/delta/{k}/{q}.xdelta'; os.makedirs(os.path.dirname(y),exist_ok=True); shutil.copyfile(x,y)
    return dict(editions=list(to),kind=k,path=q,source=s,source_size=os.path.getsize(o),source_md5=md(o),xdelta_size=os.path.getsize(x),xdelta_sha256=md(x,'sha256'),output_size=os.path.getsize(n),output_md5=md(n),output_sha256=md(n,'sha256'))
# 원본이 공개된 목록의 원본과 같은지 (배포 zip은 암호화되어 있어 바로 비교할 수 없음)
REF={r['path']:r['source_md5'] for r in json.load(open(W+'/repo/release_manifest.json',encoding='utf8'))['files']}
bad=[e[3] for e in L if REF.get(e[3],md(e[1]))!=md(e[1])]; print('원본 확인',bad or '모두 같음'); assert not bad
with ThreadPoolExecutor(3) as P: F=[r for r in P.map(one,L) if r]
F.sort(key=lambda r:(r['kind'],r['path'],r['editions']))
json.dump(dict(version=VER,game=f'ガンダムブレイカー2 / {T} / PS Vita',xdelta_options='-e -0 -S none -A',files=F),open(W+'/release_manifest.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for v,t in ED.items():
    E=[r for r in F if v in r['editions']]
    with open(XP[v]+'/list.txt','w',encoding='ascii',newline='\r\n') as f:
        for r in E: f.write(f"{r['kind']}|{r['path'].replace('/',chr(92))}|{r['source_md5']}|{r['source'].replace('/',chr(92))}\n")
    b=open(W+'/tools/apply.bat',encoding='utf8').read().replace('@VER@',VER).replace('@ED@',t).replace('@OUT@',TOP[v])
    b='\n'.join(l.replace('@'+v+'@','') for l in b.split('\n') if not any(l.startswith('@'+w+'@') for w in ED if w!=v)); assert '@V' not in b and '@P' not in b
    open(f'{XP[v]}/한글패치_적용_{t}.bat','w',encoding='utf8',newline='\r\n').write(b)
    print(t,len(E),'개',sum(r['xdelta_size'] for r in E)>>10,'KB, 되돌려 맞춤 모두 일치')
