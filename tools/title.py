"""타이틀(기체가 서 있는 화면)까지 가서 찍기: title.py 출력 초"""
import sys,time; sys.path.insert(0,'tools')
import emu; from PIL import Image
emu.launch(); time.sleep(10)
import bot
S=[]; t=time.time()
while time.time()-t<float(sys.argv[2]):
    bot.tap('cross',1.6,.5); bot.tap('circle',.12,.8)
    im=emu.shot('shots/x.png'); im and S.append(im.resize((426,240)))
W=Image.new('RGB',(1278,(len(S)+2)//3*240)); [W.paste(s,(j%3*426,j//3*240)) for j,s in enumerate(S)]; W.save(sys.argv[1])
