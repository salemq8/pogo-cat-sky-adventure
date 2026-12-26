import subprocess, sys
from PIL import Image
b="BACK={'.R':dict(wrist=(-.104,.288,.704),pole=(-1,.34,-.16),finger=(.90,.16,-.40),back=(.10,-1,-.08)),'.L':dict(wrist=(.108,.312,.664),pole=(1,.34,-.16),finger=(-.92,.08,-.32),back=(-.06,-1,.0))}"
R=[]
for k,sh,f in (('D',2,-6),('E',0,-4),('F',-3,-8)):
    s=open('dah_clips.py',encoding='utf8').read(); a=s.index("BACK={"); e=s.index("\n",a); s=s[:a]+b+s[e:]; a=s.index("shrug=",s.index("def behind")); e=s.index(")",a); s=s[:a]+f"shrug={sh},fwd={f}"+s[e:]; open('dah_clips.py','w',encoding='utf8').write(s)
    print(k,subprocess.run([sys.executable,'handclear.py','idle:0','lean:0'],capture_output=True,text=True).stdout); subprocess.run([sys.executable,'closeup.py','idle:0','0,.10,.86,.66','180 150 e200_25 0','bt_'+k+'.png'],stdout=subprocess.DEVNULL); R.append(Image.open('E:/PogoCat/Tests/dahoom/bt_'+k+'.png'))
o=Image.new('RGB',(R[0].width,sum(r.height for r in R))); y=0
for r in R: o.paste(r,(0,y)); y+=r.height
o.save('E:/PogoCat/Tests/dahoom/'+sys.argv[1])
