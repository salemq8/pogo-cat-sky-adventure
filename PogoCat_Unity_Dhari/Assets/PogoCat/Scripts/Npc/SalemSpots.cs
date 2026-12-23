using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Where Salem stands: his own little island beside the first and the last platform, always clear of the road.</summary>
    public class SalemSpot { public SalemNpc.Role role; public Vector3 position; public float radius, yaw; public Transform island; }

    public static class SalemSpots
    {
        public const float Radius = 1.15f, Gap = 0.4f; const float Clearance = 0.9f;

        /// <summary>Adds the two islands to a freshly built level. They are solid (the cat may visit) but never count as road.</summary>
        public static void Build(Level level)
        {
            var path = level.path; if (path.Count < 3) return; int n = path.Count - 1;
            // start: ahead of the cat, on the side the road does not bend to, so he is in view from the first second
            Vector3 fwd = Flat(path[1].transform.position - path[0].transform.position); Vector3 right = Vector3.Cross(Vector3.up, fwd); float bend = 0; for (int i = 2; i <= Mathf.Min(6, n); i++) bend += Vector3.Dot(path[i].transform.position - path[0].transform.position, right); float s = bend > 0 ? -1 : 1;
            Add(level, SalemNpc.Role.Start, path[0], path[1], fwd, new[] { 52 * s, 60 * s, 68 * s, 44 * s, 76 * s, -52 * s, -60 * s, -68 * s, 86 * s, -76 * s });
            // finish: beside the last landing, so the cat flies in past him and the victory view (from the front, through the arch) holds both;
            // the side follows the half of the screen that the result card leaves free, which swaps with the language
            fwd = Quaternion.Euler(0, path[n].headingYaw, 0) * Vector3.forward; s = Loc.Ar ? -1 : 1;
            Add(level, SalemNpc.Role.Goal, path[n], path[n - 1], fwd, new[] { 132 * s, 128 * s, 136 * s, 124 * s, 140 * s, 120 * s, 144 * s, 115 * s, 108 * s, 100 * s, 90 * s });
        }

        static void Add(Level level, SalemNpc.Role role, Platform home, Platform neighbour, Vector3 fwd, float[] angles)
        {
            Vector3 c = home.transform.position, best = c; float score = float.MinValue;
            for (float extra = 0; extra < 0.7f && score < Clearance; extra += 0.3f)
                foreach (float a in angles) { Vector3 p = c + Quaternion.Euler(0, a, 0) * fwd * (home.Radius + Gap + extra + Radius); float free = Free(level, p, home, neighbour); if (free > score) { score = free; best = p; } if (free >= Clearance) break; }
            if (score < Clearance) Debug.LogWarning($"[Salem] tight spot in level {level.def.number} {role}: {score:F2} m");
            var go = new GameObject("Salem island " + role) { layer = LevelBuilder.PlatformLayer }; go.transform.SetParent(level.transform, false); go.transform.position = best;
            var m = go.AddComponent<MeshCollider>(); m.sharedMesh = MeshKit.CylinderCollider(Radius, 0.8f); m.convex = true; m.sharedMaterial = level.PlatformMaterial; var f = go.AddComponent<Surface>(); f.kind = SurfaceKind.Grass;
            Vector3 look = role == SalemNpc.Role.Start ? c - fwd * home.Radius * 0.25f - best : Vector3.Lerp(c, neighbour.transform.position, 0.4f) - best;
            level.salemSpots.Add(new SalemSpot { role = role, position = best, radius = Radius, yaw = Mathf.Atan2(look.x, look.z) * Mathf.Rad2Deg, island = go.transform });
        }

        /// <summary>Smallest sideways gap between the island and anything on the road, including where moving platforms travel.</summary>
        public static float Free(Level level, Vector3 p, Platform home, Platform neighbour)
        {
            float free = 9; Vector3 a = home.transform.position, b = neighbour.transform.position, ab = b - a; ab.y = 0; Vector3 ap = p - a; ap.y = 0; float t = Mathf.Clamp01(Vector3.Dot(ap, ab) / ab.sqrMagnitude); free = Mathf.Min(free, (ap - ab * t).magnitude - Radius - 0.6f);
            foreach (var q in level.platforms)
            {
                if (q == home) continue; Vector3 c = q.motion != null ? q.motion.basePosition : q.transform.position, sl = q.motion != null ? q.motion.slide : Vector3.zero;
                for (int k = -2; k <= 2; k++) { Vector3 o = c + sl * (k * 0.5f), d = p - o; if (Mathf.Abs(d.y) > 7) continue; d.y = 0; float g; if (q.Round) g = d.magnitude - q.Radius; else if (q.motion != null && q.motion.spinSpeed != 0) g = d.magnitude - new Vector2(q.size.x, q.size.z).magnitude * 0.5f; else { Vector3 l = Quaternion.Inverse(Quaternion.Euler(0, q.headingYaw, 0)) * d; g = new Vector2(Mathf.Max(0, Mathf.Abs(l.x) - q.size.x * 0.5f), Mathf.Max(0, Mathf.Abs(l.z) - q.size.z * 0.5f)).magnitude; } free = Mathf.Min(free, g - Radius); }
            }
            foreach (var o in level.obstacles) if (o.kind == Obstacle.Kind.Pendulum) { Vector3 d = p - o.transform.position; d.y = 0; free = Mathf.Min(free, d.magnitude - o.length * 0.75f - o.radius - Radius); }
            return free;
        }
        static Vector3 Flat(Vector3 v) { v.y = 0; return v.normalized; }

        /// <summary>Grass, flowers and Salem himself. Visual only.</summary>
        public static void Decorate(Level level, Theme th)
        {
            var A = GameAssets.I; var std = A.Toon(); var grass = A.Toon("grass", 0.3f, 0, 0.35f, null, 0.8f); var ice = A.Toon("ice", 1.1f, 0.85f, 0.08f);
            foreach (var s in level.salemSpots)
            {
                LevelArt.Mesh(s.island, MeshKit.Island(s.radius, 200 + level.def.number * 2 + (int)s.role, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), std, Vector3.zero, Quaternion.identity, Vector3.one, "Island");
                var r = new System.Random(level.def.number * 31 + (int)s.role); for (int i = 0; i < 9; i++) { float a = s.yaw + 65 + i * 29 + (float)r.NextDouble() * 14; string f = th.flowers[i % 3]; bool cr = f == "Crystal", rock = f.StartsWith("Rock"); LevelArt.Mesh(s.island, A.Prop(f), cr ? ice : rock ? std : grass, Quaternion.Euler(0, a, 0) * new Vector3(0, -0.01f, s.radius * (0.74f + (float)r.NextDouble() * 0.12f)), Quaternion.Euler(0, a * 3, 0), Vector3.one * (cr ? 0.28f : rock ? 0.38f : 0.95f), f, cr || rock); }
                SalemNpc.Create(level, s);
            }
        }
    }
}
