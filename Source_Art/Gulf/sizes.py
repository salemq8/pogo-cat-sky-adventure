import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import marks_kuwait, marks_doha, marks_riyadh, marks_jeddah, marks_city, fkit
r={}
for n,g in fkit.O.items():
    k=n.replace('_Fac','').replace('_Win',''); v=[p for p in (g.v if hasattr(g,'v') else [])]
    if v: r.setdefault(k,[]).extend((p[0],p[1],p[2]) for p in v)
for k,v in r.items(): print('SIZE',k,*('%.1f..%.1f'%(min(p[i] for p in v),max(p[i] for p in v)) for i in range(3)))
