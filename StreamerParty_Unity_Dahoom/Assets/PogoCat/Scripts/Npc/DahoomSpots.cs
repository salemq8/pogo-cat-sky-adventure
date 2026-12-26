using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Where Dahoom stands: his own little island beside one quiet, safe landing of the level, always clear of the road.</summary>
    public class DahoomSpot { public Platform platform; public int index; public Vector3 position; public float radius, yaw, clearance; public Transform island; }

    /// <summary>
    /// One Dahoom in every level. The place is found automatically: a landing that does not move, break or tilt, away from checkpoints, obstacles and the other friends,
    /// clear of every jump and of the chase camera, in view while the cat flies in and with the light on his face.
    /// The island never counts as road, and Dahoom himself has no collider.
    /// </summary>
    public static class DahoomSpots
    {
        public const float Radius = 1.05f, Gap = 0.45f, Clearance = 0.9f;

        /// <summary>The kinds of the plant in bloom on his right, behind him and on his left.</summary>
        static readonly int[] Plants = { 4, 25, 6 };

        /// <summary>Why each landing was taken or left, for the tests.</summary>
        public static string Why = "";

        public static void Build(Level level)
        {
            Why = "";
            DahoomSpot best = null; float bestCost = float.MaxValue; int n = level.path.Count - 1;
            for (int i = 2; i < n - 1; i++)
            {
                if (!Safe(level, i)) { Why += $" {i}:unsafe"; continue; } if (!Place(level, i, out Vector3 at, out float free, out float cost)) { Why += $" {i}:no room {free:F2}"; continue; }
                float place = cost; cost += Quiet(level, i) + Mathf.Abs(i / (float)n - 0.45f) * 1.2f + (i > n - 4 ? 1.2f : 0); Why += $" {i}:{cost:F2} (place {place:F2}, free {free:F2})"; if (cost >= bestCost) continue; bestCost = cost;          // somewhere in the middle of the level, away from the other friends
                best = new DahoomSpot { platform = level.path[i], index = i, position = at, radius = Radius, clearance = free, yaw = Yaw(Vector3.Lerp(level.path[i].transform.position, level.path[i - 1].transform.position, 0.45f) - at) };
            }
            if (best == null) { Debug.LogWarning($"[Dahoom] no quiet place in level {level.def.number}"); return; }
            best.island = OmarSpots.Island(level, "Dahoom island " + best.index, best.position); level.dahoomSpots.Add(best);
        }

        /// <summary>A landing where the cat can take a breath: fixed, not tiny, no checkpoint, nothing swinging above it.</summary>
        static bool Safe(Level level, int i)
        {
            var p = level.path[i]; if (p.start || p.goal || p.checkpoint || p.motion != null || p.body != null || p.crumble != null || p.shape == PlatShape.Mushroom || Mathf.Min(p.size.x, p.size.z) < 1.35f) return false;
            Vector3 c = p.transform.position; foreach (var o in level.obstacles) { Vector3 d = o.transform.position - c; d.y = 0; if (d.magnitude < p.Radius + 1.6f) return false; }
            foreach (var w in level.winds) { Vector3 d = w.transform.position - c; d.y = 0; if (d.magnitude < p.Radius + 0.8f) return false; }
            return true;
        }

        /// <summary>Extra cost for standing near a checkpoint or next to another friend.</summary>
        static float Quiet(Level level, int i)
        {
            float cost = 0; int Near(IEnumerable<int> at) { int m = 9; foreach (int k in at) m = Mathf.Min(m, Mathf.Abs(k - i)); return m; }
            int f = Near(level.omarSpots.Select(s => s.index).Concat(level.dhariSpots.Select(s => s.index)).Concat(new[] { 0, level.path.Count - 1 })), c = Near(level.path.Where(p => p.checkpoint).Select(p => p.index));
            cost += f == 0 ? 9 : f == 1 ? 0.9f : 0; cost += i > 0 && level.path[i - 1].checkpoint ? 0.75f : c == 1 ? 0.35f : 0;        // right after a checkpoint the big "Checkpoint!" would stand in front of him
             cost += Mathf.Max(0, 2.0f - Mathf.Min(level.path[i].size.x, level.path[i].size.z)) * 0.6f; return cost;
        }

        /// <summary>The best place beside landing i: ahead of the flying cat and to one side, rather with the sun in his face than behind his head: nobody sees a smile and a wink in the shade.</summary>
        static bool Place(Level level, int i, out Vector3 at, out float clear, out float cost)
        {
            var path = level.path; Platform home = path[i]; Vector3 c = home.transform.position; float inYaw = Yaw(c - path[i - 1].transform.position), outYaw = Yaw(path[i + 1].transform.position - c); at = c; clear = -9; cost = float.MaxValue;
            float sun = Theme.Get(level.def.world).sunYaw; Vector3 from = Vector3.Lerp(c, path[i - 1].transform.position, 0.45f); float reach = home.Round ? home.Radius : new Vector2(home.size.x, home.size.z).magnitude * 0.5f;
            for (int e = 0; e < 10; e++) for (int k = 0; k < 72; k++)
            {
                float yaw = k * 5, extra = e * 0.25f; Vector3 dir = Quaternion.Euler(0, yaw, 0) * Vector3.forward, p = c + dir * ((home.Round ? reach : Edge(home, dir)) + Gap + extra + Radius);
                float a = Mathf.Abs(Mathf.DeltaAngle(yaw, inYaw)), o = Mathf.Abs(Mathf.DeltaAngle(yaw, outYaw)), v = Mathf.Abs(a - 52) / 34 + 0.45f * Mathf.Abs(o - 62) / 40 + (a > 95 ? 1.2f : 0) + extra * 0.4f + 0.7f * (1 - Mathf.Cos((Yaw(from - p) - sun) * Mathf.Deg2Rad));
                if (v >= cost) continue; float free = DhariSpots.Free(level, p, i); if (free < Clearance) { if (cost == float.MaxValue) clear = Mathf.Max(clear, free); continue; } v += DhariSpots.InCamera(level, p, i); if (v < cost) { cost = v; at = p; clear = free; }
            }
            return clear >= Clearance;
        }
        static float Edge(Platform q, Vector3 dir) { Vector3 l = Quaternion.Inverse(Quaternion.Euler(0, q.headingYaw, 0)) * dir; return Mathf.Min(q.size.x * 0.5f / Mathf.Max(0.01f, Mathf.Abs(l.x)), q.size.z * 0.5f / Mathf.Max(0.01f, Mathf.Abs(l.z))); }
        static float Yaw(Vector3 v) => Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg;

        /// <summary>Grass, the yellow flowers of his picture, what else grows in this world, and Dahoom himself. Visual only.</summary>
        public static void Decorate(Level level, Theme th)
        {
            var A = GameAssets.I; var std = A.Toon(); var grass = A.Toon("grass", 0.3f, 0, 0.35f, null, 0.8f); var ice = A.Toon("ice", 1.1f, 0.85f, 0.08f);
            foreach (var s in level.dahoomSpots)
            {
                int seed = level.def.number * 100 + s.index; LevelArt.Mesh(s.island, MeshKit.Island(s.radius, 900 + seed, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), std, Vector3.zero, Quaternion.identity, Vector3.one, "Island"); var r = new System.Random(seed + 13);
                for (int i = 0; i < 7; i++)          // from his right round the back to his left: the front stays free for the cat, the middle for his feet
                {
                    float a = s.yaw + 86 + i * 31 + (float)r.NextDouble() * 8 - 4; Vector3 p = Quaternion.Euler(0, a, 0) * new Vector3(0, -0.01f, s.radius * (0.80f + (float)r.NextDouble() * 0.06f)); if (i % 3 == 0) { LevelArt.Mesh(s.island, MeshKit.Blooms(Plants[i / 3]), grass, p, Quaternion.Euler(0, s.yaw + (float)r.NextDouble() * 30 - 15, 0), Vector3.one * (0.94f + (float)r.NextDouble() * 0.12f), "Blooms"); continue; }
                    string f = th.flowers[(i + 1) % 3]; bool cr = f == "Crystal", rock = f.StartsWith("Rock"); LevelArt.Mesh(s.island, A.Prop(f), cr ? ice : rock ? std : grass, p, Quaternion.Euler(0, a * 3, 0), Vector3.one * (cr ? 0.26f : rock ? 0.34f : 0.9f), f, cr || rock);
                }
                DahoomNpc.Create(level, s);
            }
        }
    }
}
