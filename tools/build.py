"""번역+글꼴+그림 → out/GxArchivedFile006.dat"""
import sys,os,pickle,glob,collections; sys.path.insert(0,'tools')
from view import V,pack
import tdt
T=0x2c1cf0e2
def ko():
    K={}
    for f in sorted(glob.glob('text/ko/*.txt')):
        b=os.path.basename(f)
        if b=='eboot.txt' or '.part' in b: continue
        for l in open(f,encoding='utf8'):
            l=l.rstrip('\n')
            if '|' in l: n,s=l.split('|',1); K[int(n)]=s
    p='text/fix.txt'   # 마지막 손질(번호|번역)
    if os.path.exists(p):
        for l in open(p,encoding='utf8'):
            if '|' in l and l[0]!='#': n,s=l.rstrip('\n').split('|',1); K[int(n)]=s
    return K
def main():
    v=V(); K=ko(); L=pickle.load(open('text/src.pkl','rb')); C=collections.defaultdict(dict); miss=0
    for n,s,w in L:
        if n not in K: miss+=1; continue
        for t,r,c in w: C[t][(r,c)]=K[n].replace('\\n','\n').encode()
    items={}
    for t,ch in (C.items() if os.environ.get('ONLY','t0')[0]=='t' and os.environ.get('ONLY')!='tex' else ()): items[(T,t)]=tdt.wrap(v.raw((T,t)),tdt.build(v.get((T,t)),ch))
    for f in (glob.glob('out/items_*.pkl') if not os.environ.get('ONLY') else [x for x in glob.glob('out/items_*.pkl') if os.environ['ONLY'] in x]):
        for k,x in pickle.load(open(f,'rb')).items(): items[k]=tdt.wrap(v.raw(k),x)
    pack(items,'out/GxArchivedFile006.dat'); print('표',len(C),'항목',len(items),'미번역',miss,os.path.getsize('out/GxArchivedFile006.dat'))
if __name__=='__main__': main()
