using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>A dome of hexagon panels round one car: builds itself up from the road, lights up where it is touched, breaks into pieces.</summary>
    public class KartShield : MonoBehaviour
    {
        static Mesh dome, ringMesh; Material mat, ringMat; Transform ring; float open, burst = -1, dim = 1; Vector4 hit = new Vector4(0, 1, 0, 9); bool on; static readonly Color Calm = new Color(0.22f, 0.72f, 1f), Late = new Color(1f, 0.55f, 0.18f); public bool Showing => on || burst >= 0;
        static readonly Vector3 Size = new Vector3(1.24f, 1.52f, 1.62f), Mid = new Vector3(0, 0.36f, 0.02f);

        /// <summary>room: larger than 1 for a car that is longer than the others. The dome turns, so its short side has to clear the nose as well.</summary>
        public static KartShield Create(Transform car, float room = 1)
        {
            var g = new GameObject("Shield"); g.transform.SetParent(car, false); g.transform.localPosition = Mid * room; g.transform.localScale = Vector3.one * room; var s = g.AddComponent<KartShield>(); s.mat = new Material(GameAssets.I.shield) { hideFlags = HideFlags.DontSave }; LevelArt.Mesh(g.transform, Dome(), s.mat, Vector3.zero, Quaternion.identity, Vector3.one, "Panels", false);
            s.ringMat = new Material(GameAssets.I.Particle("shield ring", 1, true)) { hideFlags = HideFlags.DontSave }; s.ringMat.SetFloat("_Thickness", 0.10f); s.ring = LevelArt.Mesh(g.transform, FlatQuad(), s.ringMat, new Vector3(0, 0.05f - Mid.y, 0), Quaternion.identity, Vector3.one, "Ring", false).transform; g.SetActive(false); return s;
        }
        public void Open() { on = true; open = 0; burst = -1; dim = 1; hit.w = 9; gameObject.SetActive(true); Push(1, 9); }
        /// <summary>Something touched it from this direction (world space).</summary>
        public void Touch(Vector3 from) { from = transform.InverseTransformDirection(from); if (from.sqrMagnitude < 0.001f) from = Vector3.up; from.Normalize(); hit = new Vector4(from.x, from.y, from.z, 0); }
        public void Break(Vector3 from) { if (!gameObject.activeSelf) Open(); open = 1; Touch(from); on = false; burst = 0; }
        public void Tick(float dt, float left)
        {
            if (on && left <= 0) { on = false; burst = 0; } if (!Showing) return; open = Mathf.MoveTowards(open, 1, dt / 0.55f); hit.w += dt; if (burst >= 0) { burst += dt / 0.55f; if (burst >= 1) { burst = -1; gameObject.SetActive(false); return; } }
            float late = on ? Mathf.Clamp01(1 - (left - 0.6f) / 1.6f) : 0; dim = late > 0 ? 0.65f + 0.6f * Mathf.Abs(Mathf.Sin(left * 9)) : 1; transform.localRotation = Quaternion.Euler(0, Time.time * 14, 0); Push(dim, left, late);
        }
        void Push(float d, float left, float late = 0)
        {
            Color c = Color.Lerp(Calm, Late, late); mat.SetColor("_Color", c); mat.SetColor("_Hot", Color.Lerp(new Color(0.75f, 0.97f, 1f), new Color(1, 0.88f, 0.6f), late)); mat.SetFloat("_Open", open); mat.SetFloat("_Burst", Mathf.Max(0, burst)); mat.SetFloat("_Dim", d); mat.SetVector("_Hit", hit);
            float b = Mathf.Max(0, burst); c.a = 0.8f * open * (1 - b) * d; ringMat.SetColor("_Color", c); ring.localScale = new Vector3(Size.x, 1, Size.z) * (1.12f + 0.05f * Mathf.Sin(Time.time * 5) + b * 1.2f); ring.localRotation = Quaternion.Inverse(transform.localRotation);
        }
        void OnDestroy() { Destroy(mat); Destroy(ringMat); }

        /// <summary>A flat square of 2 x 2 metres on the ground, for rings and marks.</summary>
        public static Mesh FlatQuad()
        {
            if (ringMesh != null) return ringMesh; ringMesh = new Mesh { name = "Flat quad" }; ringMesh.vertices = new[] { new Vector3(-1, 0, -1), new Vector3(-1, 0, 1), new Vector3(1, 0, 1), new Vector3(1, 0, -1) }; ringMesh.uv = new[] { Vector2.zero, Vector2.up, Vector2.one, Vector2.right }; ringMesh.colors = Enumerable.Repeat(Color.white, 4).ToArray(); ringMesh.triangles = new[] { 0, 1, 2, 0, 2, 3 }; ringMesh.normals = Enumerable.Repeat(Vector3.up, 4).ToArray(); return ringMesh;
        }

        /// <summary>Every corner of a finely divided icosahedron becomes one panel: twelve pentagons, the rest hexagons. What would be under the road is left out.</summary>
        static Mesh Dome()
        {
            if (dome != null) return dome; const int f = 3; float g = (1 + Mathf.Sqrt(5)) / 2; var ico = new[] { new Vector3(-1, g, 0), new Vector3(1, g, 0), new Vector3(-1, -g, 0), new Vector3(1, -g, 0), new Vector3(0, -1, g), new Vector3(0, 1, g), new Vector3(0, -1, -g), new Vector3(0, 1, -g), new Vector3(g, 0, -1), new Vector3(g, 0, 1), new Vector3(-g, 0, -1), new Vector3(-g, 0, 1) }.Select(q => q.normalized).ToArray();
            int[] tri = { 0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1 };
            var p = new List<Vector3>(); var near = new List<List<Vector3>>(); int Id(Vector3 v) { for (int i = 0; i < p.Count; i++) if ((p[i] - v).sqrMagnitude < 1e-5f) return i; p.Add(v); near.Add(new List<Vector3>()); return p.Count - 1; }
            for (int t = 0; t < tri.Length; t += 3)
            {
                Vector3 a = ico[tri[t]], b = ico[tri[t + 1]], c = ico[tri[t + 2]]; Vector3 At(int i, int j) => (a * (f - i - j) + b * i + c * j).normalized; void Face(Vector3 x, Vector3 y, Vector3 z) { Vector3 m = (x + y + z).normalized; near[Id(x)].Add(m); near[Id(y)].Add(m); near[Id(z)].Add(m); }
                for (int i = 0; i < f; i++) for (int j = 0; j < f - i; j++) { Face(At(i, j), At(i + 1, j), At(i, j + 1)); if (i + j < f - 1) Face(At(i + 1, j), At(i + 1, j + 1), At(i, j + 1)); }
            }
            var vs = new List<Vector3>(); var ns = new List<Vector3>(); var ds = new List<Vector4>(); var cs = new List<Vector3>(); var ts = new List<int>(); var rnd = new System.Random(8); Vector3 S(Vector3 v) => Vector3.Scale(v, Size);
            for (int k = 0; k < p.Count; k++)
            {
                var m = near[k]; Vector3 n = p[k], x = Vector3.Cross(n, Mathf.Abs(n.y) < 0.9f ? Vector3.up : Vector3.right).normalized, y = Vector3.Cross(n, x); m.Sort((u, w) => Mathf.Atan2(Vector3.Dot(u, y), Vector3.Dot(u, x)).CompareTo(Mathf.Atan2(Vector3.Dot(w, y), Vector3.Dot(w, x)))); Vector3 mid = Vector3.zero; foreach (var q in m) mid += S(q) / m.Count; if (mid.y < 0.05f - Mid.y) continue;
                float r = (float)rnd.NextDouble(), h = Mathf.InverseLerp(-Mid.y, Size.y, mid.y); Vector3 nn = new Vector3(n.x / Size.x, n.y / Size.y, n.z / Size.z).normalized; int o = vs.Count; void Add(Vector3 v, float e) { v.y = Mathf.Max(v.y, 0.03f - Mid.y); vs.Add(v); ns.Add(nn); ds.Add(new Vector4(e, r, h, 0)); cs.Add(mid); }
                Add(mid + nn * 0.03f, 0); foreach (var q in m) Add(Vector3.Lerp(mid, S(q), 0.945f), 1); for (int i = 0; i < m.Count; i++) { ts.Add(o); ts.Add(o + 1 + i); ts.Add(o + 1 + (i + 1) % m.Count); }
            }
            dome = new Mesh { name = "Shield dome" }; dome.SetVertices(vs); dome.SetNormals(ns); dome.SetUVs(0, ds); dome.SetUVs(1, cs); dome.SetTriangles(ts, 0); dome.bounds = new Bounds(Vector3.zero, Vector3.one * 9); return dome;
        }
    }
}
