using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Where one Omar stands: his own little island beside a checkpoint or the finish, always clear of the road.</summary>
    public class OmarSpot { public Platform platform; public int index; public bool goal; public Vector3 position; public float radius, yaw, clearance; public Transform island; }

    /// <summary>
    /// Omar and Dhari share the checkpoints: Omar takes the first, the third... and Dhari the ones between. Both also wait beside Salem at the finish.
    /// The places are found for any level, so new levels get their friends without extra work.
    /// The island never counts as road, and Omar himself has no collider.
    /// </summary>
    public static class OmarSpots
    {
        public const float Radius = 1.05f, Gap = 0.45f, Clearance = 0.9f;

        public static void Build(Level level)
        {
            foreach (int i in Shared(level, 0)) { var p = Beside(level, i, out float free, out float yaw); level.omarSpots.Add(new OmarSpot { platform = level.path[i], index = i, position = p, radius = Radius, clearance = free, island = Island(level, "Omar island " + i, p), yaw = yaw }); }
            if (AtGoal(level, 29, out Vector3 at, out float f, out float y)) level.omarSpots.Add(new OmarSpot { goal = true, platform = level.path[level.path.Count - 1], index = level.path.Count - 1, position = at, radius = Radius, clearance = f, island = Island(level, "Omar island goal", at), yaw = y });
        }

        /// <summary>Checkpoints of one friend: turn 0 = first, third, fifth...; turn 1 = second, fourth...</summary>
        public static IEnumerable<int> Shared(Level level, int turn) { int k = 0; for (int i = 1; i < level.path.Count - 1; i++) if (level.path[i].checkpoint && !level.path[i].goal && k++ % 2 == turn) yield return i; }

        /// <summary>A place in the row that Salem starts beside the last landing, so the victory camera sees all of them. angle: degrees from Salem along the rim.</summary>
        public static bool AtGoal(Level level, float angle, out Vector3 at, out float free, out float yaw)
        {
            int n = level.path.Count - 1; var home = level.path[n]; Vector3 c = home.transform.position; at = c; free = -9; yaw = 0; var salem = level.salemSpots.Find(s => s.role == SalemNpc.Role.Goal); if (salem == null) return false;
            float from = Yaw(salem.position - c), turn = Mathf.Sign(Mathf.DeltaAngle(from, home.headingYaw)); float best = float.MaxValue;      // away from the road, towards the front of the platform
            for (int e = 0; e < 6; e++) for (int k = -2; k <= 6; k++) { float a = angle + k * 3; Vector3 p = c + Quaternion.Euler(0, from + turn * a, 0) * Vector3.forward * (home.Radius + Gap + e * 0.2f + Radius); float fr = DhariSpots.Free(level, p, n), cost = Mathf.Abs(k) * 0.15f + e * 0.3f + Mathf.Max(0, 0.5f - fr) * 12; if (cost < best) { best = cost; at = p; free = fr; } }
            yaw = Yaw(c - at); if (free < 0.3f) Debug.LogWarning($"[Omar] tight spot at the goal of level {level.def.number}: {free:F2} m"); return free >= 0.3f;
        }

        public static Transform Island(Level level, string name, Vector3 at)
        {
            var go = new GameObject(name) { layer = LevelBuilder.PlatformLayer }; go.transform.SetParent(level.transform, false); go.transform.position = at;
            var m = go.AddComponent<MeshCollider>(); m.sharedMesh = MeshKit.CylinderCollider(Radius, 0.8f); m.convex = true; m.sharedMaterial = level.PlatformMaterial; go.AddComponent<Surface>().kind = SurfaceKind.Grass; return go.transform;
        }

        /// <summary>The best place beside a checkpoint.</summary>
        public static Vector3 Beside(Level level, int i, out float free, out float yaw)
        {
            Platform home = level.path[i], prev = level.path[i - 1], next = level.path[i + 1]; Vector3 c = home.transform.position; float inYaw = Yaw(c - prev.transform.position), outYaw = Yaw(next.transform.position - c), flag = home.transform.eulerAngles.y + 78;
            Vector3 best = c + Vector3.right * (home.Radius + Gap + Radius); float bestCost = float.MaxValue, bestFree = -9;
            for (int e = 0; e < 5; e++) for (int k = 0; k < 60; k++)
            {
                float side = k * 6, extra = e * 0.25f; Vector3 p = c + Quaternion.Euler(0, side, 0) * Vector3.forward * (home.Radius + Gap + extra + Radius); float fr = Free(level, p, home, prev, next);
                // in view while the cat flies in and again when it looks at the next jump, and not behind the flag
                float o = Mathf.Abs(Mathf.DeltaAngle(side, outYaw)), n = Mathf.Abs(Mathf.DeltaAngle(side, inYaw)), f = Mathf.Abs(Mathf.DeltaAngle(side, flag));
                float cost = Mathf.Abs(o - 58) / 40 + 0.7f * Mathf.Abs(n - 58) / 40 + (f < 34 ? (34 - f) / 34 : 0) + extra * 0.4f + (n > 115 ? 1 : 0) + Mathf.Max(0, Clearance - fr) * 12;
                if (cost < bestCost) { bestCost = cost; best = p; bestFree = fr; }
            }
            if (bestFree < Clearance) Debug.LogWarning($"[Omar] tight spot in level {level.def.number} platform {i}: {bestFree:F2} m");
            free = bestFree; yaw = Yaw(Vector3.Lerp(c, prev.transform.position, 0.3f) - best); return best;
        }

        /// <summary>Smallest sideways gap between his island and the road, both neighbouring jumps, fish and the other islands.</summary>
        public static float Free(Level level, Vector3 p, Platform home, Platform prev, Platform next)
        {
            float d = Radius - SalemSpots.Radius; float free = Mathf.Min(SalemSpots.Free(level, p, home, prev), SalemSpots.Free(level, p, home, next)) - d;
            float Flat(Vector3 q) { q -= p; return Mathf.Abs(q.y) > 6 ? 99 : new Vector2(q.x, q.z).magnitude; }
            foreach (var s in level.salemSpots) free = Mathf.Min(free, Flat(s.position) - s.radius - Radius + 0.3f); foreach (var s in level.omarSpots) if (s.platform != home) free = Mathf.Min(free, Flat(s.position) - s.radius - Radius + 0.3f);
            foreach (var f in level.fish) free = Mathf.Min(free, Flat(f.home) - Radius + 0.4f); return free;
        }
        static float Yaw(Vector3 v) => Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg;

        /// <summary>Grass, flowers and Omar himself. Visual only.</summary>
        public static void Decorate(Level level, Theme th)
        {
            var A = GameAssets.I; var std = A.Toon(); var grass = A.Toon("grass", 0.3f, 0, 0.35f, null, 0.8f); var ice = A.Toon("ice", 1.1f, 0.85f, 0.08f);
            foreach (var s in level.omarSpots)
            {
                int seed = level.def.number * 100 + s.index; LevelArt.Mesh(s.island, MeshKit.Island(s.radius, 400 + seed, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), std, Vector3.zero, Quaternion.identity, Vector3.one, "Island"); var r = new System.Random(seed);
                for (int i = 0; i < 7; i++) { float a = s.yaw + 75 + i * 35 + (float)r.NextDouble() * 14; string f = th.flowers[i % 3]; bool cr = f == "Crystal", rock = f.StartsWith("Rock"); LevelArt.Mesh(s.island, A.Prop(f), cr ? ice : rock ? std : grass, Quaternion.Euler(0, a, 0) * new Vector3(0, -0.01f, s.radius * (0.76f + (float)r.NextDouble() * 0.10f)), Quaternion.Euler(0, a * 3, 0), Vector3.one * (cr ? 0.26f : rock ? 0.34f : 0.9f), f, cr || rock); }
                OmarNpc.Create(level, s);
            }
        }
    }
}
