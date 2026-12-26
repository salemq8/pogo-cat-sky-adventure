"""strip.py out.png "view:x0,y0,x1,y1 ..." cellwidth cols: windows (drawing pixels) of the quick pictures vf_a/vf_b (drawing left, model right)"""
import sys,glob
from PIL import Image, ImageDraw
print([Image.open(p).size for p in sorted(glob.glob('E:/PogoCat/Tests/dahoom/vf_*.png'))])
