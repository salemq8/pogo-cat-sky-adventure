using System;
using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Everything round a city track: sea or desert, the coast, landmarks, houses, palms, boats, lamps. Kuwait, Doha, Riyadh and Jeddah.</summary>
    public class KartCity : MonoBehaviour
    {
        KartTrack t; Theme th; KartTrackArt art; System.Random rnd; public float Sea { get; private set; } string city; bool sand, dark; Material std, facade, floodStd, floodFac, ground, lamp, pool; Texture2D shore; Vector2 mid; float size; static GameAssets A => GameAssets.I; static Color H(string h) => UIKit.H(h); float R(float a, float b) => a + (b - a) * (float)rnd.NextDouble();
        readonly List<Vector3> placed = new List<Vector3>(); readonly List<(Transform t, float s, float lean)> boats = new List<(Transform, float, float)>(); Transform turning; ParticleSystem rockets; float nextRocket = 2; public int Moved { get; private set; } public int Count { get; private set; } public int Blocked { get; private set; } readonly List<Vector2[]> road = new List<Vector2[]>();

        public static KartCity Create(KartTrackArt a, KartTrack track, Theme theme) { var g = new GameObject("City " + track.def.city); g.transform.SetParent(a.transform, false); var c = g.AddComponent<KartCity>(); c.art = a; c.t = track; c.th = theme; c.Build(); return c; }

        void Build()
        {
            city = t.def.city; sand = city == "riyadh"; dark = city == "doha" || city == "jeddah"; rnd = new System.Random(t.def.number * 97 + 3); Sea = art.Lowest - KartTrackArt.SeaBelow; std = A.Toon(); { float night = city == "jeddah" ? 1 : city == "doha" ? 0.7f : 0, flood = city == "jeddah" ? 0.42f : 0.2f; facade = A.Facade(night); floodStd = dark ? A.Toon("floodlit " + flood, 0.45f, 0, flood) : std; floodFac = dark ? A.Facade(night, flood) : facade; } lamp = A.Toon("lamp glow " + dark, 0.2f, 0, dark ? 2.4f : 0.1f); pool = A.Particle("lamp pool", 0, true, new Color(1, 0.72f, 0.36f, 0.30f));
            Vector2 lo = Vector2.one * 1e6f, hi = -lo; foreach (var c in t.C) { lo = Vector2.Min(lo, new Vector2(c.x, c.z)); hi = Vector2.Max(hi, new Vector2(c.x, c.z)); } mid = (lo + hi) * 0.5f; size = Mathf.Max(hi.x - lo.x, hi.y - lo.y) + 230; Roads(); Terrain(); Plane(); Pillars();
            switch (city) { case "kuwait": Kuwait(); break; case "doha": Doha(); break; case "riyadh": Riyadh(); break; case "jeddah": Jeddah(); break; } Beside(); Heaven(); if (!sand) Mirror();
        }

        // ---- ground -----------------------------------------------------------------------------------------------------------------
        float[] nearRoad; int cells; float cell;
        /// <summary>Distance to the foot of the nearest embankment on a coarse grid (negative inside it). Bridges do not count, the sea goes under them.</summary>
        void Roads()
        {
            if (!sand)
            {
                // by the sea: every piece of embankment is a strip across the road, so that the shore ends where the wall ends
                cells = 176; cell = size / (cells - 1); nearRoad = new float[cells * cells]; int n = 0; var q = new float[t.N / 2 + 1, 5]; for (int i = 0; i < t.N; i += 2) { if (t.G[i] < 1.2f) continue; q[n, 0] = t.C[i].x; q[n, 1] = t.C[i].z; var r = new Vector2(t.R[i].x, t.R[i].z).normalized; q[n, 2] = r.x; q[n, 3] = r.y; q[n++, 4] = t.W[i] + t.G[i] + KartTrackArt.Slope(t.C[i].y - Sea); }
                for (int z = 0; z < cells; z++) for (int x = 0; x < cells; x++) { Vector2 p = Cell(x, z); float b = 999; for (int i = 0; i < n; i++) { float dx = p.x - q[i, 0], dz = p.y - q[i, 1], a = Mathf.Abs(dx * q[i, 3] - dz * q[i, 2]) - t.Step * 1.1f; if (a > b) continue; float l = Mathf.Abs(dx * q[i, 2] + dz * q[i, 3]) - q[i, 4]; if (l > b) continue; b = Mathf.Min(b, a <= 0 ? l : l <= 0 ? a : Mathf.Sqrt(a * a + l * l)); } nearRoad[z * cells + x] = b; }
                return;
            }
            cells = 176; cell = size / (cells - 1); nearRoad = new float[cells * cells]; var pt = new List<Vector4>(); for (int i = 0; i < t.N; i += 2) pt.Add(new Vector4(t.C[i].x, t.C[i].z, t.G[i] > 0.4f ? t.W[i] + t.G[i] + KartTrackArt.Slope(t.C[i].y - Sea) : -999, t.W[i] + t.G[i])); for (int z = 0; z < cells; z++) for (int x = 0; x < cells; x++) { Vector2 p = Cell(x, z); float b = 999; foreach (var q in pt) { if (q.z < 0) continue; float dx = p.x - q.x, dz = p.y - q.y, d = dx * dx + dz * dz; float m = b + q.z; if (d < m * m || b > 900) b = Mathf.Min(b, Mathf.Sqrt(d) - q.z); } nearRoad[z * cells + x] = b; }
        }
        Vector2 Cell(int x, int z) => mid + new Vector2(x * cell - size * 0.5f, z * cell - size * 0.5f);
        float ToRoad(Vector2 p) { float x = Mathf.Clamp((p.x - mid.x + size * 0.5f) / cell, 0, cells - 1.01f), z = Mathf.Clamp((p.y - mid.y + size * 0.5f) / cell, 0, cells - 1.01f); int i = (int)x, j = (int)z; float a = nearRoad[j * cells + i], b = nearRoad[j * cells + i + 1], c = nearRoad[(j + 1) * cells + i], d = nearRoad[(j + 1) * cells + i + 1]; return Mathf.Lerp(Mathf.Lerp(a, b, x - i), Mathf.Lerp(c, d, x - i), z - j); }
        static float N(float x, float y) => Mathf.PerlinNoise(x + 100, y + 100) * 2 - 1; static float Disc(Vector2 p, float x, float z, float r) => r - (p - new Vector2(x, z)).magnitude; /* a rectangle with round corners: metres inside it */ static float Block(Vector2 p, float x, float z, float hx, float hz, float r) { float a = Mathf.Abs(p.x - x) - hx + r, b = Mathf.Abs(p.y - z) - hz + r; return r - new Vector2(Mathf.Max(a, 0), Mathf.Max(b, 0)).magnitude - Mathf.Min(Mathf.Max(a, b), 0); }
        /// <summary>Metres inside the land (positive) or out at sea (negative).</summary>
        float Coast(Vector2 p)
        {
            float w = 5 * N(p.x * 0.03f, p.y * 0.03f) + 2 * N(p.x * 0.09f, p.y * 0.09f); switch (city)
            {
                case "kuwait": return Mathf.Max(-13 - p.x + w, p.y - 158 + w, Disc(p, 21, 84, 19) + w * 0.4f, Disc(p, 112, 14, 16) + w * 0.5f, Disc(p, 250, 78, 24) + w, Disc(p, 60, -92, 17) + w * 0.5f, Disc(p, 96, 84, 19) + w * 0.4f);
                case "doha": return Mathf.Max(p.x - 13 + w, p.y - 142 + w, Disc(p, -50, 74, 17) + w * 0.4f, Disc(p, -26, -20, 17) + w * 0.3f, Block(p, KX + 2.8f * KK, KZ, 13.2f * KK, 30.5f * KK, 7.5f * KK) - 0.8f, Disc(p, -86, 4, 12) + w * 0.4f, Disc(p, -52, -54, 14) + w * 0.4f);
                case "jeddah": return Mathf.Max(p.x - 9 + w * 0.5f, p.y - 172 + w, Disc(p, -34, -26, 21) + w * 0.4f, Disc(p, -34, 104, 7), Disc(p, -112, 34, 14) + w * 0.5f, Disc(p, -84, -110, 18) + w);
                default: return 50;
            }
        }
        float Height(Vector2 p)
        {
            float d = ToRoad(p); if (sand) { float far = Mathf.Clamp01((d - 5) / 45), dune = Mathf.Pow(0.5f + 0.5f * N(p.x * 0.017f + 3, p.y * 0.024f), 1.6f) * 13 + (0.5f + 0.5f * N(p.x * 0.05f, p.y * 0.05f)) * 2.2f; return Sea + 0.12f + far * dune * Flat(p); } float c = Coast(p); return Sea + Mathf.Clamp(c * 0.22f, -1.6f, 0.72f);
        }
        /// <summary>No dunes where something stands on the sand.</summary>
        float Flat(Vector2 p) { float f = 1; foreach (var q in level) f = Mathf.Min(f, Mathf.Clamp01(((p - new Vector2(q.x, q.y)).magnitude - q.z) / 14)); return f; } readonly List<Vector3> level = new List<Vector3> { new Vector3(48, 56, 24), new Vector3(-36, -72, 24), new Vector3(10, 158, 60), new Vector3(70, 158, 60), new Vector3(140, 60, 50), new Vector3(140, 120, 50), new Vector3(-60, 150, 45), new Vector3(-52, 26, 15), new Vector3(52, -66, 28), new Vector3(-44, 88, 12), new Vector3(118, 138, 34), new Vector3(-122, -58, 20), new Vector3(-22, -146, 22) };

        void Terrain()
        {
            const int n = 150; float s = size / (n - 1); var v = new Vector3[n * n]; var c = new Color[n * n]; var keep = new bool[n * n]; for (int z = 0; z < n; z++) for (int x = 0; x < n; x++)
            {
                Vector2 p = mid + new Vector2(x * s - size * 0.5f, z * s - size * 0.5f); float h = Height(p); if (sand) { float edge = Mathf.Max(Mathf.Abs(p.x - mid.x), Mathf.Abs(p.y - mid.y)) / (size * 0.5f); h = Mathf.Lerp(h, Sea - 0.5f, Mathf.SmoothStep(0, 1, (edge - 0.80f) / 0.2f)); } int i = z * n + x; v[i] = new Vector3(p.x, h, p.y); keep[i] = sand ? h > Sea - 0.4f : h > Sea - 1.3f;
                float k = Mathf.Clamp01((h - Sea + 0.1f) / 0.8f), g = Mathf.Clamp01(0.5f + 0.9f * N(p.x * 0.045f + 9, p.y * 0.045f)); Color beach = city == "jeddah" ? H("D8C39C") : city == "doha" ? H("E8C9A8") : H("F3DDB0"), pave = city == "jeddah" ? H("8C86A8") : city == "doha" ? H("B79BB0") : H("E2D3B6"); c[i] = Color.Lerp(beach, Color.Lerp(pave, th.grass, g > 0.55f ? 0.85f : 0.1f), Mathf.SmoothStep(0, 1, (k - 0.72f) / 0.28f)); c[i].a = 1;
            }
            var tr = new List<int>(); for (int z = 0; z < n - 1; z++) for (int x = 0; x < n - 1; x++) { int a = z * n + x; if (keep[a] || keep[a + 1] || keep[a + n] || keep[a + n + 1]) { tr.Add(a); tr.Add(a + n); tr.Add(a + n + 1); tr.Add(a); tr.Add(a + n + 1); tr.Add(a + 1); } }
            var m = new Mesh { name = "Land" }; m.vertices = v; m.colors = c; m.triangles = tr.ToArray(); m.RecalculateNormals(); m.RecalculateBounds(); land = LevelArt.Mesh(transform, m, std, Vector3.zero, Quaternion.identity, Vector3.one, "Land");
        }
        GameObject land;
        void Plane()
        {
            shore = new Texture2D(cells, cells, TextureFormat.RHalf, false, true) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, hideFlags = HideFlags.DontSave }; var px = new Color[cells * cells]; for (int z = 0; z < cells; z++) for (int x = 0; x < cells; x++) { float d = nearRoad[z * cells + x]; if (!sand) d = Mathf.Min(d, -Coast(Cell(x, z)) - 0.5f); px[z * cells + x] = new Color(Mathf.Clamp01((d + 8) / 48), 0, 0); } shore.SetPixels(px); shore.Apply(false, true);
            ground = new Material(A.ground) { hideFlags = HideFlags.DontSave }; ground.SetTexture("_Shore", shore); ground.SetVector("_Area", new Vector4(mid.x, mid.y, 1 / size, Sea)); ground.SetFloat("_Sand", sand ? 1 : 0); void C(string n, string h) => ground.SetColor(n, H(h).linear); switch (city) { case "kuwait": C("_Deep", "0D78B4"); C("_Shallow", "4FE0D8"); C("_Foam", "FFFFFF"); C("_Glint", "FFFBE8"); break; case "doha": C("_Deep", "3A3F96"); C("_Shallow", "A98BE0"); C("_Foam", "FFE1EC"); C("_Glint", "FFD2A0"); break; case "riyadh": C("_Deep", "DEBA8C"); C("_Shallow", "EED3AC"); C("_Foam", "FBECD0"); C("_Glint", "FFF4D8"); break; default: C("_Deep", "12266A"); C("_Shallow", "3FA0C8"); C("_Foam", "CFE6FF"); C("_Glint", "FFFFFF"); break; } ground.SetFloat("_Lights", city == "jeddah" ? 0.9f : city == "doha" ? 0.35f : 0); ground.SetColor("_Bank", H(city == "jeddah" ? "B9A98C" : city == "doha" ? "D9BFA6" : "E6D2A6"));
            if (!sand) { dry = new Material(ground) { hideFlags = HideFlags.DontSave }; dry.SetFloat("_Sand", 2); dry.SetColor("_Shallow", H(city == "jeddah" ? "D8C39C" : city == "doha" ? "EAD0B0" : "F3DDB0")); dry.SetColor("_Deep", H(city == "jeddah" ? "8C86A8" : city == "doha" ? "BBA2B4" : "E2D3B6")); dry.SetColor("_Foam", th.grass); dry.SetColor("_Glint", H("FFFFFF")); land.GetComponent<MeshRenderer>().sharedMaterial = dry; }
            var m = new Mesh { name = "Ground" }; const float s = 900; m.vertices = new[] { new Vector3(-s, 0, -s), new Vector3(-s, 0, s), new Vector3(s, 0, s), new Vector3(s, 0, -s) }; m.normals = new[] { Vector3.up, Vector3.up, Vector3.up, Vector3.up }; m.triangles = new[] { 0, 1, 2, 0, 2, 3 }; m.RecalculateBounds(); LevelArt.Mesh(transform, m, ground, new Vector3(mid.x, Sea, mid.y), Quaternion.identity, Vector3.one, sand ? "Desert" : "Sea", false).GetComponent<MeshRenderer>().receiveShadows = true; if (sand) land.GetComponent<MeshRenderer>().sharedMaterial = ground;
        }
        Material dry; void OnDestroy() { Destroy(shore); Destroy(ground); if (dry != null) Destroy(dry); }

        /// <summary>Concrete legs under every part of the road that is a bridge, except where another road passes below.</summary>
        void Pillars()
        {
            Color a = Color.Lerp(th.deckSide, Color.white, 0.35f), c = Color.Lerp(a, Color.black, 0.18f); a.a = c.a = 1; for (int i = 0; i < t.N; i += 13)
            {
                if (t.G[i] > 0.05f || t.Hole[i]) continue; Vector3 p = t.C[i]; float h = p.y - Sea; if (h < 1.6f) continue; bool free = true; for (int k = 0; k < t.N; k += 2) { int d = Mathf.Abs(k - i); if (Mathf.Min(d, t.N - d) < 30) continue; float dx = t.C[k].x - p.x, dz = t.C[k].z - p.z, need = t.W[k] + t.G[k] + 4.5f; if (dx * dx + dz * dz < need * need) free = false; } if (!free) continue;
                var b = new MeshKit.B(); void Box(Vector3 o, Vector3 half, Color col) { for (int f = 0; f < 6; f++) { Vector3 n = f == 0 ? Vector3.right : f == 1 ? Vector3.left : f == 2 ? Vector3.up : f == 3 ? Vector3.down : f == 4 ? Vector3.forward : Vector3.back, u = f < 2 ? Vector3.up : Vector3.right, w = Vector3.Cross(n, u); Vector3 m = o + Vector3.Scale(n, half), uu = Vector3.Scale(u, half), ww = Vector3.Scale(w, half); b.Flat(m - uu - ww, m + uu - ww, m + uu + ww, m - uu + ww, n, col); } }
                Box(new Vector3(0, -0.62f, 0), new Vector3(t.W[i] * 0.92f, 0.24f, 0.8f), a); foreach (int s in new[] { -1, 1 }) { Box(new Vector3(s * t.W[i] * 0.55f, -h * 0.5f - 0.9f, 0), new Vector3(0.52f, h * 0.5f + 0.3f, 0.52f), c); if (!sand) Box(new Vector3(s * t.W[i] * 0.55f, -h + 0.12f, 0), new Vector3(0.85f, 0.25f, 0.85f), a); } LevelArt.Mesh(transform, b.Done("Pillar"), std, p, Quaternion.Euler(0, t.H[i] * Mathf.Rad2Deg, 0), Vector3.one, "Pillar");
            }
        }

        // ---- putting things down -------------------------------------------------------------------------------------------------------
        bool Free(Vector2 p, float r, float air) { for (int k = 0; k < t.N; k += 2) { float x = p.x - t.C[k].x, z = p.y - t.C[k].z, need = r + t.W[k] + t.G[k] + air; if (x * x + z * z < need * need) return false; } foreach (var q in placed) if ((new Vector2(q.x, q.y) - p).magnitude < q.z + r) return false; return true; }
        /// <summary>Puts a model down; when the spot is taken it looks for the nearest free one.</summary>
        Transform Put(string n, float x, float z, float k, float yaw, float round = 0, float air = 2.2f, float up = 0, Material m = null)
        {
            var mesh = A.Prop(n); if (mesh == null) { Blocked++; Debug.LogError("[PC] no model " + n); return null; } float r = round > 0 ? round : Reach(n) * k * 0.98f; Vector2 p = new Vector2(x, z); bool ok = Free(p, r, air); for (int i = 1; i < 90 && !ok; i++) { float a = i * 2.4f, d = 1.6f * Mathf.Sqrt(i) * 2; Vector2 q = new Vector2(x, z) + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d; if (Free(q, r, air)) { p = q; ok = true; Moved++; } } if (!ok) { Blocked++; return null; }
            placed.Add(new Vector3(p.x, p.y, r)); Count++; Listing += FormattableString.Invariant($"{n} {p.x:F1} {p.y:F1} {r:F1} {(p - new Vector2(x, z)).magnitude:F1}\n"); float y = Mathf.Max(Height(p), Sea) - (sand ? 0.25f : 0.05f) + up; bool star = n.StartsWith("DO_") || n.StartsWith("JD_") && !n.StartsWith("JD_House"); /* landmarks are lit by floodlights after dark */ var o = LevelArt.Mesh(transform, mesh, m ?? (star ? floodStd : std), new Vector3(p.x, y, p.y), Quaternion.Euler(0, yaw, 0), Vector3.one * k, n).transform; foreach (var part in new[] { "_Fac", "_Win" }) { var w = A.Prop(n + part); if (w != null) LevelArt.Mesh(o, w, part == "_Fac" ? (star ? floodFac : facade) : n == "Lamp" ? lamp : std, Vector3.zero, Quaternion.identity, Vector3.one, n + part, part == "_Fac"); } return o;
        }
        public string Listing { get; private set; } = ""; public Vector2 Mid => mid; public float Size => size;
        /// <summary>One model on its own in the air, for the picture tool.</summary>
        public Transform Show(string n, Vector3 at, out Bounds b) { var o = new GameObject(n).transform; o.position = at; b = new Bounds(at, Vector3.zero); foreach (var part in new[] { "", "_Fac", "_Win" }) { var m = A.Prop(n + part); if (m == null) continue; LevelArt.Mesh(o, m, part == "_Fac" ? facade : std, Vector3.zero, Quaternion.identity, Vector3.one, n + part); b.Encapsulate(new Bounds(at + m.bounds.center, m.bounds.size)); } if (n.StartsWith("SH_")) { o.gameObject.AddComponent<MeshRenderer>(); Rig(o, n, shown++); } return o; } int shown;
        /// <summary>Half the ground a model takes, all its parts counted.</summary>
        static float Reach(string n) { float r = 0; foreach (var part in new[] { "", "_Fac" }) { var m = A.Prop(n + part); if (m == null) continue; var b = m.bounds; r = Mathf.Max(r, Mathf.Abs(b.center.x) + b.extents.x, Mathf.Abs(b.center.z) + b.extents.z); } return r; }
        void Palm(float x, float z, float k, float y) { var o = LevelArt.Mesh(transform, A.Prop("Palm"), std, new Vector3(x, y, z), Quaternion.Euler(0, R(0, 360), 0), Vector3.one * k, "Palm").transform; LevelArt.Mesh(o, A.Prop("PalmTop"), A.Toon("palm", 0.5f, 0.1f, 0.06f, null, 0.7f), Vector3.zero, Quaternion.identity, Vector3.one, "Palm leaves"); Count++; }
        void Palms(float x, float z, float r, int n) { for (int i = 0; i < n; i++) { float a = i * 6.283f / n + R(-0.3f, 0.3f), d = r * R(0.75f, 1.05f); Vector2 p = new Vector2(x + Mathf.Sin(a) * d, z + Mathf.Cos(a) * d); if (Free(p, 0.6f, 1.8f)) { placed.Add(new Vector3(p.x, p.y, 0.6f)); Palm(p.x, p.y, R(0.9f, 1.35f), Mathf.Max(Height(p), Sea) - 0.1f); } } }
        // ---- the old wooden ships -------------------------------------------------------------------------------------------------------
        static readonly Color[] hulls = { Color.white, new Color(0.78f, 0.68f, 0.62f), new Color(1.10f, 1.06f, 0.96f) }, sails = { Color.white, new Color(0.96f, 0.84f, 0.66f), new Color(0.88f, 0.95f, 1.0f) }, small = { Color.white, new Color(1.22f, 1.90f, 2.70f), new Color(1.12f, 1.36f, 1.05f) }; int nearShips, farShips;
        /// <summary>Close to the road the ships lie at anchor or fish, broadside to it; on open water they sail, all with the same wind. No two neighbours look the same.</summary>
        void Boat(float x, float z, float k)
        {
            Vector2 to = Vector2.up * 1e4f; for (int i = 0; i < t.N; i += 3) { var q = new Vector2(t.C[i].x - x, t.C[i].z - z); if (q.sqrMagnitude < to.sqrMagnitude) to = q; } bool close = to.magnitude < 36; int c = close ? nearShips++ : farShips++; string n = close ? (c % 2 == 0 ? "SH_Rest" : "SH_Fisher") : c % 3 == 2 ? "SH_Fisher" : "SH_Boom";
            float yaw = close ? Mathf.Atan2(to.x, to.y) * Mathf.Rad2Deg + (c % 4 < 2 ? 90 : -90) + R(-22, 22) : (city == "kuwait" ? 250 : city == "doha" ? 25 : 200) + R(-26, 26); var o = Put(n, x, z, k, yaw, 0, 1.5f); if (o == null) return; var p = o.position; p.y = Sea + 0.12f * k; o.position = p; Rig(o, n, close ? c / 2 + 1 : c);
            LevelArt.Mesh(transform, A.Prop(n + "_Foam"), A.Particle("ship foam " + city, 0, false, city == "kuwait" ? new Color(1, 1, 1, 0.62f) : city == "doha" ? new Color(1, 0.86f, 0.90f, 0.34f) : new Color(0.70f, 0.84f, 1, 0.26f)), new Vector3(p.x, Sea + 0.05f, p.z), Quaternion.Euler(0, yaw, 0), Vector3.one * k, "Fx foam", false); boats.Add((o, R(0, 6), n == "SH_Boom" ? 3.5f : 0));
        }
        /// <summary>What a ship has apart from its painted wood: planks, lamps, sails, ropes (only from near), the flag of the city.</summary>
        void Rig(Transform o, string n, int look)
        {
            float night = dark ? 0.7f : 0, fill = city == "jeddah" ? 0.26f : dark ? 0.14f : 0; var wood = A.Toon("ship wood " + fill, 0.40f, 0.10f, fill); var planks = A.Facade(night, fill, hulls[look % 3]); void Part(string s, Material m, bool shadow) { var q = A.Prop(n + s); if (q == null) return; var old = o.Find(n + s); if (old != null) old.GetComponent<MeshRenderer>().sharedMaterial = m; else LevelArt.Mesh(o, q, m, Vector3.zero, Quaternion.identity, Vector3.one, n + s, shadow); }
            o.GetComponent<MeshRenderer>().sharedMaterial = wood; Part("_Fac", planks, true); Part("_Win", A.Toon("ship lamps " + dark, 0.1f, 0, dark ? 0.95f : 0.10f), false); bool fisher = n == "SH_Fisher"; Part("_Cloth", A.Cloth((fisher ? "small sail " : "sail ") + look % 3 + fill, 2.2f, fill * 0.8f, (fisher ? small : sails)[look % 3]), true); Part("_Fine", wood, false);
            string f = city == "kuwait" ? "Flag_KW" : city == "doha" ? "Flag_QA" : "Flag_Sea"; Vector3 at = n == "SH_Boom" ? new Vector3(0, 3.58f, -4.14f) : n == "SH_Rest" ? new Vector3(-0.34f, 3.98f, -3.48f) : new Vector3(0, 2.94f, -3.21f); var flag = A.Prop(f); if (flag != null) LevelArt.Mesh(o, flag, A.Cloth("flag " + fill, 5.2f, fill), at, Quaternion.Euler(0, 34.5f, 0), Vector3.one * (fisher ? 0.62f : 0.80f), f);
            var all = o.GetComponentsInChildren<Renderer>(); var far = Array.FindAll(all, r => !r.name.EndsWith("_Fine")); float b = QualitySettings.lodBias; var lod = o.gameObject.AddComponent<LODGroup>(); lod.SetLODs(new[] { new LOD(Mathf.Min(0.9f, 0.16f * b), all), new LOD(0.003f * b, far) }); lod.RecalculateBounds();
        }
        /// <summary>A quarter of houses: rows of mixed towers, small ones in front, tall ones behind.</summary>
        void Quarter(string[] low, string[] high, float x0, float x1, float z0, float z1, int n, float tall, Vector2 front)
        {
            for (int i = 0, tries = 0; i < n && tries < n * 12; tries++) { Vector2 p = new Vector2(R(x0, x1), R(z0, z1)); if (!sand && Coast(p) < 5) continue; float far = Mathf.Clamp01(Vector2.Dot(p - new Vector2((x0 + x1) / 2, (z0 + z1) / 2), -front) / (0.5f * Mathf.Max(1, Mathf.Abs(front.x) * (x1 - x0) + Mathf.Abs(front.y) * (z1 - z0))) * 0.5f + 0.5f); var set = R(0, 1) < far ? high : low; string s = set[rnd.Next(set.Length)]; float k = R(0.85f, 1.15f) * (set == high ? tall : 1); float r = Reach(s) * k; if (!Free(p, r, 3)) continue; float yaw = Mathf.Atan2(front.x, front.y) * Mathf.Rad2Deg; Put(s, p.x, p.y, k, yaw + rnd.Next(4) * 90 * (s == "City_D" || s.StartsWith("JD_") ? 0 : 1)); i++; }
        }

        /// <summary>What is seen upside down in the water: the city and the road, not the land, the clouds and the sea itself.</summary>
        void Mirror() { foreach (Transform c in transform) if (c.name != "Sea" && c.name != "Land" && c.name != "Cloud" && !c.name.StartsWith("Fx ")) SeaMirror.Show(c); foreach (Transform c in art.transform) if (c.name.StartsWith("Road") || c.name.StartsWith("Fence")) SeaMirror.Show(c); SeaMirror.Create(transform, ground, Sea); }

        // ---- the four cities ------------------------------------------------------------------------------------------------------------
        static readonly string[] flats = { "City_A", "City_D", "City_G", "City_D", "City_A" }, towers = { "City_B", "City_C", "City_E", "City_F", "City_A" };
        void Kuwait()
        {
            Put("KW_TowerA", 17, 92, 1.0f, 180, 5.0f); Put("KW_TowerB", 28, 83, 1.0f, 180, 4.6f); Put("KW_TowerC", 17, 79, 1.0f, 180, 2.4f); Palms(21, 84, 15, 9); foreach (var p in new[] { new Vector2(107, 21), new Vector2(118, 14), new Vector2(108, 7) }) Put("KW_Mushroom", p.x, p.y, 1, 0, 5.0f); Palms(112, 14, 14, 6);
            Put("KW_Assembly", -31, 34, 1.25f, 90, 12.5f); Put("KW_Seif", -26, -32, 1.2f, 90, 11.5f); Palms(-31, 34, 17, 10); Palms(-26, -32, 15, 8);
            Put("KW_Liberation", -26, 178, 1.2f, 180); Put("KW_Hamra", 8, 184, 1.35f, 155); Put("KW_Tijaria", 34, 176, 1.25f, 180); Put("KW_NBK", 62, 182, 1.3f, 180); Put("City_E", 90, 180, 1.1f, 200); Put("City_B", -56, 178, 1.1f, 180); Quarter(flats, towers, -92, -46, -70, 150, 24, 1.0f, Vector2.right); Quarter(flats, towers, -70, 140, 196, 222, 18, 1.1f, Vector2.down); Quarter(flats, flats, -50, 130, 164, 172, 8, 0.9f, Vector2.down); Palms(250, 78, 14, 8); Put("City_D", 250, 78, 0.9f, 240); Palms(60, -92, 11, 7); Palms(96, 84, 14, 8); Put("City_D", 96, 84, 1.0f, 190);
            Boat(150, 98, 1.5f); Boat(126, 74, 1.3f); Boat(165, 18, 1.2f); Boat(48, 34, 1.4f); Boat(38, -20, 1.2f); Boat(232, 30, 1.6f); Boat(180, -52, 1.4f); Boat(110, -70, 1.5f); Boat(84, -2, 1.1f); for (int i = 0; i < 9; i++) Beach(60 + R(-8, 8), -92 + R(-6, 6)); for (int i = 0; i < 8; i++) Beach(21 + R(-14, 14), 84 + R(-14, 14));
        }
        void Beach(float x, float z) { if (Coast(new Vector2(x, z)) < 2) return; Put("Umbrella", x, z, R(0.9f, 1.15f), R(0, 360), 1.2f, 1.4f); }
        void Doha()
        {
            Put("DO_Pearl", -50, 74, 1.55f, 100, 10.2f); Palms(-50, 74, 13.5f, 9); Put("DO_Museum", -27, -20, 0.95f, 62, 12.5f, 0.9f); Katara(KX, KZ, KK); Put("DO_National", 40, 26, 1.15f, 270, 16.5f); Put("DO_Fanar", 34, -30, 1.15f, 270, 8); Put("DO_Aspire", 52, -84, 1.35f, 300);
            Put("DO_Burj", 16, 168, 1.35f, 180); Put("DO_Tornado", -20, 172, 1.4f, 180); Put("DO_Palm", 48, 176, 1.25f, 190); Put("DO_Bidda", -52, 170, 1.25f, 170); Put("City_E", -84, 176, 1.2f, 170); Put("City_F", -2, 196, 1.3f, 180); Palms(40, 26, 21, 10); Palms(34, -30, 12, 6);
            Quarter(new[] { "City_D", "City_G" }, new[] { "City_A", "City_C", "City_F" }, 24, 96, -110, 140, 24, 1.0f, Vector2.left); Quarter(new[] { "City_A", "City_C" }, new[] { "City_B", "City_E", "City_C", "City_F" }, -140, 70, 160, 208, 18, 1.2f, Vector2.down); Boat(-62, 26, 1.4f); Boat(-24, 40, 1.3f); Boat(-30, 100, 1.2f); Boat(-88, -62, 1.4f); Boat(-150, -50, 1.7f); Boat(-60, -130, 1.6f); Boat(-128, 120, 1.5f); Boat(-152, 96, 1.4f); Palms(-86, 4, 8, 5); Put("City_D", -86, 4, 0.7f, 120, 0, 1.2f); Palms(-52, -54, 9, 7); Boat(-32, -64, 1.2f);
        }
        const float KX = -165, KZ = -2, KK = 1.45f;
        /// <summary>Katara Towers on their own island: promenade, gardens, fountain, piers with yachts, palms. The front looks east, to the road.</summary>
        void Katara(float x, float z, float k)
        {
            var o = Put("DO_Katara", x, z, k, 90, 27); if (o == null) return; o.position = new Vector3(o.position.x, Sea + 1.0f, o.position.z); var glow = A.Toon("katara light", 0.2f, 0, 1.5f); foreach (var m in o.GetComponentsInChildren<MeshRenderer>()) if (m.name.EndsWith("_Win")) m.sharedMaterial = glow;
            foreach (var part in new[] { "", "_Fac", "_Win" }) { var m = A.Prop("DO_KataraIsle" + part); if (m != null) LevelArt.Mesh(o, m, part == "_Fac" ? floodFac : part == "_Win" ? glow : floodStd, Vector3.zero, Quaternion.identity, Vector3.one, "KataraIsle" + part, part != "_Win"); }
            foreach (int q in new[] { -1, 1 }) placed.Add(new Vector3(o.position.x + 4, o.position.z + q * 29, 22)); placed.Add(new Vector3(o.position.x + 32, o.position.z + 30, 13)); Vector3 At(float a, float b, float h) => o.TransformPoint(new Vector3(-a, h, -b)); void Tree(float a, float b, float h, float size) { var p = At(a, b, h); Palm(p.x, p.z, size * R(0.92f, 1.1f), p.y - 0.05f); }
            foreach (int q in new[] { -1, 1 }) { foreach (float a in new[] { 11.6f, 13.4f, 15.2f, 19.2f, 21.2f, 23.2f }) Tree(q * a, -10.65f, 0.28f, 0.62f); foreach (float a in new[] { 9.0f, 17.1f, 25.6f }) Tree(q * a, -11.6f, 0.12f, 0.74f); foreach (float b in new[] { -7.0f, -4.2f, -1.4f, 1.2f }) Tree(q * 28, b, 0.28f, 0.66f); foreach (float a in new[] { 6f, 11f, 16f, 21f, 26f }) Tree(q * a, 8.6f, 0.12f, 0.70f); Tree(q * 6.9f, -7.6f, 0.25f, 0.55f); Tree(q * 2.6f, 0, 5.16f, 0.30f); }
            var arc = new Vector3[13]; for (int i = 0; i < arc.Length; i++) { float q = i / 12f * 2 - 1; arc[i] = At(-4 + q * 12.5f, -23.5f - 4.2f * Mathf.Cos(q * 1.4f), 0); arc[i].y = Sea + 0.15f; } SeaFountain.Create(transform, arc, o.right, 11);
            var warm = A.Particle("lamp pool", 0, true, new Color(1, 0.72f, 0.36f, 0.30f)); void Glow(float a, float b, float h, float r) { var p = At(a, b, h); LevelArt.Mesh(transform, KartShield.FlatQuad(), warm, p + Vector3.up * 0.06f, Quaternion.identity, new Vector3(r, 1, r), "Pool of light", false); }
            for (int i = 0; i < 11; i++) Glow(-25 + 5 * i, -15.1f, 0.12f, 2.6f); foreach (int q in new[] { -1, 1 }) { Glow(q * 5.6f, -5.2f, 0.25f, 3.6f); for (int i = 0; i < 4; i++) Glow(q * (9 + 5 * i), -7.6f, 0.12f, 2.8f); for (int i = 0; i < 3; i++) Glow(q * 25.5f, -9 + 5 * i, 0.12f, 2.4f); }
            foreach (var y in new[] { (11.9f, -18.6f, 0f), (16.2f, -18.0f, 180f), (16.2f, -23.0f, 180f), (21.9f, -19.4f, 0f), (26.1f, -18.2f, 180f), (26.1f, -23.2f, 0f) }) { var b = Put0("Yacht", At(y.Item1, y.Item2, 0), 0.72f, 90 + y.Item3); b.position = new Vector3(b.position.x, Sea + 0.04f, b.position.z); boats.Add((b, R(0, 6), 0)); }
        }
        /// <summary>One model exactly there, without looking for room.</summary>
        Transform Put0(string n, Vector3 p, float k, float yaw) { Count++; return LevelArt.Mesh(transform, A.Prop(n), std, p, Quaternion.Euler(0, yaw, 0), Vector3.one * k, n).transform; }
        void Riyadh()
        {
            Put("RY_Fort", 50, 58, 1.35f, 205, 14); Put("RY_MudA", 27, 74, 1.05f, 160, 4.4f); Put("RY_MudB", 74, 46, 1.05f, 230, 4.6f); Palms(50, 58, 21, 12); Put("RY_Kingdom", 4, 152, 1.35f, 180, 10.5f); Put("RY_Faisaliah", 56, 156, 1.25f, 180, 10); Put("RY_TV", -46, 148, 1.3f, 170, 7.5f); Put("RY_Water", -44, 88, 1.35f, 0, 6.6f); Palms(-44, 88, 11, 6);
            Put("RY_PIF", 118, 142, 1.3f, 205, 10); Put("RY_KafdA", 98, 150, 1.25f, 200); Put("RY_KafdB", 134, 122, 1.25f, 215); Put("RY_KafdC", 104, 128, 1.15f, 200); Put("RY_KafdA", 142, 146, 1.4f, 230); Put("RY_KafdC", 126, 164, 1.45f, 200); Quarter(new[] { "City_D", "City_D", "City_G" }, new[] { "City_B", "City_C", "City_A", "City_F" }, -70, 90, 130, 205, 20, 1.0f, Vector2.down); Quarter(new[] { "City_D", "RY_MudB" }, new[] { "City_A", "City_G" }, 122, 178, 14, 108, 12, 1.0f, Vector2.left);
            Put("RY_MudA", 46, -56, 1.15f, 250); Put("RY_MudB", 60, -52, 1.15f, 230); Put("RY_MudB", 48, -74, 1.1f, 290); Put("RY_MudA", 66, -70, 1.25f, 270); Put("Tent", -34, -76, 1.25f, 25, 5); Put("Tent", -48, -68, 1.0f, 80, 4.2f); Put("Tent", -24, -66, 0.9f, -30, 4); foreach (var p in new[] { new Vector3(-36, -62, 200), new Vector3(-42, -80, 120), new Vector3(-28, -84, 20), new Vector3(34, -62, 250), new Vector3(36, -72, 240), new Vector3(30, -54, 245), new Vector3(-56, 24, 60), new Vector3(-50, 30, 90) }) Put("Camel", p.x, p.y, R(1.25f, 1.6f), p.z, 1.7f, 1.2f); Palms(-36, -72, 20, 9); Palms(-52, 26, 8, 7); Palms(54, -64, 20, 10);
            Put("RY_MudA", -120, -52, 1.3f, 90); Put("RY_MudB", -126, -66, 1.2f, 70); Put("RY_MudB", -114, -72, 1.15f, 60); Palms(-120, -60, 17, 9); Put("RY_MudB", -34, -142, 1.3f, 0); Put("RY_MudA", -20, -146, 1.4f, 10); Put("RY_MudB", -6, -142, 1.2f, -20); Palms(-22, -142, 19, 10); foreach (var p in new[] { new Vector3(-104, -58, 40), new Vector3(-106, -66, 80), new Vector3(-28, -130, 200), new Vector3(-14, -132, 120) }) Put("Camel", p.x, p.y, R(1.25f, 1.6f), p.z, 1.7f, 1.2f);
        }
        void Jeddah()
        {
            var f = Put("JD_Fountain", -34, 104, 1.5f, 90, 9.5f); if (f != null) Fountain(f.position + new Vector3(-5.6f, 1.9f, 0)); Put("JD_Bicycle", -34, -26, 1.3f, 65, 11); Palms(-34, -26, 17, 10); Put("JD_Rahma", -108, 58, 1.6f, 60, 13); Put("JD_Sail", -116, 32, 1.3f, 70, 6.4f); Palms(-112, 34, 12, 5); Put("JD_Globe", -84, -110, 1.7f, 0); Palms(-84, -110, 15, 9);
            Put("JD_Tower", 26, 214, 1.4f, 180, 11); Put("JD_Headquarters", -18, 188, 1.45f, 180); Put("JD_Bank", -54, 190, 1.35f, 180, 8); Put("JD_Nasseef", 19.5f, 44, 1.15f, 270, 7, 1.0f); string[] h = { "JD_HouseA", "JD_HouseB", "JD_HouseC", "JD_HouseD" }; for (float s = -52; s < 128; s += 9.4f) Row(h[rnd.Next(4)], s, 1, 6.2f + R(0, 1.6f)); Quarter(h, new[] { "City_A", "City_C", "City_G" }, 24, 96, -90, 175, 36, 1.0f, Vector2.left); Quarter(new[] { "City_D", "City_A" }, new[] { "City_B", "City_E", "City_C", "City_F" }, -110, 70, 184, 228, 16, 1.15f, Vector2.down);
            Boat(-60, 6, 1.3f); Boat(-28, 40, 1.4f); Boat(-104, -30, 1.3f); Boat(-150, 60, 1.6f); Boat(-124, 104, 1.5f); Boat(-160, -20, 1.5f); Boat(-60, 100, 1.1f); rockets = Fx.Make("Fireworks", transform, A.Particle("glowdot", 0, true), 1.1f, 2.0f, 9, 15, 0.5f, 1.1f, 0.35f, Fx.Mix("FFD35C", "FF6FA8", "6FE0FF", "B58BFF", "8CFFB0"), 700); { var s = rockets.shape; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = 0.2f; var l = rockets.limitVelocityOverLifetime; l.enabled = true; l.limit = 1.5f; l.dampen = 0.06f; }
        }
        /// <summary>A house right beside the road, its front to the road.</summary>
        void Row(string n, float s, int side, float off) { s = t.Wrap(s); int i = t.I((int)(s / t.Step)); Vector3 p = t.C[i] + t.R[i] * side * (t.W[i] + t.G[i] + off); if (Coast(new Vector2(p.x, p.z)) < 1.5f) return; if (!Free(new Vector2(p.x, p.z), Reach(n), 1.2f)) return; Put(n, p.x, p.z, 1, Mathf.Atan2(-t.R[i].x * side, -t.R[i].z * side) * Mathf.Rad2Deg, 0, 1.0f); }
        void Fountain(Vector3 p)
        {
            // a hard thin jet of long streaks, and round it the fine spray that the wind carries to one side
            for (int k = 0; k < 2; k++)
            {
                bool jet = k == 0; var w = Fx.Make(jet ? "Fountain jet" : "Fountain spray", transform, A.Particle(jet ? "fountain jet" : "fountain spray", jet ? 3 : 0), jet ? 2.0f : 4.2f, jet ? 2.6f : 5.4f, jet ? 26 : 18, jet ? 33 : 30, jet ? 0.55f : 1.6f, jet ? 0.95f : 2.8f, jet ? 0.9f : 0.62f, jet ? new Color(0.90f, 0.96f, 1f, 0.50f) : new Color(0.80f, 0.90f, 1f, 0.050f), 2600); w.transform.position = p;
                var s = w.shape; s.shapeType = ParticleSystemShapeType.Cone; s.angle = jet ? 1.3f : 2.6f; s.radius = 0.2f; s.rotation = new Vector3(-90, 0, 0); var e = w.emission; e.rateOverTime = jet ? 420 : 380; var m = w.main; m.prewarm = true; m.loop = true; m.duration = 6;
                var fl = w.forceOverLifetime; fl.enabled = true; fl.space = ParticleSystemSimulationSpace.World; fl.x = jet ? new ParticleSystem.MinMaxCurve(-0.5f, 0.1f) : new ParticleSystem.MinMaxCurve(-2.4f, -0.2f); var z = w.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, jet ? 0.8f : 0.5f), new Keyframe(1, jet ? 1.5f : 3.2f)));
                var r = w.GetComponent<ParticleSystemRenderer>(); if (jet) { r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = 0.07f; r.lengthScale = 2.2f; } else r.maxParticleSize = 2; w.Play();
            }
            var g = LevelArt.Mesh(transform, KartShield.FlatQuad(), A.Particle("fountain light", 0, true, new Color(0.45f, 0.70f, 1f, 0.55f)), new Vector3(p.x, Sea + 0.12f, p.z), Quaternion.identity, new Vector3(26, 1, 26), "Fountain light", false);
        }

        /// <summary>Lamps, palms and banners along the road.</summary>
        void Beside()
        {
            int n = 0; for (float s = 6; s < t.Length - 4; s += 11, n++)
            {
                if (t.Missing(s)) continue; int i = t.I((int)(s / t.Step)), side = n % 2 == 0 ? 1 : -1; if (t.G[i] < 0.6f) { if (n % 2 == 0 && t.Wall[i]) LampAt(s, side, t.W[i] + 0.25f, 0); continue; } float l = t.W[i] + t.G[i]; Vector3 p = t.Point(s, side * (l + 0.85f)); if (!Clear(p, i, 0.8f)) continue;
                if (n % 3 == 0) LampAt(s, side, l + 0.55f, -0.35f); else if (n % 3 == 1) Palm(p.x, p.z, R(0.95f, 1.25f), p.y - 0.75f); else Banner(s, side, l + 0.6f, n);
            }
            if (city != "riyadh") return; for (int k = 0; k < 60; k++) { Vector2 q = mid + new Vector2(R(-0.4f, 0.4f), R(-0.4f, 0.4f)) * size; if (!Free(q, 1.2f, 3)) continue; LevelArt.Mesh(transform, A.Prop(k % 2 == 0 ? "Rock1" : "Rock2"), std, new Vector3(q.x, Height(q) - 0.15f, q.y), Quaternion.Euler(0, R(0, 360), 0), Vector3.one * R(1.4f, 4.2f), "Desert rock"); }
        }
        bool Clear(Vector3 p, int skip, float r) { for (int k = 0; k < t.N; k += 2) { int d = Mathf.Abs(k - skip); if (Mathf.Min(d, t.N - d) < 14) continue; float x = p.x - t.C[k].x, z = p.z - t.C[k].z, need = r + t.W[k] + t.G[k] + 0.8f; if (x * x + z * z < need * need) return false; } foreach (var q in placed) if ((new Vector2(q.x - p.x, q.y - p.z)).magnitude < q.z + r) return false; return true; }
        void LampAt(float s, int side, float lat, float up) { Vector3 p = t.Point(s, side * lat, up), r = t.Right(s) * -side; var o = LevelArt.Mesh(transform, A.Prop("Lamp"), std, p, Quaternion.LookRotation(r), Vector3.one * 1.15f, "Lamp").transform; LevelArt.Mesh(o, A.Prop("Lamp_Win"), lamp, Vector3.zero, Quaternion.identity, Vector3.one, "Lamp light", false); if (!dark) return; Vector3 q = t.Point(s, side * (lat - 2.2f), 0.05f); Vector3 n = Vector3.Cross(t.Point(s + 1, 0) - t.Point(s - 1, 0), t.Right(s)).normalized; LevelArt.Mesh(transform, KartShield.FlatQuad(), pool, q, Quaternion.FromToRotation(Vector3.up, n), new Vector3(3.6f, 1, 3.6f), "Lamp pool", false); }
        static Mesh[] flags;
        void Banner(float s, int side, float lat, int n)
        {
            if (flags == null) { flags = new Mesh[4]; Color[] col = { H("D42A34"), H("7A2E8C"), H("1E8C86"), H("E0792F") }; for (int f = 0; f < 4; f++) { var b = new MeshKit.B(); Color pole = H("F7F1E6"), ink = H("2A2433"), white = H("FFF6E4"), c = col[f]; pole.a = ink.a = white.a = c.a = 1; void Q(float x0, float x1, float y0, float y1, float z, Color k) { b.Flat(new Vector3(x0, y0, z), new Vector3(x0, y1, z), new Vector3(x1, y1, z), new Vector3(x1, y0, z), Vector3.back, k); b.Flat(new Vector3(x1, y0, -z), new Vector3(x1, y1, -z), new Vector3(x0, y1, -z), new Vector3(x0, y0, -z), Vector3.forward, k); } void T(float x, float y, float w, float h, Color k) { for (int e = -1; e <= 1; e += 2) { Vector3 a1 = new Vector3(x - w, y, e * 0.024f), a2 = new Vector3(x + w, y, e * 0.024f), a3 = new Vector3(x, y + h, e * 0.024f), a4 = new Vector3(x, y - h, e * 0.024f); b.Flat(a1, a3, a2, a4, new Vector3(0, 0, e), k); } } Q(-0.045f, 0.045f, 0, 4.0f, -0.045f, pole); Q(0.05f, 0.95f, 1.0f, 3.9f, -0.012f, c); for (int e = 0; e < 2; e++) { float x = e == 0 ? 0.13f : 0.87f; Q(x - 0.03f, x + 0.03f, 1.0f, 3.9f, -0.018f, white); Q(x - 0.075f, x - 0.035f, 1.0f, 3.9f, -0.018f, ink); Q(x + 0.035f, x + 0.075f, 1.0f, 3.9f, -0.018f, ink); } for (int k = 0; k < 5; k++) { float y = 1.35f + k * 0.55f; T(0.5f, y, 0.22f, 0.24f, ink); T(0.5f, y, 0.15f, 0.165f, white); T(0.5f, y, 0.07f, 0.08f, c); } flags[f] = b.Done("Banner"); } }
            Vector3 p = t.Point(s, side * lat, -0.45f); LevelArt.Mesh(transform, flags[(n / 3) % 4], std, p, Quaternion.Euler(0, t.Heading(s) * Mathf.Rad2Deg + (side > 0 ? 0 : 180), 0), Vector3.one, "Banner");
        }
        void Heaven()
        {
            var cl = A.Toon("cloud", 0.35f, 0, 0.06f, null, 1f, 1f); int n = city == "riyadh" ? 9 : city == "jeddah" ? 8 : 18; for (int i = 0; i < n; i++) { float a = i * 6.283f / n + R(-0.2f, 0.2f), d = R(170, 300); if (city == "doha" && Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, Mathf.Atan2(KX - mid.x, KZ - mid.y) * Mathf.Rad2Deg)) < 42) continue; /* the sky behind the towers stays free */ LevelArt.Mesh(transform, A.Prop("Cloud" + (i % 4 + 1)), cl, new Vector3(mid.x + Mathf.Sin(a) * d, Sea + R(58, 105) + (city == "riyadh" ? 24 : 0), mid.y + Mathf.Cos(a) * d), Quaternion.Euler(0, R(0, 360), 0), Vector3.one * R(5, 10), "Cloud", false); }
            for (int i = 0; i < 5; i++) { float a = i * 1.257f + 0.6f, d = R(60, 120); if (city == "doha") for (int g = 0; g < 12 && (mid + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d - new Vector2(KX, KZ)).magnitude < 66; g++) a += 0.2f; /* never in front of the towers */ var o = LevelArt.Mesh(transform, A.Prop("Balloon"), std, new Vector3(mid.x + Mathf.Sin(a) * d, Sea + R(26, 44), mid.y + Mathf.Cos(a) * d), Quaternion.Euler(0, R(0, 360), 0), Vector3.one * R(3, 4.4f), "Balloon"); boats.Add((o.transform, -1 - i, 0)); }
        }

        public void Tick(float dt)
        {
            float k = Time.time; foreach (var (b, s, lean) in boats) { if (s < 0) { b.position += Vector3.up * Mathf.Sin(k * 0.5f + s * 2) * 0.15f * dt; continue; } b.localRotation = Quaternion.Euler(1.6f * Mathf.Sin(k * 0.9f + s), b.localEulerAngles.y, lean + 2.6f * Mathf.Sin(k * 0.7f + s * 2)); }
            if (rockets == null) return; nextRocket -= dt; if (nextRocket > 0) return; nextRocket = UnityEngine.Random.Range(0.8f, 3.2f); rockets.transform.position = new Vector3(mid.x + UnityEngine.Random.Range(-90, 90), Sea + UnityEngine.Random.Range(48, 72), mid.y + 170 + UnityEngine.Random.Range(-20, 40)); rockets.Emit(UnityEngine.Random.Range(45, 80));
        }
    }
}
