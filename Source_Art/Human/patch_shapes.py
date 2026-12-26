"""One-off: moves the three characters over to the shared hand and rig (kept for the record, does nothing the second time)."""
import re,io
H='E:/PogoCat/Source_Art/'
FORE={'Salem':"HA.smin(HA.cone(h,(-.30,0,0),(-.13,0,0),.102,.090),HA.cone(h,(-.13,0,0),(-.018,0,0),.090,.059),.02)",
      'Omar':"HA.cone(h,(-.12,0,0),(-.018,0,0),.067,.058)",
      'Dhari':"HA.smin(HA.cone(h,(-.36,0,0),(-.235,0,0),.104,.100),HA.smin(HA.cone(h,(-.235,0,0),(-.13,0,0),.100,.090),HA.cone(h,(-.13,0,0),(-.018,0,0),.090,.059),.02),.02)"}
CUT={'Salem':'.222','Omar':'.095','Dhari':'.372'}
for n in ('Salem','Omar','Dhari'):
    p=f'{H}{n}/{n.lower()}_shape.py'; s=open(p,encoding='utf8').read()
    if 'import hand as HA' in s: continue
    s=s.replace("HERE=os.path.dirname(os.path.abspath(__file__));","HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','Human')); import hand as HA;",1)
    a=s.index('FING={'); b=s.index('# ----',a)
    s=s[:a]+f"FING=HA.FING                                                                  # the hand itself is shared: ../Human/hand.py\ndef hand(q):\n    h=q-V(WR,0,0); fore=lambda h:{FORE[n]}\n    return np.maximum(HA.shape(h,fore),-{CUT[n]}-h[...,0])\n\n"+s[b:]
    s=re.sub(r"('hand':\(hand,\([^)]*\),\([^)]*\),)\.00\d+",r"\g<1>.0030",s)
    # the sleeve as a function of its own, the weights need it
    m=re.search(r"\n    s=np\.maximum\(\(rr-SLV.*?; k=",s); line=m.group(0); expr=line[len("\n    s="):line.rindex('; k=')]
    s=s.replace(line,"\n    s=sleeve(q); k=",1); d='tee' if n=='Dhari' else 'hoodie'
    first,second=expr.split('; s=',1); s=s.replace(f"def {d}(P):",f"def sleeve(q):\n    x=q[...,0]; rr=np.hypot(q[...,1],q[...,2]*1.02); s={first}; return {second}\ndef {d}(P):",1)
    open(p,'w',encoding='utf8').write(s); print(n,'shape ok'); print(s[s.index('def sleeve'):s.index('def sleeve')+420])
