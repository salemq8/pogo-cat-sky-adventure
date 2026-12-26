"""git clean filter for .blend files: takes the Windows account name out of the paths Blender stores in them (same length, so the file stays valid).
Run with Blender's own python, it has the zstandard module. Set up once per clone:
git config filter.blendclean.clean '"C:/Program Files/Blender Foundation/Blender 5.1/5.1/python/bin/python.exe" -I Tools/blend_clean.py'  and  echo '*.blend filter=blendclean' >> .git/info/attributes"""
import sys,re,io,zstandard as z
b=sys.stdin.buffer.read(); packed=b[:4]==b'\x28\xb5\x2f\xfd'; o=b
if packed:
    r=z.ZstdDecompressor().stream_reader(io.BytesIO(b),read_across_frames=True); p=[]
    while c:=r.read(1<<24): p.append(c)
    o=b''.join(p)
n=re.sub(rb'([A-Za-z]:[\\/]Users[\\/])([^\\/\0]{1,60})',lambda m:m[1]+(b'Player'*10)[:len(m[2])],o)
sys.stdout.buffer.write(b if n==o else z.ZstdCompressor(level=9).compress(n) if packed else n)
