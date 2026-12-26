using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>One race track as data. Distances (s) are metres along the centre line from the finish line.</summary>
    public class KartTrackDef
    {
        public struct Ramp { public float s, length, height; }
        public struct Pad { public float s, lat; }
        public struct FishRow { public float s, step, lat0, lat1; public int count; }
        public int number, stars; public string name; public World world; public bool rainbow; /// <summary>kuwait, doha, riyadh, jeddah, or null for the islands in the sky.</summary>
        public string city;
        /// <summary>x, z, height, half width of the road, width of the grass beside it.</summary>
        public float[,] nodes; public Vector2[] open = new Vector2[0], gaps = new Vector2[0]; public Ramp[] ramps = new Ramp[0]; public Pad[] pads = new Pad[0]; public float[] boxes = new float[0]; public FishRow[] fish = new FishRow[0];

        static Ramp Rm(float s, float l, float h) => new Ramp { s = s, length = l, height = h }; static Pad Pd(float s, float lat) => new Pad { s = s, lat = lat }; static Vector2 V(float a, float b) => new Vector2(a, b);
        static FishRow F(float s, int n, float a, float b, float step = 3.2f) => new FishRow { s = s, count = n, lat0 = a, lat1 = b, step = step };

        public static readonly KartTrackDef[] All =
        {
            new KartTrackDef
            {
                number = 1, stars = 1, name = "kt1", world = World.Meadow,
                nodes = new float[,] { {0,0,0,5,2.6f}, {0,40,0,5,2.6f}, {4,78,1.5f,5,2.6f}, {26,104,3,5,2.4f}, {60,108,4,5,2.4f}, {86,90,4,5,2.4f}, {92,58,3,5,2.4f}, {74,34,2,5,2.4f}, {66,8,1,5,2.4f}, {84,-18,0,5,2.4f}, {82,-52,-1,5,2.4f}, {54,-72,-1.5f,5,2.4f}, {24,-66,-1,5,2.4f}, {4,-40,0,5,2.6f} },
                ramps = new[] { Rm(424, 5, 1.0f) }, pads = new[] { Pd(150, 1.6f), Pd(252, -2f), Pd(372, 1.5f) }, boxes = new[] { 58f, 226f, 340f },
                fish = new[] { F(28, 5, -2.5f, -2.5f), F(92, 7, 2.5f, -1f), F(178, 6, -2, 2), F(285, 6, 2, -2), F(396, 5, 0, 0) }
            },
            new KartTrackDef
            {
                number = 2, stars = 2, name = "kt2", world = World.Sunset,
                nodes = new float[,] { {0,0,0,4.8f,2.4f}, {0,40,0,4.8f,2.4f}, {-6,74,2,4.8f,2}, {-34,94,5,4.6f,0}, {-66,84,8,4.6f,0}, {-78,54,9,4.8f,2}, {-64,28,9,4.8f,2}, {-30,20,9.5f,4.6f,0}, {6,18,10,4.6f,0}, {40,22,9,4.6f,0}, {66,38,6.5f,4.8f,2}, {92,28,4,4.8f,2}, {98,-4,2,4.8f,2}, {78,-28,1,4.8f,2}, {46,-30,0.5f,4.6f,0}, {26,-48,0,4.6f,2}, {6,-44,0,4.8f,2.4f} },
                open = new[] { V(104, 150), V(236, 266), V(294, 328), V(462, 480) }, gaps = new[] { V(257.5f, 264.5f) }, ramps = new[] { Rm(252, 5.5f, 1.35f) }, pads = new[] { Pd(142, 0), Pd(238, 0), Pd(392, 1.6f) }, boxes = new[] { 56f, 192f, 338f, 452f },
                fish = new[] { F(24, 5, 2.4f, 2.4f), F(80, 6, 1, -2), F(166, 6, -2, 2), F(276, 5, 0, 0), F(360, 6, 2, -1.5f), F(484, 5, -2, 1) }
            },
            new KartTrackDef
            {
                number = 3, stars = 3, name = "kt3", world = World.Night, rainbow = true,
                nodes = new float[,] { {0,0,0,4.8f,0}, {0,44,0,4.8f,0}, {2,84,3,4.6f,0}, {26,108,6,4.6f,0}, {54,96,8,4.6f,0}, {58,66,8,4.6f,0}, {82,48,7,4.6f,0}, {112,58,6,4.6f,0}, {138,40,5,4.6f,0}, {136,8,4,4.6f,0}, {108,-6,4,4.6f,0}, {80,4,5,4.6f,0}, {52,-8,6,4.6f,0}, {48,-42,5,4.6f,0}, {74,-64,3,4.6f,0}, {64,-94,1,4.6f,0}, {30,-98,0,4.6f,0}, {6,-76,0,4.6f,0}, {0,-40,0,4.8f,0} },
                open = new[] { V(12, 136), V(168, 202), V(254, 336), V(352, 398), V(414, 428), V(526, 560), V(584, 636) }, gaps = new[] { V(50.5f, 58) }, ramps = new[] { Rm(45, 5.5f, 1.35f), Rm(592, 5, 0.9f) }, pads = new[] { Pd(33, 0), Pd(262, 1.2f), Pd(386, -1.2f), Pd(566, 0) }, boxes = new[] { 76f, 192f, 326f, 494f },
                fish = new[] { F(100, 6, 2, -1), F(166, 5, -2, -2), F(286, 6, -1.5f, 1.5f), F(356, 5, 2, 0), F(448, 6, 1.5f, -1.5f), F(530, 6, -2, 0) }
            },
            new KartTrackDef
            {
                number = 4, stars = 1, name = "kt4", world = World.Kuwait, city = "kuwait",
                nodes = new float[,] { {0,0,0,5.2f,1.6f}, {0,42,0,5.2f,1.6f}, {-14,76,0.4f,5,1.6f}, {-12,114,1,5,1.6f}, {20,134,1.6f,5,1.6f}, {52,116,2.4f,5,1.6f}, {58,80,3.2f,5,1}, {86,56,4.6f,4.8f,0}, {128,54,5.8f,4.8f,0}, {170,56,5.8f,4.8f,0}, {204,38,4.6f,4.8f,0}, {208,0,3,5,1.4f}, {178,-22,2,5,1.6f}, {140,-14,1.4f,5,1.6f}, {108,-38,1,5,1.6f}, {70,-34,0.5f,5,1.6f}, {42,-62,0.2f,5,1.6f}, {8,-68,0,5,1.6f}, {-2,-36,0,5.2f,1.6f} },
                open = new[] { V(294, 326) }, gaps = new[] { V(306, 313.5f) }, ramps = new[] { Rm(300.5f, 5.5f, 1.35f) }, pads = new[] { Pd(98, -1.5f), Pd(288, 0), Pd(364, 1.4f), Pd(490, 1.5f), Pd(640, 0) }, boxes = new[] { 60f, 218f, 398f, 578f },
                fish = new[] { F(20, 6, -2.5f, -2.5f), F(106, 6, 2, -1), F(168, 7, -2, 2), F(244, 6, 0, 0), F(330, 6, -1, 1), F(430, 6, 2, -2), F(520, 6, -2, 1), F(612, 6, -2, 2) }
            },
            new KartTrackDef
            {
                number = 5, stars = 2, name = "kt5", world = World.Doha, city = "doha",
                nodes = new float[,] { {0,0,0,5.2f,1.6f}, {0,46,0,5.2f,1.6f}, {-10,90,1,5,1.6f}, {-42,116,2,5,1.6f}, {-84,110,3,5,1.6f}, {-108,78,3,5,1.6f}, {-94,42,2.6f,5,1.4f}, {-58,30,2.6f,4.8f,1.2f}, {-44,-2,3.6f,4.8f,0}, {-70,-28,5.2f,4.8f,0}, {-106,-34,6.6f,4.8f,0}, {-122,-68,6,4.8f,1.2f}, {-94,-98,4,5,1.6f}, {-54,-96,2.4f,5,1.6f}, {-22,-80,1,5,1.6f}, {-2,-46,0,5.2f,1.6f} },
                open = new[] { V(346, 366) }, ramps = new[] { Rm(596, 5, 1.05f) }, pads = new[] { Pd(44, 0), Pd(112, -1.5f), Pd(158, 1.5f), Pd(352, 0), Pd(464, -1.2f), Pd(585, 0) }, boxes = new[] { 74f, 238f, 386f, 512f },
                fish = new[] { F(22, 5, 2.5f, 2.5f), F(124, 6, -2, 2), F(190, 7, 2, -2), F(274, 5, 0, 0), F(340, 6, -1.5f, 1.5f), F(420, 6, 2, -1), F(534, 7, -2, 2), F(616, 5, 0, 0) }
            },
            new KartTrackDef
            {
                number = 6, stars = 2, name = "kt6", world = World.Riyadh, city = "riyadh",
                nodes = new float[,] { {0,0,0,5.2f,2.4f}, {0,46,0,5.2f,2.4f}, {16,84,1.2f,5,2.2f}, {54,98,3.4f,5,2}, {90,80,6.2f,5,2}, {92,42,8.4f,5,1.6f}, {62,10,9.4f,5,0}, {26,-16,9.6f,4.8f,0}, {-14,-38,9.2f,4.8f,0}, {-50,-34,8,5,1.6f}, {-80,-56,5.8f,5,2}, {-74,-94,3.4f,5,2}, {-36,-108,1.2f,5,2.2f}, {-4,-86,0,5,2.4f}, {0,-44,0,5.2f,2.4f} },
                open = new[] { V(250, 282), V(318, 332) }, gaps = new[] { V(262, 269.5f) }, ramps = new[] { Rm(256.5f, 5.5f, 1.35f), Rm(572, 5, 1.05f) }, pads = new[] { Pd(30, 1.5f), Pd(148, -1.5f), Pd(244, 0), Pd(394, 1.4f), Pd(482, 0), Pd(561, 0) }, boxes = new[] { 58f, 194f, 326f, 448f },
                fish = new[] { F(12, 5, -2.5f, -2.5f), F(98, 6, 2, -1), F(166, 6, -2, 2), F(222, 6, 0, 0), F(290, 6, 1.5f, -1.5f), F(404, 7, -2, 2), F(498, 6, 2, -2), F(594, 6, 0, 0) }
            },
            new KartTrackDef
            {
                number = 7, stars = 3, name = "kt7", world = World.Jeddah, city = "jeddah",
                nodes = new float[,] { {0,0,0,5.4f,1.4f}, {0,50,0,5.4f,1.4f}, {4,98,0,5.4f,1.4f}, {-12,140,1,5.2f,1.4f}, {-50,150,2,5.2f,1.4f}, {-80,124,3.2f,5,1.2f}, {-74,86,4.6f,5,0}, {-46,62,5.6f,5,0}, {-50,28,6,5,0}, {-82,8,5,5,0}, {-118,0,4,5,1.2f}, {-134,-36,2.6f,5.2f,1.4f}, {-108,-68,1.2f,5.2f,1.4f}, {-68,-62,0.6f,5.2f,1.4f}, {-42,-88,0,5.2f,1.4f}, {-10,-80,0,5.2f,1.4f}, {0,-44,0,5.4f,1.4f} },
                open = new[] { V(364, 388) }, gaps = new[] { V(372, 379) }, ramps = new[] { Rm(84, 5, 1.1f), Rm(366.5f, 5.5f, 1.35f) }, pads = new[] { Pd(38, 0), Pd(74, 0), Pd(252, 0), Pd(354, 0), Pd(518, 0), Pd(634, 1.5f) }, boxes = new[] { 56f, 204f, 328f, 470f, 590f },
                fish = new[] { F(16, 6, 2.5f, 2.5f), F(110, 6, -2, 2), F(166, 6, 2, -2), F(238, 5, 0, 0), F(284, 6, 1.5f, -1.5f), F(392, 5, 0, 0), F(430, 6, -2, 2), F(556, 6, 2, -2), F(652, 6, -1, 1) }
            },
        };
        public static KartTrackDef Get(int number) => All[Mathf.Clamp(number, 1, All.Length) - 1];
    }

    /// <summary>The track in one metre samples: heights, edges, what is missing, and the line a good driver takes.</summary>
    public class KartTrack
    {
        public readonly KartTrackDef def; public int N; public float Length, Step;
        public Vector3[] C, T, R; public float[] H, K, W, G, Line, LineK; public bool[] Wall, Hole;

        public KartTrack(KartTrackDef d)
        {
            def = d; int n = d.nodes.GetLength(0); var raw = new List<float[]>(); float[] Nd(int i) { i = (i % n + n) % n; var r = new float[5]; for (int k = 0; k < 5; k++) r[k] = d.nodes[i, k]; return r; }
            for (int i = 0; i < n; i++)
            {
                float[] a = Nd(i - 1), b = Nd(i), c = Nd(i + 1), e = Nd(i + 2);
                for (int j = 0; j < 100; j++) { float t = j * 0.01f; var q = new float[5]; for (int k = 0; k < 5; k++) q[k] = 0.5f * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t * t * t); raw.Add(q); }
            }
            raw.Add(raw[0]); var len = new float[raw.Count]; for (int i = 1; i < raw.Count; i++) { float x = raw[i][0] - raw[i - 1][0], z = raw[i][1] - raw[i - 1][1], y = raw[i][2] - raw[i - 1][2]; len[i] = len[i - 1] + Mathf.Sqrt(x * x + y * y + z * z); }
            Length = len[len.Length - 1]; N = Mathf.RoundToInt(Length); Step = Length / N; C = new Vector3[N]; T = new Vector3[N]; R = new Vector3[N]; H = new float[N]; K = new float[N]; W = new float[N]; G = new float[N]; Line = new float[N]; LineK = new float[N]; Wall = new bool[N]; Hole = new bool[N];
            int at = 0; for (int i = 0; i < N; i++) { float s = i * Step; while (len[at + 1] < s) at++; float k = (s - len[at]) / (len[at + 1] - len[at]); float[] p = raw[at], q = raw[at + 1]; C[i] = new Vector3(Mathf.Lerp(p[0], q[0], k), Mathf.Lerp(p[2], q[2], k), Mathf.Lerp(p[1], q[1], k)); W[i] = Mathf.Lerp(p[3], q[3], k); G[i] = Mathf.Max(0, Mathf.Lerp(p[4], q[4], k)); if (G[i] < 0.25f) G[i] = 0; }
            for (int i = 0; i < N; i++) { Vector3 t = C[I(i + 1)] - C[I(i - 1)]; t.y = 0; T[i] = t.normalized; R[i] = new Vector3(T[i].z, 0, -T[i].x); H[i] = Mathf.Atan2(T[i].x, T[i].z); float s = i * Step; Wall[i] = !In(d.open, s); Hole[i] = In(d.gaps, s); }
            for (int i = 0; i < N; i++) K[i] = Turn(H[I(i - 3)], H[I(i + 3)]) / (6 * Step);
            RacingLine();
        }
        public int I(int i) => ((i % N) + N) % N;
        static bool In(Vector2[] v, float s) { foreach (var r in v) if (s >= r.x && s < r.y) return true; return false; }
        public static float Turn(float a, float b) => Mathf.Repeat(b - a + Mathf.PI, 2 * Mathf.PI) - Mathf.PI;

        /// <summary>Pulls a rubber band tight inside the road edges: that is close to the fastest way round.</summary>
        void RacingLine()
        {
            var p = new Vector2[N]; for (int i = 0; i < N; i++) p[i] = new Vector2(C[i].x, C[i].z); const int g = 4;
            for (int pass = 0; pass < 700; pass++) for (int i = 0; i < N; i++)
            {
                Vector2 m = (p[I(i - g)] + p[I(i + g)]) * 0.5f, c = new Vector2(C[i].x, C[i].z), r = new Vector2(R[i].x, R[i].z); float lim = W[i] - (Wall[i] ? 1.25f : 1.7f); float want = Mathf.Clamp(Vector2.Dot(m - c, r), -lim, lim); Line[i] = Mathf.Lerp(Line[i], want, 0.6f); p[i] = c + r * Line[i];
            }
            foreach (var q in def.ramps) for (int i = (int)(q.s - 14); i < q.s + q.length + 14; i++) { float k = 1 - Mathf.Clamp01(Mathf.Max(q.s - 4 - i, i - q.s - q.length - 4) / 10f); Line[I(i)] *= 1 - 0.8f * k; }
            var h = new float[N]; for (int i = 0; i < N; i++) { p[i] = new Vector2(C[i].x + R[i].x * Line[i], C[i].z + R[i].z * Line[i]); }
            for (int i = 0; i < N; i++) { Vector2 d = p[I(i + 3)] - p[I(i - 3)]; h[i] = Mathf.Atan2(d.x, d.y); } for (int i = 0; i < N; i++) LineK[i] = Turn(h[I(i - 3)], h[I(i + 3)]) / (6 * Step);
        }

        public float Wrap(float s) => Mathf.Repeat(s, Length);
        /// <summary>Shortest signed way from a to b along the track.</summary>
        public float Delta(float a, float b) => Mathf.Repeat(b - a + Length * 0.5f, Length) - Length * 0.5f;
        void Split(float s, out int i, out int j, out float k) { s = Wrap(s) / Step; i = Mathf.Min((int)s, N - 1); k = s - i; j = I(i + 1); }
        public float At(float[] v, float s) { Split(s, out int i, out int j, out float k); return Mathf.Lerp(v[i], v[j], k); }
        public float Heading(float s) { Split(s, out int i, out int j, out float k); return H[i] + Turn(H[i], H[j]) * k; }
        public Vector3 Right(float s) { Split(s, out int i, out int j, out float k); return Vector3.Lerp(R[i], R[j], k).normalized; }
        public bool Walled(float s) => Wall[I((int)(Wrap(s) / Step))]; public bool Missing(float s) { s = Wrap(s); return In(def.gaps, s); }
        public float RampAt(float s) { s = Wrap(s); foreach (var r in def.ramps) if (s >= r.s && s <= r.s + r.length) return r.height * (s - r.s) / r.length; return 0; }
        public float Ground(float s) { Split(s, out int i, out int j, out float k); return Mathf.Lerp(C[i].y, C[j].y, k) + RampAt(s); }
        public Vector3 Point(float s, float lat, float up = 0) { Split(s, out int i, out int j, out float k); Vector3 p = Vector3.Lerp(C[i], C[j], k) + Vector3.Lerp(R[i], R[j], k) * lat; p.y += RampAt(s) + up; return p; }

        /// <summary>Where a point is on the track. Only looks near the last known place, so a bridge above a road is no problem.</summary>
        public void Locate(Vector3 p, ref int near, out float s, out float lat)
        {
            int best = near; float bd = float.MaxValue; for (int k = -7; k <= 7; k++) { int i = I(near + k); float x = p.x - C[i].x, z = p.z - C[i].z, d = x * x + z * z; if (d < bd) { bd = d; best = i; } }
            near = best; float along = (p.x - C[best].x) * T[best].x + (p.z - C[best].z) * T[best].z; float curve = 1 - K[best] * ((p.x - C[best].x) * R[best].x + (p.z - C[best].z) * R[best].z); s = Wrap(best * Step + Mathf.Clamp(along / Mathf.Max(0.3f, curve), -Step, Step));
            Vector3 c = Point(s, 0), r = Right(s); lat = (p.x - c.x) * r.x + (p.z - c.z) * r.z;
        }
        /// <summary>A place to be put back on the road: never in a gap or right in front of one.</summary>
        public float Safe(float s) { s = Wrap(s); foreach (var g in def.gaps) if (s > g.x - 24 && s < g.y + 3) return g.y + 3; foreach (var r in def.ramps) if (s > r.s - 2 && s < r.s + r.length + 1) return r.s + r.length + 1.5f; return s; }
    }
}
