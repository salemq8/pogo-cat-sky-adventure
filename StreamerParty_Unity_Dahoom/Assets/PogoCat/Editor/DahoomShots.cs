using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace PogoCat.EditorTools
{
    /// <summary>
    /// Pictures of the NPC_DAHOOM prefab with the shader and light of the game, framed exactly like the drawings (0.0038 m per drawn pixel).
    /// Unity -batchmode -executeMethod PogoCat.EditorTools.DahoomShots.Run -out folder [-parts turn,faces,clips,close,far,sole]
    /// </summary>
    public static class DahoomShots
    {
        const float Px = 0.0038f; static Camera cam; static string outDir; static GameObject root; static Animation anim; static readonly Dictionary<string, Transform> b = new Dictionary<string, Transform>(); static readonly Dictionary<SkinnedMeshRenderer, MeshFilter> twins = new Dictionary<SkinnedMeshRenderer, MeshFilter>();
        static string Arg(string n, string d) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : d; }

        static void Stage()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); var t = Theme.Get((World)0); var sun = new GameObject("Sun").AddComponent<Light>(); sun.type = LightType.Directional; sun.shadows = LightShadows.Soft; sun.shadowStrength = 0.9f; sun.transform.rotation = Quaternion.LookRotation(-new Vector3(-0.35f, 0.75f, 0.6f)); sun.color = t.light.gamma; sun.intensity = t.lightPower; sun.shadowBias = 0.03f; sun.shadowNormalBias = 0.35f;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.skybox = null; Shader.SetGlobalVector("_PogoSunDir", -sun.transform.forward); Shader.SetGlobalColor("_PogoFogColor", t.horizon); Shader.SetGlobalColor("_PogoLowColor", t.cloudLight); Shader.SetGlobalColor("_PogoSkyLight", t.skyLight * 0.72f); Shader.SetGlobalColor("_PogoGroundLight", t.groundLight * 0.5f); Shader.SetGlobalColor("_PogoShadowTint", t.shadowTint * 0.55f); Shader.SetGlobalColor("_PogoRimColor", t.rim); Shader.SetGlobalVector("_PogoFogParams", new Vector4(900, 1f / 9000f, -900, 0.01f));
            cam = new GameObject("Cam").AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(1, 0.98f, 0.95f); cam.nearClipPlane = 0.05f; cam.farClipPlane = 90; QualitySettings.SetQualityLevel(2, true);
        }
        static void Actor()
        {
            root = (GameObject)UnityEngine.Object.Instantiate(GameAssets.I.dahoomPrefab); root.transform.position = Vector3.zero; foreach (var t in root.GetComponentsInChildren<Transform>(true)) b[t.name] = t; anim = root.GetComponentInChildren<Animation>(); if (anim == null) anim = b["Dahoom"].gameObject.AddComponent<Animation>();
            foreach (var c in root.GetComponent<DahoomNpc>().clips) { string n = c.name.Substring(c.name.LastIndexOf('|') + 1); if (anim.GetClip(n) == null) anim.AddClip(c, n); } anim.cullingType = AnimationCullingType.AlwaysAnimate; foreach (var s in root.GetComponentsInChildren<SkinnedMeshRenderer>(true)) s.updateWhenOffscreen = true;
        }
        static void Pose(string c, float at, string c2 = null, float at2 = 0, float k = 0)
        {
            foreach (AnimationState s in anim) { s.enabled = false; s.weight = 0; } void On(string n, float f, float w) { var s = anim[n]; s.enabled = true; s.wrapMode = WrapMode.ClampForever; s.time = f * s.length; s.weight = w; } On(c, at, c2 == null ? 1 : 1 - k); if (c2 != null) On(c2, at2, k); anim.Sample();
        }
        static void Face(params (string n, float w)[] on) { foreach (var s in root.GetComponentsInChildren<SkinnedMeshRenderer>(true)) for (int i = 0; i < s.sharedMesh.blendShapeCount; i++) { string n = s.sharedMesh.GetBlendShapeName(i); n = n.Substring(n.LastIndexOf('.') + 1); s.SetBlendShapeWeight(i, on.Where(x => x.n == n).Select(x => x.w * 100).FirstOrDefault()); } }
        static void Freeze(Func<string, bool> show)
        {
            foreach (var s in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                if (!twins.TryGetValue(s, out var f)) { var g = new GameObject("twin " + s.name); f = g.AddComponent<MeshFilter>(); f.sharedMesh = new Mesh(); g.AddComponent<MeshRenderer>().sharedMaterials = s.sharedMaterials; twins[s] = f; }
                s.forceRenderingOff = true; var baked = f.sharedMesh; s.BakeMesh(baked, true); baked.RecalculateBounds(); f.sharedMesh = null; f.sharedMesh = baked; f.transform.SetPositionAndRotation(s.transform.position, s.transform.rotation); f.transform.localScale = s.transform.lossyScale; f.GetComponent<MeshRenderer>().enabled = show(s.name);
            }
        }
        static bool Near(string n) => n != "Dahoom_Far" && n != "Dahoom_Open";
        static void Shoot(string name, int w, int h)
        {
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 8 }; cam.targetTexture = rt; cam.Render(); var o = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(w, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, w, h), 0, 0); t.Apply(); RenderTexture.active = o; File.WriteAllBytes(Path.Combine(outDir, name + ".png"), t.EncodeToPNG()); cam.targetTexture = null; UnityEngine.Object.DestroyImmediate(t); UnityEngine.Object.DestroyImmediate(rt);
        }
        static Vector3 Dir(float yaw, float up = 0) => (Quaternion.Euler(0, yaw, 0) * Vector3.forward + Vector3.up * up).normalized;
        /// <summary>No perspective: a window of the drawing (pixels) seen from one side.</summary>
        static void Flat(string name, float yaw, float cx, float x0, float y0, float x1, float y1, int zoom)
        {
            cam.orthographic = true; cam.orthographicSize = (y1 - y0) * Px * 0.5f; Vector3 way = Dir(yaw), right = Vector3.Cross(Vector3.up, -way); Vector3 mid = Vector3.up * (497.5f - (y0 + y1) * 0.5f) * Px + right * ((x0 + x1) * 0.5f - cx) * Px; cam.transform.position = mid + way * 6; cam.transform.rotation = Quaternion.LookRotation(-way, Vector3.up); cam.aspect = (x1 - x0) / (y1 - y0); Shoot(name, Mathf.RoundToInt((x1 - x0) * zoom), Mathf.RoundToInt((y1 - y0) * zoom)); cam.ResetAspect();
        }
        static void Persp(string name, Vector3 at, Vector3 way, float dist, float fov, int size) { cam.orthographic = false; cam.fieldOfView = fov; cam.transform.position = at + way.normalized * dist; cam.transform.rotation = Quaternion.LookRotation(-way, Mathf.Abs(way.normalized.y) > 0.97f ? Vector3.forward : Vector3.up); Shoot(name, size, size); }

        public static void Run()
        {
            outDir = Arg("-out", "../Tests/dahoom/engine"); Directory.CreateDirectory(outDir); var parts = Arg("-parts", "turn,faces,clips,close,far").Split(','); if (parts.Contains("setup")) ProjectSetup.Run(); Stage(); Actor(); float[] cx = { 174.3f, 164.5f, 166, 170, 174, 168, 163.5f, 171 }; Pose("Neutral", 0); Freeze(n => true); Flat("warmup", 0, 174, 0, 0, 338, 510, 1); Freeze(Near);     // the first picture of a session still misses textures
            if (parts.Contains("turn")) { Pose("Neutral", 0); Freeze(Near); for (int i = 0; i < 8; i++) { Flat($"turn_{i * 45:000}", i * 45, cx[i], 0, 0, 338, 510, 3); Flat($"head_{i * 45:000}", i * 45, cx[i], 60, 0, 280, 215, 5); } }
            if (parts.Contains("faces"))
            {
                Pose("Neutral", 0); var f = new (string, (string, float)[])[] { ("base", new (string, float)[0]), ("smile", new[] { ("Smile", 1f) }), ("calm", new[] { ("Calm", 1f) }), ("laugh", new[] { ("Laugh", 1f) }), ("laughopen", new[] { ("Laugh", 1f), ("Open", 0.8f) }), ("wink", new[] { ("WinkL", 1f), ("BrowUp", 0.15f) }), ("blink", new[] { ("BlinkL", 1f), ("BlinkR", 1f) }), ("halfwink", new[] { ("WinkL", 0.5f), ("Smile", 0.4f) }), ("halflaugh", new[] { ("Laugh", 0.5f) }), ("halfblink", new[] { ("BlinkL", 0.5f), ("BlinkR", 0.5f) }), ("oh", new[] { ("Calm", 0.55f), ("BrowUp", 1f), ("Open", 0.35f) }), ("offer", new[] { ("Smile", 0.8f), ("BrowUp", 0.4f) }) };
                foreach (var (n, w) in f) { Face(w); Freeze(Near); Flat("face_" + n, 0, cx[0], 95, 60, 255, 215, 4); } Face(("WinkL", 1f)); Freeze(Near); Flat("face_wink_045", 45, cx[1], 85, 60, 245, 215, 4); Face(("Laugh", 1f), ("Open", 0.6f)); Freeze(Near); Flat("face_laugh_090", 90, cx[2], 85, 60, 245, 215, 4); Face();
                foreach (var (n, g) in new[] { ("gaze_right", new Vector2(1, 0)), ("gaze_left", new Vector2(-1, 0)), ("gaze_up", new Vector2(0, 1)), ("gaze_down", new Vector2(0, -1)) }) { var m = twins.First(x => x.Key.name == "Dahoom_Eyes").Value.GetComponent<MeshRenderer>(); var k = new Material(m.sharedMaterial); k.SetVector("_MainTex_ST", new Vector4(1, 1, DahoomNpc.GazeSign * g.x * 0.028f, -g.y * 0.034f)); var o = m.sharedMaterial; m.sharedMaterial = k; Freeze(Near); Flat("face_" + n, 0, cx[0], 95, 60, 255, 215, 4); m.sharedMaterial = o; }
            }
            if (parts.Contains("clips"))
                foreach (var (c, ts) in new[] { ("Idle", new[] { 0f, 0.5f }), ("Rock", new[] { 0.25f, 0.75f }), ("Lean", new[] { 0f }), ("Offer", new[] { 0.15f, 0.30f, 0.42f, 0.50f, 0.58f, 0.68f, 0.80f, 1f }), ("Hold", new[] { 0.5f }), ("Back", new[] { 0.2f, 0.4f, 0.55f, 0.75f }), ("Laugh", new[] { 0.3f, 0.6f }) })
                    foreach (float t in ts) { Pose(c, t); Freeze(Near); foreach (float y in new[] { 0f, 55f, 125f, 180f, 235f, 305f }) Persp($"clip_{c}_{t * 100:000}_{y:000}", new Vector3(0, 0.95f, 0), Dir(y, 0.12f), 7, 18, 330); }
            if (parts.Contains("close"))
            {
                Pose("Hold", 0); Freeze(Near); Vector3 p = b["flower"].position + Vector3.up * 0.04f; int i = 0; foreach (var w in new[] { Dir(-45, 0.1f), Dir(0, 0.1f), Dir(45, 0.1f), Dir(100, 0.1f), Dir(180, 0.1f), Dir(20, 1.2f), Dir(20, -1f), Dir(-100, 0.1f) }) Persp("flower_" + i++, p, w, 3, 10, 420);
                Pose("Idle", 0); Freeze(Near); p = Vector3.Lerp(b["hand.L"].position, b["hand.R"].position, 0.5f); i = 0; foreach (var w in new[] { Dir(180, 0.1f), Dir(135, 0.1f), Dir(225, 0.1f), Dir(90, 0.1f), Dir(270, 0.1f), Dir(180, 0.9f), Dir(180, -0.8f), Dir(150, 0.5f) }) Persp("behind_" + i++, p, w, 3, 12, 420);
            }
            if (parts.Contains("far")) { Pose("Idle", 0); foreach (var (n, far) in new[] { ("near", false), ("far", true) }) { Freeze(x => far ? x == "Dahoom_Far" || x == "Dahoom_Eyes" : Near(x)); foreach (float y in new[] { 0f, 135f }) { Persp($"lod_{n}_{y:000}", new Vector3(0, 0.95f, 0), Dir(y, 0.1f), 7, 18, 560); Persp($"lod48_{n}_{y:000}", new Vector3(0, 0.95f, 0), Dir(y, 0.1f), 48, 6, 300); } } }
            if (parts.Contains("sole")) { Pose("Neutral", 0); Freeze(Near); Persp("sole", new Vector3(0, 0.1f, 0.05f), Vector3.down, 4, 13, 700); }
            Debug.Log("[PC] dahoom shots done");
        }
    }
}
