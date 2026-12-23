# قطوة البوقو: مغامرة السما

| المجلد | شنو فيه |
|---|---|
| `PogoCat_Windows/` | اللعبة الجاهزة. شغّل `PogoCat.exe` |
| `PogoCat_Unity/` | مشروع Unity الكامل القابل للتعديل (Unity 6000.5.3f1) |
| `Source_Art/` | ملفات Blender والسكربتات اللي سوت القطوة والأشجار والأصوات |
| `Screenshots/` | صور من اللعبة |
| `Tests/` | نتائج الاختبارات |
| `Tools/` | سكربتات البناء والاختبار |

## التعديل على المشروع
1. افتح `PogoCat_Unity` من Unity Hub، وافتح المشهد `Assets/PogoCat/Scenes/Main.unity` واضغط Play.
2. المراحل كلها بملف واحد: `Assets/PogoCat/Scripts/Level/LevelLibrary.cs`. أي مرحلة تنضاف هناك تطلع بالقوائم والحفظ والاختبار بروحها.
3. أرقام الفيزياء (قوة النابض، الجاذبية، التوازن): `Assets/PogoCat/Scripts/Physics/PogoTuning.cs`.
4. إعادة البناء من قائمة Unity: **Pogo Cat > Build Windows release**.

## نسخة macOS
ما انبنت، لأن وحدة macOS مو مثبتة مع Unity على هالجهاز. إذا ثبتّ "Mac Build Support" من Unity Hub، المشروع ينبني لها من Build Profiles، بس ما انختبر هناك.

## اختبار تلقائي داخل اللعبة
```
PogoCat.exe -batchmode -nographics -simtest 1,2,3,4,5 -noise 0,0.05 -seeds 3 -out result.txt
PogoCat.exe -play 1,2,3,4,5 -out play.txt
PogoCat.exe -inputtest 1 -out input.txt
```


## نسخة سالم (منفصلة عن الأصلية)

- اللعبة: `PogoCat_Windows_Salem/PogoCat.exe`. النسخة الأصلية في `PogoCat_Windows` ما تغيّرت.
- المشروع: `PogoCat_Unity_Salem` (نفس إصدار Unity). كود سالم في `Assets/PogoCat/Scripts/Npc`.
- مجسم سالم القابل للتعديل: `Source_Art/Salem/Salem.blend`، والخامات في `Source_Art/Salem/textures`، والتصدير يصير بـ `Source_Art/Salem/build.sh`.
- الحفظ مشترك بين النسختين.

## نسخة بسبوسة (منفصلة، وفيها سالم بعد)

- اللعبة: `PogoCat_Windows_Basbousa/PogoCat.exe`. النسخ اللي قبلها ما تغيّرت.
- المشروع: `PogoCat_Unity_Basbousa` (نفس إصدار Unity). كود الشخصيات في `Assets/PogoCat/Scripts/Cat`: قائمة الشخصيات في `Characters.cs`، وبسبوسة في `BasbousaVisual.cs`، وشاشة الاختيار في `CharacterStage.cs`.
- المجسم القابل للتعديل: `Source_Art/Basbousa/Basbousa.blend` (المجسم والهيكل العظمي و12 حركة والتعابير والبوقو الوردي). الخامات في `Source_Art/Basbousa/textures`.
- بعد تعديل الشكل: `Source_Art/Basbousa/remake.sh head body`. بعد تعديل الحركات أو النظارة أو البوقو: `Source_Art/Basbousa/make.sh`. بعدها من Unity: **Pogo Cat > Set up project** ثم **Build Windows release**.
- الحفظ مشترك مع النسخ اللي قبل، فلا تشغل نسختين مع بعض.

## نسخة عمر (فيها سالم وبسبوسة وعمر)

- اللعبة: `PogoCat_Windows_Omar/PogoCat.exe`. النسخ اللي قبلها ما تغيّرت.
- المشروع: `PogoCat_Unity_Omar` (نفس إصدار Unity).
- عمر (`NPC_OMAR`): الـ prefab في `Assets/PogoCat/Prefabs/NPC_OMAR.prefab`، وخاماته في `Assets/PogoCat/Materials`، وسلوكه في `Scripts/Npc/OmarNpc.cs`.
- مكانه ينحسب بروحه من `Scripts/Npc/OmarSpots.cs`: أي مرحلة جديدة فيها `.Checkpoint()` يطلع عندها عمر.
- المجسم القابل للتعديل: `Source_Art/Omar/Omar.blend` (المجسم والهيكل العظمي والأصابع وتعابير الوجه و6 حركات). الخامات في `Source_Art/Omar/textures`.
- بعد تعديل الشكل: `Source_Art/Omar/remake.sh head hair hoodie` (أسماء الأجزاء اللي تغيّرت). بعد تعديل الحركات أو الألوان: `Source_Art/Omar/build.sh`. انسخ الخامات من `Source_Art/Omar/textures` إلى `Assets/PogoCat/Textures`، وبعدها من Unity: **Pogo Cat > Set up project** ثم **Build Windows release**.
- فحص عمر: `Tools/omar_test.sh`.

## نسخة السيارات (كل اللي قبل + سباق السيارات)

- اللعبة: `PogoCat_Windows_Karts/PogoCat.exe`. النسخ اللي قبلها ما تغيّرت.
- المشروع: `PogoCat_Unity_Karts` (نفس إصدار Unity). كود السباق كله في `Assets/PogoCat/Scripts/Kart`.
- الحلبات: `KartTrack.cs` (`KartTrackDef.All`). السواقين وألوانهم وسرعاتهم: `Kart.cs` (`KartDriver.All`). المنافسين: `KartAI.cs`. اللفات والأغراض: `KartWorld.cs`.
- مجسم السيارة: `Source_Art/Karts/kart_model.py`، والأصوات والموسيقى: `Source_Art/Karts/kart_audio.py`.
- الفحص: `Tools/kart_test.sh` (صور وفحوصات بدون نافذة)، و`Tools/unity_karts.sh KartBench.Run` (36 سباق بدون رسم).
- الحفظ مشترك مع النسخ اللي قبل. إذا لعبت بعدها نسخة أقدم ممكن تنمسح أرقام السباقات بس.

## نسخة ضاري (الأحدث: كل اللي قبل + ضاري + سيارة عمر السودة)

- اللعبة: `PogoCat_Windows_Dhari/PogoCat.exe`. النسخ اللي قبلها ما تغيّرت.
- المشروع: `PogoCat_Unity_Dhari` (نفس إصدار Unity).
- ضاري (`NPC_DHARI`): الـ prefab في `Assets/PogoCat/Prefabs/NPC_DHARI.prefab`، وسلوكه في `Scripts/Npc/DhariNpc.cs`، وأماكنه في `Scripts/Npc/DhariSpots.cs`.
- توزيع الشباب: سالم بالبداية والنهاية، ونقاط الحفظ بالدور بين عمر وضاري (`OmarSpots.Shared`)، والثلاثة عند الجرس (`OmarSpots.AtGoal`). ضاري واقف بعد يم أصعب نطتين بكل مرحلة، وتنحسب بروحها (`DhariSpots.Hardness`)، وعددها من `Jumps`.
- المجسم القابل للتعديل: `Source_Art/Dhari/Dhari.blend` (المجسم والهيكل العظمي والأصابع و6 تعابير وجه و7 حركات). الخامات في `Source_Art/Dhari/textures`، والأصوات من `Source_Art/Dhari/dhari_audio.py`.
- بعد تعديل الشكل: `Source_Art/Dhari/remake.sh head hair beard tee` (أسماء الأجزاء اللي تغيّرت). بعد تعديل الحركات أو الألوان: `Source_Art/Dhari/build.sh`. انسخ الخامات إلى `Assets/PogoCat/Textures`، وبعدها من Unity: **Pogo Cat > Set up project** ثم **Build Windows release**.
- لون سيارة عمر: `Scripts/Kart/Kart.cs` (سطر `omar`)، واللمعة من `_CAR_PAINT` في `Shaders/PogoToon.shader`.
- الفحص: `Tools/dhari_test.sh`.
