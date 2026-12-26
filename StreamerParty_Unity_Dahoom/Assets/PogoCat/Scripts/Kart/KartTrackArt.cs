using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Turns a track into scenery: road, kerbs, fences, rock underneath, islands with trees, pads, ramps and pickups.</summary>
    public class KartTrackArt : MonoBehaviour
    {
        KartTrack t; Theme th; System.Random rnd; Material std, leaf, glow, cloud, grass, shiny, boostMat; bool night; public KartCity city; bool town; public const float SeaBelow = 1.1f; /// <summary>How far an embankment of this height reaches out.</summary>
        public static float Slope(float h) => Mathf.Clamp(h * 0.55f, 0.6f, 4.2f); public readonly List<Transform> boxes = new List<Transform>(), fish = new List<Transform>(); public float Lowest { get; private set; } = 1e6f; public float Clearance { get; private set; } = 99;
        static Color H(string h) => UIKit.H(h); float R(float a, float b) => a + (b - a) * (float)rnd.NextDouble(); static GameAssets A => GameAssets.I;

        public static KartTrackArt Create(KartWorld w)
        {
            var g = new GameObject("Track " + w.track.def.number); var a = g.AddComponent<KartTrackArt>(); a.t = w.track; a.th = Theme.Get(w.track.def.world); a.night = w.track.def.rainbow; a.town = w.track.def.city != null; a.rnd = new System.Random(w.track.def.number * 31 + 4); a.Build(w); return a;
        }

        void Build(KartWorld w)
        {
            std = A.Toon(); leaf = A.Toon("leaf", 0.35f, 0, 0.04f, null, 0.7f); glow = A.Toon("kart glow", 0.3f, 0, 0.55f, null, 0.8f); cloud = A.Toon("cloud", 0.35f, 0, 0.06f, null, 1f, 1f); grass = A.Toon("grass", 0.3f, 0, 0.35f, null, 0.8f); shiny = A.Toon("shiny", 0.6f, 0.6f); boostMat = A.Toon("kart boost", 0.2f, 0, 0.9f, null, 0.9f);
            foreach (var c in t.C) Lowest = Mathf.Min(Lowest, c.y); const int chunk = 34; for (int i = 0; i < t.N; i += chunk) { Road(i, Mathf.Min(t.N, i + chunk)); Fence(i, Mathf.Min(t.N, i + chunk)); }
            foreach (var r in t.def.ramps) Ramp(r); foreach (var p in t.def.pads) Pad(p); StartLine(w); Signs(); Shoulders(); if (town) city = KartCity.Create(this, t, th); else { Islands(); Sky(); }
            foreach (var b in w.boxes) { var o = LevelArt.Mesh(transform, A.Prop("Item_Box"), A.Toon("kart box", 0.7f, 0.6f, 0.25f), b.p, Quaternion.identity, Vector3.one * 1.25f, "Item box"); boxes.Add(o.transform); }
            foreach (var f in w.fish) { var o = LevelArt.Mesh(transform, A.Prop("Fish"), A.Toon("gold", 0.8f, 0.75f, 0.18f), f.p, Quaternion.identity, Vector3.one * 1.25f, "Kart fish"); fish.Add(o.transform); }
        }

        // ---- road ------------------------------------------------------------------------------------------------------
        static readonly string[] rainbow = { "FF7FA8", "FFB06B", "FFE27A", "8FE0A0", "6FC4F2", "A98BF0" };
        Color RoadColor(int i, float lat, float w)
        {
            if (night) { float k = Mathf.Clamp01((lat / w + 1) * 0.5f) * 5; int a = Mathf.Min(4, (int)k); return Color.Lerp(Color.Lerp(H(rainbow[a]), H(rainbow[a + 1]), k - a), H("4B4596"), 0.32f + 0.05f * (i / 3 % 2)); }
            Color c = town ? t.def.city == "riyadh" ? H("8C7F84") : t.def.city == "jeddah" ? H("565C8C") : t.def.city == "doha" ? H("6E6290") : H("767C90") : th == Theme.Get(World.Sunset) ? H("94688A") : H("868099"); return Color.Lerp(c, Color.white, 0.035f * (i / 4 % 2)); }

        void Road(int from, int to)
        {
            var b = new MeshKit.B(); Color kerbA = night ? H("FFF3C4") : th.uiAccent, kerbB = night ? H("7C6BFF") : H("FFF6E8"), dash = night ? H("FFFFFF") : H("FFF1D2");
            Vector3 P(int i, float lat, float y) { int k = t.I(i); return t.C[k] + t.R[k] * lat + Vector3.up * y; } float Nz(float x, float y) => Mathf.PerlinNoise(x + 31, y + 17) * 2 - 1; Color Op(Color c) { c.a = 1; return c; }
            for (int i = from; i < to; i++)
            {
                int j = i + 1, i0 = t.I(i), j0 = t.I(j); if (t.Hole[i0]) continue; float wi = t.W[i0], wj = t.W[j0], gi = t.G[i0], gj = t.G[j0]; Vector3 up = Vector3.Cross(t.C[j0] - t.C[i0], t.R[i0]).normalized;
                void Top(float a0, float a1, float b0, float b1, float ya, float yb, Color c0, Color c1) => b.Quad(P(i, a0, ya), P(j, b0, ya), P(j, b1, yb), P(i, a1, yb), up, up, up, up, Op(c0), Op(c0), Op(c1), Op(c1));
                const float kb = 0.42f; int parts = night ? 8 : 4; for (int q = 0; q < parts; q++) { float u0 = -1 + 2f * q / parts, u1 = -1 + 2f * (q + 1) / parts; Top(u0 * (wi - kb), u1 * (wi - kb), u0 * (wj - kb), u1 * (wj - kb), 0, 0, RoadColor(i, u0 * wi, wi), RoadColor(i, u1 * wi, wi)); }
                if (i % 5 < 2) Top(-0.10f, 0.10f, -0.10f, 0.10f, 0.012f, 0.012f, dash, dash); Color k = (i / 2) % 2 == 0 ? kerbA : kerbB;
                for (int s = -1; s <= 1; s += 2)
                {
                    void Side(float li, float lj, float yi, float mi, float mj, float zi, Color c0, Color c1, Vector3 n) { n.Normalize(); b.Quad(P(i, s * li, yi), P(j, s * lj, yi), P(j, s * mj, zi), P(i, s * mi, zi), n, n, n, n, Op(c0), Op(c0), Op(c1), Op(c1)); }
                    Vector3 o = t.R[i0] * s; Side(wi - kb, wj - kb, 0, wi - kb * 0.5f, wj - kb * 0.5f, 0.055f, k, k, up - o * 0.25f); Side(wi - kb * 0.5f, wj - kb * 0.5f, 0.055f, wi, wj, 0, k, k, up + o * 0.25f);
                    float ei = wi + gi, ej = wj + gj, gk = Mathf.Clamp01(Mathf.Min(gi, gj) / 1.6f);
                    if (gi > 0.01f || gj > 0.01f) { Color G(int m, float l) => Color.Lerp(th.grass, th.grassLight, Mathf.Clamp01(0.5f + 0.5f * Nz(m * 0.11f, l * 0.6f + s * 9))); Side(wi, wj, 0, wi + gi * 0.55f, wj + gj * 0.55f, 0.0f, G(i, 0), G(i, 1.2f), up); Side(wi + gi * 0.55f, wj + gj * 0.55f, 0, ei, ej, -0.03f, G(i, 1.2f), Color.Lerp(G(i, 2.4f), th.grassLight, 0.4f), up + o * 0.1f); }
                    // edge and underside: grass lip over rock, thin deck where the road is a bridge
                    float gki = Mathf.Clamp01(gi / 1.6f), gkj = Mathf.Clamp01(gj / 1.6f); float Lip(int m, float g) => Mathf.Lerp(0.30f, 0.44f + 0.16f * Mathf.Sin(m * 1.25f + s) + 0.10f * Mathf.Sin(m * 0.47f), g); float Dp(int m, float d, float g) => Mathf.Lerp(0.42f, d + (0.9f + d * 0.3f) * Nz(m * 0.16f, s * 3 + d), g); Color deck = night ? H("6A5FD0") : th.deckSide, deckLow = night ? H("38307E") : Color.Lerp(th.deckSide, th.rockDark, 0.55f);
                    Color lip = Color.Lerp(deck, th.lip, gk), rk = Color.Lerp(deckLow, th.rock, gk), rd = Color.Lerp(deckLow, th.rockDark, gk); float li0 = Lip(i, gki), lj0 = Lip(j, gkj), a1 = Dp(i, 1.7f, gki), a2 = Dp(j, 1.7f, gkj), c1 = Dp(i, 3.6f, gki), c2 = Dp(j, 3.6f, gkj); float mi1 = Mathf.Lerp(0.94f, 0.80f, gki), mj1 = Mathf.Lerp(0.94f, 0.80f, gkj), mi2 = Mathf.Lerp(0.02f, 0.34f, gki), mj2 = Mathf.Lerp(0.02f, 0.34f, gkj); float x1 = 0, x2 = 0; if (town) { float g1 = t.C[i0].y - Lowest + SeaBelow, g2 = t.C[j0].y - Lowest + SeaBelow; a1 = Mathf.Lerp(0.42f, g1 + 0.5f, gki); a2 = Mathf.Lerp(0.42f, g2 + 0.5f, gkj); mi1 = Mathf.Lerp(0.94f, 1, gki); mj1 = Mathf.Lerp(0.94f, 1, gkj); x1 = Slope(g1) * gki; x2 = Slope(g2) * gkj; c1 = a1; c2 = a2; }
                    Vector3 e0 = P(i, s * ei, -0.03f * gki), e1 = P(j, s * ej, -0.03f * gkj), f0 = P(i, s * (ei + 0.03f), -li0), f1 = P(j, s * (ej + 0.03f), -lj0), r0 = P(i, s * (ei * mi1 + x1), -a1), r1 = P(j, s * (ej * mj1 + x2), -a2), q0 = P(i, s * ei * mi2, -c1), q1 = P(j, s * ej * mj2, -c2);
                    b.Flat(e0, e1, f1, f0, o, Op(Color.Lerp(lip, th.grassLight, 0.25f * gk))); float v = 0.5f + 0.5f * Nz(i * 0.31f, s * 5); b.Flat(f0, f1, r1, r0, o + Vector3.down * 0.5f, Op(Color.Lerp(rk, rd, 0.25f + 0.3f * v))); b.Flat(r0, r1, q1, q0, o * 0.4f + Vector3.down, Op(Color.Lerp(rk, rd, 0.7f + 0.3f * v)));
                    if (!town && gk > 0.01f) b.Flat(q0, q1, P(j, 0, -c2 - 0.3f * gkj), P(i, 0, -c1 - 0.3f * gki), Vector3.down, Op(rd));
                }
                // close the cut ends at a gap
                for (int e = 0; e < 2; e++) { int m = e == 0 ? i : j, mm = t.I(e == 0 ? i - 1 : j); if (!t.Hole[mm]) continue; Vector3 n = t.T[t.I(m)] * (e == 0 ? -1 : 1); float x = t.W[t.I(m)] + t.G[t.I(m)]; for (int c = 0; c < 6; c++) { float u0 = -x + 2 * x * c / 6, u1 = -x + 2 * x * (c + 1) / 6; b.Flat(P(m, u0, 0.01f), P(m, u1, 0.01f), P(m, u1, -0.42f), P(m, u0, -0.42f), n, Op(c % 2 == 0 ? H("FF6B6B") : H("FFF6E8"))); } }
            }
            if (b.v.Count > 0) LevelArt.Mesh(transform, b.Done("Road"), night ? glow : std, Vector3.zero, Quaternion.identity, Vector3.one, "Road " + from);
        }

        void Fence(int from, int to)
        {
            var b = new MeshKit.B(); Color rail = night ? H("BFE9FF") : H("FFF6E8"), post = night ? H("8E7BFF") : th.uiAccent; rail.a = post.a = 1;
            for (int s = -1; s <= 1; s += 2) for (int i = from; i < to; i++)
            {
                int i0 = t.I(i), j0 = t.I(i + 1); if (!t.Wall[i0]) continue; float l0 = t.W[i0] + t.G[i0] - 0.02f, l1 = t.W[j0] + t.G[j0] - 0.02f; bool more = t.Wall[j0]; Vector3 r0 = t.R[i0] * s, r1 = t.R[j0] * s;
                if (more) for (int k = 0; k < 2; k++) { float y0 = 0.30f + 0.30f * k, y1 = y0 + 0.13f; Vector3 a = t.C[i0] + r0 * (l0 - 0.05f), c = t.C[j0] + r1 * (l1 - 0.05f), a2 = t.C[i0] + r0 * (l0 + 0.05f), c2 = t.C[j0] + r1 * (l1 + 0.05f); Vector3 u = Vector3.up; b.Flat(a + u * y0, c + u * y0, c + u * y1, a + u * y1, -r0, rail); b.Flat(a2 + u * y0, c2 + u * y0, c2 + u * y1, a2 + u * y1, r0, rail * 0.93f); b.Flat(a + u * y1, c + u * y1, c2 + u * y1, a2 + u * y1, u, rail); b.Flat(a + u * y0, c + u * y0, c2 + u * y0, a2 + u * y0, -u, rail * 0.8f); }
                if (i % 2 == 0 || !more || !t.Wall[t.I(i - 1)]) { Vector3 c = t.C[i0] + r0 * l0, x = r0 * 0.085f, z = t.T[i0] * 0.085f, u = Vector3.up * 0.86f, d = Vector3.down * 0.05f; b.Flat(c - x - z + d, c - x + z + d, c - x + z + u, c - x - z + u, -x, post); b.Flat(c + x - z + d, c + x + z + d, c + x + z + u, c + x - z + u, x, post); b.Flat(c - x - z + d, c + x - z + d, c + x - z + u, c - x - z + u, -z, post * 0.95f); b.Flat(c - x + z + d, c + x + z + d, c + x + z + u, c - x + z + u, z, post * 0.95f); b.Flat(c - x - z + u, c - x + z + u, c + x + z + u, c + x - z + u, Vector3.up, Color.Lerp(post, Color.white, 0.3f)); }
            }
            if (b.v.Count > 0) LevelArt.Mesh(transform, b.Done("Fence"), night ? glow : std, Vector3.zero, Quaternion.identity, Vector3.one, "Fence " + from);
        }

        void Ramp(KartTrackDef.Ramp r)
        {
            var b = new MeshKit.B(); const int n = 10; Color a = H("FFC63D"), c = H("FF8A3D"), sd = H("CF5B22"); a.a = c.a = sd.a = 1; for (int i = 0; i < n; i++)
            {
                float s0 = r.s + r.length * i / n, s1 = r.s + r.length * (i + 1) / n - 0.001f; float w = t.At(t.W, s0) - 0.45f; Vector3 up = Vector3.Cross(t.Point(s1, 0) - t.Point(s0, 0), t.Right(s0)).normalized;
                for (int q = 0; q < 8; q++) { float u0 = -w + 2 * w * q / 8, u1 = -w + 2 * w * (q + 1) / 8; int m = Mathf.FloorToInt(i * 0.5f + Mathf.Abs(q - 3.5f) + 0.5f) % 2; Color k = m == 0 ? a : c; b.Quad(t.Point(s0, u0, 0.015f), t.Point(s1, u0, 0.015f), t.Point(s1, u1, 0.015f), t.Point(s0, u1, 0.015f), up, up, up, up, k, k, k, k); }
                for (int s = -1; s <= 1; s += 2) { Vector3 p0 = t.Point(s0, s * w, 0.015f), p1 = t.Point(s1, s * w, 0.015f); b.Flat(p0, p1, p1 + Vector3.down * (t.RampAt(s1) + 0.05f), p0 + Vector3.down * (t.RampAt(s0) + 0.05f), t.Right(s0) * s, sd); }
            }
            float e = r.s + r.length - 0.002f, ww = t.At(t.W, e) - 0.45f; b.Flat(t.Point(e, -ww, 0.015f), t.Point(e, ww, 0.015f), t.Point(e, ww, -r.height - 0.05f), t.Point(e, -ww, -r.height - 0.05f), t.T[t.I((int)(e / t.Step))], sd * 0.9f); LevelArt.Mesh(transform, b.Done("Ramp"), std, Vector3.zero, Quaternion.identity, Vector3.one, "Ramp");
        }

        void Pad(KartTrackDef.Pad p)
        {
            var b = new MeshKit.B(); Color a = H("35B6A8"), c = H("BFFFF2"), e = H("1E857B"); a.a = c.a = e.a = 1; const int n = 24, m = 12; for (int i = 0; i < n; i++) for (int q = 0; q < m; q++)
            {
                float u = (q + 0.5f) / m * 2 - 1, v = (i + 0.5f) / n; bool frame = Mathf.Abs(u) > 0.88f || v < 0.05f || v > 0.95f; float z = v * 3.0f + Mathf.Abs(u) * 0.75f; Color k = frame ? e : z % 1f < 0.45f ? c : a; float s0 = p.s + 3.1f * i / n, s1 = p.s + 3.1f * (i + 1) / n, l0 = p.lat - 1.45f + 2.9f * q / m, l1 = p.lat - 1.45f + 2.9f * (q + 1) / m;
                b.Quad(t.Point(s0, l0, 0.03f), t.Point(s1, l0, 0.03f), t.Point(s1, l1, 0.03f), t.Point(s0, l1, 0.03f), Vector3.up, Vector3.up, Vector3.up, Vector3.up, k, k, k, k);
            }
            LevelArt.Mesh(transform, b.Done("Boost pad"), boostMat, Vector3.zero, Quaternion.identity, Vector3.one, "Boost pad", false); Fx.Loop(transform, Fx.Kind.Sparkle, t.Point(p.s + 1.5f, p.lat, 0.4f), 5, 1.1f);
        }

        void StartLine(KartWorld w)
        {
            var b = new MeshKit.B(); float hw = t.W[0] - 0.44f; const int n = 14; for (int i = 0; i < 3; i++) for (int q = 0; q < n; q++) { Color k = (i + q) % 2 == 0 ? H("FFFDF6") : H("3A2C40"); k.a = 1; float s0 = -0.75f + i * 0.5f, l0 = -hw + 2 * hw * q / n, l1 = l0 + 2 * hw / n; b.Quad(t.Point(s0, l0, 0.02f), t.Point(s0 + 0.5f, l0, 0.02f), t.Point(s0 + 0.5f, l1, 0.02f), t.Point(s0, l1, 0.02f), Vector3.up, Vector3.up, Vector3.up, Vector3.up, k, k, k, k); }
            foreach (var k in w.karts) for (int e = 0; e < 3; e++) { Color c = H("FFF6E8"); c.a = 1; float s = k.s + 1.25f, l = k.lat; float[] q = e == 0 ? new[] { s, s + 0.1f, l - 0.85f, l + 0.85f } : new[] { s - 0.9f, s + 0.1f, e == 1 ? l - 0.95f : l + 0.85f, e == 1 ? l - 0.85f : l + 0.95f }; b.Quad(t.Point(q[0], q[2], 0.02f), t.Point(q[1], q[2], 0.02f), t.Point(q[1], q[3], 0.02f), t.Point(q[0], q[3], 0.02f), Vector3.up, Vector3.up, Vector3.up, Vector3.up, c, c, c, c); }
            LevelArt.Mesh(transform, b.Done("Start line"), std, Vector3.zero, Quaternion.identity, Vector3.one, "Start line", false); float scale = (t.W[0] + t.G[0] + 0.28f) / 6.9f; LevelArt.Mesh(transform, A.Prop("Kart_Gantry"), night ? glow : shiny, t.Point(0, 0), Quaternion.Euler(0, t.H[0] * Mathf.Rad2Deg, 0), new Vector3(scale, Mathf.Max(0.86f, scale), scale), "Start arch");
        }

        // ---- things beside the road ----------------------------------------------------------------------------------------
        void Signs()
        {
            for (int i = 0; i < t.N; i++)
            {
                if (Mathf.Abs(t.K[i]) < 0.052f) continue; bool peak = true; for (int k = -16; k <= 16; k++) if (Mathf.Abs(t.K[t.I(i + k)]) > Mathf.Abs(t.K[i]) || (k < 0 && Mathf.Abs(t.K[t.I(i + k)]) == Mathf.Abs(t.K[i]))) peak = false; if (!peak) continue; float side = -Mathf.Sign(t.K[i]);
                for (int k = -1; k <= 1; k++) { int q = t.I(i + k * 5 + 1); if (!Free(t.C[q] + t.R[q] * side * (t.W[q] + t.G[q] + 0.7f), 0.3f, q, 12)) continue; float yaw = (Mathf.Atan2(-t.R[q].x * side, -t.R[q].z * side) * Mathf.Rad2Deg); var o = LevelArt.Mesh(transform, A.Prop("Kart_Sign"), night ? glow : std, t.C[q] + t.R[q] * side * (t.W[q] + t.G[q] + 0.30f) + Vector3.up * 0.55f, Quaternion.Euler(0, yaw, 0), new Vector3(t.K[i] > 0 ? 1.25f : -1.25f, 1.25f, 1.25f), "Corner sign"); }
            }
        }
        /// <summary>True when a round thing at p keeps clear of every part of the road, bridges included.</summary>
        bool Free(Vector3 p, float r, int skip = -1, int span = 0) { for (int k = 0; k < t.N; k++) { if (skip >= 0) { int d = Mathf.Abs(k - skip); if (Mathf.Min(d, t.N - d) < span) continue; } float x = p.x - t.C[k].x, z = p.z - t.C[k].z, need = r + t.W[k] + t.G[k] + 1.1f; if (x * x + z * z < need * need) return false; } return true; }

        void Shoulders()
        {
            for (float s = 3; s < t.Length; s += R(2.2f, 5.5f)) for (int e = -1; e <= 1; e += 2) { float g = t.At(t.G, s); if (g < 1.4f || t.Missing(s)) continue; float l = t.At(t.W, s) + R(0.5f, g - 0.25f); int k = rnd.Next(6); bool bare = t.def.city == "riyadh"; if (bare && k < 4) continue; string n = k < 3 ? "Grass" : th.flowers[rnd.Next(th.flowers.Length)]; LevelArt.Mesh(transform, A.Prop(n), n == "Grass" ? grass : std, t.Point(s, e * l, -0.03f), Quaternion.Euler(0, R(0, 360), 0), Vector3.one * R(1.2f, 2.0f) * (bare ? 0.55f : 1), n, false); }
            for (float s = 9; s < t.Length; s += 26) for (int e = -1; e <= 1; e += 2) if (!town && t.At(t.G, s) > 1.8f && t.Walled(s)) { float l = t.At(t.W, s) + t.At(t.G, s) + 0.36f; LevelArt.Mesh(transform, A.Prop("Kart_Tyres"), std, t.Point(s, e * l, -0.35f), Quaternion.Euler(0, R(0, 360), 0), Vector3.one * 1.15f, "Tyres"); }
        }

        void Islands()
        {
            int made = 0; for (int tries = 0; tries < 900 && made < 44; tries++)
            {
                int i = rnd.Next(t.N); float side = rnd.Next(2) * 2 - 1, r = R(1.9f, 4.6f), l = t.W[i] + t.G[i] + r + R(1.6f, made < 26 ? 5 : 24); Vector3 p = t.C[i] + t.R[i] * side * l; p.y += R(-2.2f, 0.4f) - (made < 26 ? 0 : R(0, 5)); if (!Free(p, r)) continue; bool hit = false; foreach (var q in placed) if ((new Vector2(q.x - p.x, q.z - p.z)).magnitude < q.w + r + 0.8f) hit = true; if (hit) continue; placed.Add(new Vector4(p.x, p.y, p.z, r)); made++;
                var isl = LevelArt.Mesh(transform, MeshKit.Island(r, 200 + tries, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), std, p, Quaternion.Euler(0, R(0, 360), 0), Vector3.one, "Side island").transform; int trees = r > 3.2f ? 3 : 2; float a0 = R(0, 360);
                for (int k = 0; k < trees; k++) { string n = th.trees[rnd.Next(th.trees.Length)]; Vector3 lp = Quaternion.Euler(0, a0 + k * 360f / trees + R(-20, 20), 0) * Vector3.forward * r * R(0.32f, 0.58f); LevelArt.Mesh(isl, A.Prop(n), n == "Crystal" ? A.Toon("ice", 1.1f, 0.85f, 0.08f) : n == "Lantern" ? A.Toon("glow", 0.3f, 0, 1.6f) : leaf, lp, Quaternion.Euler(0, R(0, 360), 0), Vector3.one * R(1.7f, 2.7f), n); }
                for (int k = 0; k < 4; k++) { string n = k == 0 ? (rnd.Next(2) == 0 ? "Rock1" : "Rock2") : k == 1 ? "Grass" : th.flowers[rnd.Next(th.flowers.Length)]; LevelArt.Mesh(isl, A.Prop(n), n == "Grass" ? grass : std, Quaternion.Euler(0, R(0, 360), 0) * Vector3.forward * r * R(0.2f, 0.85f), Quaternion.Euler(0, R(0, 360), 0), Vector3.one * R(1.2f, 1.9f), n, k == 0); }
            }
            Made = made;
        }
        public int Made { get; private set; } readonly List<Vector4> placed = new List<Vector4>();

        void Sky()
        {
            string[] cl = { "Cloud1", "Cloud2", "Cloud3", "Cloud4" }; Bounds b = new Bounds(t.C[0], Vector3.zero); foreach (var c in t.C) b.Encapsulate(c);
            for (int i = 0; i < 60; i++) { Vector3 p = b.center + new Vector3(R(-1, 1) * (b.extents.x + 70), 0, R(-1, 1) * (b.extents.z + 70)); bool free = Free(p, 7); p.y = free ? Lowest + R(-12, 16) : Lowest - R(9, 16); LevelArt.Mesh(transform, A.Prop(cl[i % 4]), cloud, p, Quaternion.Euler(0, R(0, 360), 0), Vector3.one * R(1.6f, 3.8f), "Cloud", false); }
            for (int i = 0, n = 0; i < 200 && n < 6; i++) { Vector3 p = b.center + new Vector3(R(-1, 1) * (b.extents.x + 12), 0, R(-1, 1) * (b.extents.z + 12)); if (!Free(p, 4)) continue; p.y = Lowest + R(9, 17); var o = LevelArt.Mesh(transform, A.Prop("Balloon"), std, p, Quaternion.Euler(0, R(0, 360), 0), Vector3.one * R(2.4f, 3.6f), "Balloon"); balloons.Add(o.transform); n++; }
        }
        readonly List<Transform> balloons = new List<Transform>();

        public void Tick(KartWorld w, Vector3 cam)
        {
            float k = Time.time; if (city != null) city.Tick(Time.deltaTime); boostMat.SetFloat("_Emission", 0.75f + 0.45f * Mathf.Sin(k * 7)); for (int i = 0; i < boxes.Count; i++) { var b = w.boxes[i]; bool on = b.away <= 0; if (boxes[i].gameObject.activeSelf != on) boxes[i].gameObject.SetActive(on); if (!on || (b.p - cam).sqrMagnitude > 12000) continue; float grow = Mathf.Clamp01(-b.away * 4); boxes[i].localScale = Vector3.one * 1.25f * grow; boxes[i].SetPositionAndRotation(b.p + Vector3.up * (0.09f * Mathf.Sin(k * 2.4f + i)), Quaternion.Euler(18 * Mathf.Sin(k * 1.3f + i), k * 80 + i * 40, 0)); }
            for (int i = 0; i < fish.Count; i++) { var f = w.fish[i]; bool on = f.away <= 0; if (fish[i].gameObject.activeSelf != on) fish[i].gameObject.SetActive(on); if (on && (f.p - cam).sqrMagnitude < 9000) fish[i].SetPositionAndRotation(f.p + Vector3.up * (0.07f * Mathf.Sin(k * 3 + i * 0.6f)), Quaternion.Euler(0, k * 130 + i * 24, 0)); }
            for (int i = 0; i < balloons.Count; i++) balloons[i].position += Vector3.up * Mathf.Sin(k * 0.5f + i * 2) * 0.12f * Time.deltaTime;
        }
    }
}
