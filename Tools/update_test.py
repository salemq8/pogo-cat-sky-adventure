"""Tries the update inside the game from a local folder instead of GitHub, without any window.
py -3.12 -X utf8 update_test.py <build folder> <work folder> [good|damaged|locked|offline|pictures]
good: a copy called 1.0.9 finds 1.1.0, downloads, installs and restarts.   damaged: wrong SHA-256.   locked: one file in use, the old version must come back whole."""
import sys,os,json,hashlib,shutil,subprocess,time,zipfile,pathlib
build,work,mode=pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2])/sys.argv[3],sys.argv[3]
if work.exists(): work=work.with_name(work.name+time.strftime('_%H%M%S'))
game=work/'لعبة قديمة'/'StreamerParty'; feed=work/'feed'; pics=work/'pics'; feed.mkdir(parents=True); pics.mkdir()
skip=('DoNotShip','ButDontShip'); files=[p for p in build.rglob('*') if p.is_file() and not any(s in str(p) for s in skip)]
def digest(root): return {str(p.relative_to(root)):hashlib.md5(p.read_bytes()).hexdigest() for p in sorted(root.rglob('*')) if p.is_file() and p.name not in('probe.txt','marker.txt')}
for p in files: q=game/p.relative_to(build); q.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,q)
# the "new" version: the same build plus one new file and one changed file, so an install can be told from no install
z=feed/'new.zip'; mark='changed %f'%time.time()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as f:
    for p in files: f.write(p,'StreamerParty/'+p.relative_to(build).as_posix())
    f.writestr('StreamerParty/Licenses/new_file.txt',mark); f.writestr('StreamerParty/اقرأني.txt',mark)
(game/'اقرأني.txt').write_text('old',encoding='utf-8'); sha=hashlib.sha256(z.read_bytes()).hexdigest()
info=dict(version='1.1.0',url=z.as_uri(),size=z.stat().st_size,sha256=('0'*64 if mode=='damaged' else sha),notes_ar=['سيارات جديدة، لكل سايق سيارته','فيزياء سواقة أحسن وتصادم حقيقي','التحديث صار بزر من داخل اللعبة'],notes_en=['New cars, one for every driver','Better driving physics and real bumps','Updates with one button inside the game'])
(feed/'update.json').write_text(json.dumps(info,ensure_ascii=False),encoding='utf-8'); url=(feed/'update.json').as_uri() if mode!='offline' else (feed/'missing.json').as_uri()
before=digest(game); hold=open(game/'UnityPlayer.dll' if False else game/'StreamerParty_Data'/'resources.assets','rb') if mode=='locked' else None
lang=sys.argv[4] if len(sys.argv)>4 else 'ar'; ver='1.1.0' if mode=='pictures' else '1.0.9'
a=[str(game/'StreamerParty.exe'),'-batchmode','-updates',str(pics),'-feed',url,'-asversion',ver,'-lang',lang,'-logFile',str(work/'game.log')]+(['-go','1'] if mode!='pictures' else [])
t=time.time(); r=subprocess.run(a,timeout=50).returncode; print(mode,'game closed',r,f'{time.time()-t:.1f}s'); probe=game/'probe.txt'
if mode in('good','locked'):
    while not probe.exists() and time.time()-t<60: time.sleep(.3)
    time.sleep(.5); print('restarted after',f'{time.time()-t:.1f}s:',probe.read_text() if probe.exists() else 'NOTHING')
after=digest(game); left=[k for k in after if k.endswith('~')]; print((pics/f'up_{lang}.txt').read_text(encoding='utf-8'))
if mode=='good':
    ok=(game/'اقرأني.txt').read_text(encoding='utf-8')==mark and (game/'Licenses'/'new_file.txt').exists() and not left and 'updated True' in probe.read_text(); 
elif mode=='locked': ok=after==before and not left and 'updated False' in probe.read_text()
else: ok=after==before
print('PASS' if ok else 'FAIL',mode,'leftovers',left[:4],'changed',[k for k in after if before.get(k)!=after[k]][:6])
