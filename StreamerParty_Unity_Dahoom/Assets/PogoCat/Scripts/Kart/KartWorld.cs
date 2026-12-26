using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>The race itself without any graphics: karts, collisions, items, laps, places. Same input, same seed, same race.</summary>
    public partial class KartWorld
    {
        public class Box { public Vector3 p; public float s, away; } public class FishItem { public Vector3 p, home; public float s, away; public bool pulled; }
        public readonly KartTrack track; public readonly KartRules rules; public readonly List<Kart> karts = new List<Kart>(); public readonly List<Box> boxes = new List<Box>(); public readonly List<FishItem> fish = new List<FishItem>();
        public float time = -3.6f, clock; public int laps, difficulty; public event Action<Kart, KartEvent, float> Happened; readonly System.Random rnd; int beep = 4; public bool Started => time >= 0; readonly float[] gasSince = new float[KartDriver.All.Length]; public Kart Human { get; private set; } public static readonly float[] Pace = { 0.845f, 0.908f, 0.960f };
        public int FishCap => rules.mode == KartMode.Fish ? 999 : 10; public int Alive => karts.Count(k => !k.gone); /// <summary>Knockout: seconds until the last one is out. Fish hunt: seconds left.</summary>
        public float Countdown => rules.mode == KartMode.Fish ? KartRules.FishTime - clock : outAt - clock; float outAt = KartRules.FirstOut; int ticked = 99; public bool over;
        public void Raise(Kart k, KartEvent e, float v = 0) => Happened?.Invoke(k, e, v); float R(float a, float b) => a + (b - a) * (float)rnd.NextDouble();

        /// <summary>Where the i-th car of the grid waits, in metres from the line: two columns, one car every 2.6 m.</summary>
        public static float GridAt(int i) => -4.0f - i * 2.6f;
        public KartWorld(KartTrack t, string human, int difficulty, int seed, KartRules rules = null)
        {
            track = t; this.difficulty = difficulty; this.rules = rules ?? new KartRules(); laps = this.rules.laps; rnd = new System.Random(seed); var order = KartDriver.All.Where(d => d.id != human).OrderBy(_ => rnd.Next()).ToList(); if (!this.rules.Rivals) order.Clear(); order.Insert(Mathf.Min(2, order.Count), KartDriver.Get(human));
            for (int i = 0; i < order.Count; i++)
            {
                var k = new Kart(this, order[i], i) { human = order[i].id == human }; k.PlaceAt(GridAt(i), i % 2 == 0 ? -1.75f : 1.75f); k.progress = GridAt(i); k.place = i + 1; k.ai = new KartAI(k, seed, k.human ? 1 : 0.72f + 0.14f * difficulty); karts.Add(k); gasSince[i] = -1;
            }
            Human = karts.Find(k => k.human); if (this.rules.items > 0 && this.rules.mode != KartMode.Trial) foreach (float s in t.def.boxes) for (int j = 0; j < 4; j++) boxes.Add(new Box { s = s, p = t.Point(s, (j - 1.5f) * 2.1f, 0.62f) });
            void Row(float at, int n, float step, float a, float b) { for (int j = 0; j < n; j++) { float s = at + j * step; Vector3 p = t.Point(s, Mathf.Lerp(a, b, n < 2 ? 0 : j / (n - 1f)), 0.62f); fish.Add(new FishItem { s = s, p = p, home = p }); } }
            foreach (var f in t.def.fish) Row(f.s, f.count, f.step, f.lat0, f.lat1);
            float end = t.Length + GridAt(karts.Count - 1) - 9.5f;   // a row is 7.8 m long: the last one ends before the rearmost car of the grid, nobody finds fish under his wheels
            if (this.rules.mode == KartMode.Fish) for (float s = 18; s < end; s += 17) { bool free = !t.Missing(s) && !t.Missing(s + 11); foreach (var f in fish) if (Mathf.Abs(t.Delta(f.s, s + 4)) < 7) free = false; foreach (var b in t.def.boxes) if (Mathf.Abs(t.Delta(b, s + 4)) < 7) free = false; foreach (var q in t.def.ramps) if (Mathf.Abs(t.Delta(q.s, s + 4)) < 14) free = false; if (free) { float l = R(-2.4f, 2.4f); Row(s, 4, 2.6f, l, Mathf.Clamp(l + R(-2, 2), -2.6f, 2.6f)); } }
            if (this.rules.mode == KartMode.Trial) { Human.item = KartItem.Dates; Human.count = 3; } PutCones();
        }
        /// <summary>The next one in front who is still racing.</summary>
        public Kart Ahead(Kart k) => k.place <= 1 ? null : karts.Find(o => o.place == k.place - 1 && !o.gone); public Kart Leader => karts.Find(o => o.place == 1 && !o.gone);

        public void Step(float dt)
        {
            float t0 = time; time += dt; if (time < 0) { int b = Mathf.CeilToInt(-time); if (b < beep && b <= 3) { beep = b; Raise(null, KartEvent.Beep, b); } } else if (t0 < 0) { Raise(null, KartEvent.Go); foreach (var k in karts) Launch(k); } if (Started) clock += dt;
            foreach (var k in karts) { if (!k.gone && (!k.human || k.Finished || autopilot)) k.input = k.ai.Think(dt); if (!Started) { gasSince[k.id] = k.input.gas > 0.5f ? (gasSince[k.id] < -50 || gasSince[k.id] == -1 ? time : gasSince[k.id]) : -1; } if (!k.human) k.handicap = Chase(k); else if (k.Finished) k.handicap = 0.9f; k.Step(dt, Started); }
            for (int i = 0; i < karts.Count; i++) for (int j = i + 1; j < karts.Count; j++) Touch(karts[i], karts[j], dt);
            foreach (var b in boxes) b.away -= dt; foreach (var f in fish) { if (f.away > 0) { f.away -= dt; if (f.away <= 0) { f.p = f.home; f.pulled = false; } } else if (f.pulled) { f.pulled = false; f.p = Vector3.MoveTowards(f.p, f.home, 4 * dt); } else if (f.p != f.home) f.p = Vector3.MoveTowards(f.p, f.home, 4 * dt); }
            foreach (var k in karts) { if (k.gone) continue; Draft(k, dt); Pads(k); Pick(k, dt); Laps(k); } Balls(dt); Spills(dt); Birds(dt); Cones(dt);
            Places(); if (Started && !over) Referee();
        }
        void Places() { foreach (var a in karts) { int p = 1; foreach (var b in karts) if (b != a && (Order(b) < Order(a) || (Order(b) == Order(a) && b.id < a.id))) p++; a.place = p; } }
        /// <summary>Smaller is better.</summary>
        float Order(Kart k)
        {
            if (rules.mode == KartMode.Fish) return -k.fish * 1000f - Mathf.Clamp(k.progress, 0, 9999) * 0.05f; if (rules.mode == KartMode.Knockout) return k.gone ? 2e5f - k.goneAt * 100 : 1e5f - k.progress; return k.Finished ? k.finishTime : 1e5f - k.progress;
        }
        /// <summary>The rules that end a round other than by laps.</summary>
        void Referee()
        {
            if (rules.mode != KartMode.Fish && rules.mode != KartMode.Knockout) return; int left = Mathf.CeilToInt(Countdown); if (left != ticked && left <= 5 && left > 0) { ticked = left; Raise(null, KartEvent.Tick, left); } if (Countdown > 0) return; ticked = 99;
            if (rules.mode == KartMode.Fish) { over = true; foreach (var k in karts) { k.finishTime = clock; if (k.human) Raise(k, KartEvent.Finish); } return; }
            Kart last = karts.Where(k => !k.gone).OrderByDescending(k => k.place).First(); outAt = clock + KartRules.NextOut; last.gone = true; last.goneAt = clock; last.speed = last.boost = last.slide = last.charge = 0; last.driftSide = last.driftLevel = 0; last.item = last.rolling = KartItem.None; last.finishTime = clock; Places(); Raise(last, KartEvent.Out); if (last.human) Raise(last, KartEvent.Finish); if (Alive == 1) { over = true; var w = karts.Find(k => !k.gone); w.finishTime = clock; Raise(w, KartEvent.Finish); }
        }

        /// <summary>Gas pressed shortly before GO gives a rocket start; far too early stalls the engine.</summary>
        void Launch(Kart k)
        {
            float held; if (!k.human) held = rnd.NextDouble() < 0.25 + 0.25 * difficulty ? 0.4f : 0; else { held = gasSince[k.id] == -1 ? 0 : -gasSince[k.id]; if (autopilot) held = 0.4f; } if (held > 0.05f && held < 1.05f) { k.Boost(0.9f); Raise(k, KartEvent.Boost); } else if (held > 2.2f) { k.stun = 0.55f; Raise(k, KartEvent.Stall); }
        }
        public bool autopilot;
        /// <summary>Keeps the pack together: rivals ahead of the player ease off a little, rivals behind try harder. The first term spreads them from slow to quick, by the same amount however many race.</summary>
        float Chase(Kart k) { var h = Human; float p = Pace[difficulty] + (k.id * 5f / Mathf.Max(1, karts.Count - 1) - 1.5f) * 0.004f; if (h == null || h.Finished) return p; float gap = k.progress - h.progress; return p + (gap > 0 ? -Mathf.Clamp01((gap - 8) / 40) * (0.10f - 0.025f * difficulty) : Mathf.Clamp01((-gap - 10) / 45) * 0.055f); }

        // ---- collisions ---------------------------------------------------------------------------------------------------------
        static float Reach(Kart k, Vector2 nose, Vector2 ax) => k.Long * Mathf.Abs(nose.x * ax.x + nose.y * ax.y) + Kart.HalfWide * Mathf.Abs(nose.y * ax.x - nose.x * ax.y); static Vector2 Flat(Vector3 v) => new Vector2(v.x, v.z); static Vector2 Side(Vector2 n) => new Vector2(n.y, -n.x);
        static float Arm(Vector2 r, Vector2 j) => r.y * j.x - r.x * j.y; static readonly List<Vector2> hitPoints = new List<Vector2>();
        /// <summary>
        /// Two cars as turned boxes. The way out with the least overlap is the direction of the blow; the corners that are inside the other car say where it lands. From that
        /// come a bounce and a rub, shared by weight, and a turn for whoever is hit off the middle: a tap on the back corner swings a car round, a straight one just pushes it.
        /// </summary>
        void Touch(Kart a, Kart b, float dt)
        {
            if (a.back > 0 || b.back > 0 || a.gone || b.gone) return; float dy = a.pos.y - b.pos.y; if (Mathf.Abs(dy) > 1.15f) return; Vector2 pa = Flat(a.pos), pb = Flat(b.pos), d = pb - pa; if (d.sqrMagnitude > 7.2f) return; Vector2 na = Flat(a.Nose), nb = Flat(b.Nose), n = Vector2.zero; float pen = 99;
            for (int q = 0; q < 4; q++) { Vector2 ax = q == 0 ? na : q == 1 ? Side(na) : q == 2 ? nb : Side(nb); float along = Vector2.Dot(d, ax), over = Reach(a, na, ax) + Reach(b, nb, ax) - Mathf.Abs(along); if (over <= 0) return; if (over < pen - 0.004f) { pen = over; n = along < 0 ? -ax : ax; } }
            // coming down on somebody's roof
            if (Mathf.Abs(dy) > 0.42f) { Kart up = dy > 0 ? a : b, low = dy > 0 ? b : a; if (up.vy < -1.5f && !up.grounded) { up.vy = 6.2f; up.airTime = 0; up.ramped = true; if (low.shield <= 0 && low.safe <= 0) { low.flat = 2.4f; low.speed *= 0.6f; low.squash = 1; low.hitBy = KartItem.Pogo; low.hitFrom = up; } Raise(low, KartEvent.Stomp); } return; }
            hitPoints.Clear(); Corners(a, pa, na, b, pb, nb); Corners(b, pb, nb, a, pa, na); Vector2 c = Vector2.zero; if (hitPoints.Count == 0) c = pa + n * Reach(a, na, n) * 0.5f + (pb - n * Reach(b, nb, n) - pa) * 0.5f; else { foreach (var h in hitPoints) c += h; c /= hitPoints.Count; }
            float ma = a.Mass, mb = b.Mass, ia = a.Inertia, ib = b.Inertia, ka = mb / (ma + mb); a.pos -= new Vector3(n.x, 0, n.y) * (pen * ka); b.pos += new Vector3(n.x, 0, n.y) * (pen * (1 - ka));
            Vector2 ra = c - pa, rb = c - pb, rel = Flat(b.Velocity) + Side(rb) * b.yawRate - Flat(a.Velocity) - Side(ra) * a.yawRate, t = Side(n); float vn = Vector2.Dot(rel, n), vt = Vector2.Dot(rel, t); Vector3 at = new Vector3(c.x, Mathf.Max(a.pos.y, b.pos.y) + 0.38f, c.y);
            if (Mathf.Abs(vt) > 1.2f || vn < -0.6f) { a.contact.at = b.contact.at = at; a.contact.rub = b.contact.rub = 0.08f; a.contact.way = new Vector3(-n.x, 0, -n.y); b.contact.way = new Vector3(n.x, 0, n.y); } if (vn >= 0) return;
            float hit = -vn, e = Mathf.Lerp(0.22f, 0.55f, Mathf.Clamp01((hit - 1) / 9)), aa = Arm(ra, n), ab = Arm(rb, n), j = (1 + e) * hit / (1 / ma + 1 / mb + aa * aa / ia + ab * ab / ib), ta = Arm(ra, t), tb = Arm(rb, t), jt = Mathf.Clamp(-vt / (1 / ma + 1 / mb + ta * ta / ia + tb * tb / ib), -0.30f * j, 0.30f * j); Vector2 J = n * j + t * jt;
            float lean = Mathf.Clamp01((hit - 0.6f) / 1.5f); /* only a real blow turns a car: two that lean on each other may both still steer */ a.Struck(new Vector3(-J.x, 0, -J.y) / ma, -Arm(ra, J) / ia * lean, hit); b.Struck(new Vector3(J.x, 0, J.y) / mb, Arm(rb, J) / ib * lean, hit); a.contact.power = b.contact.power = hit;
            if (hit > 1.6f && a.bumpWait <= 0 && b.bumpWait <= 0) { a.bumpWait = b.bumpWait = 0.14f; Raise(a, KartEvent.Bump, hit); Raise(b, KartEvent.Bump, hit); if (rules.mode == KartMode.Fish && hit > 4) { bool mine = Vector2.Dot(Flat(a.Velocity), n) > -Vector2.Dot(Flat(b.Velocity), n); Kart by = mine ? a : b, to = mine ? b : a; if (to.fish > 0 && to.safe <= 0 && to.shield <= 0) { int m = Mathf.Min(to.fish, hit > 8 ? 2 : 1); to.fish -= m; by.fish += m; Raise(to, KartEvent.Steal, m); } } }
        }
        static void Corners(Kart a, Vector2 p, Vector2 n, Kart b, Vector2 q, Vector2 m) { Vector2 s = Side(n), u = Side(m); for (int i = 0; i < 4; i++) { Vector2 c = p + n * (i < 2 ? a.Long : -a.Long) + s * (i % 2 == 0 ? Kart.HalfWide : -Kart.HalfWide), r = c - q; if (Mathf.Abs(Vector2.Dot(r, m)) < b.Long + 0.03f && Mathf.Abs(Vector2.Dot(r, u)) < Kart.HalfWide + 0.03f) hitPoints.Add(c); } }

        /// <summary>Things that stand beside the road and fly when a car runs into them.</summary>
        public class Cone { public Vector3 home, pos, last, vel, spin; public Quaternion rot = Quaternion.identity, rot0 = Quaternion.identity; public int kind, near; public float away, hold, fresh = 1; public bool loose; } public readonly List<Cone> cones = new List<Cone>();
        void PutCones()
        {
            var T = track; void Put(float s, float lat, int kind) { s = T.Wrap(s); if (T.Missing(s) || T.RampAt(s) > 0) return; Vector3 p = T.Point(s, lat); cones.Add(new Cone { home = p, pos = p, last = p, kind = kind, near = T.I((int)(s / T.Step)), rot = Quaternion.Euler(0, R(0, 360), 0) }); }
            for (int i = 0; i < T.N; i++)
            {
                if (Mathf.Abs(T.K[i]) < 0.045f || cones.Count > 44) continue; bool peak = true; for (int k = -14; k <= 14; k++) { float q = Mathf.Abs(T.K[T.I(i + k)]), m = Mathf.Abs(T.K[i]); if (q > m || (k < 0 && q == m)) peak = false; } if (!peak) continue; float side = Mathf.Sign(T.K[i]), s0 = i * T.Step, edge = T.G[i] > 0.7f ? T.W[i] + 0.38f : T.W[i] - 0.28f; int kind = cones.Count / 4 % 3;
                for (int k = -1; k <= 1; k++) Put(s0 + k * 2.3f, side * edge, kind); if (T.G[i] > 0.7f) Put(s0 + 9, -side * edge, (kind + 1) % 3);
            }
            for (int e = -1; e <= 1; e += 2) for (int k = 0; k < 2; k++) if (T.G[T.I(20 + k * 3)] > 0.7f) Put(20 + k * 3, e * (T.W[20] + 0.38f), 0);
        }
        void Cones(float dt)
        {
            foreach (var c in cones)
            {
                c.last = c.pos; c.rot0 = c.rot; c.hold -= dt; c.fresh = Mathf.Min(1, c.fresh + dt * 3);
                if (c.hold <= 0) foreach (var k in karts)
                {
                    if (k.gone || k.back > 0) continue; Vector3 d = c.pos - k.pos; if (d.sqrMagnitude > 3.2f || Mathf.Abs(d.y) > 0.9f) continue; Vector3 n = k.Nose; float z = d.x * n.x + d.z * n.z, x = d.x * n.z - d.z * n.x; if (Mathf.Abs(z) > k.Long + 0.24f || Mathf.Abs(x) > Kart.HalfWide + 0.24f) continue;
                    float v = Mathf.Abs(k.speed); Vector3 v0 = k.Velocity; if (v < 0.8f) continue; Vector3 outward = new Vector3(n.z, 0, -n.x) * Mathf.Sign(x); c.vel = v0 * R(0.85f, 1.2f) + outward * R(1, 2.5f + v * 0.12f) + Vector3.up * R(1.6f, 2.5f + v * 0.18f); c.spin = new Vector3(R(-1, 1), R(-0.5f, 0.5f), R(-1, 1)) * (4 + v * 0.7f); c.loose = true; c.hold = 0.35f; c.away = 7; k.speed *= c.kind == 0 ? 0.985f : 0.955f; k.Struck(outward * -0.35f, R(-0.25f, 0.25f), 0.5f); Raise(k, KartEvent.Cone, cones.IndexOf(c)); break;
                }
                if (!c.loose) continue; c.away -= dt; if (c.away <= 0) { c.loose = false; c.pos = c.last = c.home; c.rot = c.rot0 = Quaternion.identity; c.vel = Vector3.zero; c.fresh = 0; continue; }
                c.vel.y -= 19 * dt; c.pos += c.vel * dt; if (c.spin.sqrMagnitude > 0.01f) c.rot = Quaternion.AngleAxis(c.spin.magnitude * Mathf.Rad2Deg * dt, c.spin.normalized) * c.rot;
                track.Locate(c.pos, ref c.near, out float s, out float lat); float edge = track.At(track.W, s) + track.At(track.G, s), gy = track.Ground(s); if (Mathf.Abs(lat) > edge + 0.2f || track.Missing(s)) continue; Vector3 r = track.Right(s) * Mathf.Sign(lat); if (track.Walled(s) && Mathf.Abs(lat) > edge - 0.25f && c.pos.y < gy + 0.9f) { float into = Vector3.Dot(c.vel, r); if (into > 0) c.vel -= r * into * 1.45f; }
                float floor = gy + 0.10f; if (c.pos.y < floor && c.pos.y > gy - 0.8f) { c.pos.y = floor; if (c.vel.y < -1.2f) { c.vel.y *= -0.42f; c.vel.x *= 0.72f; c.vel.z *= 0.72f; c.spin *= 0.62f; } else { c.vel.y = 0; float k = Mathf.Exp(-3.5f * dt); c.vel.x *= k; c.vel.z *= k; c.spin *= k; } }
            }
        }

        /// <summary>Behind another car the air is thinner: stay there for a second and you go faster.</summary>
        void Draft(Kart k, float dt)
        {
            bool on = false; if (k.speed > 11 && k.back <= 0 && k.spin <= 0 && !k.falling) foreach (var q in karts) { if (q == k || q.gone || q.speed < 10 || q.back > 0) continue; float d = track.Delta(k.s, q.s); if (d > 1.5f && d < (k.magnet > 0 ? 17 : 9.5f) && Mathf.Abs(q.lat - k.lat) < (k.magnet > 0 ? 2.4f : 1.15f)) on = true; }
            float was = k.draft; k.draft = Mathf.MoveTowards(k.draft, on ? 1 : 0, dt * (on ? 0.9f : 0.8f)); if (was < 0.7f && k.draft >= 0.7f) Raise(k, KartEvent.Draft);
        }
        void Pads(Kart k) { if (!k.grounded || k.back > 0) return; foreach (var p in track.def.pads) { float d = track.Delta(p.s, k.s); if (d > -0.4f && d < 3.4f && Mathf.Abs(k.lat - p.lat) < 1.75f) { if (k.boost < 0.55f) Raise(k, KartEvent.Pad); k.Boost(0.95f); } } }
        void Pick(Kart k, float dt)
        {
            if (k.back > 0.3f || k.Finished) return; foreach (var b in boxes) if (b.away <= 0 && (b.p - k.pos).sqrMagnitude < 1.95f) { b.away = rules.items == 2 ? 1.4f : 3.5f; Raise(k, KartEvent.Box, boxes.IndexOf(b)); if (k.item == KartItem.None && k.rolling == KartItem.None) { k.rolling = Draw(k); k.roll = rules.items == 2 ? 0.6f : 1.15f; } }
            foreach (var f in fish)
            {
                if (f.away > 0) continue; Vector3 d = k.pos + Vector3.up * 0.6f - f.p; float m = d.sqrMagnitude; if (k.magnet > 0 && m < 92) { f.pulled = true; f.p += d.normalized * Mathf.Min(Mathf.Sqrt(m), (17 + 60 / (1 + m * 0.2f)) * dt); }
                if (m < 1.6f) { f.away = rules.mode == KartMode.Fish ? 5 : 7; f.pulled = false; k.fish = Mathf.Min(FishCap, k.fish + 1); Raise(k, KartEvent.Fish, fish.IndexOf(f)); }
            }
        }
        void Laps(Kart k)
        {
            if (k.Finished) return; int done = Mathf.FloorToInt(k.progress / track.Length); if (done < k.lap) return; float t = clock - k.lapStart; k.lapStart = clock; k.bestLap = Mathf.Min(k.bestLap, t); bool endless = rules.mode == KartMode.Fish || rules.mode == KartMode.Knockout; if (!endless && k.lap >= laps) { k.finishTime = clock; Places(); Raise(k, KartEvent.Finish); return; } k.lap++; Raise(k, !endless && k.lap == laps ? KartEvent.FinalLap : KartEvent.Lap, t);
        }
        /// <summary>Final table as soon as the player is through: the others get the time they are heading for.</summary>
        public List<(Kart kart, float time, bool real)> Table()
        {
            if (rules.mode == KartMode.Fish || rules.mode == KartMode.Knockout) return karts.OrderBy(k => k.place).Select(k => (k, k.Finished ? k.finishTime : clock, k.Finished)).ToList();
            return karts.Select(k => (k, k.Finished ? k.finishTime : clock + (track.Length * laps - k.progress) / (k.who.top * Mathf.Max(0.8f, k.handicap) * 0.97f), k.Finished)).OrderBy(x => x.Item2).ToList();
        }
    }
}
