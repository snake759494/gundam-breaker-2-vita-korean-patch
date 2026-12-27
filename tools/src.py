"""src.py: 화면에 나오는 일본어 글(중국어판과 다른 칸)을 표 차례로 → text/src.pkl [(번호, 글, [(표,줄,칸)…])]"""
import pickle,re,json
D,K=pickle.load(open('t2.pkl','rb')); A,N=pickle.load(open('t3.pkl','rb')); jp=re.compile('[\u3040-\u30ff\u3400-\u9fff]')
U={}; 
for h in A:
    a={(i,j):s for i,j,s in D[h]}; b={(i,j):s for i,j,s in D[h-0x4f]}; c={(i,j):s for i,j,s in D[h+0x179]}
    for k,s in a.items():
        if s and (b.get(k)!=s or c.get(k)!=s or jp.search(s)) : U.setdefault(s,[]).append((h,)+k)
L=[(n,s,U[s]) for n,s in enumerate(U)]; pickle.dump(L,open('text/src.pkl','wb')); print(len(L),sum(len(s) for _,s,_ in L))
