"""tries several places for the hands behind the back: backtry.py out.png  (rewrites the BACK line of dah_clips.py; the last variant stays)"""
import subprocess, sys
from PIL import Image
V={'A':("BACK={'.R':dict(wrist=(-.104,.288,.704),pole=(-1,.34,-.16),finger=(.90,.16,-.40),back=(.10,-1,-.08)),'.L':dict(wrist=(.108,.312,.664),pole=(1,.34,-.16),finger=(-.92,.08,-.32),back=(-.06,-1,.0))}",-12),
   'B':("BACK={'.R':dict(wrist=(-.098,.290,.690),pole=(-1,.34,-.16),finger=(.90,.16,-.36),back=(.10,-1,-.08)),'.L':dict(wrist=(.112,.316,.646),pole=(1,.34,-.16),finger=(-.93,.08,-.24),back=(-.06,-1,.0))}",-16),
   'C':("BACK={'.R':dict(wrist=(-.112,.300,.668),pole=(-1,.34,-.16),finger=(.93,.12,-.26),back=(.10,-1,-.08)),'.L':dict(wrist=(.100,.284,.690),pole=(1,.34,-.16),finger=(-.90,.18,-.38),back=(-.10,-1,-.04))}",-16)}
R=[]
for k,(b,f) in V.items():
    s=open('dah_clips.py',encoding='utf8').read(); a=s.index("BACK={"); e=s.index("\n",a); s=s[:a]+b+s[e:]; a=s.index("shrug=0,fwd="); e=s.index(")",a); s=s[:a]+f"shrug=0,fwd={f}"+s[e:]; open('dah_clips.py','w',encoding='utf8').write(s)
    print(k,subprocess.run([sys.executable,'handclear.py','idle:0','lean:0','hold:0'],capture_output=True,text=True).stdout); subprocess.run([sys.executable,'closeup.py','idle:0','0,.20,.76,.80','180 150 210 120','bt_'+k+'.png'],stdout=subprocess.DEVNULL); R.append(Image.open('E:/PogoCat/Tests/dahoom/bt_'+k+'.png'))
o=Image.new('RGB',(R[0].width,sum(r.height for r in R))); y=0
for r in R: o.paste(r,(0,y)); y+=r.height
o.save('E:/PogoCat/Tests/dahoom/'+sys.argv[1])
