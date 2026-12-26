"""Packs a finished game folder for GitHub: py -3.12 -X utf8 Tools/pack_streamer.py StreamerParty_Windows_1.4.3
Writes Builds/Upload/<version>/StreamerParty_Windows.zip and update.json (the file the Updates button in the game reads).
The game folder is only read. Before a new version: change bundleVersion in ProjectSetup.cs, build, write what is new below
(short lines) and in Tools/readme_streamer.txt. Both files go to the release under exactly these names."""
import hashlib,json,pathlib,re,sys,zipfile
# the update page in the game shows the first four lines
NEW_AR=['4 حلبات يديدة: الكويت والدوحة والرياض وجدة','7 سواقين بسياراتهم، ومعاهم نوني ودحوم','درفت يديد وتصادم حقيقي، و4 مودات و3 كؤوس و10 أدوات','يد بلايستيشن وإكس بوكس، وسباقات أسرع وأنعم']
NEW_EN=['Four new tracks: Kuwait, Doha, Riyadh and Jeddah','Seven drivers with their own cars, Noni and Dahoom among them','New drifting and real bumps, four ways to race, three cups, ten items','PlayStation and Xbox controllers, and faster, smoother races']
root=pathlib.Path(__file__).resolve().parent.parent; game=root/sys.argv[1]; readme='اقرأني - README.txt'
version=re.search(r'bundleVersion: (\S+)',(root/'StreamerParty_Unity_Dahoom/ProjectSettings/ProjectSettings.asset').read_text(encoding='utf-8'))[1]
assert game.name.endswith(version),(game.name,version)
up=root/'Builds'/'Upload'/version; up.mkdir(parents=True,exist_ok=True); z=up/'StreamerParty_Windows.zip'; files=sorted(p for p in game.rglob('*') if p.is_file())
bad=[p for p in files if p.name in('probe.txt','job.txt','write_test.tmp') or p.suffix in('.log','.pdb') or p.name.endswith('~') or 'DoNotShip' in str(p) or 'ButDontShip' in str(p) or '_update' in p.parts]
assert (game/'StreamerParty.exe') in files and len(list((game/'Licenses').iterdir()))>=2 and not bad,bad
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as f:
    for p in files: f.write(root/'Tools'/'readme_streamer.txt' if p.name==readme else p,'StreamerParty/'+p.relative_to(game).as_posix())
    f.write(root/'StreamerParty_Unity_Dahoom/Assets/TextMesh Pro/Fonts/LiberationSans - OFL.txt','StreamerParty/Licenses/LiberationSans-OFL.txt')
info=dict(version=version,url=f'https://github.com/salemq8/streamer-party/releases/download/v{version}/{z.name}',sha256=hashlib.sha256(z.read_bytes()).hexdigest(),size=z.stat().st_size,notes_ar=NEW_AR,notes_en=NEW_EN)
(up/'update.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),encoding='utf-8'); print(len(files),'files',z.stat().st_size,'bytes'); print((up/'update.json').read_text(encoding='utf-8'))
