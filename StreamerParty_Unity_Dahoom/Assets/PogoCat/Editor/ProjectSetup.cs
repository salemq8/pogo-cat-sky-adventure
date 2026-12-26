using System.Collections.Generic;
using System.IO;
using System.Linq;
using TMPro;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace PogoCat.EditorTools
{
    /// <summary>Import rules for the generated art and audio.</summary>
    public class PogoImporter : AssetPostprocessor
    {
        void OnPreprocessModel()
        {
            if (!assetPath.Contains("/PogoCat/Models/")) return; var m = (ModelImporter)assetImporter; bool salem = assetPath.EndsWith("/Salem.fbx") || assetPath.EndsWith("/Basbousa.fbx") || assetPath.EndsWith("/Noni.fbx") || assetPath.EndsWith("/Omar.fbx") || assetPath.EndsWith("/Dhari.fbx") || assetPath.EndsWith("/Dahoom.fbx"), cat = assetPath.EndsWith("/Cat.fbx") || salem;
            m.materialImportMode = ModelImporterMaterialImportMode.None; m.importCameras = m.importLights = false; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.None; m.importBlendShapes = salem; if (salem) m.importBlendShapeNormals = ModelImporterNormals.None; m.meshCompression = ModelImporterMeshCompression.Off;
            m.animationType = cat ? ModelImporterAnimationType.Legacy : ModelImporterAnimationType.None; m.importAnimation = cat; m.isReadable = assetPath.EndsWith("/GulfCity.fbx"); /* readable = exact window counts in the UVs, not rounded */ m.optimizeMeshPolygons = m.optimizeMeshVertices = true; m.skinWeights = ModelImporterSkinWeights.Standard;
        }
        void OnPreprocessTexture()
        {
            if (!assetPath.Contains("/PogoCat/Textures/")) return; var t = (TextureImporter)assetImporter; t.npotScale = TextureImporterNPOTScale.None; t.mipmapEnabled = true; t.filterMode = FilterMode.Trilinear; t.wrapMode = TextureWrapMode.Clamp; t.textureCompression = TextureImporterCompression.CompressedHQ; if (assetPath.Contains("Icon")) { t.textureCompression = TextureImporterCompression.Uncompressed; t.alphaIsTransparency = true; }
        }
        void OnPreprocessAudio()
        {
            if (!assetPath.Contains("/PogoCat/Audio/")) return; var a = (AudioImporter)assetImporter; bool music = Path.GetFileName(assetPath).StartsWith("music"); var s = a.defaultSampleSettings;
            s.loadType = music ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad; s.compressionFormat = AudioCompressionFormat.Vorbis; s.quality = music ? 0.6f : 0.8f; a.defaultSampleSettings = s; a.forceToMono = !music && !assetPath.Contains("wind");
        }
    }

    public static class ProjectSetup
    {
        const string R = "Assets/PogoCat/";

        [MenuItem("Streamer Party/Set up project")]
        public static void Run()
        {
            Player(); Physic(); Layers(); Pipelines(); Assets(); Scene(); AssetDatabase.SaveAssets(); Debug.Log("[PC] setup done");
        }

        static void Player()
        {
            PlayerSettings.companyName = "PogoCat Studio"; PlayerSettings.productName = "Streamer Party"; PlayerSettings.bundleVersion = "1.4.3"; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.SplashScreen.show = false;
            PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true; PlayerSettings.runInBackground = false; PlayerSettings.defaultScreenWidth = 1280; PlayerSettings.defaultScreenHeight = 720; PlayerSettings.usePlayerLog = true; PlayerSettings.gcIncremental = true; PlayerSettings.meshDeformation = MeshDeformation.GPUBatched; /* seven drivers with up to 70 000 corners each: the graphics card bends them, the processor needed a third of the frame for it */
            PlayerSettings.SetApplicationIdentifier(UnityEditor.Build.NamedBuildTarget.Standalone, "com.pogocat.streamerparty");
            var so = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/ProjectSettings.asset")[0]); var p = so.FindProperty("activeInputHandler"); if (p != null) p.intValue = 1; so.ApplyModifiedPropertiesWithoutUndo();
            var icon = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Icon.png"); if (icon != null) PlayerSettings.SetIcons(UnityEditor.Build.NamedBuildTarget.Unknown, new[] { icon }, IconKind.Any);
        }

        static void Physic()
        {
            var so = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TimeManager.asset")[0]); so.FindProperty("Maximum Allowed Timestep").floatValue = 0.05f; so.ApplyModifiedPropertiesWithoutUndo();
            Physics.gravity = new Vector3(0, -9.81f, 0); Physics.defaultSolverIterations = 8; Physics.defaultSolverVelocityIterations = 2; Physics.bounceThreshold = 0.5f; Physics.defaultContactOffset = 0.008f;
        }

        static void Layers()
        {
            var so = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]); var l = so.FindProperty("layers"); l.GetArrayElementAtIndex(8).stringValue = "Player"; l.GetArrayElementAtIndex(9).stringValue = "Platform"; l.GetArrayElementAtIndex(10).stringValue = "Sea mirror"; so.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Pipelines()
        {
            Directory.CreateDirectory(R + "Settings"); var names = new[] { "Low", "Medium", "High" }; var assets = new List<RenderPipelineAsset>(); string mp = R + "Settings/Renderer_Mirror.asset"; AssetDatabase.DeleteAsset(mp); var mirror = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(mirror, mp); mirror.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset"); mirror.intermediateTextureMode = IntermediateTextureMode.Auto; EditorUtility.SetDirty(mirror);   // draws the reflection in the sea: no contact shadows
            for (int i = 0; i < 3; i++)
            {
                string rp = R + $"Settings/Renderer_{names[i]}.asset", ap = R + $"Settings/URP_{names[i]}.asset";
                AssetDatabase.DeleteAsset(ap); AssetDatabase.DeleteAsset(rp);
                var rd = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(rd, rp); rd.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset");
                if (i == 2)
                {
                    var t = typeof(UniversalRendererData).Assembly.GetType("UnityEngine.Rendering.Universal.ScreenSpaceAmbientOcclusion"); var f = (ScriptableRendererFeature)ScriptableObject.CreateInstance(t); f.name = "SSAO"; AssetDatabase.AddObjectToAsset(f, rd);
                    var fs = new SerializedObject(f); void Set(string n, float v) { var q = fs.FindProperty("m_Settings." + n); if (q == null) return; if (q.propertyType == SerializedPropertyType.Float) q.floatValue = v; else if (q.propertyType == SerializedPropertyType.Boolean) q.boolValue = v > 0; else q.intValue = (int)v; }
                    Set("Intensity", 1.1f); Set("Radius", 0.32f); Set("DirectLightingStrength", 0.35f); Set("Source", 1); Set("Downsample", 0); Set("Falloff", 60); fs.ApplyModifiedPropertiesWithoutUndo();
                    var rs = new SerializedObject(rd); var arr = rs.FindProperty("m_RendererFeatures"); arr.arraySize = 1; arr.GetArrayElementAtIndex(0).objectReferenceValue = f; rs.ApplyModifiedPropertiesWithoutUndo(); AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out string _, out long id); var map = rs.FindProperty("m_RendererFeatureMap"); map.arraySize = 1; map.GetArrayElementAtIndex(0).longValue = id; rs.ApplyModifiedPropertiesWithoutUndo();
                }
                EditorUtility.SetDirty(rd); var a = UniversalRenderPipelineAsset.Create(rd); AssetDatabase.CreateAsset(a, ap);
                a.msaaSampleCount = i == 0 ? 1 : i == 1 ? 2 : 4; a.shadowDistance = i == 0 ? 28 : i == 1 ? 38 : 48; a.shadowCascadeCount = i == 0 ? 1 : 2; a.supportsHDR = true; a.renderScale = 1; a.mainLightShadowmapResolution = i == 0 ? 1024 : i == 1 ? 2048 : 4096; a.supportsCameraDepthTexture = false; a.supportsCameraOpaqueTexture = false; a.useSRPBatcher = true;
                var so = new SerializedObject(a); var rl = so.FindProperty("m_RendererDataList"); rl.arraySize = 2; rl.GetArrayElementAtIndex(1).objectReferenceValue = mirror; so.FindProperty("m_SoftShadowsSupported").boolValue = true; var sq = so.FindProperty("m_SoftShadowQuality"); if (sq != null) sq.intValue = i + 1; var add = so.FindProperty("m_AdditionalLightsRenderingMode"); if (add != null) add.intValue = 0; so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(a); assets.Add(a);
            }
            GraphicsSettings.defaultRenderPipeline = assets[2];
            var qs = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset")[0]); var ql = qs.FindProperty("m_QualitySettings"); ql.arraySize = 3;
            for (int i = 0; i < 3; i++)
            {
                var q = ql.GetArrayElementAtIndex(i); q.FindPropertyRelative("name").stringValue = names[i]; q.FindPropertyRelative("customRenderPipeline").objectReferenceValue = assets[i]; q.FindPropertyRelative("vSyncCount").intValue = 1; q.FindPropertyRelative("skinWeights").intValue = 4; q.FindPropertyRelative("shadowDistance").floatValue = 48; var ex = q.FindPropertyRelative("excludedTargetPlatforms"); if (ex != null) ex.arraySize = 0;
            }
            qs.FindProperty("m_CurrentQuality").intValue = 2; var pd = qs.FindProperty("m_PerPlatformDefaultQuality"); if (pd != null) pd.ClearArray(); qs.ApplyModifiedPropertiesWithoutUndo();
        }

        static TMP_FontAsset Font(string ttf, string name)
        {
            string path = R + $"Fonts/{name} SDF.asset"; AssetDatabase.DeleteAsset(path); var f = AssetDatabase.LoadAssetAtPath<Font>(R + "Fonts/" + ttf);
            var fa = TMP_FontAsset.CreateFontAsset(f, 72, 8, UnityEngine.TextCore.LowLevel.GlyphRenderMode.SDFAA, 2048, 2048, AtlasPopulationMode.Dynamic, true); fa.name = name + " SDF"; AssetDatabase.CreateAsset(fa, path);
            fa.material.name = name + " Material"; AssetDatabase.AddObjectToAsset(fa.material, fa); foreach (var t in fa.atlasTextures) { t.name = name + " Atlas"; AssetDatabase.AddObjectToAsset(t, fa); }
            var ch = new System.Text.StringBuilder(); for (int c = 32; c < 127; c++) ch.Append((char)c); for (int c = 0xFE80; c <= 0xFEFC; c++) ch.Append((char)c); for (int c = 0x660; c <= 0x669; c++) ch.Append((char)c); ch.Append("،؟؛×•…"); fa.TryAddCharacters(ch.ToString(), out string miss); Debug.Log($"[PC] font {name} glyphs={fa.characterTable.Count} missing='{miss}'");
            EditorUtility.SetDirty(fa); return fa;
        }

        static void Assets()
        {
            AssetDatabase.Refresh(); string p = R + "Resources/GameAssets.asset"; var g = AssetDatabase.LoadAssetAtPath<GameAssets>(p); if (g == null) { Directory.CreateDirectory(R + "Resources"); g = ScriptableObject.CreateInstance<GameAssets>(); AssetDatabase.CreateAsset(g, p); }
            g.catModel = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/Cat.fbx"); g.pogoModel = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/Pogo.fbx");
            g.catClips = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Cat.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToArray();
            g.salemModel = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/Salem.fbx"); g.salemClips = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Salem.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToArray(); g.salemColor = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Salem_Color.png"); g.salemEyes = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Salem_Eyes.png"); Debug.Log($"[PC] salem model={g.salemModel != null} clips={string.Join(",", g.salemClips.Select(c => c.name + ":" + c.length.ToString("F2")))} tex={g.salemColor != null},{g.salemEyes != null}");
            g.basModel = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/Basbousa.fbx"); g.basPogoModel = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/BasbousaPogo.fbx"); g.basClips = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Basbousa.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToArray(); g.basColor = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Basbousa_Color.png"); g.basEyes = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Basbousa_Eyes.png"); Debug.Log($"[PC] basbousa model={g.basModel != null} pogo={g.basPogoModel != null} clips={string.Join(",", g.basClips.Select(c => c.name + ":" + c.length.ToString("F2")))} tex={g.basColor != null},{g.basEyes != null}");
            var ts = g.toon != null ? g.toon : Shader.Find("PogoCat/Toon"); g.omarPrefab = OmarPrefab(ts); g.dhariPrefab = DhariPrefab(ts); g.dahoomPrefab = DahoomPrefab(ts); DahoomCar(g, ts);
            g.noniModel = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/Noni.fbx"); g.noniPogoModel = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/NoniPogo.fbx"); g.noniClips = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Noni.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToArray(); g.noniColor = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Noni_Color.png"); g.noniEyes = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "Textures/Noni_Eyes.png"); Debug.Log($"[PC] noni model={g.noniModel != null} pogo={g.noniPogoModel != null} clips={string.Join(",", g.noniClips.Select(c => c.name + ":" + c.length.ToString("F2")))} tex={g.noniColor != null},{g.noniEyes != null}");
            g.props = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Props.fbx").Concat(AssetDatabase.LoadAllAssetsAtPath(R + "Models/Karts.fbx")).Concat(AssetDatabase.LoadAllAssetsAtPath(R + "Models/Cars.fbx")).Concat(AssetDatabase.LoadAllAssetsAtPath(R + "Models/CarNoni.fbx")).Concat(AssetDatabase.LoadAllAssetsAtPath(R + "Models/CarDhari.fbx")).Concat(AssetDatabase.LoadAllAssetsAtPath(R + "Models/CarDahoom.fbx")).Concat(AssetDatabase.LoadAllAssetsAtPath(R + "Models/GulfItems.fbx")).Concat(AssetDatabase.LoadAllAssetsAtPath(R + "Models/GulfCity.fbx")).OfType<Mesh>().Select(m => new GameAssets.NamedMesh { name = m.name, mesh = m }).ToList();
            var gone = "Paint Trim Glow Brake Dark WheelF WheelR CaliperF CaliperR".Split(' ').Select(n => "Kart_" + n + "_dahoom").Where(n => g.props.All(x => x.name != n)).ToArray(); if (gone.Length > 0) Debug.LogWarning("[PC] CarDahoom.fbx lacks " + string.Join(", ", gone) + ": Dahoom drives without them");
            g.sounds = AssetDatabase.FindAssets("t:AudioClip", new[] { R + "Audio" }).Select(AssetDatabase.GUIDToAssetPath).Select(x => new GameAssets.NamedClip { name = Path.GetFileNameWithoutExtension(x), clip = AssetDatabase.LoadAssetAtPath<AudioClip>(x) }).ToList();
            g.toon = Shader.Find("PogoCat/Toon"); g.sky = Shader.Find("PogoCat/Sky"); g.cloudSea = Shader.Find("PogoCat/CloudSea"); g.particle = Shader.Find("PogoCat/Particle"); g.shield = Shader.Find("PogoCat/Shield"); g.ghost = Shader.Find("PogoCat/Ghost"); g.ground = Shader.Find("PogoCat/Ground"); g.facade = Shader.Find("PogoCat/Facade"); g.itemIcons = Directory.GetFiles(R + "Textures", "ItemIcon_*.png").Select(x => AssetDatabase.LoadAssetAtPath<Texture2D>(x.Replace((char)92, (char)47))).ToArray();
            if (g.displayFont == null) g.displayFont = Font("PogoDisplay.ttf", "PogoDisplay"); if (g.textFont == null) g.textFont = Font("PogoText.ttf", "PogoText");
            g.levelPreviews = Enumerable.Range(1, LevelLibrary.All.Length).Select(i => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/Level{i}.png")).ToArray();
            g.kartPreviews = Enumerable.Range(1, KartTrackDef.All.Length).Select(i => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/Kart{i}.png")).ToArray();
            EditorUtility.SetDirty(g); Debug.Log($"[PC] assets props={g.props.Count} clips={string.Join(",", g.catClips.Select(c => c.name + ":" + c.length.ToString("F2") + (c.legacy ? "L" : "")))} sounds={g.sounds.Count} icons={g.itemIcons.Count(x => x != null)} shaders={g.facade != null},{g.shield != null},{g.ground != null},{g.toon != null},{g.sky != null},{g.cloudSea != null},{g.particle != null}");
        }

        /// <summary>One material of a painted character, kept as an asset.</summary>
        static Material Mat(Shader toon, string name, string tex, float rim, float gloss, float emission)
        {
            string p = R + $"Materials/{name}.mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); if (m == null) { m = new Material(toon); AssetDatabase.CreateAsset(m, p); }
            m.shader = toon; m.enableInstancing = true; m.SetFloat("_Rim", rim); m.SetFloat("_Gloss", gloss); m.SetFloat("_Emission", emission); m.SetColor("_Color", Color.white); m.SetFloat("_Softness", 0.45f); m.SetFloat("_Cloud", 0); m.SetFloat("_Cull", 2); m.SetTexture("_MainTex", AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/{tex}.png")); m.SetFloat("_VertexColor", 0); m.EnableKeyword("_ALBEDO_MAP"); EditorUtility.SetDirty(m); return m;
        }

        /// <summary>NPC_OMAR: model, clips and his two materials in one reusable prefab.</summary>
        static GameObject OmarPrefab(Shader toon)
        {
            Directory.CreateDirectory(R + "Materials"); Directory.CreateDirectory(R + "Prefabs"); AssetDatabase.Refresh();
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/Omar.fbx"); if (model == null) { Debug.LogError("[PC] Omar.fbx is missing"); return null; }
            var root = new GameObject(OmarNpc.Id); var body = (GameObject)PrefabUtility.InstantiatePrefab(model, root.transform); body.name = "Omar"; body.transform.localPosition = Vector3.zero; var npc = root.AddComponent<OmarNpc>(); npc.bodyMaterial = Mat(toon, "Omar_Skin_Cloth", "Omar_Color", 0.55f, 0.04f, 0.16f); npc.eyesMaterial = Mat(toon, "Omar_Eyes", "Omar_Eyes", 0.05f, 0.25f, 0.10f);
            npc.clips = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Omar.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToArray(); foreach (var r in root.GetComponentsInChildren<Renderer>(true)) r.sharedMaterial = r.name == "Omar_Eyes" ? npc.eyesMaterial : npc.bodyMaterial;
            var prefab = PrefabUtility.SaveAsPrefabAsset(root, R + "Prefabs/NPC_OMAR.prefab"); Debug.Log($"[PC] omar clips={string.Join(",", npc.clips.Select(c => c.name + ":" + c.length.ToString("F2")))} parts={string.Join(",", root.GetComponentsInChildren<Renderer>(true).Select(r => r.name))} tex={npc.bodyMaterial.mainTexture != null},{npc.eyesMaterial.mainTexture != null}"); UnityEngine.Object.DestroyImmediate(root); return prefab;
        }

        /// <summary>NPC_DHARI: model, clips and his two materials in one reusable prefab.</summary>
        static GameObject DhariPrefab(Shader toon)
        {
            Directory.CreateDirectory(R + "Materials"); Directory.CreateDirectory(R + "Prefabs"); AssetDatabase.Refresh();
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/Dhari.fbx"); if (model == null) { Debug.LogError("[PC] Dhari.fbx is missing"); return null; }
            var root = new GameObject(DhariNpc.Id); var body = (GameObject)PrefabUtility.InstantiatePrefab(model, root.transform); body.name = "Dhari"; body.transform.localPosition = Vector3.zero; var npc = root.AddComponent<DhariNpc>(); npc.bodyMaterial = Mat(toon, "Dhari_Skin_Cloth", "Dhari_Color", 0.55f, 0.04f, 0.16f); npc.eyesMaterial = Mat(toon, "Dhari_Eyes", "Dhari_Eyes", 0.05f, 0.25f, 0.10f);
            npc.clips = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Dhari.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToArray(); foreach (var r in root.GetComponentsInChildren<Renderer>(true)) r.sharedMaterial = r.name == "Dhari_Eyes" ? npc.eyesMaterial : npc.bodyMaterial;
            var prefab = PrefabUtility.SaveAsPrefabAsset(root, R + "Prefabs/NPC_DHARI.prefab"); Debug.Log($"[PC] dhari clips={string.Join(",", npc.clips.Select(c => c.name + ":" + c.length.ToString("F2")))} parts={string.Join(",", root.GetComponentsInChildren<Renderer>(true).Select(r => r.name))} tex={npc.bodyMaterial.mainTexture != null},{npc.eyesMaterial.mainTexture != null}"); UnityEngine.Object.DestroyImmediate(root); return prefab;
        }

        /// <summary>NPC_DAHOOM: model, clips and his four materials in one reusable prefab. Head, body and eyes are painted; wreath, flower and open hands carry their colours in the mesh.</summary>
        static GameObject DahoomPrefab(Shader toon)
        {
            Directory.CreateDirectory(R + "Materials"); Directory.CreateDirectory(R + "Prefabs"); AssetDatabase.Refresh();
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/Dahoom.fbx"); if (model == null) { Debug.LogError("[PC] Dahoom.fbx is missing"); return null; }
            var root = new GameObject(DahoomNpc.Id); var body = (GameObject)PrefabUtility.InstantiatePrefab(model, root.transform); body.name = "Dahoom"; body.transform.localPosition = Vector3.zero; var npc = root.AddComponent<DahoomNpc>();
            npc.bodyMaterial = Mat(toon, "Dahoom_Body", "Dahoom_Body", 0.55f, 0.04f, 0.58f); npc.headMaterial = Mat(toon, "Dahoom_Head", "Dahoom_Head", 0.55f, 0.04f, 0.58f); npc.eyesMaterial = Mat(toon, "Dahoom_Eyes", "Dahoom_Eyes", 0.05f, 0.25f, 0.60f); npc.colorMaterial = Mat(toon, "Dahoom_Colors", "none", 0.45f, 0.05f, 0.58f); foreach (var m in new[] { npc.bodyMaterial, npc.headMaterial, npc.colorMaterial, npc.eyesMaterial }) { float g = m == npc.eyesMaterial ? 0.86f : 0.78f; m.SetColor("_Color", new Color(g, g, g, 1)); EditorUtility.SetDirty(m); } npc.colorMaterial.SetFloat("_VertexColor", 1); npc.colorMaterial.DisableKeyword("_ALBEDO_MAP");
            npc.clips = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Dahoom.fbx").OfType<AnimationClip>().Where(c => !c.name.StartsWith("__")).ToArray(); foreach (var r in root.GetComponentsInChildren<Renderer>(true)) { r.sharedMaterials = r.name == "Dahoom_Far" ? new[] { npc.bodyMaterial, npc.headMaterial, npc.colorMaterial } : new[] { r.name == "Dahoom_Body" ? npc.bodyMaterial : r.name == "Dahoom_Head" ? npc.headMaterial : r.name == "Dahoom_Eyes" ? npc.eyesMaterial : npc.colorMaterial }; r.enabled = r.name != "Dahoom_Far" && r.name != "Dahoom_Open"; }
            var prefab = PrefabUtility.SaveAsPrefabAsset(root, R + "Prefabs/NPC_DAHOOM.prefab"); Debug.Log($"[PC] dahoom clips={string.Join(",", npc.clips.Select(c => c.name + ":" + c.length.ToString("F2")))} parts={string.Join(",", root.GetComponentsInChildren<SkinnedMeshRenderer>(true).Select(r => r.name + ":" + r.sharedMesh.vertexCount + "v" + r.sharedMesh.subMeshCount + "s" + r.sharedMesh.blendShapeCount + "b"))} tex={npc.bodyMaterial.mainTexture != null},{npc.headMaterial.mainTexture != null},{npc.eyesMaterial.mainTexture != null}"); UnityEngine.Object.DestroyImmediate(root); return prefab;
        }

        /// <summary>The four materials of Dahoom's matte black car in the races. The body is painted, everything else carries its colours in the mesh; the openings are drawn from both sides.</summary>
        static void DahoomCar(GameAssets g, Shader toon)
        {
            Directory.CreateDirectory(R + "Materials"); Material M(string n, string tex, float c, float rim, float gloss, float emission, bool two = false) { var m = Mat(toon, "DahoomCar_" + n, tex, rim, gloss, emission); m.SetColor("_Color", new Color(c, c, c)); m.SetFloat("_Cull", two ? 0 : 2); if (tex == "none") { m.SetFloat("_VertexColor", 1); m.DisableKeyword("_ALBEDO_MAP"); m.SetTexture("_MainTex", null); } m.DisableKeyword("_CAR_PAINT"); m.DisableKeyword("_PANES"); EditorUtility.SetDirty(m); return m; }
            var paint = M("Paint", "DahoomCar_Paint", 0.65f, 0.05f, 0.045f, 1.50f); var trim = M("Trim", "none", 0.65f, 0.04f, 0.05f, 1.50f); var light = M("Light", "none", 0.74f, 0.0f, 0.20f, 1.60f); var dark = M("Dark", "none", 0.62f, 0.0f, 0.0f, 1.20f, true); paint.SetFloat("_Softness", 0.85f); trim.SetFloat("_Softness", 0.85f); paint.SetFloat("_Matte", 1); trim.SetFloat("_Matte", 1);          // matte: most of the shading is painted, the sun only adds a broad soft gradient
            g.dahoomCarPaint = paint; g.dahoomCarTrim = trim; g.dahoomCarLight = light; g.dahoomCarDark = dark; if (paint.mainTexture == null) Debug.LogWarning("[PC] DahoomCar_Paint.png is missing: Dahoom's car stays without its painted body");
        }

        static void Scene()
        {
            var s = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); new GameObject("Game").AddComponent<GameRoot>(); Directory.CreateDirectory(R + "Scenes"); EditorSceneManager.SaveScene(s, R + "Scenes/Main.unity"); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(R + "Scenes/Main.unity", true) };
        }
    }

    public static class Builder
    {
        static void Build(string path, ScriptingImplementation back, BuildOptions o)
        {
            PlayerSettings.SetScriptingBackend(UnityEditor.Build.NamedBuildTarget.Standalone, back); var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { "Assets/PogoCat/Scenes/Main.unity" }, locationPathName = path, target = BuildTarget.StandaloneWindows64, options = o });
            Debug.Log($"[PC] build {r.summary.result} {r.summary.totalSize / 1048576} MB errors={r.summary.totalErrors} {path}"); if (r.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded) EditorApplication.Exit(1);
        }
        public static void SetupAndDev() { ProjectSetup.Run(); Dev(); }
        public static void Dev() => Build("../Builds/DevDahoom/StreamerParty.exe", ScriptingImplementation.Mono2x, BuildOptions.None);
        [MenuItem("Streamer Party/Build Windows release")]
        public static void Release() => Build("../StreamerParty_Windows_1.4.3/StreamerParty.exe", ScriptingImplementation.IL2CPP, BuildOptions.CleanBuildCache);
    }
}
