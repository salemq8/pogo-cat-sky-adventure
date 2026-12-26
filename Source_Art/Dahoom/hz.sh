#!/bin/bash
# hz.sh: head sculpt + hair -> zoom of the fringe from four sides (clay)
cd /e/PogoCat/Source_Art/Dahoom; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2; T=E:/PogoCat/Tests/dahoom; if [ -z "$1" ]; then nice -n 10 py -3.12 dah_shape.py head & fi; nice -n 10 py -3.12 dah_hair.py; wait; py -3.12 check_locks.py; bash clay.sh "000 315 045 090" head wreath
py -3.12 -c "
from PIL import Image
T='E:/PogoCat/Tests/dahoom/'; o=Image.new('RGB',(1500,1000))
for i,(v,b) in enumerate((('000',(200,60,1000,560)),('315',(100,60,900,560)),('090',(500,60,1260,560)),('045',(400,60,1260,560)))):
    im=Image.open(T+f'h_{v}.png').crop(b); im=im.resize((750,int(750*im.height/im.width))); o.paste(im,((i%2)*750,(i//2)*500))
o.save(T+'hs.png')"
