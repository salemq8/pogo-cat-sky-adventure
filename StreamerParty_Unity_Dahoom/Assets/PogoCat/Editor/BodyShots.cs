using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace PogoCat.EditorTools
{
    /// <summary>
    /// Pictures and measurements of every character in every clip, in the blends between clips and at the wheel, without starting the game.
    /// Unity -batchmode -executeMethod PogoCat.EditorTools.BodyShots.Run -out folder [-only salem,omar] [-parts clips,hands,fades,cars,measure] [-clip Wave] [-bones 4]
    /// </summary>
    public static class BodyShots
    {
        const int S = 330; static Camera cam; static RenderTexture rt; static string outDir; static int bones;
        static string Arg(string n, string d = null) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : d; }
        static string Short(string n) => n.Contains("|") ? n.Substring(n.LastIndexOf('|') + 1) : n;

        class Actor { public string id; public GameObject root; public Animation anim; public Dictionary<string, Transform> b = new Dictionary<string, Transform>(); public string[] clips; public (string, string)[] fades; public SkinnedMeshRenderer[] skins; }

        static readonly Dictionary<string, string> Fades = new Dictionary<string, string>
        {
            { "salem", "Idle>Wave Wave>WaveBig WaveBig>Clap Clap>Idle Idle>ThumbsUp ThumbsUp>Celebrate Celebrate>Clap" },
            { "omar", "Idle>ThumbsUp IdlePocket>ThumbsUp ThumbsUp>Idle ThumbsUp>Cheer Idle>Cheer IdlePocket>Encourage Encourage>IdlePocket Double>Idle" },
            { "dhari", "Idle>Tap Idle>Cheer Cheer>Clap Clap>Idle Idle>Oops Oops>Palm Palm>Idle Nod>Cheer" },
            { "basbousa", "" }, { "cat", "" }
        };

        static Actor Make(string id)
        {
            var A = GameAssets.I; GameObject src; AnimationClip[] clips; Func<string, Material> mat;
            switch (id)
            {
                case "salem": { src = A.salemModel; clips = A.salemClips; var body = A.Textured("salem", A.salemColor, 0.55f, 0.04f, 0.07f); var eyes = A.Textured("salem eyes", A.salemEyes, 0.05f, 0.25f, 0.10f); mat = n => n.EndsWith("_Eyes") ? eyes : body; break; }
                case "omar": { var n0 = A.omarPrefab.GetComponent<OmarNpc>(); src = A.omarPrefab.transform.GetChild(0).gameObject; clips = n0.clips; mat = n => n.EndsWith("_Eyes") ? n0.eyesMaterial : n0.bodyMaterial; break; }
                case "dhari": { var n0 = A.dhariPrefab.GetComponent<DhariNpc>(); src = A.dhariPrefab.transform.GetChild(0).gameObject; clips = n0.clips; mat = n => n.EndsWith("_Eyes") ? n0.eyesMaterial : n0.bodyMaterial; break; }
                case "basbousa": { src = A.basModel; clips = A.basClips; var body = A.Textured("basbousa", A.basColor, 0.6f, 0.03f, 0.17f); var eyes = A.Textured("basbousa eyes", A.basEyes, 0.05f, 0.3f, 0.12f); var gear = A.Toon("basbousa gear", 0.45f, 0.8f, 0.05f); var fur = A.Toon("basbousa fur", 0.5f, 0.1f, 0.15f); mat = n => n.StartsWith("Bas_Eye") ? eyes : n == "Bas_Gear" ? gear : n == "Bas_Fur" ? fur : body; break; }
                default: { src = A.catModel; clips = A.catClips; var fur = A.Toon("fur", 0.75f, 0, 0.05f, null, 0.6f); var gear = A.Toon("gear", 0.6f, 0.45f); var eye = A.Toon("eye", 0.2f, 0.95f, 0.1f); mat = n => n == "Cat_EyesOpen" ? eye : n == "Cat_Gear" ? gear : fur; break; }
            }
            var a = new Actor { id = id, root = UnityEngine.Object.Instantiate(src) }; a.root.transform.position = Vector3.zero;
            foreach (var r in a.root.GetComponentsInChildren<Renderer>(true)) { r.sharedMaterial = mat(r.name); if (r.name.EndsWith("_Far") || r.name == "Cat_EyesHappy" || r.name == "Cat_EyesDizzy" || r.name == "Cat_MouthOpen") r.enabled = false; }
            foreach (var t in a.root.GetComponentsInChildren<Transform>(true)) a.b[t.name] = t; a.skins = a.root.GetComponentsInChildren<SkinnedMeshRenderer>(true).Where(r => r.enabled).ToArray(); foreach (var s in a.skins) s.updateWhenOffscreen = true;
            a.anim = a.root.GetComponent<Animation>(); if (a.anim == null) a.anim = a.root.AddComponent<Animation>(); a.anim.cullingType = AnimationCullingType.AlwaysAnimate; foreach (var c in clips) if (a.anim.GetClip(Short(c.name)) == null) a.anim.AddClip(c, Short(c.name)); a.clips = clips.Select(c => Short(c.name)).Distinct().ToArray();
            a.fades = Fades[id].Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries).Select(x => (x.Split('>')[0], x.Split('>')[1])).Where(x => a.clips.Contains(x.Item1) && a.clips.Contains(x.Item2)).ToArray(); return a;
        }

        /// <summary>One clip, or a blend of two, at one moment.</summary>
        static void Pose(Animation an, string c, float t, string c2 = null, float t2 = 0, float k = 0)
        {
            foreach (AnimationState s in an) { s.enabled = false; s.weight = 0; } void On(string n, float time, float w) { var s = an[n]; s.enabled = true; s.wrapMode = WrapMode.Loop; s.time = time; s.weight = w; s.blendMode = AnimationBlendMode.Blend; }
            On(c, t, c2 == null ? 1 : 1 - k); if (c2 != null) On(c2, t2, k); an.Sample();
        }

        static void Stage()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); var t = Theme.Get((World)0); Vector3 toSun = Quaternion.Euler(-t.sunPitch, t.sunYaw, 0) * Vector3.forward; var sun = new GameObject("Sun").AddComponent<Light>(); sun.type = LightType.Directional; sun.shadows = LightShadows.Soft; sun.shadowStrength = 0.9f; sun.transform.rotation = Quaternion.LookRotation(-new Vector3(-0.35f, 0.75f, 0.6f)); sun.color = t.light.gamma; sun.intensity = t.lightPower; sun.shadowBias = 0.03f; sun.shadowNormalBias = 0.35f;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.skybox = null; Shader.SetGlobalVector("_PogoSunDir", -sun.transform.forward); Shader.SetGlobalColor("_PogoFogColor", t.horizon); Shader.SetGlobalColor("_PogoLowColor", t.cloudLight); Shader.SetGlobalColor("_PogoSkyLight", t.skyLight * 0.72f); Shader.SetGlobalColor("_PogoGroundLight", t.groundLight * 0.5f); Shader.SetGlobalColor("_PogoShadowTint", t.shadowTint * 0.55f); Shader.SetGlobalColor("_PogoRimColor", t.rim); Shader.SetGlobalVector("_PogoFogParams", new Vector4(900, 1f / 9000f, -900, 0.01f));
            cam = new GameObject("Cam").AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.62f, 0.70f, 0.78f); cam.nearClipPlane = 0.05f; cam.farClipPlane = 60; rt = new RenderTexture(S, S, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; cam.targetTexture = rt; QualitySettings.SetQualityLevel(2, true); if (bones > 0) QualitySettings.skinWeights = (SkinWeights)bones;
        }

        /// <summary>The editor does not re-skin between pictures without a frame, so every pose is baked into plain meshes first.</summary>
        static readonly Dictionary<SkinnedMeshRenderer, MeshFilter> twins = new Dictionary<SkinnedMeshRenderer, MeshFilter>();
        static void Freeze(GameObject root, Func<Renderer, bool> show = null)
        {
            foreach (var s in root.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                if (!twins.TryGetValue(s, out var f)) { if (!s.enabled) continue; var g = new GameObject("twin"); f = g.AddComponent<MeshFilter>(); f.sharedMesh = new Mesh(); g.AddComponent<MeshRenderer>().sharedMaterial = s.sharedMaterial; twins[s] = f; }
                s.forceRenderingOff = true; { var baked = f.sharedMesh; s.BakeMesh(baked, true); baked.RecalculateBounds(); f.sharedMesh = null; f.sharedMesh = baked; } f.transform.SetPositionAndRotation(s.transform.position, s.transform.rotation); f.transform.localScale = s.transform.lossyScale; f.GetComponent<MeshRenderer>().enabled = s.enabled && (show == null || show(s));
            }
        }
        static void Thaw() { foreach (var f in twins.Values) if (f != null) UnityEngine.Object.DestroyImmediate(f.gameObject); twins.Clear(); }

        class Sheet
        {
            readonly List<Color32[]> cells = new List<Color32[]>(); readonly int cols; public Sheet(int c) { cols = c; }
            public void Add(Vector3 target, Vector3 dir, float dist, float fov, bool hide = false)
            {
                cam.fieldOfView = fov; cam.transform.position = target + dir.normalized * dist; cam.transform.rotation = Quaternion.LookRotation(-dir, Mathf.Abs(dir.normalized.y) > 0.98f ? Vector3.forward : Vector3.up); cam.Render(); var o = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(S, S, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, S, S), 0, 0); t.Apply(); RenderTexture.active = o; cells.Add(t.GetPixels32()); UnityEngine.Object.DestroyImmediate(t);
            }
            public void Save(string name)
            {
                int rows = (cells.Count + cols - 1) / cols; const int g = 4; int w = cols * (S + g) - g, h = rows * (S + g) - g; var px = Enumerable.Repeat(new Color32(255, 255, 255, 255), w * h).ToArray();
                for (int i = 0; i < cells.Count; i++) { int cx = (i % cols) * (S + g), cy = h - S - (i / cols) * (S + g); for (int y = 0; y < S; y++) Array.Copy(cells[i], y * S, px, (cy + y) * w + cx, S); }
                var t = new Texture2D(w, h, TextureFormat.RGB24, false); t.SetPixels32(px); File.WriteAllBytes(Path.Combine(outDir, name + ".png"), t.EncodeToPNG()); UnityEngine.Object.DestroyImmediate(t); Debug.Log($"[PC] sheet {name} {cols}x{rows}");
            }
        }

        static Vector3 Dir(float yaw, float up = 0.12f) => Quaternion.Euler(0, yaw, 0) * Vector3.forward + Vector3.up * up;
        static float[] Views => new[] { 0f, 55f, 125f, 180f, 235f, 305f };

        static void Row(Sheet s, Actor a, float mid, float size) { if (!a.b.ContainsKey("middle1.L")) mid = (a.b["head"].position.y + a.b["pelvis"].position.y) / 2 + 0.05f; foreach (float v in Views) s.Add(new Vector3(a.b["pelvis"].position.x, mid, a.b["pelvis"].position.z), Dir(v), 7, size); }
        static void HandRow(Sheet s, Actor a) { foreach (string h in new[] { ".L", ".R" }) { Vector3 p = Vector3.Lerp(a.b["hand" + h].position, a.b[a.b.ContainsKey("middle1" + h) ? "middle1" + h : "hand" + h].position, 0.4f); float side = h == ".L" ? -1 : 1; s.Add(p, Dir(0, 0.15f), 3, 10.5f); s.Add(p, Dir(side * 95, 0.15f), 3, 10.5f); s.Add(p, Dir(180, 0.15f), 3, 10.5f); } }

        public static void Run()
        {
            outDir = Arg("-out", "../Tests/body"); Directory.CreateDirectory(outDir); bones = int.Parse(Arg("-bones", "0")); var parts = Arg("-parts", "clips,hands,fades,cars,measure").Split(','); string only = Arg("-clip"); var sb = new StringBuilder(); Stage(); Debug.Log("[PC] skin weights used: " + QualitySettings.skinWeights);
            foreach (string id in Arg("-only", "salem,omar,dhari,basbousa,cat").Split(',').Where(Fades.ContainsKey))   // the others are only looked at in their cars here
            {
                var a = Make(id); bool human = a.b.ContainsKey("middle1.L"); float mid = human ? 0.92f : 0.6f, size = human ? 17 : 13;
                foreach (string c in a.clips.Where(x => only == null || only.Split(',').Contains(x)))
                {
                    var st = a.anim[c]; int n = 4; if (parts.Contains("clips")) { var s = new Sheet(6); for (int i = 0; i < n; i++) { Pose(a.anim, c, st.length * (i + 0.5f) / n); Freeze(a.root); Row(s, a, mid, size); } s.Save($"{id}_{c}"); }
                    if (parts.Contains("hands") && human) { var s = new Sheet(6); for (int i = 0; i < n; i++) { Pose(a.anim, c, st.length * (i + 0.5f) / n); Freeze(a.root); HandRow(s, a); } s.Save($"{id}_{c}_hands"); }
                }
                if (parts.Contains("fades")) foreach (var f in a.fades) { var s = new Sheet(6); foreach (float k in new[] { 0.25f, 0.5f, 0.75f }) { Pose(a.anim, f.Item1, a.anim[f.Item1].length * 0.4f, f.Item2, a.anim[f.Item2].length * 0.08f * k, k); Freeze(a.root); Row(s, a, mid, size); } s.Save($"{id}_fade_{f.Item1}_{f.Item2}"); }
                if (parts.Contains("measure")) Measure(a, sb); Thaw(); UnityEngine.Object.DestroyImmediate(a.root);
            }
            if (parts.Contains("cars")) Cars(sb); if (sb.Length > 0) File.WriteAllText(Path.Combine(outDir, "measure.txt"), sb.ToString()); Debug.Log("[PC] body shots done");
        }

        static void Cars(StringBuilder sb)
        {
            foreach (var d in KartDriver.All.Where(d => Arg("-only", d.id).Split(',').Contains(d.id)))
            {
                var v = KartVisual.Create(null, d, null); var an = v.rig.GetComponentInChildren<Animation>(); var s = new Sheet(6); var h = new Sheet(6); string rest = v.rig.Rest, win = v.rig.Win; if (Arg("-parts", "measure").Contains("measure")) MeasureDriver(v, an, rest, win, sb);
                for (int row = 0; row < 5; row++)
                {
                    bool bare = row == 3; foreach (var r in v.GetComponentsInChildren<Renderer>(true)) if (!r.transform.IsChildOf(v.rig.transform)) r.enabled = !bare; float steer = row == 1 ? -1 : row == 2 ? 1 : 0;
                    if (row == 4) { v.rig.Cheer(true); } for (int k = 0; k < 40; k++) { Pose(an, row == 4 ? win : rest, row == 4 ? an[win].length * 0.45f : 0.5f); v.wheel.localRotation = Quaternion.Euler(0, 0, -steer * v.WheelTurn); v.rig.Pose(0.05f, v.cabin, v.wheel, steer, 0, 0); }
                    Freeze(v.rig.gameObject); foreach (float y in Views) s.Add(new Vector3(0, 0.98f, -0.1f), Dir(y, y > 100 && y < 260 ? 0.42f : 0.25f), 7, 13); for (int i = 0; i < 2; i++) { Vector3 p = v.rig.Hand(i).position; float side = i == 0 ? -1 : 1; h.Add(p, Dir(side * 25, 0.35f), 3, 9); h.Add(p, Dir(side * 110, 0.35f), 3, 9); h.Add(p, Vector3.up * 1.6f + Dir(side * 60, 0), 3, 9); }
                }
                s.Save($"car_{d.id}"); h.Save($"car_{d.id}_hands"); Thaw(); UnityEngine.Object.DestroyImmediate(v.gameObject);
            }
        }

        // ------------------------------------------------------------------------------------------------ numbers
        /// <summary>Compares the length of every edge of a skinned mesh with its length in the rest pose: torn, crushed or stretched places show up as numbers.</summary>
        class Stretch
        {
            readonly SkinnedMeshRenderer skin; readonly List<(int, int, float)> e = new List<(int, int, float)>(); readonly BoneWeight[] bw; readonly string[] names; readonly Mesh m = new Mesh(); readonly float size; public float bad, worst; public string at;
            public Stretch(SkinnedMeshRenderer s)
            {
                skin = s; var rest = s.sharedMesh.vertices; var tri = s.sharedMesh.triangles; bw = s.sharedMesh.boneWeights; names = s.bones.Select(b => b.name).ToArray(); var seen = new HashSet<long>(); size = (s.bones[0].localToWorldMatrix * s.sharedMesh.bindposes[0]).lossyScale.y;
                for (int i = 0; i < tri.Length; i += 3) for (int j = 0; j < 3; j++) { int x = tri[i + j], y = tri[i + (j + 1) % 3]; if (x > y) { int z = x; x = y; y = z; } if (seen.Add((long)x << 32 | (uint)y)) e.Add((x, y, (rest[x] - rest[y]).magnitude)); }
            }
            public void Look()
            {
                skin.BakeMesh(m, true); var v = m.vertices; Matrix4x4 w = skin.transform.localToWorldMatrix; for (int i = 0; i < v.Length; i++) v[i] = w.MultiplyPoint3x4(v[i]); int n = 0; var where = new Dictionary<string, int>(); worst = 1;
                foreach (var (x, y, l) in e) { if (l * size < 0.002f) continue; float r = (v[x] - v[y]).magnitude / (l * size); if (r > 1.9f || r < 0.35f) { n++; string b = names[bw[x].boneIndex0]; where.TryGetValue(b, out int q); where[b] = q + 1; } worst = Mathf.Max(worst, r); }
                bad = 100f * n / e.Count; at = string.Join(" ", where.OrderByDescending(q => q.Value).Take(4).Select(q => q.Key + ":" + q.Value));
            }
        }
        static void Measure(Actor a, StringBuilder sb)
        {
            var skin = a.skins.OrderByDescending(r => r.sharedMesh.vertexCount).First(r => a.id == "cat" || r.name.EndsWith("_Body")); var names = skin.bones.Select(b => b.name).ToArray(); var bind = skin.sharedMesh.bindposes; Matrix4x4 Rest(string n) { int i = Array.IndexOf(names, n); return bind[i].inverse; } bool human = a.b.ContainsKey("middle1.L"); var z = new Stretch(skin);
            void Look(string what) { z.Look(); string bend = ""; if (human) foreach (string h in new[] { ".L", ".R" }) { var (tw, be) = Wrist(a, h, Rest); bend += $" {h}: twist {tw:F0} bend {be:F0}"; } sb.AppendLine($"{a.id} {what} bad {z.bad:F2}% worst x{z.worst:F1}{bend} at {z.at}"); }
            foreach (string c in a.clips) { for (int i = 0; i < 8; i++) { Pose(a.anim, c, a.anim[c].length * (i + 0.5f) / 8); Look($"{c}@{i}"); } }
            foreach (var f in a.fades) foreach (float k in new[] { 0.25f, 0.5f, 0.75f }) { Pose(a.anim, f.Item1, a.anim[f.Item1].length * 0.4f, f.Item2, a.anim[f.Item2].length * 0.08f * k, k); Look($"{f.Item1}>{f.Item2}@{k}"); }
        }
        /// <summary>The driver with the wheel all the way from left to right, and on the way into cheering.</summary>
        static void MeasureDriver(KartVisual v, Animation an, string rest, string win, StringBuilder sb)
        {
            var z = new Stretch(v.rig.GetComponentsInChildren<SkinnedMeshRenderer>().Where(r => r.enabled && !r.name.EndsWith("_Far")).OrderByDescending(r => r.name.EndsWith("_Body")).ThenByDescending(r => r.sharedMesh.vertexCount).First()); void Look(string what) { z.Look(); var l = v.rig.Limbs; sb.AppendLine($"{v.who.id} drive {what} bad {z.bad:F2}% worst x{z.worst:F1} grip {v.rig.GripError * 1000:F1} mm" + (l != null ? $" twist {l.twist[0]:F0} {l.twist[1]:F0} bend {l.bend[0]:F0} {l.bend[1]:F0} reach {l.reach[0]:F2} {l.reach[1]:F2}" : "") + " at " + z.at); }
            for (int i = 0; i <= 8; i++) { float steer = i / 4f - 1; for (int k = 0; k < 40; k++) { Pose(an, rest, k * 0.05f); v.wheel.localRotation = Quaternion.Euler(0, 0, -steer * v.WheelTurn); v.rig.Pose(0.05f, v.cabin, v.wheel, steer, Mathf.Sin(i), 0); } Look($"steer {steer:F2}"); }
            v.rig.Cheer(true); for (int k = 0; k < 8; k++) { Pose(an, rest, 0.5f, win, k * 0.05f, Mathf.Min(1, k * 0.2f)); v.rig.Pose(0.05f, v.cabin, v.wheel, 0, 0, 0); Look($"cheer {k}"); } v.rig.Cheer(false);
        }
        /// <summary>How far the hand is turned against the forearm (about its length) and bent, both in degrees from the rest pose.</summary>
        static (float, float) Wrist(Actor a, string h, Func<string, Matrix4x4> rest)
        {
            var f = a.b["lowerarm" + h]; var w = a.b["hand" + h]; Quaternion r0 = Quaternion.Inverse(rest("lowerarm" + h).rotation) * rest("hand" + h).rotation, now = Quaternion.Inverse(f.rotation) * w.rotation, d = now * Quaternion.Inverse(r0); Vector3 ax = Quaternion.Inverse(rest("lowerarm" + h).rotation) * (rest("hand" + h).GetPosition() - rest("lowerarm" + h).GetPosition()).normalized;
            Vector3 q = new Vector3(d.x, d.y, d.z); float p = Vector3.Dot(q, ax); float twist = 2 * Mathf.Atan2(p, d.w) * Mathf.Rad2Deg; if (twist > 180) twist -= 360; if (twist < -180) twist += 360; return (twist, Vector3.Angle(ax, d * ax));
        }
    }
}
