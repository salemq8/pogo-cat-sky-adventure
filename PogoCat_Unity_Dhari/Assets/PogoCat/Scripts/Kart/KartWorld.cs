using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>The race itself without any graphics: karts, items, laps, places. Same input, same seed, same race.</summary>
    public class KartWorld
    {
        public class Box { public Vector3 p; public float s, away; } public class FishItem { public Vector3 p; public float s, away; } public class YarnBall { public Kart from, target; public float s, lat, life = 6, up; public Vector3 pos, last; public bool dead; }
        public readonly KartTrack track; public readonly List<Kart> karts = new List<Kart>(); public readonly List<Box> boxes = new List<Box>(); public readonly List<FishItem> fish = new List<FishItem>(); public readonly List<YarnBall> yarn = new List<YarnBall>();
        public float time = -3.6f, clock; public int laps = 3, difficulty; public event Action<Kart, KartEvent, float> Happened; readonly System.Random rnd; int beep = 4; public bool Started => time >= 0; readonly float[] gasSince = new float[8]; public Kart Human { get; private set; } public static readonly float[] Pace = { 0.885f, 0.945f, 0.995f };
        public void Raise(Kart k, KartEvent e, float v = 0) => Happened?.Invoke(k, e, v);

        public KartWorld(KartTrack t, string human, int difficulty, int seed)
        {
            track = t; this.difficulty = difficulty; rnd = new System.Random(seed); var order = KartDriver.All.Where(d => d.id != human).OrderBy(_ => rnd.Next()).ToList(); order.Insert(2, KartDriver.Get(human));
            for (int i = 0; i < order.Count; i++)
            {
                var k = new Kart(this, order[i], i) { human = order[i].id == human }; k.PlaceAt(-4.0f - i * 2.6f, i % 2 == 0 ? -1.75f : 1.75f); k.progress = -4.0f - i * 2.6f; k.place = i + 1; k.ai = new KartAI(k, seed, k.human ? 1 : 0.72f + 0.14f * difficulty); karts.Add(k); gasSince[i] = -1;
            }
            Human = karts.Find(k => k.human); foreach (float s in t.def.boxes) for (int j = 0; j < 4; j++) boxes.Add(new Box { s = s, p = t.Point(s, (j - 1.5f) * 2.1f, 0.62f) });
            foreach (var f in t.def.fish) for (int j = 0; j < f.count; j++) { float s = f.s + j * f.step; fish.Add(new FishItem { s = s, p = t.Point(s, Mathf.Lerp(f.lat0, f.lat1, f.count < 2 ? 0 : j / (f.count - 1f)), 0.62f) }); }
        }
        public Kart Ahead(Kart k) => k.place <= 1 ? null : karts.Find(o => o.place == k.place - 1);

        public void Step(float dt)
        {
            float t0 = time; time += dt; if (time < 0) { int b = Mathf.CeilToInt(-time); if (b < beep && b <= 3) { beep = b; Raise(null, KartEvent.Beep, b); } } else if (t0 < 0) { Raise(null, KartEvent.Go); foreach (var k in karts) Launch(k); } if (Started) clock += dt;
            foreach (var k in karts) { if (!k.human || k.Finished || autopilot) k.input = k.ai.Think(dt); if (!Started) { gasSince[k.id] = k.input.gas > 0.5f ? (gasSince[k.id] < -50 || gasSince[k.id] == -1 ? time : gasSince[k.id]) : -1; } if (!k.human) k.handicap = Chase(k); else if (k.Finished) k.handicap = 0.9f; k.Step(dt, Started); }
            for (int i = 0; i < karts.Count; i++) for (int j = i + 1; j < karts.Count; j++) Touch(karts[i], karts[j]);
            foreach (var k in karts) { Pads(k); Pick(k); Laps(k); } Balls(dt); foreach (var b in boxes) b.away -= dt; foreach (var f in fish) f.away -= dt;
            foreach (var a in karts) { int p = 1; foreach (var b in karts) if (b != a && (Order(b) < Order(a) || (Order(b) == Order(a) && b.id < a.id))) p++; a.place = p; }
        }
        static float Order(Kart k) => k.Finished ? k.finishTime : 1e5f - k.progress;
        /// <summary>Gas pressed shortly before GO gives a rocket start; far too early stalls the engine.</summary>
        void Launch(Kart k)
        {
            float held; if (!k.human) held = rnd.NextDouble() < 0.25 + 0.25 * difficulty ? 0.4f : 0; else { held = gasSince[k.id] == -1 ? 0 : -gasSince[k.id]; if (autopilot) held = 0.4f; } if (held > 0.05f && held < 1.05f) { k.Boost(0.9f); Raise(k, KartEvent.Boost); } else if (held > 2.2f) { k.stun = 0.55f; Raise(k, KartEvent.Stall); }
        }
        public bool autopilot;
        /// <summary>Keeps the pack together: rivals ahead of the player ease off a little, rivals behind try harder.</summary>
        float Chase(Kart k) { var h = Human; float p = Pace[difficulty] + (k.id - 1.5f) * 0.004f; if (h == null || h.Finished) return p; float gap = k.progress - h.progress; return p + (gap > 0 ? -Mathf.Clamp01((gap - 8) / 40) * (0.10f - 0.025f * difficulty) : Mathf.Clamp01((-gap - 10) / 45) * 0.055f); }

        void Touch(Kart a, Kart b)
        {
            if (a.back > 0 || b.back > 0 || Mathf.Abs(a.pos.y - b.pos.y) > 1.1f) return; Vector3 d = b.pos - a.pos; d.y = 0; float r = Kart.Radius * 2, m = d.magnitude; if (m >= r) return; Vector3 n = m > 0.01f ? d / m : a.Forward; float wa = a.who.weight * (a.boost > 0 ? 1.5f : 1), wb = b.who.weight * (b.boost > 0 ? 1.5f : 1), ka = wb / (wa + wb), kb = wa / (wa + wb);
            a.pos -= n * (r - m) * ka; b.pos += n * (r - m) * kb; float v = Vector3.Dot(a.Forward * a.speed + a.push - b.Forward * b.speed - b.push, n); if (v <= 0) return; float hit = v + 1.0f; a.push -= n * hit * ka * 1.1f; b.push += n * hit * kb * 1.1f; if (v > 1.6f) { Raise(a, KartEvent.Bump, v); Raise(b, KartEvent.Bump, v); }
        }
        void Pads(Kart k) { if (!k.grounded || k.back > 0) return; foreach (var p in track.def.pads) { float d = track.Delta(p.s, k.s); if (d > -0.4f && d < 3.4f && Mathf.Abs(k.lat - p.lat) < 1.75f) { if (k.boost < 0.55f) Raise(k, KartEvent.Pad); k.Boost(0.95f); } } }
        void Pick(Kart k)
        {
            if (k.back > 0.3f) return; foreach (var b in boxes) if (b.away <= 0 && (b.p - k.pos).sqrMagnitude < 1.75f) { b.away = 3.5f; Raise(k, KartEvent.Box, boxes.IndexOf(b)); if (k.item == KartItem.None && k.rolling == KartItem.None && !k.Finished) { k.rolling = Draw(k); k.roll = 1.15f; } }
            foreach (var f in fish) if (f.away <= 0 && (f.p - k.pos).sqrMagnitude < 1.5f) { f.away = 7; k.fish = Mathf.Min(10, k.fish + 1); Raise(k, KartEvent.Fish, fish.IndexOf(f)); }
        }
        /// <summary>Whoever is behind gets speed more often, the leader gets protection.</summary>
        KartItem Draw(Kart k) { double r = rnd.NextDouble(); switch (k.place) { case 1: return r < 0.55 ? KartItem.Bubble : r < 0.85 ? KartItem.Tuna : KartItem.Yarn; case 2: return r < 0.40 ? KartItem.Yarn : r < 0.75 ? KartItem.Tuna : KartItem.Bubble; case 3: return r < 0.42 ? KartItem.Tuna : r < 0.84 ? KartItem.Yarn : KartItem.Bubble; default: return r < 0.60 ? KartItem.Tuna : r < 0.95 ? KartItem.Yarn : KartItem.Bubble; } }

        public void Use(Kart k, KartItem i)
        {
            Raise(k, KartEvent.Use, (int)i); if (i == KartItem.Tuna) k.Boost(1.7f); else if (i == KartItem.Bubble) k.shield = 9;
            else if (i == KartItem.Yarn) { float s = track.Wrap(k.s + 1.9f); yarn.Add(new YarnBall { from = k, target = Ahead(k), s = s, lat = k.lat, pos = track.Point(s, k.lat, 0.45f), last = track.Point(s, k.lat, 0.45f) }); }
        }
        void Balls(float dt)
        {
            foreach (var y in yarn)
            {
                y.life -= dt; y.last = y.pos; y.s = track.Wrap(y.s + 29 * dt); if (y.target != null && y.target.back <= 0) { float d = track.Delta(y.s, y.target.s); if (d > -2 && d < 26) y.lat = Mathf.MoveTowards(y.lat, y.target.lat, 7.5f * dt); else y.lat = Mathf.MoveTowards(y.lat, track.At(track.Line, y.s), 3 * dt); } else y.lat = Mathf.MoveTowards(y.lat, track.At(track.Line, y.s), 2 * dt);
                y.pos = track.Point(y.s, y.lat, 0.45f); if (y.life <= 0) y.dead = true; foreach (var k in karts) if (!y.dead && (k != y.from || y.life < 5) && (k.pos + Vector3.up * 0.45f - y.pos).sqrMagnitude < 1.7f) { y.dead = true; k.Hit(); }
            }
            yarn.RemoveAll(y => y.dead);
        }
        void Laps(Kart k)
        {
            if (k.Finished) return; int done = Mathf.FloorToInt(k.progress / track.Length); if (done < k.lap) return; float t = clock - k.lapStart; k.lapStart = clock; k.bestLap = Mathf.Min(k.bestLap, t); if (k.lap >= laps) { k.finishTime = clock; Raise(k, KartEvent.Finish); return; } k.lap++; Raise(k, k.lap == laps ? KartEvent.FinalLap : KartEvent.Lap, t);
        }
        /// <summary>Final table as soon as the player is through: the others get the time they are heading for.</summary>
        public List<(Kart kart, float time, bool real)> Table() => karts.Select(k => (k, k.Finished ? k.finishTime : clock + (track.Length * laps - k.progress) / (k.who.top * Mathf.Max(0.8f, k.handicap) * 0.97f), k.Finished)).OrderBy(x => x.Item2).ToList();
    }
}
