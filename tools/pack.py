"""pack.py [버전]: 게임 폴더에 rePatch 묶음과 xdelta 묶음을 만들고 되돌려 맞춰 봄 (원본은 배포 zip에서 확인)"""
import os,sys,shutil,hashlib,json,subprocess,glob,zipfile
from concurrent.futures import ThreadPoolExecutor
W=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); G=os.path.dirname(W); sys.path.insert(0,W+'/tools')
VER=sys.argv[1] if len(sys.argv)>1 else 'v1.0'; T='PCSG00412'; XD=os.path.join(G,'xdelta.exe')
RP=os.path.join(G,'GundamBreaker2_KR_rePatch'); XP=os.path.join(G,'GundamBreaker2_KR_xdelta')
def md(p,k='md5'):
    h=hashlib.new(k)
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
EB=W+'/base/PCSG00412/eboot.bin'; L=[('app',EB,W+'/out/eboot.bin','eboot.bin','eboot.bin'),('app',EB,W+'/out/GxArchivedFile006.dat','masterPSP2/GxArchivedFile006.dat','eboot.bin')]
mv=W+'/v3kpref/ux0/app/PCSG00412/finalizedPSP2/GP/movie/'
for q in sorted(glob.glob(W+'/base/movie/*.usm')): n=os.path.basename(q); r='finalizedPSP2/GP/movie/'+n; L.append(('app',q,mv+n,r,r))
S=W+'/v3kpref/ux0/app/PCSG00412/sce_sys/manual/'
for q in sorted(glob.glob(W+'/img/man/*.png')): n=os.path.basename(q); L.append(('sys',S+n,q,'sce_sys/manual/'+n,'sce_sys/manual/'+n))
for q in ('livearea/contents/frame5.png','livearea/contents/frame7.png','livearea/contents/gate.png','livearea/contents/template.xml','param.sfo'): L.append(('sys',W+'/base/'+q,W+'/out/sce_sys/'+q,'sce_sys/'+q,'sce_sys/'+q))
OUT={'app':'rePatch/'+T,'sys':'선택_sce_sys/'+T}
for d in (RP,XP):
    if os.path.isdir(d): shutil.rmtree(d)   # 둘 다 이 스크립트가 만든 폴더
def one(e):
    k,o,n,q,s=e
    if md(o)==md(n): return None
    r=f'{RP}/{OUT[k]}/{q}'; x=f'{XP}/delta/{k}/{q}.xdelta'
    for p in (r,x): os.makedirs(os.path.dirname(p),exist_ok=True)
    shutil.copyfile(n,r); subprocess.run([XD,'-e','-f','-0','-S','none','-A','-s',o,n,x],check=True,capture_output=True)
    t=x+'.chk'; subprocess.run([XD,'-d','-f','-s',o,x,t],check=True,capture_output=True)
    ok=md(t,'sha256')==md(n,'sha256'); os.remove(t); assert ok,q
    return dict(kind=k,path=q,source=s,source_size=os.path.getsize(o),source_md5=md(o),xdelta_size=os.path.getsize(x),xdelta_sha256=md(x,'sha256'),output_size=os.path.getsize(n),output_sha256=md(n,'sha256'))
# 원본이 정말 배포 zip의 원본인지
Z=zipfile.ZipFile(G+'/PCSG00412-Gundam Breaker 2 (Japan).zip'); N=set(Z.namelist()); bad=[]
for k,o,n,q,s in L:
    z=[p+s for p in ('patch/PCSG00412/','app/PCSG00412/') if p+s in N]
    if not z: bad.append(('없음',s)); continue
    h=hashlib.md5()
    with Z.open(z[0]) as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    if h.hexdigest()!=md(o): bad.append(('다름',s))
print('원본 확인',bad or '모두 같음')
with ThreadPoolExecutor(3) as P: F=[r for r in P.map(one,L) if r]
F.sort(key=lambda r:(r['kind'],r['path']))
json.dump(dict(version=VER,game=f'ガンダムブレイカー2 / {T} / PS Vita',xdelta_options='-e -0 -S none -A',files=F),open(W+'/release_manifest.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
with open(XP+'/list.txt','w',encoding='ascii',newline='\r\n') as f:
    for r in F: f.write(f"{r['kind']}|{r['path'].replace('/',chr(92))}|{r['source_md5']}|{r['source'].replace('/',chr(92))}\n")
open(XP+'/한글패치_적용.bat','w',encoding='utf8',newline='\r\n').write(open(W+'/tools/apply.bat',encoding='utf8').read().replace('@VER@',VER))
print(len(F),'개',{k:(sum(r['kind']==k for r in F),sum(r['xdelta_size'] for r in F if r['kind']==k)>>10) for k in OUT},'KB, 되돌려 맞춤 모두 일치')
