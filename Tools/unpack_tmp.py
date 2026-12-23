import tarfile,sys,os
src,proj=sys.argv[1],sys.argv[2]
t=tarfile.open(src); d={}
for m in t.getmembers():
    p=m.name.lstrip('./').split('/')
    if len(p)==2 and m.isfile(): d.setdefault(p[0],{})[p[1]]=t.extractfile(m).read()
root=os.path.abspath(proj)
for g,f in d.items():
    path=f['pathname'].decode().splitlines()[0]
    dst=os.path.abspath(os.path.join(root,path))
    assert dst.startswith(root+os.sep+'Assets'),dst
    if 'asset' in f:
        os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,'wb').write(f['asset'])
    else: os.makedirs(dst,exist_ok=True)
    if 'asset.meta' in f: open(dst+'.meta','wb').write(f['asset.meta'])
print(len(d),'assets')
