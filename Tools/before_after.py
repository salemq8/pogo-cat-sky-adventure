"""before / after pictures of the character rework from Tests/<old>, Tests/<new>"""
import sys; sys.path.insert(0,'E:/PogoCat/Tools')
from ar_text import ar
from PIL import Image, ImageDraw, ImageFont
s=334; F=ImageFont.truetype('C:/Windows/Fonts/tahomabd.ttf',32); T='E:/PogoCat/Tests/'
def cell(f,c,r,box=(0,0,330,330)): return Image.open(T+f+'.png').convert('RGB').crop((c*s+box[0],r*s+box[1],c*s+box[2],r*s+box[3])).resize((400,400),3)
def sheet(rows,out):
    W=400*len(rows[0][1])+100; im=Image.new('RGB',(W,sum(60+404*2 for _ in rows)),(28,30,40)); d=ImageDraw.Draw(im); y=0
    for title,before,after in rows:
        d.text((W/2,y+30),ar(title),font=F,fill=(255,214,90),anchor='mm'); y+=60
        for lab,cells,col in (('قبل',before,(255,120,110)),('بعد',after,(120,230,140))):
            for i,c in enumerate(cells): im.paste(c,(i*400,y))
            d.text((W-50,y+200),ar(lab),font=F,fill=col,anchor='mm'); y+=404
    im.save(T+'look/'+out,quality=92); print(out,im.size)
B=(60,70,270,280); car=lambda d,n:[cell(f'{d}/car_{n}',c,3,B) for c in (2,3,4)]+[cell(f'{d}/car_{n}',3,1,B)]
hands=lambda d,n,q:[cell(f'{d}/{n}_{x}_hands',c,1) for x,c in q]
old,new=sys.argv[1],sys.argv[2]; cars=sys.argv[3] if len(sys.argv)>3 else new; dh=sys.argv[4] if len(sys.argv)>4 else new
sheet([('سالم داخل السيارة من ورا',car(old,'salem'),car(cars,'salem')),('عمر داخل السيارة من ورا',car(old,'omar'),car(cars,'omar'))],'ba_cars.jpg')
g=lambda d:[cell(f'{d}/car_salem_hands',c,1) for c in (0,1,3,4)]
sheet([('يد سالم على الدركسون',g(old),g(cars)),('يد عمر',hands(old,'omar',(('ThumbsUp',3),('ThumbsUp',4),('Cheer',0),('Cheer',1))),hands(new,'omar',(('ThumbsUp',3),('ThumbsUp',4),('Cheer',0),('Cheer',1)))),('يد ضاري',hands(old,'dhari',(('Palm',3),('Cheer',0),('Cheer',1),('Clap',0))),hands(dh,'dhari',(('Palm',3),('Cheer',0),('Cheer',1),('Clap',0))))],'ba_hands.jpg')

cat=lambda d:[cell(f'{d}/cat_Victory',c,0,(40,10,260,230)) for c in (0,3,4,5)]
sheet([('القطوة',cat('body3'),cat(sys.argv[5]))],'ba_cat.jpg') if len(sys.argv)>5 else 0
