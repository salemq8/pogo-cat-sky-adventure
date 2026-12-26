using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>The items: who gets which, what they do, and everything that flies or lies around because of them.</summary>
    public partial class KartWorld
    {
        public class YarnBall { public Kart from, target; public float s, lat, life = 6; public Vector3 pos, last; public bool dead; public float Age => 6 - life; }
        /// <summary>A spilled glass of karak: the glass flies for a moment, then the puddle lies there until somebody slides on it or it dries.</summary>
        public class SpillSpot { public Kart from; public Vector3 start, p, up; public float s, lat, age, life = 24; public bool wet, dead; }
        /// <summary>The falcon looks for the leader: up, along the track, a warning circle, then the dive.</summary>
        public class Bird { public Kart from, target; public Vector3 pos, last, top; public float s, lat, age, phaseAge; public int phase; public bool dead, struck; }
        public class Wave { public Kart from; public Vector3 p; public float age; }
        public readonly List<YarnBall> yarn = new List<YarnBall>(); public readonly List<SpillSpot> spills = new List<SpillSpot>(); public readonly List<Bird> birds = new List<Bird>(); public readonly List<Wave> waves = new List<Wave>();
        public const float SpillFly = 0.5f, SpillSize = 1.35f, BlastReach = 9, BirdHigh = 5.6f, BirdWarn = 1.15f, BirdDive = 0.42f;
        public static readonly int ItemCount = System.Enum.GetValues(typeof(KartItem)).Length;

        //                                      Tuna Yarn Bubble Dates Karak Falcon Magnet Horn Dust Pogo
        static readonly float[][] odds = { new[] { 0f, 10, 0, 28, 0, 30, 0, 16, 14, 0, 2 }, new[] { 0f, 16, 22, 14, 6, 14, 0, 8, 12, 0, 8 }, new[] { 0f, 16, 20, 8, 14, 8, 4, 6, 9, 5, 10 }, new[] { 0f, 16, 17, 5, 20, 4, 12, 5, 7, 8, 8 } };
        /// <summary>Whoever is behind gets speed and the strong things more often, the leader gets protection and traps. The rows are made for places 1, 2, 3 and 4 to 6 of six; more cars share them in even steps, so that only the last three get the strongest one.</summary>
        KartItem Draw(Kart k)
        {
            float at = Mathf.Min((k.place - 1) * 5f / Mathf.Max(1, karts.Count - 1), odds.Length - 1), all = 0; int row = Mathf.Min((int)at, odds.Length - 2); float W(int i) { float w = rules.items == 2 && i > 0 ? 8 : Mathf.Lerp(odds[row][i], odds[row + 1][i], at - row); if (rules.mode == KartMode.Fish) { if (i == (int)KartItem.Magnet) w = 22; if (i == (int)KartItem.Dust || i == (int)KartItem.Bubble) w *= 0.6f; } if (i == (int)KartItem.Falcon && (k.place == 1 || birds.Count > 0)) w = 0; if (i == (int)KartItem.Dust && k.place == 1) w = 0; return w; }
            for (int i = 1; i < ItemCount; i++) all += W(i); double r = rnd.NextDouble() * all; for (int i = 1; i < ItemCount; i++) { r -= W(i); if (r < 0) return (KartItem)i; } return KartItem.Tuna;
        }

        public void Use(Kart k, KartItem i)
        {
            Raise(k, KartEvent.Use, (int)i);
            switch (i)
            {
                case KartItem.Tuna: k.Boost(1.7f); break;
                case KartItem.Dates: k.Boost(0.85f); break;
                case KartItem.Bubble: k.shield = ShieldTime; break;
                case KartItem.Magnet: k.magnet = MagnetTime; break;
                case KartItem.Pogo: if (k.grounded && k.spin <= 0) k.Jump(8.6f); break;
                case KartItem.Yarn: { float s = track.Wrap(k.s + 1.9f); Vector3 p = track.Point(s, k.lat, 0.45f); yarn.Add(new YarnBall { from = k, target = Ahead(k), s = s, lat = k.lat, pos = p, last = p }); break; }
                case KartItem.Karak: { float s = track.Wrap(k.s - 4.2f), w = track.At(track.W, s) - 0.9f, l = Mathf.Clamp(k.lat, -w, w); if (spills.Count > 11) spills[0].dead = true; spills.Add(new SpillSpot { from = k, start = k.pos + Vector3.up * 0.9f - k.Nose * 0.8f, s = s, lat = l, p = track.Point(s, l, 0.02f), dead = track.Missing(s) }); break; }
                case KartItem.Falcon: { var t = Leader; if (t == k) t = karts.Find(o => o.place == 2 && !o.gone); if (t == null) break; birds.Add(new Bird { from = k, target = t, s = k.s, lat = k.lat, pos = k.pos + Vector3.up * 1.4f, last = k.pos + Vector3.up * 1.4f }); break; }
                case KartItem.Horn: Blast(k); break;
                case KartItem.Dust: foreach (var o in karts) { if (o == k || o.gone || o.Finished || o.place > k.place || o.back > 0) continue; if (o.shield > 0) { o.shield = 0; Raise(o, KartEvent.ShieldPop); continue; } o.dusty = 4.6f; o.hitBy = KartItem.Dust; o.hitFrom = k; Raise(o, KartEvent.Dusty); } break;
            }
        }
        public const float ShieldTime = 9, MagnetTime = 7;

        /// <summary>The horn: everybody near is thrown away from it, and whatever was on its way is blown apart.</summary>
        void Blast(Kart k)
        {
            waves.Add(new Wave { from = k, p = k.pos }); k.blast = 0.7f;
            foreach (var o in karts)
            {
                if (o == k || o.gone || o.back > 0) continue; Vector3 d = o.pos - k.pos; float m = d.magnitude; if (m > BlastReach || Mathf.Abs(d.y) > 3) continue; if (o.shield > 0) { o.shield = 0; o.safe = 0.6f; Raise(o, KartEvent.ShieldPop); continue; } if (o.safe > 0.3f) continue;
                float f = 1 - 0.55f * m / BlastReach; d.y = 0; d = m > 0.1f ? d.normalized : k.Nose; Vector3 r = new Vector3(o.Nose.z, 0, -o.Nose.x); o.hitBy = KartItem.Horn; o.hitFrom = k; o.Struck(d * 9.5f * f / Mathf.Sqrt(o.who.weight), (Vector3.Dot(d, r) >= 0 ? 1 : -1) * 3.2f * f, 9 * f); o.speed *= 0.72f; o.stun = Mathf.Max(o.stun, 0.4f); o.boost = 0; o.driftSide = o.driftLevel = 0; o.charge = 0; if (o.grounded) { o.vy = 2.4f * f; o.grounded = false; o.airTime = 0; o.ramped = false; } Raise(o, KartEvent.Blast, f);
            }
            foreach (var y in yarn) if (y.from != k && (y.pos - k.pos).sqrMagnitude < 144) y.dead = true; foreach (var p in spills) if ((p.p - k.pos).sqrMagnitude < 81) p.dead = true; foreach (var b in birds) if (b.target == k && !b.struck && b.phase >= 2) { b.phase = 4; b.phaseAge = 0; }
            foreach (var c in cones) { Vector3 d = c.pos - k.pos; if (d.sqrMagnitude > 49) continue; c.vel = d.normalized * 9 + Vector3.up * 5; c.spin = new Vector3(R(-9, 9), 2, R(-9, 9)); c.loose = true; c.away = 7; c.hold = 0.3f; }
        }

        void Balls(float dt)
        {
            foreach (var y in yarn)
            {
                y.life -= dt; y.last = y.pos; y.s = track.Wrap(y.s + 29 * dt); if (y.target != null && y.target.gone) y.target = null; if (y.target != null && y.target.back <= 0) { float d = track.Delta(y.s, y.target.s); if (d > -2 && d < 26) y.lat = Mathf.MoveTowards(y.lat, y.target.lat, 7.5f * dt); else y.lat = Mathf.MoveTowards(y.lat, track.At(track.Line, y.s), 3 * dt); } else y.lat = Mathf.MoveTowards(y.lat, track.At(track.Line, y.s), 2 * dt);
                y.pos = track.Point(y.s, y.lat, 0.45f + (y.Age < 0.4f ? Mathf.Sin(y.Age / 0.4f * Mathf.PI) * 0.9f : 0)); if (y.life <= 0) y.dead = true; foreach (var k in karts) if (!y.dead && !k.gone && (k != y.from || y.life < 5) && (k.pos + Vector3.up * 0.45f - y.pos).sqrMagnitude < 1.7f) { y.dead = true; k.Hit(KartItem.Yarn, y.from); }
            }
            yarn.RemoveAll(y => y.dead);
        }
        void Spills(float dt)
        {
            foreach (var p in spills)
            {
                p.age += dt; p.life -= dt; if (p.life <= 0) p.dead = true; if (p.dead || p.age < SpillFly) continue; if (!p.wet) { p.wet = true; Raise(p.from, KartEvent.Spill, spills.IndexOf(p)); }
                foreach (var k in karts) { if (p.dead || k.gone || !k.grounded || k.back > 0 || (k == p.from && p.age < 1.4f)) continue; Vector3 d = k.pos - p.p; if (d.x * d.x + d.z * d.z > (SpillSize + 0.25f) * (SpillSize + 0.25f) || Mathf.Abs(d.y) > 0.8f || k.safe > 0) continue; p.dead = true; k.Hit(KartItem.Karak, p.from); }
            }
            spills.RemoveAll(p => p.dead); foreach (var w in waves) w.age += dt; waves.RemoveAll(w => w.age > 0.8f);
        }
        void Birds(float dt)
        {
            foreach (var b in birds)
            {
                b.age += dt; b.phaseAge += dt; b.last = b.pos; var t = b.target; void Next(int p) { b.phase = p; b.phaseAge = 0; b.top = b.pos; } if (b.age > 22) { b.dead = true; continue; }
                if (b.phase < 3 && (t.gone || t.Finished)) Next(4); Vector3 Above(float h) => t.pos + Vector3.up * h;
                switch (b.phase)
                {
                    case 0: b.s = track.Wrap(b.s + 24 * dt); b.pos = track.Point(b.s, b.lat, 1.4f + (BirdHigh - 1.4f) * Mathf.SmoothStep(0, 1, b.phaseAge / 0.9f)); if (b.phaseAge > 0.9f) Next(1); break;
                    case 1: { b.s = track.Wrap(b.s + 46 * dt); b.lat = Mathf.MoveTowards(b.lat, t.lat, 5 * dt); b.pos = Vector3.Lerp(b.pos, track.Point(b.s, b.lat, BirdHigh), 1 - Mathf.Exp(-dt * 9)); float d = track.Delta(b.s, t.s); if (d < 5 && d > -8) { Next(2); Raise(t, KartEvent.Swoop); } break; }
                    case 2: { float a = b.phaseAge * 5.2f; Vector3 want = Above(4.6f) + new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)) * 1.9f; b.pos = Vector3.Lerp(b.pos, want, 1 - Mathf.Exp(-dt * 9)); if (b.phaseAge > BirdWarn && t.back <= 0) Next(3); break; }
                    case 3: { float k = Mathf.Clamp01(b.phaseAge / BirdDive); b.pos = Vector3.Lerp(b.top + (t.pos - t.last) * (b.phaseAge / dt), Above(0.7f), k * k); if (k >= 1) { b.struck = true; Next(4); if (t.pos.y - track.Ground(t.s) < 1.0f) t.Hit(KartItem.Falcon, b.from); } break; }
                    default: { Vector3 f = t.Forward; b.pos += (f * 13 + Vector3.up * (4 + b.phaseAge * 9)) * dt; if (b.phaseAge > 1.6f) b.dead = true; break; }
                }
            }
            birds.RemoveAll(b => b.dead);
        }
        /// <summary>What is about to hit this car: the kind and how far away it still is.</summary>
        public KartItem Threat(Kart k, out float far)
        {
            far = 99; var what = KartItem.None; foreach (var y in yarn) { float d = track.Delta(y.s, k.s); if (y.from != k && y.target == k && d > 0 && d < 34 && d < far) { far = d; what = KartItem.Yarn; } } foreach (var b in birds) if (b.target == k && b.phase >= 1 && b.phase < 4) { float d = b.phase == 1 ? Mathf.Abs(track.Delta(b.s, k.s)) : 2; if (d < 60 && d < far) { far = d; what = KartItem.Falcon; } } return what;
        }
    }
}
