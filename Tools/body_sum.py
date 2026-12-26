"""body_sum.py body1 body3 ...  -> one line per character: how many edges are torn or crushed, the worst place, wrist limits"""
import re,sys
from collections import defaultdict
for d in sys.argv[1:]:
    D=defaultdict(list); G=defaultdict(list)
    for l in open(f'E:/PogoCat/Tests/{d}/measure.txt',encoding='utf8'):
        m=re.match(r'(\w+) (drive )?(.+?) bad ([\d.]+)% worst x([\d.]+)(.*) at (.*)',l)
        if not m: continue
        k=m[1]+(' drive' if m[2] else ''); D[k].append((float(m[4]),float(m[5]),m[3],m[7])); g=re.search(r'grip ([\d.]+)',m[6]); r=re.search(r'reach ([\d.]+) ([\d.]+)',m[6]); b=re.search(r'bend (\d+) (\d+)',m[6])
        if g and 'steer' in m[3]: G[k].append((float(g[1]),max(map(float,r.groups())) if r else 0,max(map(int,b.groups())) if b else 0))
    print('==',d)
    for k,v in D.items():
        w=max(v,key=lambda x:x[1]); print(f"{k:15} {len(v):3} poses  avg bad {sum(x[0] for x in v)/len(v):.2f}%  max bad {max(v)[0]:.2f}% ({max(v)[2]})  worst x{w[1]:.1f} ({w[2]}; {w[3][:60]})",(f' grip off {max(x[0] for x in G[k]):.1f} mm, reach {max(x[1] for x in G[k]):.2f}, wrist {max(x[2] for x in G[k])}' if G[k] else ''))
