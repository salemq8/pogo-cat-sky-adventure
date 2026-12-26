#!/bin/bash
# export_all.sh: Blender file + FBX + textures into the Unity copy of Dahoom (about 25 s)
cd /e/PogoCat/Source_Art/Dahoom; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; U=/e/PogoCat/StreamerParty_Unity_Dahoom/Assets/PogoCat; mkdir -p build/head_all
# four processors at most, but not with -t 4: the light far version is thinned out in pieces, one per thread, and would come out a little different (3 corners of the collar)
PIN='import ctypes as c,subprocess,sys; k=c.WinDLL("kernel32"); k.GetCurrentProcess.restype=c.c_void_p; k.SetProcessAffinityMask.argtypes=[c.c_void_p,c.c_size_t]; assert k.SetProcessAffinityMask(k.GetCurrentProcess(),15); sys.exit(subprocess.run(sys.argv[1:]).returncode)'
nice -n 10 py -3.12 -c "$PIN" "$(cygpath -w "$BL")" -b --python-exit-code 3 --python dah_build.py -- "E:/PogoCat/StreamerParty_Unity_Dahoom/Assets/PogoCat/Models/Dahoom.fbx" >build/head_all/build.log 2>&1 || { echo EXPORT FAILED; tail -15 build/head_all/build.log; exit 1; }
for t in Body Head Eyes; do cp textures/Dahoom_$t.png $U/Textures/ || exit 1; done; grep -iE "warn|error" build/head_all/build.log | sort | uniq -c | head -5; ls -la $U/Models/Dahoom.fbx $U/Textures/Dahoom_*.png | awk '{print $5,$6,$7,$8,$9}'; echo EXPORT DONE
