#!/bin/bash
# fast check of the C# code without starting Unity (a few seconds)
cd /e/PogoCat/StreamerParty_Unity_Dahoom; D="/c/Program Files/Unity/Hub/Editor/6000.5.3f1/Editor/Data"; T=/e/PogoCat/Tests/dahoom/tmp; mkdir -p $T
CSC=$(find "$D/DotNetSdk/sdk" -name csc.dll | grep -i bincore | head -1); O=Library/Bee/artifacts/1900b0aE.dag; [ -d $O ] || O=Library/Bee/artifacts/1900b0aP.dag
grep -v "^\"\?Assets/\|^-out\|^-refout\|^/out\|^-pdb\|additionalfile\|^-analyzer" $O/Assembly-CSharp.rsp > $T/a.rsp; echo "-out:\"E:/PogoCat/Tests/dahoom/tmp/Assembly-CSharp.dll\"" >> $T/a.rsp; find Assets -name "*.cs" -not -path "*/Editor/*" | sed 's/.*/"&"/' >> $T/a.rsp
"$D/DotNetSdk/dotnet.exe" "$(cygpath -w "$CSC")" -nologo -noconfig @E:/PogoCat/Tests/dahoom/tmp/a.rsp 2>&1 | tee $T/a.txt | grep -E "error" | sort -u | sed 's/Assets.PogoCat.Scripts.//' | head -${1:-40}
[ -f $T/Assembly-CSharp.dll ] && [ -f $O/Assembly-CSharp-Editor.rsp ] && { grep -v "^\"\?Assets/\|^-out\|^-refout\|^-pdb\|additionalfile\|^-analyzer\|Assembly-CSharp.ref.dll\|Assembly-CSharp.dll" $O/Assembly-CSharp-Editor.rsp > $T/b.rsp; echo "-out:\"E:/PogoCat/Tests/dahoom/tmp/Assembly-CSharp-Editor.dll\"" >> $T/b.rsp; echo "-r:\"E:/PogoCat/Tests/dahoom/tmp/Assembly-CSharp.dll\"" >> $T/b.rsp; find Assets -name "*.cs" -path "*/Editor/*" | sed 's/.*/"&"/' >> $T/b.rsp; "$D/DotNetSdk/dotnet.exe" "$(cygpath -w "$CSC")" -nologo -noconfig @E:/PogoCat/Tests/dahoom/tmp/b.rsp 2>&1 | grep -E "error" | sort -u | head -20; }
echo checked
