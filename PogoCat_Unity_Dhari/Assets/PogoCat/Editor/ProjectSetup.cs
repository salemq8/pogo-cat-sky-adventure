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
            if (!assetPath.Contains("/PogoCat/Models/")) return; var m = (ModelImporter)assetImporter; bool salem = assetPath.EndsWith("/Salem.fbx") || assetPath.EndsWith("/Basbousa.fbx") || assetPath.EndsWith("/Omar.fbx") || assetPath.EndsWith("/Dhari.fbx"), cat = assetPath.EndsWith("/Cat.fbx") || salem;
            m.materialImportMode = ModelImporterMaterialImportMode.None; m.importCameras = m.importLights = false; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.None; m.importBlendShapes = salem; if (salem) m.importBlendShapeNormals = ModelImporterNormals.None; m.meshCompression = ModelImporterMeshCompression.Off;
            m.animationType = cat ? ModelImporterAnimationType.Legacy : ModelImporterAnimationType.None; m.importAnimation = cat; m.isReadable = false; m.optimizeMeshPolygons = m.optimizeMeshVertices = true; m.skinWeights = ModelImporterSkinWeights.Standard;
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

        [MenuItem("Pogo Cat/Set up project")]
        public static void Run()
        {
            Player(); Physic(); Layers(); Pipelines(); Assets(); Scene(); AssetDatabase.SaveAssets(); Debug.Log("[PC] setup done");
        }

        static void Player()
        {
            PlayerSettings.companyName = "PogoCat Studio"; PlayerSettings.productName = "Pogo Cat Sky Adventure"; PlayerSettings.bundleVersion = "1.0.0"; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.SplashScreen.show = false;
            PlayerSettings.fullScreenMode = FullScreenMode.FullScreenWindow; PlayerSettings.resizableWindow = true; PlayerSettings.runInBackground = false; PlayerSettings.defaultScreenWidth = 1280; PlayerSettings.defaultScreenHeight = 720; PlayerSettings.usePlayerLog = true; PlayerSettings.gcIncremental = true;
            PlayerSettings.SetApplicationIdentifier(UnityEditor.Build.NamedBuildTarget.Standalone, "com.pogocat.skyadventure");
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
            var so = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]); var l = so.FindProperty("layers"); l.GetArrayElementAtIndex(8).stringValue = "Player"; l.GetArrayElementAtIndex(9).stringValue = "Platform"; so.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Pipelines()
        {
            Directory.CreateDirectory(R + "Settings"); var names = new[] { "Low", "Medium", "High" }; var assets = new List<RenderPipelineAsset>();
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
                var so = new SerializedObject(a); so.FindProperty("m_SoftShadowsSupported").boolValue = true; var sq = so.FindProperty("m_SoftShadowQuality"); if (sq != null) sq.intValue = i + 1; var add = so.FindProperty("m_AdditionalLightsRenderingMode"); if (add != null) add.intValue = 0; so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(a); assets.Add(a);
            }
            GraphicsSettings.defaultRenderPipeline = assets[2];
            var qs = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/QualitySettings.asset")[0]); var ql = qs.FindProperty("m_QualitySettings"); ql.arraySize = 3;
            for (int i = 0; i < 3; i++)
            {
                var q = ql.GetArrayElementAtIndex(i); q.FindPropertyRelative("name").stringValue = names[i]; q.FindPropertyRelative("customRenderPipeline").objectReferenceValue = assets[i]; q.FindPropertyRelative("vSyncCount").intValue = 1; q.FindPropertyRelative("shadowDistance").floatValue = 48; var ex = q.FindPropertyRelative("excludedTargetPlatforms"); if (ex != null) ex.arraySize = 0;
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
            var ts = g.toon != null ? g.toon : Shader.Find("PogoCat/Toon"); g.omarPrefab = OmarPrefab(ts); g.dhariPrefab = DhariPrefab(ts);
            g.props = AssetDatabase.LoadAllAssetsAtPath(R + "Models/Props.fbx").Concat(AssetDatabase.LoadAllAssetsAtPath(R + "Models/Karts.fbx")).OfType<Mesh>().Select(m => new GameAssets.NamedMesh { name = m.name, mesh = m }).ToList();
            g.sounds = AssetDatabase.FindAssets("t:AudioClip", new[] { R + "Audio" }).Select(AssetDatabase.GUIDToAssetPath).Select(x => new GameAssets.NamedClip { name = Path.GetFileNameWithoutExtension(x), clip = AssetDatabase.LoadAssetAtPath<AudioClip>(x) }).ToList();
            g.toon = Shader.Find("PogoCat/Toon"); g.sky = Shader.Find("PogoCat/Sky"); g.cloudSea = Shader.Find("PogoCat/CloudSea"); g.particle = Shader.Find("PogoCat/Particle");
            if (g.displayFont == null) g.displayFont = Font("PogoDisplay.ttf", "PogoDisplay"); if (g.textFont == null) g.textFont = Font("PogoText.ttf", "PogoText");
            g.levelPreviews = Enumerable.Range(1, LevelLibrary.All.Length).Select(i => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/Level{i}.png")).ToArray();
            g.kartPreviews = Enumerable.Range(1, KartTrackDef.All.Length).Select(i => AssetDatabase.LoadAssetAtPath<Texture2D>(R + $"Textures/Kart{i}.png")).ToArray();
            EditorUtility.SetDirty(g); Debug.Log($"[PC] assets props={g.props.Count} clips={string.Join(",", g.catClips.Select(c => c.name + ":" + c.length.ToString("F2") + (c.legacy ? "L" : "")))} sounds={g.sounds.Count} shaders={g.toon != null},{g.sky != null},{g.cloudSea != null},{g.particle != null}");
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
        public static void Dev() => Build("../Builds/DevDhari/PogoCat.exe", ScriptingImplementation.Mono2x, BuildOptions.None);
        [MenuItem("Pogo Cat/Build Windows release")]
        public static void Release() => Build("../PogoCat_Windows_Dhari/PogoCat.exe", ScriptingImplementation.IL2CPP, BuildOptions.CleanBuildCache);
    }
}
