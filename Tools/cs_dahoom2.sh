#!/bin/bash
# cs_dahoom2.sh <name> : like cs_dahoom.sh, but every user has a temp folder of his own, so several checks can run side by side
N=${1:-main}; cd /e/PogoCat/StreamerParty_Unity_Dahoom; D="/c/Program Files/Unity/Hub/Editor/6000.5.3f1/Editor/Data"; T=/e/PogoCat/Tests/dahoom/tmp_$N; W=E:/PogoCat/Tests/dahoom/tmp_$N; mkdir -p $T
CSC=$(find "$D/DotNetSdk/sdk" -name csc.dll | grep -i bincore | head -1); O=Library/Bee/artifacts/1900b0aE.dag; [ -d $O ] || O=Library/Bee/artifacts/1900b0aP.dag
grep -v "^\"\?Assets/\|^-out\|^-refout\|^/out\|^-pdb\|additionalfile\|^-analyzer" $O/Assembly-CSharp.rsp > $T/a.rsp; echo "-out:\"$W/Assembly-CSharp.dll\"" >> $T/a.rsp; find Assets -name "*.cs" -not -path "*/Editor/*" | sed 's/.*/"&"/' >> $T/a.rsp
nice -n 10 "$D/DotNetSdk/dotnet.exe" "$(cygpath -w "$CSC")" -nologo -noconfig "@$W/a.rsp" 2>&1 | tee $T/a.txt | grep -E "error" | sort -u | sed 's/Assets.PogoCat.Scripts.//' | head -${2:-40}
[ -f $T/Assembly-CSharp.dll ] && [ -f $O/Assembly-CSharp-Editor.rsp ] && { grep -v "^\"\?Assets/\|^-out\|^-refout\|^-pdb\|additionalfile\|^-analyzer\|Assembly-CSharp.ref.dll\|Assembly-CSharp.dll" $O/Assembly-CSharp-Editor.rsp > $T/b.rsp; echo "-out:\"$W/Assembly-CSharp-Editor.dll\"" >> $T/b.rsp; echo "-r:\"$W/Assembly-CSharp.dll\"" >> $T/b.rsp; find Assets -name "*.cs" -path "*/Editor/*" | sed 's/.*/"&"/' >> $T/b.rsp; nice -n 10 "$D/DotNetSdk/dotnet.exe" "$(cygpath -w "$CSC")" -nologo -noconfig "@$W/b.rsp" 2>&1 | grep -E "error" | sort -u | head -20; }
echo checked
