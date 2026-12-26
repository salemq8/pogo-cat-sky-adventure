def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
P='E:/PogoCat/StreamerParty_Unity_Dahoom/Assets/PogoCat/'
f=P+'Editor/ProjectSetup.cs'; s=open(f,encoding='utf8').read()
i=s.index('var paint = M("Paint"'); j=s.index('\n',i); line=s[i:j]; print(line)
new='''var paint = M("Paint", "DahoomCar_Paint", 0.38f, 0.05f, 0.03f, 1.50f); var glass = M("Glass", "DahoomCar_Paint", 0.42f, 0.04f, 0.50f, 1.40f); var trim = M("Trim", "none", 0.38f, 0.04f, 0.05f, 1.50f); var light = M("Light", "none", 0.50f, 0.0f, 0.20f, 1.60f); var dark = M("Dark", "none", 0.38f, 0.0f, 0.0f, 1.20f, true); paint.SetFloat("_Softness", 0.85f); trim.SetFloat("_Softness", 0.85f);          // matte: most of the shading is painted, the sun only adds a broad soft gradient'''
s=s[:i]+new+s[j:]
s=r(s,'r.name.StartsWith("Tail")) r.shadowCastingMode = ShadowCastingMode.Off;','r.name.StartsWith("Tail")) r.shadowCastingMode = ShadowCastingMode.Off; else if (r.name == "Body") r.shadowCastingMode = ShadowCastingMode.TwoSided;')
open(f,'w',encoding='utf8',newline='').write(s)
f=P+'Scripts/Npc/DahoomSpots.cs'; s=open(f,encoding='utf8').read()
s=r(s,'CarSide = 2.55f, CarBehind = 2.35f, CarTurn = 34f','CarSide = 2.40f, CarBehind = 1.90f, CarTurn = 34f'); open(f,'w',encoding='utf8',newline='').write(s); print('ok')
