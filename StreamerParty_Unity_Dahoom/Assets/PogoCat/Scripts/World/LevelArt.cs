using UnityEngine;
using UnityEngine.Rendering;

namespace PogoCat
{
    /// <summary>Dresses a level: meshes, flags, wind streaks, floating scenery. Purely visual, never adds colliders.</summary>
    public static class LevelArt
    {
        static GameAssets A => GameAssets.I;

        public static GameObject Mesh(Transform parent, Mesh mesh, Material mat, Vector3 lp, Quaternion lr, Vector3 ls, string name = "Visual", bool shadows = true)
        {
            var go = new GameObject(name); go.transform.SetParent(parent, false); go.transform.localPosition = lp; go.transform.localRotation = lr; go.transform.localScale = ls;
            go.AddComponent<MeshFilter>().sharedMesh = mesh; var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = mat;
            r.shadowCastingMode = shadows ? ShadowCastingMode.On : ShadowCastingMode.Off; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return go;
        }
        static GameObject Prop(Transform parent, string prop, Vector3 lp, float yaw, float scale, string mat = "std", bool shadows = true) =>
            Mesh(parent, A.Prop(prop), Mat(mat), lp, Quaternion.Euler(0, yaw, 0), Vector3.one * scale, prop, shadows);

        static Material Mat(string k)
        {
            switch (k)
            {
                case "leaf": return A.Toon("leaf", 0.35f, 0, 0.04f, null, 0.7f);
                case "gold": return A.Toon("gold", 0.8f, 0.75f, 0.18f);
                case "ice": return A.Toon("ice", 1.1f, 0.85f, 0.08f);
                case "cloud": return A.Toon("cloud", 0.35f, 0, 0.06f, null, 1f, 1f);
                case "glow": return A.Toon("glow", 0.3f, 0, 1.6f);
                case "cloth": return A.Toon("cloth", 0.5f, 0, 0.45f, null, 0.8f, 0, true);
                case "grass": return A.Toon("grass", 0.3f, 0, 0.35f, null, 0.8f);
                case "shiny": return A.Toon("shiny", 0.6f, 0.6f);
                default: return A.Toon();
            }
        }

        public static void Decorate(Level level, Theme th)
        {
            var rnd = new System.Random(level.def.number * 97 + 5);
            float R(float a, float b) => a + (b - a) * (float)rnd.NextDouble();
            for (int i = 0; i < level.platforms.Count; i++) Dress(level.platforms[i], th, i, rnd);
            foreach (var o in level.obstacles) Dress(o, th, rnd);
            foreach (var w in level.winds) WindFx(w, th);
            foreach (var f in level.fish)
            {
                var v = Prop(f.transform, "Fish", Vector3.zero, 0, 1.45f, "gold"); f.visual = v.transform; v.AddComponent<FishSpin>().phase = f.id * 1.7f;
                Fx.Loop(f.transform, Fx.Kind.Sparkle, Vector3.zero, 3f);
            }
            Scenery(level, th, rnd);
            SalemSpots.Decorate(level, th);
            OmarSpots.Decorate(level, th);
            DhariSpots.Decorate(level, th);
            DahoomSpots.Decorate(level, th);
        }

        static void Dress(Platform p, Theme th, int i, System.Random rnd)
        {
            float R(float a, float b) => a + (b - a) * (float)rnd.NextDouble();
            var t = p.transform; GameObject vis; bool moves = p.motion != null; float h = p.size.y;
            Color accent = moves ? th.accentMove : th.accentStone;
            switch (p.shape)
            {
                case PlatShape.Island:
                    vis = Mesh(t, MeshKit.Island(p.Radius, i * 3 + 1, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), Mat("std"), Vector3.zero, Quaternion.identity, Vector3.one);
                    int n = Mathf.RoundToInt(p.Radius * 4.2f);
                    for (int k = 0; k < n; k++)
                    {
                        float a = R(0, 360), q = p.Radius * Mathf.Sqrt(R(0.52f, 0.86f)); var pos = Quaternion.Euler(0, a, 0) * new Vector3(0, -0.01f, q);
                        string f = k % 3 == 0 ? th.flowers[2] : th.flowers[rnd.Next(2)]; bool cr = f == "Crystal", rock = f.StartsWith("Rock");
                        Prop(t, f, pos, R(0, 360), cr ? R(0.25f, 0.45f) : rock ? R(0.35f, 0.6f) : R(0.8f, 1.25f), cr ? "ice" : rock ? "std" : "grass", cr || rock);
                    }
                    if (p.start || p.goal)
                        for (int k = 0; k < 2; k++)
                        {
                            float a = p.start ? 180 + (k == 0 ? -42 : 38) : (k == 0 ? 63 : 108) * (Loc.Ar ? 1 : -1); /* the other side belongs to the three friends */ string tr = th.trees[rnd.Next(th.trees.Length)];
                            Prop(t, tr, Quaternion.Euler(0, a, 0) * new Vector3(0, -0.02f, p.Radius - 0.42f), R(0, 360), R(0.95f, 1.35f), tr == "Crystal" ? "ice" : "leaf");
                        }
                    if (!p.start && !p.goal && rnd.NextDouble() < 0.45) Prop(t, rnd.Next(2) == 0 ? "Rock1" : "Rock2", Quaternion.Euler(0, R(70, 110) * (rnd.Next(2) * 2 - 1), 0) * new Vector3(0, -0.02f, p.Radius - 0.3f), R(0, 360), R(0.6f, 0.9f));
                    break;
                case PlatShape.Mushroom:
                    vis = Prop(t, "Mushroom", Vector3.zero, R(0, 360), p.Radius, "shiny"); vis.AddComponent<BouncyCap>().surface = p.surface; break;
                case PlatShape.Box:
                {
                    bool ice = p.surface.kind == SurfaceKind.Ice, st = p.surface.kind == SurfaceKind.Stone;
                    Color top = ice ? Hex("CFEFFF") : st ? th.stone : th.deck, alt = ice ? Hex("BCE6FB") : st ? Color.Lerp(th.stone, accent, 0.16f) : th.deckAlt, side = ice ? Hex("8CC4E8") : st ? Color.Lerp(th.stone, th.rockDark, 0.35f) : th.deckSide;
                    vis = Mesh(t, MeshKit.Slab(p.size, top, alt, ice ? Hex("F4FCFF") : accent, side), Mat(ice ? "ice" : "std"), Vector3.zero, Quaternion.identity, Vector3.one); break;
                }
                default:
                {
                    var k = p.surface.kind;
                    if (k == SurfaceKind.Cookie) vis = Mesh(t, MeshKit.Cookie(p.Radius, h, Hex("F0BE7C"), Hex("C98A4B"), Hex("5A3424")), Mat("std"), Vector3.zero, Quaternion.identity, Vector3.one);
                    else if (k == SurfaceKind.Ice) vis = Mesh(t, MeshKit.Disc(p.Radius, h, Hex("CFEFFF"), Hex("F4FCFF"), Hex("8CC4E8")), Mat("ice"), Vector3.zero, Quaternion.identity, Vector3.one);
                    else if (k == SurfaceKind.Cloth) vis = Mesh(t, MeshKit.Disc(p.Radius, h, Hex("FFF4E2"), Hex("F7B733"), Hex("D98E2B"), 6), Mat("std"), Vector3.zero, Quaternion.identity, Vector3.one);
                    else vis = Mesh(t, MeshKit.Disc(p.Radius, h, k == SurfaceKind.Stone ? th.stone : th.deck, accent, k == SurfaceKind.Stone ? Color.Lerp(th.stone, th.rockDark, 0.35f) : th.deckSide, moves && p.motion.spinSpeed != 0 ? 6 : 0), Mat("std"), Vector3.zero, Quaternion.identity, Vector3.one);
                    break;
                }
            }
            if (p.crumble != null) { p.crumble.SetVisual(vis.transform); p.crumble.Broke += () => { Fx.Burst(Fx.Kind.Crumbs, p.transform.position, 26); GameEvents.RaiseSound("crumble", p.transform.position); }; }
            if (moves && p.motion.slide != Vector3.zero)
            {
                // little propellers explain why it floats
                float x = p.size.x * 0.30f, z = (p.Round ? p.size.x : p.size.z) * 0.30f;
                for (int k = 0; k < 2; k++) Propeller(t, new Vector3(k == 0 ? -x : x, -h - 0.16f, k == 0 ? -z : z), 0.42f, 620);
            }
            else if (moves) Propeller(t, new Vector3(0, -h - 0.22f, 0), 0.7f, 420);
            if (p.body != null && !p.body.isKinematic)
            {
                // gimbal foot that stays put while the plate tips
                var foot = Prop(t.parent, "Balloon", t.position + Vector3.down * 2.62f, R(0, 360), 1.55f, "std"); foot.name = "Tilt balloon";
                foot.transform.SetParent(t.parent, true);
            }
            if (p.checkpoint && !p.start)
            {
                Vector3 lp = Quaternion.Euler(0, 78, 0) * new Vector3(0, 0, p.Radius - 0.28f);
                Prop(t, "FlagPole", lp, 0, 1f); var flag = Prop(t, "Flag", lp + Vector3.up * 1.92f, -25, 1f, "cloth");
                var cf = flag.AddComponent<CheckpointFlag>(); cf.platform = p; cf.on = th.uiAccent;
            }
            if (p.goal)
            {
                var g = new GameObject("Goal gate"); g.transform.SetParent(t, false); g.transform.localRotation = Quaternion.identity;
                Prop(g.transform, "GoalArch", new Vector3(0, 0, 0.9f), 0, 1.15f, "shiny"); var bell = Prop(g.transform, "GoalBell", new Vector3(0, 2.92f, 0.9f), 0, 1.15f, "gold"); bell.AddComponent<BellSwing>();
                Prop(g.transform, "GoalCushion", new Vector3(0, 0.02f, 0), 0, 1.15f, "std"); Fx.Loop(g.transform, Fx.Kind.Sparkle, new Vector3(0, 2.4f, 0.9f), 8f, 1.2f);
            }
        }

        static void Propeller(Transform t, Vector3 lp, float s, float speed)
        {
            var go = Mesh(t, A.Prop("Fan"), Mat("std"), lp, Quaternion.Euler(90, 0, 0), Vector3.one * s, "Propeller"); go.AddComponent<Spinner>().speed = speed;
        }

        static void Dress(Obstacle o, Theme th, System.Random rnd)
        {
            var t = o.transform;
            switch (o.kind)
            {
                case Obstacle.Kind.Pendulum:
                    Prop(t, "Yarn", new Vector3(0, -o.length, 0), 40, o.radius, "std");
                    var rope = Mesh(t, MeshKit.StripedBar(o.length - o.radius * 0.8f, 0.035f, Hex("C3A6FF"), Hex("8E6BE0")), Mat("std"), new Vector3(0, -(o.length - o.radius * 0.8f) * 0.5f, 0), Quaternion.Euler(0, 0, 90), Vector3.one, "Rope");
                    Prop(t.parent, "Cloud4", t.position + Vector3.up * 0.25f, t.eulerAngles.y + 90, 0.85f, "cloud", false); break;
                case Obstacle.Kind.Sweeper:
                    Mesh(t, MeshKit.StripedBar(o.length, o.radius, Hex("FF6B6B"), Hex("FFF6E8")), Mat("shiny"), Vector3.zero, Quaternion.identity, Vector3.one, "Bar");
                    Mesh(t, MeshKit.Disc(0.34f, 0.42f, Hex("FFD35C"), Hex("FF6B6B"), Hex("D98E2B")), Mat("shiny"), new Vector3(0, 0.16f, 0), Quaternion.identity, Vector3.one, "Hub"); break;
                case Obstacle.Kind.Foam:
                    string[] c = { "FF8FA3", "8FD3F4", "FFD98A", "B9E3A4", "C9B6FF" }; Color k = Hex(c[rnd.Next(c.Length)]);
                    Mesh(t, MeshKit.Slab(Vector3.one * o.length, k, k, Color.Lerp(k, Color.white, 0.35f), Color.Lerp(k, Color.white, 0.12f), 9), Mat("std"), new Vector3(0, o.length * 0.5f, 0), Quaternion.identity, Vector3.one, "Foam"); break;
            }
        }

        static void WindFx(WindZoneVolume w, Theme th)
        {
            var ps = Fx.WindStreaks(w); ps.gameObject.AddComponent<WindPulse>().zone = w;
            // a big fan at the source
            Vector3 dir = w.wind.normalized; float reach = Mathf.Abs(Vector3.Dot(w.transform.InverseTransformDirection(dir), w.size)) * 0.5f;
            Vector3 pos = w.transform.position - dir * (reach + 0.4f);
            if (Mathf.Abs(dir.y) > 0.5f) pos = w.transform.position + Vector3.down * (w.size.y * 0.5f);
            else { bool near = false; foreach (var p in w.GetComponentInParent<Level>().path) if (Vector3.Distance(p.transform.position, pos) < p.size.magnitude * 0.5f + 2.6f && Mathf.Abs(Vector3.Dot(p.transform.position - w.transform.position, dir)) > 1) near = true; if (near) pos += Vector3.down * 3.1f; }
            var fan = Mesh(w.transform.parent, A.Prop("Fan"), Mat("std"), pos, Quaternion.LookRotation(dir, Mathf.Abs(dir.y) > 0.5f ? Vector3.forward : Vector3.up), Vector3.one * 1.7f, "Wind fan");
            var s = fan.AddComponent<Spinner>(); s.speed = 520; s.zone = w;
            Mesh(w.transform.parent, A.Prop("Cloud4"), Mat("cloud"), pos - dir * 0.5f + Vector3.down * 0.3f, Quaternion.LookRotation(Vector3.Cross(Vector3.up, dir).sqrMagnitude > 0.1f ? dir : Vector3.forward) * Quaternion.Euler(0, 0, 0), Vector3.one * 0.95f, "Fan cloud", false);
        }

        static void Scenery(Level level, Theme th, System.Random rnd)
        {
            float R(float a, float b) => a + (b - a) * (float)rnd.NextDouble();
            var b = new Bounds(level.path[0].transform.position, Vector3.zero); foreach (var p in level.path) b.Encapsulate(p.transform.position);
            var root = new GameObject("Scenery").transform; root.SetParent(level.transform, false);
            bool Clear(Vector3 p, float r) { foreach (var q in level.path) { Vector3 d = q.transform.position - p; d.y *= 0.5f; if (d.magnitude < r + q.size.x * 0.5f) return false; } return true; }
            string[] clouds = { "Cloud1", "Cloud2", "Cloud3", "Cloud4" };
            int made = 0;
            for (int i = 0; i < 160 && made < 46; i++)
            {
                Vector3 p = new Vector3(R(b.min.x - 48, b.max.x + 48), R(b.min.y - 14, b.max.y + 9), R(b.min.z - 40, b.max.z + 48)); float s = R(1.3f, 4.2f);
                if (!Clear(p, 7 + s * 2.4f)) continue;
                var c = Prop(root, clouds[rnd.Next(4)], p, R(0, 360), s, "cloud", false); c.AddComponent<Drifter>().speed = R(0.12f, 0.45f); made++;
            }
            made = 0;
            for (int i = 0; i < 120 && made < 11; i++)
            {
                Vector3 p = new Vector3(R(b.min.x - 34, b.max.x + 34), R(b.min.y - 9, b.max.y + 3), R(b.min.z - 24, b.max.z + 34)); float r = R(1.6f, 3.6f); if (!Clear(p, 8 + r)) continue;
                var isl = Mesh(root, MeshKit.Island(r, 50 + i, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), Mat("std"), p, Quaternion.Euler(0, R(0, 360), 0), Vector3.one, "Far island"); int k = rnd.Next(1, 4);
                for (int j = 0; j < k; j++) { string tr = th.trees[rnd.Next(th.trees.Length)]; Prop(isl.transform, tr, Quaternion.Euler(0, j * 125 + R(0, 60), 0) * new Vector3(0, 0, r * R(0.25f, 0.6f)), R(0, 360), R(0.9f, 1.7f), tr == "Crystal" ? "ice" : tr == "Lantern" ? "glow" : "leaf"); }
                isl.AddComponent<Bobber>().phase = R(0, 9); made++;
            }
            for (int i = 0; i < 4; i++)
            {
                Vector3 p = new Vector3(R(b.min.x - 40, b.max.x + 40), R(b.max.y + 2, b.max.y + 14), R(b.min.z - 10, b.max.z + 45)); if (!Clear(p, 14)) continue;
                var bl = Prop(root, "Balloon", p, R(0, 360), R(1.8f, 3f)); bl.AddComponent<Bobber>().phase = R(0, 9);
            }
        }

        static Color Hex(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c; }
    }

    // ---- tiny visual behaviours -------------------------------------------------------------------------------------
    public class Spinner : MonoBehaviour
    {
        public float speed; public WindZoneVolume zone; float v = 1;
        void Update() { if (zone != null) v = Mathf.MoveTowards(v, 0.12f + zone.CurrentStrength, Time.deltaTime * 1.5f); transform.Rotate(0, 0, speed * v * Time.deltaTime, Space.Self); }
    }
    public class FishSpin : MonoBehaviour
    {
        public float phase; void Update() { float t = Time.time + phase; transform.localRotation = Quaternion.Euler(0, t * 95, Mathf.Sin(t * 2.2f) * 9); transform.localPosition = Vector3.up * Mathf.Sin(t * 1.9f) * 0.11f; }
    }
    public class Bobber : MonoBehaviour { public float phase; Vector3 b; void Start() => b = transform.localPosition; void Update() => transform.localPosition = b + Vector3.up * Mathf.Sin(Time.time * 0.45f + phase) * 0.45f; }
    public class Drifter : MonoBehaviour { public float speed; Vector3 b; float x; void Start() { b = transform.localPosition; x = Random.value * 20; } void Update() { x += speed * Time.deltaTime; transform.localPosition = b + Vector3.right * (Mathf.PingPong(x, 20) - 10); } }
    public class BellSwing : MonoBehaviour
    {
        float amp = 3; public static BellSwing Last; void OnEnable() => Last = this; public void Ring() => amp = 34;
        void Update() { amp = Mathf.Lerp(amp, 3, Time.deltaTime * 0.5f); transform.localRotation = Quaternion.Euler(Mathf.Sin(Time.time * 5.2f) * amp, 0, 0); }
    }
    public class BouncyCap : MonoBehaviour
    {
        public Surface surface; float x, v; Vector3 s0; void Start() { s0 = transform.localScale; surface.Landed += (p, i) => v -= 5.5f; }
        void Update() { float dt = Mathf.Min(Time.deltaTime, 0.02f); v += (-240 * x - 9 * v) * dt; x += v * dt; transform.localScale = new Vector3(s0.x * (1 - x * 0.45f), s0.y * (1 + x), s0.z * (1 - x * 0.45f)); }
    }
    public class CheckpointFlag : MonoBehaviour
    {
        public Platform platform; public Color on; float k, wave; MaterialPropertyBlock b; MeshRenderer r; Vector3 up;
        static readonly int ColorId = Shader.PropertyToID("_Color");
        void Start() { r = GetComponent<MeshRenderer>(); b = new MaterialPropertyBlock(); up = transform.localPosition; }
        void Update()
        {
            var l = platform.GetComponentInParent<Level>(); bool active = l != null && l.CheckpointIndex >= platform.index; k = Mathf.MoveTowards(k, active ? 1 : 0, Time.deltaTime * 1.6f);
            float e = 1 - Mathf.Pow(1 - k, 3); transform.localPosition = up + Vector3.down * (1 - e) * 1.05f; transform.localRotation = Quaternion.Euler(Mathf.Sin(Time.time * 3.1f) * 4 * e, -25 + Mathf.Sin(Time.time * 2.3f) * 12 * e, Mathf.Lerp(-12, 0, e));
            b.SetColor(ColorId, Color.Lerp(new Color(0.90f, 0.93f, 1f), on, e)); r.SetPropertyBlock(b);
        }
    }
    public class WindPulse : MonoBehaviour
    {
        public WindZoneVolume zone; ParticleSystem ps; float rate; void Start() { ps = GetComponent<ParticleSystem>(); rate = ps.emission.rateOverTime.constant; }
        void Update() { var e = ps.emission; e.rateOverTime = rate * zone.CurrentStrength; }
    }
    /// <summary>Loose coupling between scenery and the audio system.</summary>
    public static class GameEvents { public static event System.Action<string, Vector3> Sound; public static void RaiseSound(string n, Vector3 p) => Sound?.Invoke(n, p); }
}
