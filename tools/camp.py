"""camp.py 이름 임무… : 행거(시작 자리)에서 임무를 차례로 받아 깨고 돌아오기를 되풀이. 60초마다 shots/이름_임무_k.png
   시작=now 이면 첫 임무는 이미 진행 중"""
import sys,subprocess,time,os; sys.path.insert(0,'tools')
import emu,bot
P=sys.executable
def hangar(): return bot.hang(emu.shot('shots/x.png'))
def run(*a,t=170):
    try: return subprocess.run([P,*a],capture_output=True,timeout=t).stdout.decode('utf8','replace')
    except subprocess.TimeoutExpired: return '시간초과'
name=sys.argv[1]; L=sys.argv[2:]; LOG=open(f'shots/{name}.log','a',encoding='utf8')
def log(*a): print(time.strftime('%H:%M:%S'),*a,file=LOG,flush=True)
emu.awake()
BASH=r'C:\Program Files\Git\bin\bash.exe'
def alive(): return emu.shot('shots/x.png') is not None
def start(m):
    for r in range(3):
        log(m,'다시 켬',r); subprocess.run([BASH,'tools/gom.sh',m,f'{name}_{m}'],capture_output=True); time.sleep(4)
        if alive() and not hangar(): return True
    log(m,'출격 못 함'); return False
for m in L:
    for again in range(2):
        if m!='now' and not start(m): break
        t=time.time(); ok=0; big=False; dead=False
        for k in range(1,int(os.environ.get('MAXK','28'))+1):
            o=run('tools/bk.py' if big else 'tools/bot.py','42',f'shots/{name}_{m}_{k:02d}.png','6',t=110); log(m,k,'보스봇' if big else '봇',o[-90:].strip())
            big=(not big or k%3) and k>(0 if m=="now" else 1) and "(1, 1)" not in o[-60:]
            if not alive(): dead=True; log(m,'꺼짐'); break
            if hangar() and hangar(): time.sleep(3); ok=1; break
        log(m,'완료' if ok else '실패',round(time.time()-t))
        if ok: run('tools/seq.py',f'shots/{name}_{m}_z.png','1','-','cross','-')
        if not dead: break
log('모두 끝')
