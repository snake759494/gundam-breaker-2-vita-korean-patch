"""land.py x z [y…] : 그 자리에 떨어뜨려 서는지 봄"""
import sys,time; sys.path.insert(0,'tools')
import bot,emu,tri
def land(x,z,ys=(8,16,28,45)):
    for y in ys:
        m=tri.me(); 
        if not m: return None
        bot.goto(m,x,y,z); L=[]
        for _ in range(7):
            time.sleep(.35); m=tri.me(); L.append(m['p'][1] if m and abs(m['p'][0]-x)<9 and abs(m['p'][2]-z)<9 else -99)
        if L[-1]>-50 and abs(L[-1]-L[-2])<.3: return m['p']
if __name__=='__main__':
    a=[float(v) for v in sys.argv[1:]]; print(land(a[0],a[1],a[2:] or (8,16,28,45)), tri.ic(3)); emu.shot('shots/x1.png')
