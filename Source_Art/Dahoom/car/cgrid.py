"""cgrid.py view x0 y0 x1 y1 zoom out [step]: a window of a car drawing, enlarged, with a pixel grid to read coordinates"""
import sys
from PIL import Image, ImageDraw, ImageFont
D='E:/PogoCat/Source_Art/Dahoom/ref2_zip/Dahoom/Vehicle/Views/'; NN={'000':'000_Front','045':'045_Front_Right','090':'090_Right','135':'135_Rear_Right','180':'180_Rear','225':'225_Rear_Left','270':'270_Left','315':'315_Front_Left'}
def main(v,x0,y0,x1,y1,z,out,step=20):
    im=Image.open(D+NN[v]+'.png').convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*z,(y1-y0)*z),Image.LANCZOS); im=im.point(lambda p:min(255,int((p/255)**.62*255))); d=ImageDraw.Draw(im,'RGBA'); f=ImageFont.truetype('arial.ttf',13)
    for x in range((x0+step-1)//step*step,x1,step): b=x%100==0; d.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(0,200,255,150 if b else 70),width=1); d.text(((x-x0)*z+2,1),str(x),fill=(0,90,255,255),font=f)
    for y in range((y0+step-1)//step*step,y1,step): b=y%100==0; d.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(0,200,255,150 if b else 70),width=1); d.text((1,(y-y0)*z+1),str(y),fill=(0,90,255,255),font=f)
    im.save('E:/PogoCat/Tests/dahoom/car/'+out); print(im.size)
if __name__=='__main__': a=sys.argv; main(a[1],*[int(x) for x in a[2:6]],int(a[6]),a[7],int(a[8]) if len(a)>8 else 20)
