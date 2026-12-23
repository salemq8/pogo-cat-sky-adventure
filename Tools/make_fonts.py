import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
src,out=sys.argv[1],sys.argv[2]
def rename(t,fam):
    for r in t['name'].names:
        if r.nameID in (1,3,4,16): r.string=fam
        if r.nameID==6: r.string=fam.replace(' ','')
BASE={0x621:(0xFE80,'i'),0x622:(0xFE81,'if'),0x623:(0xFE83,'if'),0x624:(0xFE85,'if'),0x625:(0xFE87,'if'),0x626:(0xFE89,'ifnm'),
0x627:(0xFE8D,'if'),0x628:(0xFE8F,'ifnm'),0x629:(0xFE93,'if'),0x62A:(0xFE95,'ifnm'),0x62B:(0xFE99,'ifnm'),0x62C:(0xFE9D,'ifnm'),
0x62D:(0xFEA1,'ifnm'),0x62E:(0xFEA5,'ifnm'),0x62F:(0xFEA9,'if'),0x630:(0xFEAB,'if'),0x631:(0xFEAD,'if'),0x632:(0xFEAF,'if'),
0x633:(0xFEB1,'ifnm'),0x634:(0xFEB5,'ifnm'),0x635:(0xFEB9,'ifnm'),0x636:(0xFEBD,'ifnm'),0x637:(0xFEC1,'ifnm'),0x638:(0xFEC5,'ifnm'),
0x639:(0xFEC9,'ifnm'),0x63A:(0xFECD,'ifnm'),0x641:(0xFED1,'ifnm'),0x642:(0xFED5,'ifnm'),0x643:(0xFED9,'ifnm'),0x644:(0xFEDD,'ifnm'),
0x645:(0xFEE1,'ifnm'),0x646:(0xFEE5,'ifnm'),0x647:(0xFEE9,'ifnm'),0x648:(0xFEED,'if'),0x649:(0xFEEF,'if'),0x64A:(0xFEF1,'ifnm')}
FEAT={'f':'fina','n':'init','m':'medi'}
LAMALEF={0x622:0xFEF5,0x623:0xFEF7,0x625:0xFEF9,0x627:0xFEFB}
def fix(t):
    cmap=t.getBestCmap(); add={}
    g=t['GSUB'].table
    maps={'fina':{},'init':{},'medi':{}}; ligs={}
    def subs(lk):
        for st in lk.SubTable:
            if st.LookupType==7: st=st.ExtSubTable
            yield st
    for fr in g.FeatureList.FeatureRecord:
        for li in fr.Feature.LookupListIndex:
            for st in subs(g.LookupList.Lookup[li]):
                if fr.FeatureTag in maps and st.LookupType==1:
                    for a,b in st.mapping.items(): maps[fr.FeatureTag].setdefault(a,b)
                if fr.FeatureTag in('rlig','liga','ccmp') and st.LookupType==4:
                    for a,ls in st.ligatures.items():
                        for l in ls: ligs.setdefault((a,*l.Component),l.LigGlyph)
    miss=[]
    for u,(b,forms) in BASE.items():
        if u not in cmap: miss.append(hex(u)); continue
        for i,f in enumerate(forms):
            cp=b+i
            if cp in cmap: continue
            gl=cmap[u] if f=='i' else maps[FEAT[f]].get(cmap[u])
            if gl is None: miss.append(hex(cp)+f); gl=cmap[u]
            add[cp]=gl
    li=maps['init'].get(cmap[0x644]); lm=maps['medi'].get(cmap[0x644])
    for a,cp in LAMALEF.items():
        af=maps['fina'].get(cmap[a])
        for k,l in ((0,li),(1,lm)):
            if cp+k in cmap: continue
            gl=ligs.get((l,af))
            if gl: add[cp+k]=gl
            else: miss.append('lamalef'+hex(cp+k))
    for tb in t['cmap'].tables:
        if tb.isUnicode(): 
            for cp,gl in add.items():
                if cp<0x10000 or tb.format==12: tb.cmap.setdefault(cp,gl)
    return len(add),miss
t=TTFont(src+'/Lalezar-Regular.ttf'); print('Lalezar',fix(t)); rename(t,'Pogo Display'); t.save(out+'/PogoDisplay.ttf')
t=TTFont(src+'/ReadexPro-VF.ttf'); print([(a.axisTag,a.minValue,a.maxValue) for a in t['fvar'].axes])
t=instantiateVariableFont(t,{a.axisTag:(620 if a.axisTag=='wght' else 0) for a in t['fvar'].axes})
print('Readex',fix(t)); print(t['name'].getDebugName(0),t['name'].getDebugName(13)); rename(t,'Pogo Text'); t.save(out+'/PogoText.ttf')
