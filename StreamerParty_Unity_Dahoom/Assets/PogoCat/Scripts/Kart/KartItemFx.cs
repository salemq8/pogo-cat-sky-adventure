using System;
using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Everything the items look like during a race: the one being carried behind the car, how it is used, what flies, what lies on the road, and what it does to whoever is hit.
    /// Only looks at the race, never changes it.
    /// </summary>
    public class KartItemFx : MonoBehaviour
    {
        class CarFx
        {
            public KartVisual v; public KartShield shield; public Transform held, wrap, magnet, spring, whirl, balloon, ropes; public Transform[] dates; public KartItem holding; public float heldFor, wrapFor = -1, magnetOn, springOn, whirlFor = -1, balloonFor, dizzy, was; public bool away; public ParticleSystem stars, sand, steam; public Vector3 heldAt; public bool heldSet;
            /// <summary>1 for the usual cars, more for a longer one: what goes round it or hangs behind it needs that much more room.</summary>
            public float Room => Mathf.Max(1, (v.who.car.front.z + 0.5f) / 1.16f);
            /// <summary>A place measured from the driver as he sits in most cars, moved along with the cabin of this one.</summary>
            public Vector3 Seat(float x, float y, float z) => v.transform.TransformPoint(new Vector3(x, y, z) + v.who.car.Cabin);
        }
        /// <summary>A short animation that runs by itself: t goes from 0 to 1.</summary>
        class Act { public float age, life; public Action<float, float> step; public Action end; }
        KartRace race; KartWorld W => race.world; readonly List<CarFx> cars = new List<CarFx>(); readonly List<Act> acts = new List<Act>(); static GameAssets A => GameAssets.I; float time;
        readonly List<Transform> balls = new List<Transform>(), glasses = new List<Transform>(), puddles = new List<Transform>(), falcons = new List<Transform>(), marks = new List<Transform>(), cones = new List<Transform>(); readonly List<LineRenderer> arcs = new List<LineRenderer>(), threads = new List<LineRenderer>(); ParticleSystem chips, sparks, drops, feathers, steam;
        static Color H(string h) => UIKit.H(h);

        public static KartItemFx Create(KartRace r) { var g = new GameObject("Item effects"); g.transform.SetParent(r.transform, false); var f = g.AddComponent<KartItemFx>(); f.race = r; f.Build(); return f; }
        void Build()
        {
            foreach (var v in race.cars)
            {
                var c = new CarFx { v = v }; c.shield = KartShield.Create(v.transform, c.Room); c.stars = Fx.Make("Dizzy", v.transform, A.Particle("star", 2), 0.30f, 0.45f, 0, 0.1f, 0.13f, 0.24f, 0, Fx.Mix("FFD35C", "FFF6C8", "FF9DB8"), 60); c.stars.Play(); c.sand = Fx.Make("Sand", v.transform, A.Particle("kart smoke", 0), 0.35f, 0.8f, 0.6f, 2.2f, 0.35f, 0.9f, -0.02f, new ParticleSystem.MinMaxGradient(new Color(0.90f, 0.72f, 0.43f, 0.55f), new Color(0.97f, 0.86f, 0.62f, 0.4f)), 120); c.sand.transform.localPosition = new Vector3(0, 0.7f, 0); { var s = c.sand.shape; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = 0.85f; } c.sand.Play(); cars.Add(c);
            }
            chips = Fx.Make("Chips", transform, A.Toon("kart box", 0.7f, 0.6f, 0.25f), 0.6f, 1.1f, 2.5f, 6f, 0.5f, 1.1f, 1.5f, Fx.Mix("FFF0B8", "FF9A5C", "FFC63D"), 300); Meshy(chips, Chip()); { var s = chips.shape; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = 0.35f; }
            sparks = Fx.Make("Metal sparks", transform, A.Particle("kart fire", 0, true), 0.12f, 0.34f, 3, 8.5f, 0.035f, 0.075f, 1.1f, Fx.Mix("FFF6C8", "FFC24A", "FF8A3D"), 400); { var s = sparks.shape; s.shapeType = ParticleSystemShapeType.Cone; s.angle = 38; s.radius = 0.05f; var r = sparks.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 2.2f; r.velocityScale = 0.05f; var m = sparks.main; m.startRotation = 0; }
            drops = Fx.Make("Karak drops", transform, A.Particle("puff", 4), 0.35f, 0.7f, 1.5f, 4.2f, 0.06f, 0.17f, 1.3f, Fx.Mix("C27C3C", "E8B47A", "8E4A1C"), 200); { var s = drops.shape; s.shapeType = ParticleSystemShapeType.Cone; s.angle = 48; s.radius = 0.25f; s.rotation = new Vector3(-90, 0, 0); }
            feathers = Fx.Make("Feathers", transform, A.Particle("petal", 5), 0.8f, 1.6f, 1, 3, 0.09f, 0.20f, 0.15f, Fx.Mix("7A5236", "4B3022", "FBEBD0"), 120); { var s = feathers.shape; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = 0.3f; var ro = feathers.rotationOverLifetime; ro.enabled = true; ro.z = new ParticleSystem.MinMaxCurve(-4, 4); var l = feathers.limitVelocityOverLifetime; l.enabled = true; l.limit = 0.6f; l.dampen = 0.12f; }
            steam = Fx.Make("Steam", transform, A.Particle("kart smoke", 0), 0.7f, 1.3f, 0.2f, 0.5f, 0.25f, 0.5f, -0.07f, new Color(1, 1, 1, 0.35f), 120);
            foreach (var c in W.cones) cones.Add(LevelArt.Mesh(transform, A.Prop(c.kind == 0 ? "Loose_Cone" : c.kind == 1 ? "Loose_Barrel" : "Loose_Tyre"), A.Toon(), c.pos, c.rot, Vector3.one, "Loose thing").transform);
        }
        static void Meshy(ParticleSystem p, Mesh m) { var r = p.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Mesh; r.mesh = m; r.enableGPUInstancing = false; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On; r.alignment = ParticleSystemRenderSpace.World; var mm = p.main; mm.startRotation3D = true; var full = new ParticleSystem.MinMaxCurve(0, 6.28f); mm.startRotationX = mm.startRotationY = mm.startRotationZ = full; var ro = p.rotationOverLifetime; ro.enabled = true; ro.separateAxes = true; ro.x = ro.y = ro.z = new ParticleSystem.MinMaxCurve(-9, 9); }
        static Mesh chip; static Mesh Chip()
        {
            if (chip != null) return chip; var b = new MeshKit.B(); var p = new[] { new Vector3(0, 0, 0.15f), new Vector3(0.14f, 0, -0.08f), new Vector3(-0.12f, 0, -0.10f) }; Vector3 u = Vector3.up * 0.045f; Color w = Color.white; b.Flat(p[0] + u, p[1] + u, p[2] + u, p[2] + u, Vector3.up, w); b.Flat(p[0] - u, p[1] - u, p[2] - u, p[2] - u, Vector3.down, w); for (int i = 0; i < 3; i++) { Vector3 q = p[i], r = p[(i + 1) % 3]; b.Flat(q - u, r - u, r + u, q + u, Vector3.Cross(r - q, Vector3.up) * -1, w * 0.9f); } chip = b.Done("Chip"); return chip;
        }

        // ---- the models -----------------------------------------------------------------------------------------------------------
        static Transform M(Transform p, string n, Vector3 at, float k, Material m = null) => LevelArt.Mesh(p, A.Prop(n), m != null ? m : A.Toon("item", 0.55f, 0.55f, 0.10f), at, Quaternion.identity, Vector3.one * k, n).transform;
        /// <summary>One item as a thing you can hold, about 60 cm big.</summary>
        public static Transform Model(KartItem i, Transform parent)
        {
            var g = new GameObject("Item " + i).transform; g.SetParent(parent, false); switch (i)
            {
                case KartItem.Tuna: M(g, "Item_Tuna", Vector3.zero, 1.0f); break; case KartItem.Yarn: M(g, "Yarn", Vector3.zero, 0.30f, A.Toon()); break; case KartItem.Bubble: M(g, "Item_Shield", Vector3.zero, 0.95f); break; case KartItem.Dates: M(g, "Item_Date", Vector3.zero, 1.1f); break;
                case KartItem.Karak: M(g, "Item_Karak", Vector3.zero, 1.0f); break; case KartItem.Falcon: { M(g, "Item_Falcon", Vector3.zero, 1, A.Toon("feather", 0.5f, 0.1f, 0.06f)); foreach (int s in new[] { -1, 1 }) M(g, s < 0 ? "Item_WingL" : "Item_WingR", new Vector3(s * 0.09f, 0.07f, 0.05f), 1, A.Toon("wing", 0.5f, 0.1f, 0.06f, null, 0.45f, 0, true)); break; }
                case KartItem.Magnet: M(g, "Item_Magnet", Vector3.zero, 1.0f); break; case KartItem.Horn: M(g, "Item_Horn", Vector3.zero, 0.95f); break; case KartItem.Dust: M(g, "Item_Dust", Vector3.zero, 1.0f); break; case KartItem.Pogo: M(g, "Item_Pogo", Vector3.zero, 0.95f); break;
            }
            return g;
        }
        static void Flap(Transform bird, float t, float strength) { float f = Mathf.Sin(t) * 38 * strength + 8; bird.GetChild(1).localRotation = Quaternion.Euler(0, 0, -f); bird.GetChild(2).localRotation = Quaternion.Euler(0, 0, f); }

        void Run(float life, Action<float, float> step, Action end = null) => acts.Add(new Act { life = life, step = step, end = end });
        static float Pop(float t) { t = Mathf.Clamp01(t); return 1 + 2.7f * Mathf.Pow(t - 1, 3) + 1.7f * Mathf.Pow(t - 1, 2); }
        /// <summary>A ring of light that spreads over the ground or stands in the air.</summary>
        void Ring(Vector3 p, Quaternion r, Color c, float from, float to, float life, float thick = 0.16f)
        {
            var m = new Material(A.Particle("kart ring", 1, true)) { hideFlags = HideFlags.DontSave }; m.SetFloat("_Thickness", thick); var o = LevelArt.Mesh(transform, KartShield.FlatQuad(), m, p, r, Vector3.one, "Ring", false); Run(life, (t, dt) => { float k = 1 - (1 - t) * (1 - t) * (1 - t); o.transform.localScale = Vector3.one * Mathf.Lerp(from, to, k); c.a = (1 - t) * (1 - t); m.SetColor("_Color", c); }, () => { Destroy(o); Destroy(m); });
        }
        /// <summary>The item jumps up over the car, turns once, then does its thing.</summary>
        void ShowOver(CarFx c, KartItem i, float up, float life, Action<Vector3> end = null) { var g = Model(i, transform); var car = c.v.transform; Run(life, (t, dt) => { float k = Pop(t * 2.4f), gone = Mathf.Clamp01((t - 0.72f) / 0.28f); g.position = c.Seat(0, 0.9f + up * Mathf.Sin(Mathf.Min(1, t * 1.5f) * Mathf.PI * 0.5f), -0.05f); g.rotation = car.rotation * Quaternion.Euler(0, 180 + 540 * (1 - (1 - t) * (1 - t)), 0); g.localScale = new Vector3(1 + gone * 0.6f, 1 - gone, 1 + gone * 0.6f) * k * 1.15f; }, () => { end?.Invoke(g.position); Destroy(g.gameObject); }); }

        // ---- what happened ----------------------------------------------------------------------------------------------------------
        public void On(Kart k, KartEvent e, float v)
        {
            if (k == null) return; var c = cars.Find(x => x.v.kart == k); Transform car = c.v.transform; switch (e)
            {
                case KartEvent.Box: { Vector3 p = W.boxes[(int)v].p; chips.transform.position = p; var m = chips.inheritVelocity; m.enabled = false; chips.Emit(14); Ring(p, Quaternion.LookRotation(k.Nose) * Quaternion.Euler(90, 0, 0), new Color(1, 0.8f, 0.4f), 0.3f, 1.5f, 0.35f); break; }
                case KartEvent.Item: c.heldFor = 0; break;
                case KartEvent.Use: Used(c, (KartItem)(int)v); break;
                case KartEvent.ShieldPop: { Vector3 from = k.hitFrom != null ? k.hitFrom.pos - k.pos : -k.Nose; c.shield.Break(from); Ring(k.pos + Vector3.up * 0.1f, Quaternion.identity, new Color(0.4f, 0.85f, 1), 1, 4.2f, 0.5f); break; }
                case KartEvent.Bump: if (k.shield > 0 && k.contact.way != Vector3.zero) c.shield.Touch(-k.contact.way); if (v > 2.2f) { Sparks(k.contact.at, k.contact.way + Vector3.up * 0.5f, (int)Mathf.Min(26, v * 3)); if (v > 5) Ring(k.contact.at, Quaternion.LookRotation(Vector3.up, k.contact.way) * Quaternion.Euler(90, 0, 0), new Color(1, 0.9f, 0.6f), 0.2f, 1.1f, 0.22f); } break;
                case KartEvent.Wall: if (k.shield > 0) c.shield.Touch(-k.contact.way); Sparks(k.contact.at, k.contact.way * 0.6f - k.Forward * 0.8f + Vector3.up * 0.3f, (int)Mathf.Min(20, v * 2.5f)); break;
                case KartEvent.Hit:
                    if (k.hitBy == KartItem.Yarn) { c.wrapFor = 0; Ring(k.pos + Vector3.up * 0.6f, Quaternion.identity, H("8E7BFF"), 0.5f, 2.6f, 0.4f); }
                    else if (k.hitBy == KartItem.Karak) { drops.transform.position = k.pos + Vector3.up * 0.1f; drops.Emit(40); }
                    else if (k.hitBy == KartItem.Falcon) { feathers.transform.position = k.pos + Vector3.up; feathers.Emit(22); Ring(k.pos + Vector3.up * 0.1f, Quaternion.identity, H("FFD98A"), 0.5f, 3.2f, 0.45f); } break;
                case KartEvent.Swoop: { var g = LevelArt.Mesh(transform, KartShield.FlatQuad(), A.Particle("bird mark", 1, false, new Color(1, 0.25f, 0.2f, 0.85f)), Vector3.zero, Quaternion.identity, Vector3.one, "Falcon mark", false).transform; Run(KartWorld.BirdWarn + KartWorld.BirdDive, (t, dt) => { g.position = car.position + Vector3.up * 0.06f; g.localScale = Vector3.one * Mathf.Lerp(2.6f, 0.8f, t) * (1 + 0.08f * Mathf.Sin(t * 50)); }, () => Destroy(g.gameObject)); break; }
                case KartEvent.Dusty: c.sand.Emit(30); break;
                case KartEvent.Stomp: Ring(k.pos + Vector3.up * 0.1f, Quaternion.identity, H("FFE27A"), 0.6f, 3, 0.4f); Fx.Burst(Fx.Kind.Dust, k.pos, 14); break;
                case KartEvent.Out: c.balloonFor = 0; c.away = false; Fx.Burst(Fx.Kind.Poof, k.pos + Vector3.up * 0.8f, 16); break;
                case KartEvent.Back: c.balloonFor = 0; c.away = false; break;
                case KartEvent.Spill: { var p = W.spills[(int)v]; drops.transform.position = p.p + Vector3.up * 0.1f; drops.Emit(26); chipsAt(p.p); break; void chipsAt(Vector3 q) { steam.transform.position = q; steam.Emit(8); } }
                case KartEvent.Cone: { var q = W.cones[(int)v]; Fx.Burst(Fx.Kind.Dust, q.pos + Vector3.up * 0.3f, 5); break; }
            }
        }
        void Used(CarFx c, KartItem i)
        {
            Transform car = c.v.transform; var k = c.v.kart; switch (i)
            {
                case KartItem.Tuna: ShowOver(c, i, 1.0f, 0.5f, p => { Fx.Burst(Fx.Kind.FishPop, p, 16); }); Ring(k.pos - k.Nose + Vector3.up * 0.5f, Quaternion.LookRotation(k.Nose) * Quaternion.Euler(90, 0, 0), new Color(1, 0.6f, 0.25f), 0.3f, 1.8f, 0.4f); break;
                case KartItem.Dates: { var g = Model(i, transform); Vector3 from = car.position + car.right * 1.2f + Vector3.up; Run(0.28f, (t, dt) => { Vector3 mouth = c.Seat(0, 1.15f, 0.2f); g.position = Vector3.Lerp(from, mouth, t) + Vector3.up * Mathf.Sin(t * Mathf.PI) * 0.5f; g.localScale = Vector3.one * (1 - 0.6f * t); g.Rotate(0, 900 * dt, 500 * dt); }, () => { Fx.Burst(Fx.Kind.Gold, g.position, 12); c.v.rig.SetFace(KartDriverRig.Face.Happy, 0.7f); Destroy(g.gameObject); }); break; }
                case KartItem.Bubble: c.shield.Open(); ShowOver(c, i, 1.15f, 0.7f); Ring(k.pos + Vector3.up * 0.08f, Quaternion.identity, new Color(0.35f, 0.85f, 1), 0.4f, 2.6f, 0.6f); break;
                case KartItem.Horn:
                {
                    var g = Model(i, transform); Run(0.75f, (t, dt) => { float s = Pop(t * 4), blow = t > 0.12f && t < 0.72f ? 1 + 0.16f * Mathf.Sin(t * 95) : 1, off = Mathf.Clamp01((t - 0.8f) / 0.2f); g.position = c.Seat(0, 1.75f, 0.1f); g.rotation = car.rotation * Quaternion.Euler(-12 * (t < 0.12f ? -1.6f : 1), 0, 0); g.localScale = new Vector3(blow, blow, 2 - blow) * s * 1.7f * (1 - off); }, () => Destroy(g.gameObject));
                    for (int n = 0; n < 4; n++) { float wait = n * 0.09f; Vector3 at = k.pos + Vector3.up * (0.15f + n * 0.25f); Color col = Color.Lerp(new Color(1, 0.85f, 0.35f), new Color(1, 0.35f, 0.3f), n / 3f); Run(Mathf.Max(0.01f, wait), (t, dt) => { }, () => Ring(at, Quaternion.identity, col, 0.6f, KartWorld.BlastReach + 1, 0.6f, 0.10f)); } Fx.Burst(Fx.Kind.Dust, k.pos, 30); break;
                }
                case KartItem.Dust:
                {
                    var g = Model(i, transform); g.position = car.position + Vector3.up * 0.5f; Vector3 fwd = k.Forward; float s0 = k.s, lat = k.lat; Run(1.5f, (t, dt) => { float s = s0 + 2 + t * 46; g.position = W.track.Point(s, Mathf.Lerp(lat, Mathf.Sin(t * 9) * 2, t), 1.0f + t * 0.8f); g.Rotate(0, -1100 * dt, 0, Space.World); g.localScale = Vector3.one * Mathf.Lerp(0.8f, 4.2f, t) * Mathf.Clamp01((1 - t) * 5); c.sand.transform.position = g.position; if (t < 0.92f) c.sand.Emit(3); }, () => { c.sand.transform.localPosition = new Vector3(0, 0.7f, 0); Destroy(g.gameObject); }); break;
                }
                case KartItem.Pogo: Fx.Burst(Fx.Kind.Dust, k.pos, 14); Ring(k.pos + Vector3.up * 0.08f, Quaternion.identity, H("2FB5AC"), 0.4f, 2.2f, 0.4f); break;
                case KartItem.Magnet: Ring(k.pos + Vector3.up * 0.1f, Quaternion.identity, new Color(1, 0.35f, 0.4f), 7, 0.8f, 0.6f, 0.08f); break;
                case KartItem.Falcon: feathers.transform.position = car.position + Vector3.up * 1.3f; feathers.Emit(6); break;
            }
        }
        public void Sparks(Vector3 at, Vector3 dir, int n) { if (dir.sqrMagnitude < 0.01f) dir = Vector3.up; sparks.transform.SetPositionAndRotation(at, Quaternion.LookRotation(dir)); sparks.Emit(n); }

        // ---- every frame --------------------------------------------------------------------------------------------------------------
        public void Tick(float dt, float a)
        {
            time += dt; for (int i = acts.Count - 1; i >= 0; i--) { var x = acts[i]; x.age += dt; float t = Mathf.Clamp01(x.age / x.life); x.step(t, dt); if (t >= 1) { acts.RemoveAt(i); x.end?.Invoke(); } }
            foreach (var c in cars) Car(c, dt); Yarn(dt, a); Karak(dt); Birds(dt, a); Loose(a); Arcs();
        }

        void Car(CarFx c, float dt)
        {
            var k = c.v.kart; Transform t = c.v.transform; c.shield.Tick(dt, k.shield); if (k.contact.rub > 0 && !k.gone) { float v = Mathf.Abs(k.speed); if (v > 3 && UnityEngine.Random.value < dt * 60) Sparks(k.contact.at, k.contact.way * 0.5f - k.Forward + Vector3.up * 0.45f, 1 + (int)(v / 9)); }
            // carried behind the bumper, or three dates that circle the car
            var want = k.item == KartItem.Dates || k.gone || k.Finished || k.back > 0 ? KartItem.None : k.item; if (want != c.holding) { if (c.held != null) Destroy(c.held.gameObject); c.held = null; c.holding = want; c.heldFor = 0; c.heldSet = false; if (want != KartItem.None) c.held = Model(want, transform); }
            if (c.held != null) { c.heldFor += dt; Vector3 to = t.TransformPoint(new Vector3(0, 0.62f + 0.05f * Mathf.Sin(time * 5 + k.id), -1.62f * c.Room)); if (!c.heldSet) { c.heldSet = true; c.heldAt = to; } c.heldAt = Vector3.Lerp(c.heldAt, to, 1 - Mathf.Exp(-dt * 26)); if ((c.heldAt - to).magnitude > 0.6f) c.heldAt = to + (c.heldAt - to).normalized * 0.6f; c.held.position = c.heldAt; c.held.rotation = t.rotation * Quaternion.Euler(8, c.holding == KartItem.Falcon ? 0 : time * 70, Mathf.Clamp(-k.yawRate * 9, -22, 22)); c.held.localScale = Vector3.one * 0.82f * Pop(c.heldFor * 3.4f) * (c.holding == KartItem.Falcon ? 0.8f : 1); if (c.holding == KartItem.Falcon) Flap(c.held, time * 15, 0.7f); }
            bool dates = k.item == KartItem.Dates && !k.gone && k.back <= 0; if (dates || c.dates != null) { if (c.dates == null) { c.dates = new Transform[3]; for (int i = 0; i < 3; i++) c.dates[i] = Model(KartItem.Dates, transform); c.heldFor = 0; } c.heldFor += dt; for (int i = 0; i < 3; i++) { bool on = dates && i < k.count; if (c.dates[i].gameObject.activeSelf != on) c.dates[i].gameObject.SetActive(on); if (!on) continue; float an = time * 3.1f + i * 2.094f; c.dates[i].position = t.TransformPoint(new Vector3(Mathf.Sin(an) * 1.15f, 0.75f + 0.12f * Mathf.Sin(an * 2 + i), Mathf.Cos(an) * 1.55f * c.Room)); c.dates[i].rotation = Quaternion.Euler(18, -an * Mathf.Rad2Deg * 1.7f, 14); c.dates[i].localScale = Vector3.one * 1.05f * Pop(c.heldFor * 3 - i * 0.25f + 0.2f); } }
            // tied up in yarn
            if (c.wrapFor >= 0) { if (c.wrap == null) { c.wrap = LevelArt.Mesh(t, A.Prop("Item_Wrap"), A.Toon("yarn wrap", 0.6f, 0.1f, 0.06f, H("9C8CFF"), 0.6f), Vector3.zero, Quaternion.identity, Vector3.one, "Wrap").transform; } c.wrapFor += dt; float w = c.wrapFor, off = Mathf.Clamp01((w - Kart.SpinTime + 0.1f) / 0.35f); c.wrap.gameObject.SetActive(true); c.wrap.localPosition = Vector3.up * 0.08f; c.wrap.localRotation = Quaternion.Euler(0, w * 700, 0); c.wrap.localScale = Vector3.one * (c.Room * Pop(w * 6) * (1 + off * 0.9f)) - new Vector3(0, off * 1.7f, 0); if (off >= 1) { c.wrapFor = -1; c.wrap.gameObject.SetActive(false); } }
            c.magnetOn = Mathf.MoveTowards(c.magnetOn, k.magnet > 0 && !k.gone ? 1 : 0, dt * 4); if (c.magnetOn > 0 || c.magnet != null) { if (c.magnet == null) c.magnet = Model(KartItem.Magnet, transform); bool on = c.magnetOn > 0; if (c.magnet.gameObject.activeSelf != on) c.magnet.gameObject.SetActive(on); if (on) { float late = k.magnet > 0 && k.magnet < 1.4f ? 0.75f + 0.25f * Mathf.Sin(k.magnet * 26) : 1; c.magnet.position = c.Seat(0, 1.95f + 0.05f * Mathf.Sin(time * 6), 0.35f); c.magnet.rotation = t.rotation * Quaternion.Euler(-32, 0, 0) * Quaternion.Euler(0, 0, 9 * Mathf.Sin(time * 11)); c.magnet.localScale = Vector3.one * 1.15f * Pop(c.magnetOn) * late; if (Mathf.Repeat(time, 0.42f) < dt) Ring(t.TransformPoint(new Vector3(0, 0.6f, 1.6f)), t.rotation * Quaternion.Euler(90, 0, 0), new Color(1, 0.4f, 0.45f), 1.5f, 0.3f, 0.4f, 0.08f); } }
            // the spring under a jumping car
            bool jump = k.pogo && !k.grounded; c.springOn = Mathf.MoveTowards(c.springOn, jump ? 1 : 0, dt * (jump ? 12 : 7)); if (c.springOn > 0 || c.spring != null) { if (c.spring == null) c.spring = Model(KartItem.Pogo, transform); bool on = c.springOn > 0; if (c.spring.gameObject.activeSelf != on) c.spring.gameObject.SetActive(on); if (on) { float len = Mathf.Clamp(k.airTime * 6, 0.25f, 1) * (k.vy < -5 ? 0.8f : 1); c.spring.position = t.TransformPoint(new Vector3(0, -0.42f * len, 0)); c.spring.rotation = t.rotation; c.spring.localScale = new Vector3(1.9f, 1.6f * len, 1.9f) * c.springOn; } }
            // hit hard: stars circle over the head
            var e = c.stars.emission; bool dizzy = k.spin > 0.05f || k.flat > 0.3f || k.stun > 0.3f && k.hitBy == KartItem.Horn; e.rateOverTime = dizzy ? 34 : 0; if (dizzy) { float an = time * 7.5f; c.stars.transform.localPosition = new Vector3(Mathf.Sin(an) * 0.55f, 1.78f + 0.06f * Mathf.Sin(an * 2), Mathf.Cos(an) * 0.55f) + c.v.who.car.Cabin; } var se = c.sand.emission; se.rateOverTime = k.dusty > 0 ? 34 : 0;
            Balloon(c, k, t, dt);
        }

        /// <summary>A hot-air balloon brings back whoever fell off, and takes along whoever is out of a knockout race.</summary>
        void Balloon(CarFx c, Kart k, Transform t, float dt)
        {
            if (c.balloonFor < 0 && c.balloon == null) return; if (c.balloon == null) { if (k.back <= 0 && !k.gone) return; c.balloon = new GameObject("Rescue balloon").transform; c.balloon.SetParent(transform, false); LevelArt.Mesh(c.balloon, A.Prop("Balloon"), A.Toon(), new Vector3(0, 0, 0), Quaternion.identity, Vector3.one * 1.9f, "Balloon"); c.ropes = new GameObject("Ropes").transform; c.ropes.SetParent(transform, false); for (int i = 0; i < 4; i++) { var l = new GameObject("Rope").AddComponent<LineRenderer>(); l.transform.SetParent(c.ropes, false); l.sharedMaterial = A.Particle("rope", 5, false, H("8A5A34")); l.widthMultiplier = 0.045f; l.positionCount = 2; l.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; } }
            c.balloonFor += dt; bool hold = k.gone || k.back > 0.25f; if (!hold && !c.away) { c.away = true; c.was = 0; } if (c.away) c.was += dt; bool on = c.away ? c.was < 1.6f : c.balloonFor < 6; if (c.balloon.gameObject.activeSelf != on) { c.balloon.gameObject.SetActive(on); } if (!on) { c.ropes.gameObject.SetActive(false); return; }
            float grow = k.gone ? Pop(c.balloonFor * 2.5f) : Mathf.Clamp01(c.balloonFor * 8); if (!c.away) { c.balloon.position = t.position + Vector3.up * 3.6f; c.balloon.rotation = Quaternion.Euler(3 * Mathf.Sin(time * 3), t.eulerAngles.y, 3 * Mathf.Cos(time * 2.3f)); } else c.balloon.position += (Vector3.up * (2 + c.was * 7) + Vector3.right * 1.2f) * dt; c.balloon.localScale = Vector3.one * grow * (c.away ? Mathf.Clamp01((1.6f - c.was) * 3) : 1);
            c.ropes.gameObject.SetActive(!c.away); if (!c.away) for (int i = 0; i < 4; i++) { var l = c.ropes.GetChild(i).GetComponent<LineRenderer>(); l.SetPosition(0, t.TransformPoint(new Vector3(i % 2 == 0 ? -0.5f : 0.5f, 0.55f, i < 2 ? 0.8f : -0.8f))); l.SetPosition(1, c.balloon.position + t.rotation * new Vector3(i % 2 == 0 ? -0.22f : 0.22f, -0.75f, i < 2 ? 0.22f : -0.22f)); }
        }

        static void Need<T>(List<T> l, int n, Func<T> make) { while (l.Count < n) l.Add(make()); }
        void Yarn(float dt, float a)
        {
            var w = W.yarn; Need(balls, w.Count, () => { var o = LevelArt.Mesh(transform, A.Prop("Yarn"), A.Toon(), Vector3.zero, Quaternion.identity, Vector3.one * 0.45f, "Yarn ball").transform; return o; }); Need(threads, w.Count, () => { var l = new GameObject("Thread").AddComponent<LineRenderer>(); l.transform.SetParent(transform, false); l.sharedMaterial = A.Particle("thread", 5, false, H("A99BFF")); l.widthCurve = new AnimationCurve(new Keyframe(0, 0.10f), new Keyframe(1, 0.03f)); l.positionCount = 14; l.numCornerVertices = 2; l.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; return l; });
            for (int i = 0; i < balls.Count; i++)
            {
                bool on = i < w.Count; if (balls[i].gameObject.activeSelf != on) { balls[i].gameObject.SetActive(on); threads[i].gameObject.SetActive(on); } if (!on) continue; var y = w[i]; Vector3 p = Vector3.Lerp(y.last, y.pos, a), d = y.pos - y.last; balls[i].position = p; float g = Pop(y.Age * 5); balls[i].localScale = Vector3.one * 0.45f * g; if (d.sqrMagnitude > 1e-6f) balls[i].rotation = Quaternion.AngleAxis(dt * 29 / 0.45f * Mathf.Rad2Deg, Vector3.Cross(Vector3.up, d.normalized)) * balls[i].rotation;
                for (int q = 0; q < 14; q++) { float back = Mathf.Min(q * 0.32f, y.Age * 24); Vector3 z = W.track.Point(y.s - back, y.lat + Mathf.Sin(time * 16 - q * 0.9f) * 0.035f * q, 0.05f + 0.16f * Mathf.Exp(-q * 0.6f)); threads[i].SetPosition(q, z); }
            }
        }
        void Karak(float dt)
        {
            var w = W.spills; Need(glasses, w.Count, () => Model(KartItem.Karak, transform)); Need(puddles, w.Count, () => LevelArt.Mesh(transform, A.Prop("Item_Spill"), A.Toon("karak spill", 0.7f, 0.9f, 0.05f), Vector3.zero, Quaternion.identity, Vector3.one, "Karak", false).transform); for (int i = 0; i < puddles.Count; i++)
            {
                bool on = i < w.Count, fly = on && w[i].age < KartWorld.SpillFly, wet = on && !fly; if (glasses[i].gameObject.activeSelf != fly) glasses[i].gameObject.SetActive(fly); if (puddles[i].gameObject.activeSelf != wet) puddles[i].gameObject.SetActive(wet); if (!on) continue; var p = w[i]; float t = Mathf.Clamp01(p.age / KartWorld.SpillFly);
                if (fly) { glasses[i].position = Vector3.Lerp(p.start, p.p, t) + Vector3.up * Mathf.Sin(t * Mathf.PI) * 1.5f; glasses[i].rotation = Quaternion.Euler(t * 420, p.age * 300, 0); glasses[i].localScale = Vector3.one * 1.15f; }
                else { float g = Pop((p.age - KartWorld.SpillFly) * 3.2f), dry = Mathf.Clamp01(p.life / 1.2f); puddles[i].position = p.p; int s = (int)p.s; Vector3 up = Vector3.Cross(W.track.Point(p.s + 0.7f, 0) - W.track.Point(p.s - 0.7f, 0), W.track.Right(p.s)).normalized; puddles[i].rotation = Quaternion.FromToRotation(Vector3.up, up) * Quaternion.Euler(0, p.s * 37, 0); puddles[i].localScale = new Vector3(g * dry, 1, g * dry); if (UnityEngine.Random.value < dt * 1.6f) { steam.transform.position = p.p + new Vector3(UnityEngine.Random.Range(-0.7f, 0.7f), 0.1f, UnityEngine.Random.Range(-0.7f, 0.7f)); steam.Emit(1); } }
            }
        }
        void Birds(float dt, float a)
        {
            var w = W.birds; Need(falcons, w.Count, () => { var f = Model(KartItem.Falcon, transform); var t = f.gameObject.AddComponent<TrailRenderer>(); t.sharedMaterial = A.Particle("bird trail", 5, true, new Color(1, 0.9f, 0.7f, 0.35f)); t.time = 0.35f; t.widthCurve = new AnimationCurve(new Keyframe(0, 0.5f), new Keyframe(1, 0)); t.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; return f; });
            for (int i = 0; i < falcons.Count; i++)
            {
                bool on = i < w.Count; var f = falcons[i]; if (f.gameObject.activeSelf != on) { f.gameObject.SetActive(on); if (on) f.GetComponent<TrailRenderer>().Clear(); } if (!on) continue; var b = w[i]; Vector3 p = Vector3.Lerp(b.last, b.pos, a), d = b.pos - b.last; f.position = p; f.localScale = Vector3.one * 1.9f * Pop(b.age * 4); if (d.sqrMagnitude > 1e-7f) { Quaternion look = Quaternion.LookRotation(d.normalized, Vector3.up); if (b.phase == 2) look *= Quaternion.Euler(0, 0, -28); f.rotation = Quaternion.Slerp(f.rotation, look, 1 - Mathf.Exp(-dt * 14)); }
                if (b.phase == 3) { f.GetChild(1).localRotation = Quaternion.Euler(0, 42, -52); f.GetChild(2).localRotation = Quaternion.Euler(0, -42, 52); } else Flap(f, time * (b.phase == 1 ? 21 : 14), b.phase == 2 ? 0.55f : 1);
            }
        }
        void Loose(float a)
        {
            for (int i = 0; i < cones.Count; i++) { var c = W.cones[i]; if (!c.loose && c.fresh >= 1 && cones[i].localScale.x >= 1) continue; Quaternion r = Quaternion.Slerp(c.rot0, c.rot, a); Vector3 p = Vector3.Lerp(c.last, c.pos, a); if (c.loose) p += Vector3.up * 0.25f - r * Vector3.up * 0.30f; cones[i].SetPositionAndRotation(p, r); cones[i].localScale = Vector3.one * (c.loose ? Mathf.Clamp01(c.away * 3) : Mathf.Max(0.01f, Pop(c.fresh))); }
        }
        /// <summary>Little lightning between a magnet and the fish it is pulling in.</summary>
        void Arcs()
        {
            int n = 0; foreach (var c in cars) { var k = c.v.kart; if (k.magnet <= 0 || c.magnet == null) continue; foreach (var f in W.fish) { if (!f.pulled || f.away > 0 || n >= 6) continue; Vector3 p = c.magnet.position, q = f.p; if ((p - q).sqrMagnitude > 90) continue; Need(arcs, n + 1, () => { var l = new GameObject("Arc").AddComponent<LineRenderer>(); l.transform.SetParent(transform, false); l.sharedMaterial = A.Particle("arc", 5, true, new Color(1, 0.82f, 0.35f, 0.9f)); l.widthMultiplier = 0.055f; l.positionCount = 8; l.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; return l; }); var r = arcs[n++]; r.gameObject.SetActive(true); for (int j = 0; j < 8; j++) { float t = j / 7f; r.SetPosition(j, Vector3.Lerp(p, q, t) + UnityEngine.Random.insideUnitSphere * 0.22f * Mathf.Sin(t * Mathf.PI)); } } } for (int i = n; i < arcs.Count; i++) if (arcs[i].gameObject.activeSelf) arcs[i].gameObject.SetActive(false);
        }
    }
}
