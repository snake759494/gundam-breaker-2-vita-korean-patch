"""usse.py: 셰이더 명령의 칸(부호표는 Vita3K usse_translator_entry.cpp). dec(명령)->(이름,{글자:값}), setf(명령,글자,값)"""
P=[('SMP','11100pppsn-ymrceffaaddlltbbggkhhiijjoooooooqqqqqqquuuuuuuvvvvvvv'),('VLDST','111oopppsnmycrbakkkkddeetgffihjlqquuvvvvvvvwwwwwwwxxxxxxxzzzzzzz'),
('VMOV','00111pppstrydecbmmaanoooiwwwwkllffgghhhhjjjjjjqqqqqquuuuuuvvvvvv'),('VPCK','01000pppsnuydercaaaaffftttmmmmbbkkllgggggggoohiijjqqqqqqvwwwwwwx'),
('VDUAL','0010cgsskdtpuuuunaaalriiiiwwwwmmffeebbbbbbbooohhjqvvxxyyyzzzzzzz'),('VMAD','00011pppsg1oderaaittnwwwwcbfhzkkjjllmmmmmmqqqquuuuvvxyAAAABBBBBB'),
('V32NMAD','00001pppsrrydcbawwwwneeeemmoiittkkllffffffzzzzzzzggghhhhhhjjjjjj'),('VBW','01ooopppsnrydecxaaaaittttthhbwkkffggjjjjjjjlllllllmmmmmmmqqqqqqq'),
('VMAD2','00000dpps-ry-cbawwwineeeemmookttffgghhhhhhzzjjllllllqqqqqquuuuuu')]
def pat(v):
    b=format(v,'064b')
    for n,p in P:
        if all(c not in'01' or c==x for c,x in zip(p,b)): return n,p,b
    return '?',None,b
def dec(v):
    n,p,b=pat(v); F={}
    for c,x in zip(p or '',b):
        if c not in'01-': F[c]=F.get(c,'')+x
    return n,{k:int(x,2) for k,x in F.items()}
def setf(v,c,x):
    n,p,b=pat(v); i=[k for k,q in enumerate(p) if q==c]; assert x<1<<len(i); b=list(b)
    for k,q in zip(i,format(x,'0%db'%len(i))): b[k]=q
    return int(''.join(b),2)
