using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Where one Dhari stands: his own little island beside a checkpoint, a hard jump or the finish, always clear of the road and of the landing.</summary>
    public class DhariSpot { public enum Kind { Checkpoint, Jump, Goal } public Kind kind; public Platform platform; public int index; public Vector3 position; public float radius, yaw, clearance, hardness; public Transform island; }

    /// <summary>
    /// Shares the checkpoints with Omar (every second one is Dhari's), waits with his friends at the finish, and watches the hardest jumps of the level,
    /// which are found automatically together with a safe place beside their landing.
    /// The island never counts as road, and Dhari himself has no collider.
    /// </summary>
    public static class DhariSpots
    {
        public const float Radius = 1.05f, Gap = 0.45f, Clearance = 0.9f; const int Jumps = 2, Apart = 3;

        public static void Build(Level level)
        {
            var path = level.path; int n = path.Count - 1, jumps = 0;
            foreach (int i in OmarSpots.Shared(level, 1)) { var p = OmarSpots.Beside(level, i, out float free, out float yaw); level.dhariSpots.Add(new DhariSpot { kind = DhariSpot.Kind.Checkpoint, platform = path[i], index = i, position = p, radius = Radius, clearance = free, island = OmarSpots.Island(level, "Dhari island " + i, p), yaw = yaw }); }
            if (OmarSpots.AtGoal(level, 58, out Vector3 at, out float f, out float y)) level.dhariSpots.Add(new DhariSpot { kind = DhariSpot.Kind.Goal, platform = path[n], index = n, position = at, radius = Radius, clearance = f, island = OmarSpots.Island(level, "Dhari island goal", at), yaw = y });
            // the platform before the goal belongs to Salem, checkpoints belong to Omar
            var hard = Enumerable.Range(3, Mathf.Max(0, n - 3)).Where(i => !path[i].checkpoint && !path[i].goal).OrderByDescending(i => Hardness(level, i)).ToList();
            foreach (int i in hard) { if (jumps >= Jumps) break; if (level.dhariSpots.Any(s => Mathf.Abs(s.index - i) < Apart)) continue; if (TryAdd(level, i)) jumps++; }
            level.dhariSpots.Sort((a, b) => a.index - b.index);
        }

        /// <summary>How demanding the jump onto platform i is: distance, climb, size of the landing and everything that moves or breaks.</summary>
        public static float Hardness(Level level, int i)
        {
            Platform a = level.path[i - 1], b = level.path[i]; Vector3 pa = Base(a), pb = Base(b), d = pb - pa; float up = d.y; d.y = 0; Vector3 dir = d.normalized; float h = Mathf.Max(0, d.magnitude - Reach(a, dir) - Reach(b, dir));
            h += a.shape == PlatShape.Mushroom ? 0.8f : Mathf.Clamp(up, 0, 1.6f) * 0.9f; h += Mathf.Max(0, 1.2f - Reach(b, dir)) * 1.2f;
            if (b.crumble != null) h += 0.9f; else if (b.body != null && b.motion == null) h += 0.6f; if (b.motion != null) h += b.motion.slide.magnitude * 0.45f + (b.motion.spinSpeed != 0 ? 0.6f : 0);
            foreach (var o in level.obstacles) { Vector3 q = o.transform.position; if (o.kind == Obstacle.Kind.Pendulum && Seg(q, pa, pb) < 1.2f) h += 1.6f; if (o.kind == Obstacle.Kind.Sweeper && Flat(q - pb) < 0.5f) h += 1.6f; }
            return h;
        }

        static bool TryAdd(Level level, int i)
        {
            var path = level.path; Platform home = path[i], prev = path[i - 1], next = path[i + 1]; Vector3 c = Base(home); float inYaw = Yaw(c - Base(prev)), outYaw = Yaw(Base(next) - c); Vector3 best = Vector3.zero; float bestCost = float.MaxValue, bestFree = -9;
            for (int e = 0; e < 13; e++) for (int k = 0; k < 60; k++)
            {
                float yaw = k * 6, extra = e * 0.25f; Vector3 p = c + Quaternion.Euler(0, yaw, 0) * Vector3.forward * (home.Radius + Gap + extra + Radius); float free = Free(level, p, i);
                // ahead and to one side of the flying cat, so he is in view for the whole jump; never where the camera travels
                float n = Mathf.Abs(Mathf.DeltaAngle(yaw, inYaw)), o = Mathf.Abs(Mathf.DeltaAngle(yaw, outYaw)); float cost = Mathf.Abs(n - 55) / 34 + 0.35f * Mathf.Abs(o - 65) / 40 + (n > 100 ? 1 : 0) + extra * 0.35f + Mathf.Max(0, Clearance - free) * 12 + InCamera(level, p, i);
                if (cost < bestCost) { bestCost = cost; best = p; bestFree = free; }
            }
            if (bestFree < Clearance) return false;                      // no safe place here: the next hardest jump gets him
            level.dhariSpots.Add(new DhariSpot { kind = DhariSpot.Kind.Jump, platform = home, index = i, position = best, radius = Radius, clearance = bestFree, hardness = Hardness(level, i), island = OmarSpots.Island(level, "Dhari island " + i, best), yaw = Yaw(Vector3.Lerp(c, Base(prev), 0.45f) - best) }); return true;
        }

        static Vector3 Base(Platform q) => q.motion != null ? q.motion.basePosition : q.transform.position;
        static float Yaw(Vector3 v) => Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg;
        static float Flat(Vector3 v) => new Vector2(v.x, v.z).magnitude;
        static float Seg(Vector3 p, Vector3 a, Vector3 b) { a.y = b.y = p.y = 0; Vector3 ab = b - a; return (p - a - ab * Mathf.Clamp01(Vector3.Dot(p - a, ab) / Mathf.Max(0.0001f, ab.sqrMagnitude))).magnitude; }
        static float Reach(Platform q, Vector3 dir) { if (q.Round) return q.Radius; Vector3 l = Quaternion.Inverse(Quaternion.Euler(0, q.headingYaw, 0)) * dir; return Mathf.Min(q.size.x * 0.5f / Mathf.Max(0.01f, Mathf.Abs(l.x)), q.size.z * 0.5f / Mathf.Max(0.01f, Mathf.Abs(l.z))); }

        /// <summary>Smallest sideways gap between his island and every platform (wherever it travels), jump, obstacle, fish and the other islands.</summary>
        public static float Free(Level level, Vector3 p, int i)
        {
            float free = 9; var path = level.path;
            for (int j = Mathf.Max(1, i - 4); j <= Mathf.Min(path.Count - 1, i + 4); j++) { Vector3 a = Base(path[j - 1]), b = Base(path[j]); if (Mathf.Min(Mathf.Abs(a.y - p.y), Mathf.Abs(b.y - p.y)) < 7) free = Mathf.Min(free, Seg(p, a, b) - Radius - 0.6f); }
            foreach (var q in level.platforms)
            {
                Vector3 c = Base(q), sl = q.motion != null ? q.motion.slide : Vector3.zero; bool own = q == path[i];
                for (int k = -2; k <= 2; k++) { Vector3 d = p - c - sl * (k * 0.5f); if (Mathf.Abs(d.y) > 7) continue; d.y = 0; float g; if (q.Round) g = d.magnitude - q.Radius; else if (q.motion != null && q.motion.spinSpeed != 0) g = d.magnitude - new Vector2(q.size.x, q.size.z).magnitude * 0.5f; else { Vector3 l = Quaternion.Inverse(Quaternion.Euler(0, q.headingYaw, 0)) * d; g = new Vector2(Mathf.Max(0, Mathf.Abs(l.x) - q.size.x * 0.5f), Mathf.Max(0, Mathf.Abs(l.z) - q.size.z * 0.5f)).magnitude; } free = Mathf.Min(free, g - Radius + (own ? Clearance - Gap : 0)); }
            }
            foreach (var o in level.obstacles) { Vector3 d = p - o.transform.position; if (o.kind == Obstacle.Kind.Pendulum) free = Mathf.Min(free, Flat(d) - o.length * 0.75f - o.radius - Radius); if (o.kind == Obstacle.Kind.Sweeper && Mathf.Abs(d.y) < 5) free = Mathf.Min(free, Flat(d) - o.length * 0.5f - Radius + 0.4f); }
            void Isle(Vector3 q, float r) { if (Mathf.Abs(q.y - p.y) < 6) free = Mathf.Min(free, Flat(q - p) - r - Radius + 0.3f); }
            foreach (var s in level.salemSpots) Isle(s.position, s.radius); foreach (var s in level.omarSpots) Isle(s.position, s.radius); foreach (var s in level.dhariSpots) Isle(s.position, s.radius);
            foreach (var f in level.fish) if (Mathf.Abs(f.home.y - p.y) < 6) free = Mathf.Min(free, Flat(f.home - p) - Radius + 0.4f); return free;
        }

        /// <summary>Cost of standing between the chase camera and the cat anywhere along the neighbouring jumps.</summary>
        public static float InCamera(Level level, Vector3 p, int i, float keep = 2.1f)
        {
            float worst = 9; for (int j = Mathf.Max(1, i - 3); j <= Mathf.Min(level.path.Count - 1, i + 3); j++) { Vector3 a = Base(level.path[j - 1]), b = Base(level.path[j]), dir = b - a; if (Mathf.Abs(a.y - p.y) > 5) continue; dir.y = 0; dir.Normalize(); for (int t = 0; t <= 4; t++) { Vector3 q = Vector3.Lerp(a, b, t * 0.25f); worst = Mathf.Min(worst, Seg(p, q - dir * 6.5f, q)); } }
            return Mathf.Max(0, keep - worst) * 1.6f;
        }

        /// <summary>Grass, flowers and Dhari himself. Visual only.</summary>
        public static void Decorate(Level level, Theme th)
        {
            var A = GameAssets.I; var std = A.Toon(); var grass = A.Toon("grass", 0.3f, 0, 0.35f, null, 0.8f); var ice = A.Toon("ice", 1.1f, 0.85f, 0.08f);
            foreach (var s in level.dhariSpots)
            {
                int seed = level.def.number * 100 + s.index; LevelArt.Mesh(s.island, MeshKit.Island(s.radius, 700 + seed, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), std, Vector3.zero, Quaternion.identity, Vector3.one, "Island"); var r = new System.Random(seed + 7);
                for (int i = 0; i < 7; i++) { float a = s.yaw + 75 + i * 35 + (float)r.NextDouble() * 14; string f = th.flowers[(i + 1) % 3]; bool cr = f == "Crystal", rock = f.StartsWith("Rock"); LevelArt.Mesh(s.island, A.Prop(f), cr ? ice : rock ? std : grass, Quaternion.Euler(0, a, 0) * new Vector3(0, -0.01f, s.radius * (0.76f + (float)r.NextDouble() * 0.10f)), Quaternion.Euler(0, a * 3, 0), Vector3.one * (cr ? 0.26f : rock ? 0.34f : 0.9f), f, cr || rock); }
                DhariNpc.Create(level, s);
            }
        }
    }
}
