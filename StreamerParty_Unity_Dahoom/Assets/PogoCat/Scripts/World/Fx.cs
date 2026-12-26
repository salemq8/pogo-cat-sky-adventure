using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>All particle effects, built in code and pooled.</summary>
    public static class Fx
    {
        public enum Kind { Dust, Stars, Confetti, Sparkle, Crumbs, FishPop, Poof, Skid, Petals, Snow, Fireflies, Leaves, Pollen, Gold, Splash, Sand }
        static readonly Dictionary<Kind, ParticleSystem> pool = new Dictionary<Kind, ParticleSystem>();
        static Transform root;

        static Color C(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c; }
        internal static ParticleSystem.MinMaxGradient Mix(params string[] h)
        {
            var g = new Gradient(); var k = new GradientColorKey[h.Length]; for (int i = 0; i < h.Length; i++) k[i] = new GradientColorKey(C(h[i]), h.Length == 1 ? 0 : i / (h.Length - 1f));
            g.SetKeys(k, new[] { new GradientAlphaKey(1, 0), new GradientAlphaKey(1, 1) }); return new ParticleSystem.MinMaxGradient(g) { mode = ParticleSystemGradientMode.RandomColor };
        }

        internal static ParticleSystem Make(string name, Transform parent, Material mat, float life0, float life1, float speed0, float speed1, float size0, float size1, float gravity, ParticleSystem.MinMaxGradient color, int max = 400)
        {
            var go = new GameObject("Fx " + name); go.transform.SetParent(parent, false); var ps = go.AddComponent<ParticleSystem>(); ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var m = ps.main; m.playOnAwake = false; m.startLifetime = new ParticleSystem.MinMaxCurve(life0, life1); m.startSpeed = new ParticleSystem.MinMaxCurve(speed0, speed1); m.startSize = new ParticleSystem.MinMaxCurve(size0, size1);
            m.gravityModifier = gravity; m.startColor = color; m.simulationSpace = ParticleSystemSimulationSpace.World; m.maxParticles = max; m.startRotation = new ParticleSystem.MinMaxCurve(0, 6.28f);
            var e = ps.emission; e.rateOverTime = 0; var r = go.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var s = ps.sizeOverLifetime; s.enabled = true; s.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.EaseInOut(0, 1, 1, 0)); return ps;
        }

        static ParticleSystem Get(Kind k)
        {
            if (pool.TryGetValue(k, out var ps) && ps != null) return ps;
            if (root == null) { root = new GameObject("Fx pool").transform; Object.DontDestroyOnLoad(root.gameObject); }
            var A = GameAssets.I; ParticleSystem.ShapeModule sh;
            switch (k)
            {
                case Kind.Dust: ps = Make("Dust", root, A.Particle("puff", 4), 0.35f, 0.65f, 1.2f, 2.6f, 0.10f, 0.26f, 0.05f, Mix("FFFFFF", "FFF3DE")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Circle; sh.radius = 0.1f; sh.rotation = new Vector3(-90, 0, 0); break;
                case Kind.Poof: ps = Make("Poof", root, A.Particle("puff", 4), 0.4f, 0.8f, 1.5f, 3.4f, 0.25f, 0.6f, -0.05f, Mix("FFFFFF", "E9F3FF")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Sphere; sh.radius = 0.35f; break;
                case Kind.Stars: ps = Make("Stars", root, A.Particle("star", 2), 0.5f, 0.9f, 2.5f, 4.5f, 0.14f, 0.30f, 0.7f, Mix("FFD35C", "FFF6C8", "FF9DB8")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = 62; sh.radius = 0.15f; sh.rotation = new Vector3(-90, 0, 0); break;
                case Kind.Gold: ps = Make("Gold", root, A.Particle("star", 2), 1.0f, 1.9f, 0.7f, 1.8f, 0.10f, 0.25f, 0.06f, Mix("FFD24A", "FFF0A8", "F7A823")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Sphere; sh.radius = 0.55f; break;
                case Kind.FishPop: ps = Make("FishPop", root, A.Particle("star", 2), 0.5f, 0.9f, 1.8f, 4f, 0.12f, 0.28f, 0.2f, Mix("FFE27A", "FFFFFF", "F39A2B")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Sphere; sh.radius = 0.2f; break;
                case Kind.Crumbs: ps = Make("Crumbs", root, A.Particle("puff", 4), 0.6f, 1.1f, 0.8f, 2.4f, 0.07f, 0.2f, 1f, Mix("F0BE7C", "C98A4B", "5A3424")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Circle; sh.radius = 1.1f; sh.rotation = new Vector3(-90, 0, 0); break;
                case Kind.Splash: ps = Make("Splash", root, A.Particle("puff", 4), 0.6f, 1.25f, 4, 9.5f, 0.12f, 0.42f, 1.7f, Mix("FFFFFF", "BFEFFF", "7FD8F0")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = 26; sh.radius = 0.7f; sh.rotation = new Vector3(-90, 0, 0); break;
                case Kind.Sand: ps = Make("Sand puff", root, A.Particle("puff", 4), 0.7f, 1.4f, 2, 6, 0.25f, 0.8f, 0.7f, Mix("F2CE92", "D9A566", "FFE6B8")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = 40; sh.radius = 0.7f; sh.rotation = new Vector3(-90, 0, 0); break;
                case Kind.Skid: ps = Make("Skid", root, A.Particle("puff", 4), 0.25f, 0.45f, 0.4f, 1.2f, 0.06f, 0.14f, 0.4f, Mix("FFFFFF", "D7F1FF")); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Sphere; sh.radius = 0.05f; break;
                case Kind.Confetti:
                    ps = Make("Confetti", root, A.Particle("confetti", 5), 2.2f, 3.8f, 6, 11, 0.10f, 0.20f, 0.55f, Mix("FF6B6B", "FFD35C", "4FC1C9", "8E6BE0", "7CCB7A"), 900); sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = 34; sh.radius = 0.4f; sh.rotation = new Vector3(-90, 0, 0);
                    var l = ps.limitVelocityOverLifetime; l.enabled = true; l.limit = 1.6f; l.dampen = 0.09f; var ro = ps.rotationOverLifetime; ro.enabled = true; ro.z = new ParticleSystem.MinMaxCurve(-6, 6); break;
                default: ps = Make(k.ToString(), root, A.Particle("star", 2), 0.8f, 1.4f, 0.05f, 0.25f, 0.06f, 0.16f, -0.02f, Mix("FFF6C8", "FFFFFF")); break;
            }
            pool[k] = ps; return ps;
        }

        public static void Burst(Kind k, Vector3 p, int n, Vector3? normal = null)
        {
            if (GameAssets.I == null || GameAssets.I.particle == null || !Application.isPlaying) return;
            var ps = Get(k); ps.transform.SetPositionAndRotation(p, normal.HasValue ? Quaternion.FromToRotation(Vector3.up, normal.Value) : Quaternion.identity); ps.Emit(n);
        }

        public static void Loop(Transform parent, Kind k, Vector3 lp, float rate, float radius = 0.45f)
        {
            var A = GameAssets.I; var ps = Make("Sparkle", parent, A.Particle("star", 2), 0.8f, 1.4f, 0.05f, 0.25f, 0.05f, 0.14f, -0.02f, Mix("FFF6C8", "FFFFFF"), 40); ps.transform.localPosition = lp;
            var s = ps.shape; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = radius; var e = ps.emission; e.rateOverTime = rate; ps.Play();
        }

        /// <summary>Weather that follows the camera: petals, snow, fireflies, leaves or pollen.</summary>
        public static ParticleSystem Ambient(World w, Transform cam)
        {
            var A = GameAssets.I; ParticleSystem ps; Vector3 vel;
            switch (w)
            {
                case World.Blossom: ps = Make("Petals", cam, A.Particle("petal", 5), 5, 8, 0, 0.2f, 0.07f, 0.15f, 0.02f, Mix("FFB9CF", "FF8FB0", "FFFFFF")); vel = new Vector3(1.3f, -0.7f, 0.2f); break;
                case World.Frost: ps = Make("Snow", cam, A.Particle("snow", 4), 5, 8, 0, 0.1f, 0.04f, 0.11f, 0.02f, Mix("FFFFFF")); vel = new Vector3(0.4f, -1.1f, 0.1f); break;
                case World.Night: ps = Make("Fireflies", cam, A.Particle("glowdot", 0, true), 3, 6, 0.05f, 0.4f, 0.06f, 0.16f, 0, Mix("FFE9A0", "A0FFE9")); vel = new Vector3(0.1f, 0.12f, 0); break;
                case World.Sunset: ps = Make("Leaves", cam, A.Particle("petal", 5), 5, 8, 0, 0.2f, 0.08f, 0.16f, 0.02f, Mix("FF9B54", "FFC766", "E0643A")); vel = new Vector3(0.9f, -0.6f, 0); break;
                case World.Riyadh: ps = Make("Blown sand", cam, A.Particle("glowdot2", 0), 2.5f, 4.5f, 0, 0.3f, 0.03f, 0.10f, 0, Mix("FFE3AE", "F2C27E", "FFF4D8")); vel = new Vector3(4.2f, 0.15f, 0.6f); break;
                case World.Doha: case World.Jeddah: ps = Make("Lights", cam, A.Particle("glowdot", 0, true), 3, 6, 0.05f, 0.4f, 0.03f, 0.09f, 0, Mix("FFD9A0", "FFB0D8")); vel = new Vector3(0.3f, 0.10f, 0); break;
                default: ps = Make("Pollen", cam, A.Particle("glowdot2", 0), 4, 7, 0, 0.15f, 0.03f, 0.09f, 0, Mix("FFFFFF", "FFF6C8")); vel = new Vector3(0.35f, 0.08f, 0); break;
            }
            var s = ps.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(26, 14, 22); s.position = new Vector3(0, 3, 12); var e = ps.emission; e.rateOverTime = 24; var m = ps.main; m.prewarm = false; m.loop = true;
            var v = ps.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.World; v.x = vel.x; v.y = vel.y; v.z = vel.z; var ro = ps.rotationOverLifetime; ro.enabled = true; ro.z = 1.5f;
            var sz = ps.sizeOverLifetime; sz.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, 0), new Keyframe(0.15f, 1), new Keyframe(0.85f, 1), new Keyframe(1, 0))); ps.Play(); return ps;
        }

        public static ParticleSystem WindStreaks(WindZoneVolume w)
        {
            var A = GameAssets.I; Vector3 dir = w.wind.normalized; float reach = Mathf.Abs(Vector3.Dot(w.transform.InverseTransformDirection(dir), w.size)); float sp = Mathf.Max(5, w.wind.magnitude * 1.1f);
            var ps = Make("Wind", w.transform, A.Particle("streak", 3), reach / sp * 0.8f, reach / sp, sp * 0.9f, sp * 1.15f, 0.05f, 0.10f, 0, Mix("FFFFFF"), 300);
            ps.transform.rotation = Quaternion.LookRotation(dir); Vector3 lx = ps.transform.right, ly = ps.transform.up;
            float ex = Extent(w, lx), ey = Extent(w, ly); ps.transform.position = w.transform.position - dir * reach * 0.5f;
            var s = ps.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(ex * 0.95f, ey * 0.95f, 0.1f); var e = ps.emission; e.rateOverTime = Mathf.Clamp(ex * ey * 0.8f, 12, 60);
            var r = ps.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 14; r.velocityScale = 0; var m = ps.main; m.startRotation = 0; m.startColor = new Color(1, 1, 1, 0.6f); m.loop = true;
            var sz = ps.sizeOverLifetime; sz.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, 0), new Keyframe(0.3f, 1), new Keyframe(0.7f, 1), new Keyframe(1, 0))); ps.Play(); return ps;
        }
        static float Extent(WindZoneVolume w, Vector3 d) { Vector3 l = w.transform.InverseTransformDirection(d); return Mathf.Abs(l.x) * w.size.x + Mathf.Abs(l.y) * w.size.y + Mathf.Abs(l.z) * w.size.z; }
    }
}
