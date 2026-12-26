using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Procedural platform meshes with vertex colours (sRGB values, decoded in the shader).</summary>
    public static class MeshKit
    {
        static readonly Dictionary<string, Mesh> cache = new Dictionary<string, Mesh>();

        internal class B
        {
            public List<Vector3> v = new List<Vector3>(), n = new List<Vector3>(); public List<Color> c = new List<Color>(); public List<int> t = new List<int>();
            public void Quad(Vector3 a, Vector3 b, Vector3 d, Vector3 e, Vector3 na, Vector3 nb, Vector3 nd, Vector3 ne, Color ca, Color cb, Color cd, Color ce)
            {
                int i = v.Count; v.Add(a); v.Add(b); v.Add(d); v.Add(e); n.Add(na); n.Add(nb); n.Add(nd); n.Add(ne); c.Add(ca); c.Add(cb); c.Add(cd); c.Add(ce);
                Vector3 g = Vector3.Cross(b - a, d - a);
                if (g.sqrMagnitude < 1e-12f) g = Vector3.Cross(d - a, e - a);
                if (Vector3.Dot(g, na + nb + nd + ne) >= 0) { t.Add(i); t.Add(i + 1); t.Add(i + 2); t.Add(i); t.Add(i + 2); t.Add(i + 3); }
                else { t.Add(i); t.Add(i + 2); t.Add(i + 1); t.Add(i); t.Add(i + 3); t.Add(i + 2); }
            }
            public void Flat(Vector3 a, Vector3 b, Vector3 d, Vector3 e, Vector3 outward, Color col)
            {
                Vector3 g = Vector3.Cross(b - a, d - a); if (g.sqrMagnitude < 1e-10f) g = Vector3.Cross(d - a, e - a);
                g.Normalize(); if (Vector3.Dot(g, outward) < 0) g = -g;
                Quad(a, b, d, e, g, g, g, g, col, col, col, col);
            }
            public Mesh Done(string name)
            {
                var m = new Mesh { name = name };
                if (v.Count > 65000) m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                m.SetVertices(v); m.SetNormals(n); m.SetColors(c); m.SetTriangles(t, 0); m.RecalculateBounds(); return m;
            }
        }

        public static Mesh CylinderCollider(float r, float h)
        {
            string key = $"col{r:F3}_{h:F3}"; if (cache.TryGetValue(key, out var m) && m != null) return m;
            const int n = 32; var v = new Vector3[n * 2 + 2]; var t = new List<int>();
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2 / n; var p = new Vector3(Mathf.Sin(a) * r, 0, Mathf.Cos(a) * r);
                v[i] = p; v[n + i] = p + Vector3.down * h; int j = (i + 1) % n;
                t.AddRange(new[] { i, j, n * 2, n + j, n + i, n * 2 + 1, i, n + i, j, j, n + i, n + j });
            }
            v[n * 2] = Vector3.zero; v[n * 2 + 1] = Vector3.down * h;
            m = new Mesh { name = key }; m.vertices = v; m.triangles = t.ToArray(); m.RecalculateNormals(); m.RecalculateBounds(); cache[key] = m; return m;
        }

        /// <summary>Surface of revolution. Each profile entry: radius, height, normal angle handled automatically, colour of the band that starts there.</summary>
        static void Lathe(B b, IList<Vector2> p, IList<Color> bands, int seg, System.Func<float, float, Color, Color> tint = null)
        {
            var nrm = new Vector2[p.Count];
            for (int i = 0; i < p.Count; i++)
            {
                Vector2 d = p[Mathf.Min(i + 1, p.Count - 1)] - p[Mathf.Max(i - 1, 0)]; nrm[i] = new Vector2(-d.y, d.x).normalized;
            }
            for (int i = 0; i + 1 < p.Count; i++)
                for (int j = 0; j < seg; j++)
                {
                    float a0 = j * Mathf.PI * 2 / seg, a1 = (j + 1) * Mathf.PI * 2 / seg;
                    Vector3 P(int k, float a) => new Vector3(Mathf.Sin(a) * p[k].x, p[k].y, Mathf.Cos(a) * p[k].x);
                    Vector3 N(int k, float a) => new Vector3(Mathf.Sin(a) * nrm[k].x, nrm[k].y, Mathf.Cos(a) * nrm[k].x);
                    Color c = bands[Mathf.Min(i, bands.Count - 1)]; if (tint != null) c = tint((a0 + a1) * 0.5f, (p[i].x + p[i + 1].x) * 0.5f, c);
                    b.Quad(P(i, a0), P(i, a1), P(i + 1, a1), P(i + 1, a0), N(i, a0), N(i, a1), N(i + 1, a1), N(i + 1, a0), c, c, c, c);
                }
        }

        /// <summary>Round platform. ring = accent stripe, pie = alternating wedges (0 = none).</summary>
        public static Mesh Disc(float r, float h, Color top, Color accent, Color side, int pie = 0)
        {
            const float bv = 0.07f; int seg = Mathf.Clamp(Mathf.RoundToInt(r * 28), 36, 84); if (pie > 0) seg = Mathf.CeilToInt(seg / (float)(pie * 2)) * pie * 2;
            var b = new B(); var p = new List<Vector2>(); var c = new List<Color>();
            void A(float x, float y, Color k) { p.Add(new Vector2(x, y)); c.Add(k); }
            A(0.001f, 0, accent); A(r * 0.16f, 0, accent); A(r * 0.161f, 0, top); A(r * 0.5f, 0, top); A(r - 0.30f, 0, top); A(r - 0.299f, 0, accent); A(r - 0.12f, 0, accent); A(r - 0.119f, 0, top); A(r - bv, 0, top);
            for (int i = 1; i <= 4; i++) { float a = i * Mathf.PI / 8; A(r - bv + Mathf.Sin(a) * bv, -bv + Mathf.Cos(a) * bv, i < 4 ? top : side); }
            A(r, -h * 0.55f, side * 0.94f); A(r - 0.06f, -h * 0.8f, side * 0.86f); A(r * 0.72f, -h, side * 0.78f); A(0.001f, -h - 0.02f, side * 0.7f);
            for (int i = 0; i < c.Count; i++) { var k = c[i]; k.a = 1; c[i] = k; }
            Lathe(b, p, c, seg, pie == 0 ? null : (a, rr, k) => rr < r - 0.31f && rr > r * 0.16f && k == top && Mathf.FloorToInt(a / (Mathf.PI * 2) * pie * 2) % 2 == 1 ? Color.Lerp(top, accent, 0.55f) : k);
            return b.Done("Disc");
        }

        /// <summary>Rounded slab with planks across its length and an accent frame.</summary>
        public static Mesh Slab(Vector3 s, Color top, Color plank, Color accent, Color side, float plankLen = 0.6f)
        {
            const float bv = 0.08f; var b = new B();
            Vector3 h = s * 0.5f, inner = h - Vector3.one * bv;
            List<float> Cuts(float half, bool planks)
            {
                var l = new List<float> { -half };
                for (int i = 1; i <= 3; i++) l.Add(-half + bv * (1 - Mathf.Cos(i * Mathf.PI / 6)));
                float a = -half + 0.2f, z = half - 0.2f; l.Add(a);
                if (planks) { int k = Mathf.Max(1, Mathf.RoundToInt((z - a) / plankLen)); for (int i = 1; i < k; i++) l.Add(Mathf.Lerp(a, z, i / (float)k)); }
                l.Add(z); for (int i = 3; i >= 1; i--) l.Add(half - bv * (1 - Mathf.Cos(i * Mathf.PI / 6))); l.Add(half); return l;
            }
            Vector3 cen = new Vector3(0, -h.y, 0);
            for (int ax = 0; ax < 3; ax++)
                for (int sg = -1; sg <= 1; sg += 2)
                {
                    int u = (ax + 1) % 3, w = (ax + 2) % 3; var cu = Cuts(h[u], ax == 1 && u == 2); var cw = Cuts(h[w], ax == 1 && w == 2);
                    for (int i = 0; i + 1 < cu.Count; i++)
                        for (int j = 0; j + 1 < cw.Count; j++)
                        {
                            void V(float x, float y, out Vector3 pos, out Vector3 nn)
                            {
                                Vector3 q = Vector3.zero; q[ax] = h[ax] * sg; q[u] = x; q[w] = y;
                                Vector3 c = new Vector3(Mathf.Clamp(q.x, -inner.x, inner.x), Mathf.Clamp(q.y, -inner.y, inner.y), Mathf.Clamp(q.z, -inner.z, inner.z));
                                nn = (q - c).normalized; pos = c + nn * bv + cen;
                            }
                            V(cu[i], cw[j], out var p0, out var n0); V(cu[i + 1], cw[j], out var p1, out var n1); V(cu[i + 1], cw[j + 1], out var p2, out var n2); V(cu[i], cw[j + 1], out var p3, out var n3);
                            float mu = (cu[i] + cu[i + 1]) * 0.5f, mw = (cw[j] + cw[j + 1]) * 0.5f;
                            Color col = side;
                            if (ax == 1 && sg > 0)
                            {
                                bool frame = Mathf.Abs(mu) > h[u] - 0.2f || Mathf.Abs(mw) > h[w] - 0.2f; int pi = u == 2 ? i : j;
                                col = frame ? accent : pi % 2 == 0 ? top : plank;
                            }
                            else if (ax == 1) col = side * 0.75f;
                            col.a = 1;
                            b.Quad(p0, p1, p2, p3, n0, n1, n2, n3, col, col, col, col);
                        }
                }
            return b.Done("Slab");
        }

        static float Noise(float x, float y, float s) => Mathf.PerlinNoise(x + s * 13.7f, y + s * 7.3f) * 2 - 1;

        /// <summary>Floating island: flat grass top matching the collider, scalloped lip, faceted rock underneath.</summary>
        public static Mesh Island(float r, int seed, Color grass, Color grassLight, Color lip, Color rock, Color rockDark)
        {
            var b = new B(); int seg = Mathf.Clamp(Mathf.RoundToInt(r * 18), 28, 64);
            // top: rings with soft colour variation
            float[] rr = { 0.001f, r * 0.35f, r * 0.68f, r - 0.16f, r - 0.05f, r };
            float[] yy = { 0, 0, 0, 0, -0.025f, -0.09f };
            Vector3 P(int k, int j) { float a = j * Mathf.PI * 2 / seg; return new Vector3(Mathf.Sin(a) * rr[k], yy[k], Mathf.Cos(a) * rr[k]); }
            Color G(Vector3 p) { float n = Noise(p.x * 0.55f, p.z * 0.55f, seed) * 0.5f + 0.5f; float e = Mathf.InverseLerp(r - 0.5f, r, new Vector2(p.x, p.z).magnitude); return Color.Lerp(Color.Lerp(grass, grassLight, n), grassLight, e * 0.6f); }
            Vector3 NT(int k, int j) { float a = j * Mathf.PI * 2 / seg; float t = k <= 3 ? 0 : k == 4 ? 0.6f : 1.2f; return new Vector3(Mathf.Sin(a) * Mathf.Sin(t), Mathf.Cos(t), Mathf.Cos(a) * Mathf.Sin(t)); }
            for (int k = 0; k < 5; k++) for (int j = 0; j < seg; j++)
                b.Quad(P(k, j), P(k, j + 1), P(k + 1, j + 1), P(k + 1, j), NT(k, j), NT(k, j + 1), NT(k + 1, j + 1), NT(k + 1, j), G(P(k, j)), G(P(k, j + 1)), G(P(k + 1, j + 1)), G(P(k + 1, j)));
            // lip
            Vector3 L(int k, int j)
            {
                j = (j % seg + seg) % seg; float a = j * Mathf.PI * 2 / seg; float drop = 0.30f + 0.13f * Mathf.Sin(j * 2.1f + seed) + 0.10f * Mathf.Sin(j * 0.9f + seed * 2);
                float y = k == 0 ? -0.09f : k == 1 ? -0.09f - drop * 0.6f : -0.09f - drop; float q = k == 0 ? r : k == 1 ? r + 0.02f : r - 0.10f;
                return new Vector3(Mathf.Sin(a) * q, y, Mathf.Cos(a) * q);
            }
            for (int k = 0; k < 2; k++) for (int j = 0; j < seg; j++)
            {
                Vector3 o = (L(k, j) + L(k, j + 1)); o.y = 0; o.Normalize(); Vector3 o0 = L(k, j); o0.y = 0; o0.Normalize(); Vector3 o1 = L(k, j + 1); o1.y = 0; o1.Normalize();
                Color c0 = k == 0 ? Color.Lerp(lip, grassLight, 0.45f) : lip; b.Quad(L(k, j), L(k, j + 1), L(k + 1, j + 1), L(k + 1, j), o0, o1, o1, o0, c0, c0, lip, lip);
            }
            // rock: starts right under the grass, so that no sky shows between the two
            int rs = Mathf.Clamp(Mathf.RoundToInt(r * 6), 11, 22); float depth = 0.9f + r * 1.05f; float[] ty = { 0.12f, 0.26f, 0.48f, 0.72f, 0.92f, 1f }; float[] tr = { 0.97f, 0.90f, 0.70f, 0.42f, 0.17f, 0.02f };
            Vector3 R(int k, int j)
            {
                j = (j % rs + rs) % rs; float a = (j + (k % 2) * 0.5f) * Mathf.PI * 2 / rs; float n = Noise(Mathf.Sin(a) * 2f + k, Mathf.Cos(a) * 2f, seed);
                float q = (r - 0.05f) * tr[k] * (1 + (k == 0 ? 0.0f : 0.24f) * n); return new Vector3(Mathf.Sin(a) * q, k == 0 ? -0.12f : -depth * ty[k] + 0.16f * Noise(j * 0.7f, k * 1.3f, seed + 3), Mathf.Cos(a) * q);
            }
            for (int k = 0; k < 5; k++) for (int j = 0; j < rs; j++)
            {
                Vector3 a = R(k, j), c = R(k, j + 1), d = R(k + 1, j), e = R(k + 1, j + 1); Vector3 o = a + c; o.y = -0.6f;
                float s = 0.5f + 0.5f * Noise(j * 0.9f, k * 0.8f, seed + 9); Color col = Color.Lerp(rockDark, rock, Mathf.Clamp01(1 - k / 4.6f + (s - 0.5f) * 0.55f));
                if (k % 2 == 0) { b.Flat(a, c, d, d, o, col); b.Flat(c, e, d, d, o, col * 0.96f + Color.black * 0.04f); }
                else { b.Flat(a, c, e, e, o, col); b.Flat(a, e, d, d, o, col * 0.96f + Color.black * 0.04f); }
            }
            return b.Done("Island");
        }

        /// <summary>A plant in bloom as drawn round Dahoom: broad pointed leaves and two or three round yellow flowers that look towards +z. Stands on y=0, about 0.6 m wide and 0.35 m high. Every kind is built only once.</summary>
        public static Mesh Blooms(int kind)
        {
            string key = "blooms" + kind; if (cache.TryGetValue(key, out var made) && made != null) return made;
            Color leaf = new Color(0.14f, 0.43f, 0.18f), light = new Color(0.52f, 0.76f, 0.24f), petal = new Color(0.92f, 0.70f, 0.12f), edge = new Color(0.82f, 0.43f, 0.05f); var b = new B(); var rnd = new System.Random(kind); float R(float x, float y) => x + (y - x) * (float)rnd.NextDouble();
            // one leaf: a strip that rises from the middle and bends over, folded along its rib, with a face on either side
            void Leaf(float yaw, float len, float half, float rise, float bend, float tone)
            {
                const int n = 7; const float fold = 0.36f; Quaternion q = Quaternion.Euler(0, yaw, 0); Vector3 x = q * Vector3.right; var rib = new Vector3[n + 1]; var up = new Vector3[n + 1]; rib[0] = q * Vector3.forward * 0.015f;
                for (int k = 0; k <= n; k++) { float e = (rise - bend * k / n) * Mathf.Deg2Rad; up[k] = q * new Vector3(0, Mathf.Cos(e), -Mathf.Sin(e)); if (k < n) rib[k + 1] = rib[k] + q * new Vector3(0, Mathf.Sin(e), Mathf.Cos(e)) * (len / n); }
                float W(int k) { float t = k / (float)n; return half * Mathf.Max(0.20f * (1 - t), Mathf.Pow(Mathf.Max(0, Mathf.Sin(Mathf.PI * t)), 0.72f)); }
                for (int s = -1; s <= 1; s += 2) for (int k = 0; k < n; k++)
                {
                    Vector3 E(int j) => rib[j] + (x * s + up[j] * fold) * W(j); Vector3 N(int j) => (up[j] - x * (s * fold)).normalized; Color C(int j, float o) => Color.Lerp(leaf, light, Mathf.Clamp01(tone + 0.42f * j / n + o)); Color a0 = C(k, 0), a1 = C(k, 0.26f), a2 = C(k + 1, 0.26f), a3 = C(k + 1, 0); const float d = 0.80f;
                    b.Quad(rib[k], E(k), E(k + 1), rib[k + 1], N(k), N(k), N(k + 1), N(k + 1), a0, a1, a2, a3); b.Quad(rib[k], E(k), E(k + 1), rib[k + 1], -N(k), -N(k), -N(k + 1), -N(k + 1), a0 * d, a1 * d, a2 * d, a3 * d);
                }
            }
            // a round cushion with a coloured edge and a flat back
            Color back = Color.Lerp(edge, petal, 0.65f);
            void Cushion(Vector3 o, Vector3 ax, Vector3 ay, Vector3 az, float rx, float ry, float h, Color top)
            {
                const int m = 12; Vector3 P(int j, int k, bool nrm) { float a = j * Mathf.PI * 2 / m, e = k * Mathf.PI / 4, x = Mathf.Cos(a) * Mathf.Cos(e), y = Mathf.Sin(a) * Mathf.Cos(e), z = Mathf.Sin(e); return nrm ? (ax * (x / rx) + ay * (y / ry) + az * (z / h)).normalized : o + ax * (x * rx) + ay * (y * ry) + az * (z * h); }
                for (int j = 0; j < m; j++) { for (int k = 0; k < 2; k++) { Color c = k == 0 ? edge : top; b.Quad(P(j, k, false), P(j + 1, k, false), P(j + 1, k + 1, false), P(j, k + 1, false), P(j, k, true), P(j + 1, k, true), P(j + 1, k + 1, true), P(j, k + 1, true), c, c, top, top); } b.Quad(o, o, P(j, 0, false), P(j + 1, 0, false), -az, -az, -az, -az, back, back, back, back); }
            }
            void Flower(Vector3 at, Vector3 face, float r)
            {
                Vector3 u = Vector3.Cross(Vector3.up, face).normalized, w = Vector3.Cross(face, u), root = new Vector3(at.x, 0, at.z) * 0.25f, mid = Vector3.Lerp(root, at, 0.55f) - new Vector3(face.x, 0, face.z) * 0.03f; float turn = R(0, 72);
                Vector3 S(int k) => Vector3.Lerp(Vector3.Lerp(root, mid, k * 0.25f), Vector3.Lerp(mid, at, k * 0.25f), k * 0.25f); Vector3 O(int j) { float a = j * Mathf.PI * 0.4f; return new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)); }
                for (int k = 0; k < 4; k++) for (int j = 0; j < 5; j++) b.Quad(S(k) + O(j) * 0.009f, S(k) + O(j + 1) * 0.009f, S(k + 1) + O(j + 1) * 0.009f, S(k + 1) + O(j) * 0.009f, O(j), O(j + 1), O(j + 1), O(j), light, light, light, light);
                for (int i = 0; i < 5; i++) { float a = (turn + i * 72) * Mathf.Deg2Rad; Vector3 d = u * Mathf.Cos(a) + w * Mathf.Sin(a), z = (face - d * 0.20f).normalized, y = Vector3.Cross(z, d).normalized; Cushion(at + d * (r * 0.54f), Vector3.Cross(y, z), y, z, r * 0.49f, r * 0.47f, r * 0.20f, petal); }
                Cushion(at + face * (r * 0.11f), u, w, face, r * 0.27f, r * 0.27f, r * 0.20f, Color.Lerp(petal, Color.white, 0.10f));
            }
            for (int i = 0; i < 8; i++) { bool front = i < 2 || i > 6; Leaf(i * 45 + R(-8, 8), R(0.27f, 0.32f), R(0.060f, 0.070f), front ? R(30, 38) : R(46, 58), front ? R(44, 56) : R(60, 76), 0.04f); } for (int i = 0; i < 5; i++) Leaf(80 + i * 50 + R(-9, 9), R(0.27f, 0.32f), R(0.058f, 0.068f), R(66, 78), R(34, 48), 0.16f);          // low in front of the flowers, high behind them
            int many = 2 + kind % 2; for (int i = 0; i < many; i++) { float s = (i / (many - 1f) * 2 - 1) * ((kind & 2) == 0 ? 1 : -1); Flower(new Vector3(s * 0.10f + R(-0.012f, 0.012f), 0.225f + (i % 2) * 0.065f + R(-0.012f, 0.012f), 0.115f - (i % 2) * 0.05f), new Vector3(s * 0.28f, 0.80f + R(-0.1f, 0.1f), 1).normalized, R(0.080f, 0.090f)); }
            return cache[key] = b.Done("Blooms");
        }

        /// <summary>Biscuit with chocolate chips and a crimped rim.</summary>
        public static Mesh Cookie(float r, float h, Color dough, Color crust, Color chip)
        {
            var b = new B(); int seg = 60; var p = new List<Vector2>(); var c = new List<Color>();
            void A(float x, float y, Color k) { k.a = 1; p.Add(new Vector2(x, y)); c.Add(k); }
            A(0.001f, 0, dough); A(r * 0.6f, 0, dough); A(r - 0.14f, 0, Color.Lerp(dough, crust, 0.4f)); A(r - 0.04f, -0.03f, crust); A(r, -0.12f, crust); A(r - 0.02f, -h * 0.7f, crust * 0.9f); A(r - 0.14f, -h, crust * 0.8f); A(0.001f, -h, crust * 0.75f);
            Lathe(b, p, c, seg);
            var rnd = new System.Random(7);
            for (int i = 0; i < 11; i++)
            {
                float a = i * 2.4f, q = r * 0.82f * Mathf.Sqrt((i + 0.6f) / 11f), s = 0.07f + 0.035f * (float)rnd.NextDouble(); Vector3 o = new Vector3(Mathf.Sin(a) * q, 0, Mathf.Cos(a) * q);
                for (int j = 0; j < 8; j++) for (int k = 0; k < 2; k++)
                {
                    float a0 = j * Mathf.PI / 4, a1 = (j + 1) * Mathf.PI / 4, e0 = k * Mathf.PI / 4, e1 = (k + 1) * Mathf.PI / 4;
                    Vector3 S(float x, float e) => new Vector3(Mathf.Sin(x) * Mathf.Cos(e), Mathf.Sin(e) * 0.55f, Mathf.Cos(x) * Mathf.Cos(e));
                    b.Quad(o + S(a0, e0) * s, o + S(a1, e0) * s, o + S(a1, e1) * s, o + S(a0, e1) * s, S(a0, e0), S(a1, e0), S(a1, e1), S(a0, e1), chip, chip, chip, chip);
                }
            }
            return b.Done("Cookie");
        }

        /// <summary>Capsule along X with candy stripes (sweeper bar).</summary>
        public static Mesh StripedBar(float length, float r, Color a, Color c)
        {
            var b = new B(); int n = Mathf.Max(4, Mathf.RoundToInt(length / 0.32f)); int seg = 20; float x0 = -length / 2 + r, L = length - 2 * r;
            void Ring(float xa, float ra, float xb, float rb, Color col, float na, float nb)
            {
                for (int j = 0; j < seg; j++)
                {
                    float t0 = j * Mathf.PI * 2 / seg, t1 = (j + 1) * Mathf.PI * 2 / seg; Vector3 D(float t) => new Vector3(0, Mathf.Cos(t), Mathf.Sin(t));
                    b.Quad(D(t0) * ra + Vector3.right * xa, D(t1) * ra + Vector3.right * xa, D(t1) * rb + Vector3.right * xb, D(t0) * rb + Vector3.right * xb,
                        D(t0) + Vector3.right * na, D(t1) + Vector3.right * na, D(t1) + Vector3.right * nb, D(t0) + Vector3.right * nb, col, col, col, col);
                }
            }
            for (int i = 0; i < n; i++) Ring(x0 + L * i / n, r, x0 + L * (i + 1) / n, r, i % 2 == 0 ? a : c, 0, 0);
            for (int k = 0; k < 4; k++)
            {
                float e0 = k * Mathf.PI / 8, e1 = (k + 1) * Mathf.PI / 8;
                Ring(x0 - Mathf.Sin(e0) * r, Mathf.Cos(e0) * r, x0 - Mathf.Sin(e1) * r, Mathf.Cos(e1) * r + 0.0001f, c, -Mathf.Tan(e0), -Mathf.Tan(Mathf.Min(e1, 1.45f)));
                Ring(-x0 + Mathf.Sin(e0) * r, Mathf.Cos(e0) * r, -x0 + Mathf.Sin(e1) * r, Mathf.Cos(e1) * r + 0.0001f, c, Mathf.Tan(e0), Mathf.Tan(Mathf.Min(e1, 1.45f)));
            }
            return b.Done("Bar");
        }
    }
}
