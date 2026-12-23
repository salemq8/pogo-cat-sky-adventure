using UnityEngine;

namespace PogoCat
{
    public enum KartItem { None, Tuna, Yarn, Bubble }
    public enum KartEvent { Hop, Land, DriftLevel, MiniTurbo, Boost, Pad, Wall, Bump, Hit, ShieldPop, Box, Item, Use, Fish, Fell, Back, Trick, Lap, FinalLap, Finish, Beep, Go, Stall }
    public struct KartInput { public float gas, steer; public bool drift, item; }

    /// <summary>The four drivers. Small differences only: everybody can win with everybody.</summary>
    public class KartDriver
    {
        public string id, name, about; public Color paint, accent, ui; public bool gloss; public float voice = 1, top = 17, accel = 11.5f, turn = 1.76f, weight = 1, charge = 1; public string hurt, happy; public int[] bars;
        static Color H(string h) => UIKit.H(h);
        public static readonly KartDriver[] All =
        {
            new KartDriver { id = "cat", name = "char_cat", about = "kd_cat", paint = H("FF8A3D"), accent = H("2FB5AC"), ui = H("FF8A3D"), top = 17.0f, accel = 13.0f, turn = 1.78f, weight = 0.85f, hurt = "meow_ouch", happy = "meow_happy", bars = new[] { 3, 5, 4 } },
            new KartDriver { id = "basbousa", name = "char_basbousa", about = "kd_basbousa", paint = H("FF6F91"), accent = H("FFD35C"), ui = H("FF6F91"), voice = 1.16f, top = 16.85f, accel = 12.0f, turn = 1.95f, weight = 0.8f, hurt = "meow_ouch", happy = "meow_happy", bars = new[] { 3, 4, 5 } },
            new KartDriver { id = "salem", name = "npc_salem", about = "kd_salem", voice = 1.14f, paint = H("3E8FE0"), accent = H("FFC63D"), ui = H("3E8FE0"), top = 17.45f, accel = 10.8f, turn = 1.68f, weight = 1.1f, hurt = "bump", happy = "omar_cheer", bars = new[] { 5, 3, 3 } },
            new KartDriver { id = "omar", name = "npc_omar", about = "kd_omar", paint = H("0E0F12"), accent = H("6C727C"), ui = H("33363E"), gloss = true, top = 17.2f, accel = 11.2f, turn = 1.73f, weight = 1.25f, charge = 1.15f, hurt = "bump", happy = "omar_cheer", bars = new[] { 4, 3, 4 } },
        };
        public static int Index(string id) => System.Array.FindIndex(All, d => d.id == id);
        public static KartDriver Get(string id) => All[Mathf.Max(0, Index(id))];
    }

    /// <summary>One kart: arcade handling in the space of the track. No rigidbody, so every kart behaves the same on every computer.</summary>
    public class Kart
    {
        public const float Gravity = 22, Radius = 0.78f; public static readonly float[] Levels = { 0.85f, 1.75f, 2.9f };
        public readonly KartWorld world; public readonly KartDriver who; public readonly int id; public bool human; public KartAI ai; public KartInput input;
        // motion: the kart travels along dir, its nose points along dir + slip
        public Vector3 pos, last, push; public float dir, slip, lastYaw, speed, vy, steer, s, lat, progress, airTime, groundUp; public int near; public bool grounded = true, falling;
        public int driftSide, driftLevel; public float charge, boost, spin, shield, stun, back, safe, trick, squash; public bool ramped; bool driftHeld, itemHeld; float fallFor;
        // race
        public int lap = 1, place = 1, fish, falls, bumps, hits; public float finishTime = -1, lapStart, bestLap = 999, stuck, handicap = 1; public KartItem item, rolling; public float roll; public float Yaw => dir + slip; public bool Finished => finishTime >= 0; public float Top => who.top * (1 + 0.006f * fish) * handicap;
        public Vector3 Forward => new Vector3(Mathf.Sin(dir), 0, Mathf.Cos(dir)); public Vector3 Nose => new Vector3(Mathf.Sin(Yaw), 0, Mathf.Cos(Yaw)); KartTrack T => world.track;

        public Kart(KartWorld w, KartDriver d, int n) { world = w; who = d; id = n; }

        public void PlaceAt(float at, float side, float up = 0)
        {
            s = T.Wrap(at); near = T.I((int)(s / T.Step)); lat = side; pos = last = T.Point(s, side, up); dir = T.Heading(s); slip = lastYaw = 0; lastYaw = dir; speed = vy = steer = airTime = fallFor = stuck = charge = boost = spin = 0; push = Vector3.zero; driftSide = driftLevel = 0; grounded = up <= 0; falling = false; trick = 0;
        }
        /// <summary>Lowered back onto the road by a bubble.</summary>
        public void Rescue() { PlaceAt(T.Safe(s), 0, 2.4f); back = 1.0f; safe = 2.4f; world.Raise(this, KartEvent.Back); }

        public void Boost(float seconds) { boost = Mathf.Max(boost, seconds); speed = Mathf.Max(speed, Top * 0.8f); }
        /// <summary>A hit from a yarn ball. Returns false when the bubble took it.</summary>
        public bool Hit()
        {
            if (safe > 0 || spin > 0 || back > 0) return false; if (shield > 0) { shield = 0; safe = 0.6f; world.Raise(this, KartEvent.ShieldPop); return false; }
            spin = 1.05f; safe = 2.3f; speed *= 0.35f; boost = 0; driftSide = driftLevel = 0; charge = 0; int lose = Mathf.Min(3, fish); fish -= lose; hits++; world.Raise(this, KartEvent.Hit, lose); return true;
        }

        public float TurnRate(float v) => who.turn * Mathf.Clamp01(Mathf.Abs(v) / 4.5f) * Mathf.Lerp(1.15f, 0.78f, Mathf.Abs(v) / 23);
        public const float DriftMin = 0.45f, DriftMax = 1.95f; public float DriftRate => 0.62f * who.turn;

        public void Step(float dt, bool started)
        {
            last = pos; lastYaw = Yaw; var i = input; if (!started) { i = default; }
            if (spin > 0) { spin -= dt; i = default; } if (back > 0) { back -= dt; i = default; } if (stun > 0) { stun -= dt; i.gas = 0; } safe = Mathf.Max(0, safe - dt); shield = Mathf.Max(0, shield - dt); boost = Mathf.Max(0, boost - dt); trick = Mathf.Max(0, trick - dt);
            steer = Mathf.MoveTowards(steer, Mathf.Clamp(i.steer, -1, 1), dt * (Mathf.Abs(i.steer) < 0.1f ? 9 : 6.5f)); bool pressed = i.drift && !driftHeld; driftHeld = i.drift;

            // ---- items ----
            if (roll > 0) { roll -= dt; if (roll <= 0) { item = rolling; rolling = KartItem.None; world.Raise(this, KartEvent.Item); } } if (i.item && !itemHeld && item != KartItem.None) { var u = item; item = KartItem.None; world.Use(this, u); } itemHeld = i.item;

            // ---- engine ----
            float half = T.At(T.W, s), edge = half + T.At(T.G, s); bool rough = grounded && Mathf.Abs(lat) > half + 0.15f; float top = Top; if (boost > 0) top += 6; else if (rough) top *= 0.62f; if (driftSide == 0) top *= 1 - 0.05f * Mathf.Abs(steer);
            if (spin > 0) speed = Mathf.MoveTowards(speed, 0, 6 * dt);
            else if (!grounded) speed = Mathf.MoveTowards(speed, Mathf.Min(speed, top), 2 * dt);
            else if (boost > 0) speed = Mathf.MoveTowards(speed, top, 30 * dt);
            else if (speed > top) speed = Mathf.MoveTowards(speed, top, (rough ? 17 : 7) * dt);
            else if (i.gas > 0.05f) speed = speed < 0 ? speed + 26 * dt : Mathf.Min(top, speed + (who.accel * (1 - Mathf.Pow(speed / top, 1.7f)) + 0.5f) * i.gas * dt);
            else if (i.gas < -0.05f) speed = speed > 0.3f ? speed - 25 * dt : Mathf.Max(-6, speed - 9 * dt);
            else speed = Mathf.MoveTowards(speed, 0, 5 * dt);

            // ---- hop, drift, mini turbo ----
            if (pressed) { if (grounded && speed > 6 && driftSide == 0) { vy = groundUp + 2.7f; grounded = false; airTime = 0; ramped = false; world.Raise(this, KartEvent.Hop); } else if (!grounded && ramped && trick <= 0 && airTime < 0.6f) { trick = 0.62f; charge = -1; world.Raise(this, KartEvent.Trick); } }
            if (driftSide == 0 && i.drift && grounded && speed > 7 && Mathf.Abs(i.steer) > 0.25f && spin <= 0 && charge >= 0) { driftSide = i.steer > 0 ? 1 : -1; charge = 0; driftLevel = 0; }
            if (driftSide != 0)
            {
                float t = steer * driftSide; if (grounded) charge += dt * who.charge * (1 + 0.5f * Mathf.Max(0, t)); int lv = charge > Levels[2] ? 3 : charge > Levels[1] ? 2 : charge > Levels[0] ? 1 : 0; if (lv > driftLevel) { driftLevel = lv; world.Raise(this, KartEvent.DriftLevel, lv); }
                if (!i.drift || speed < 5.5f || spin > 0) { if (driftLevel > 0 && spin <= 0 && speed > 5) { Boost(driftLevel == 1 ? 0.65f : driftLevel == 2 ? 1.15f : 1.8f); world.Raise(this, KartEvent.MiniTurbo, driftLevel); } driftSide = driftLevel = 0; charge = 0; }
            }
            if (!i.drift && charge < 0 && grounded) charge = 0;

            // ---- direction ----
            float rate; if (driftSide != 0) rate = driftSide * DriftRate * Mathf.Lerp(DriftMin, DriftMax, (steer * driftSide + 1) * 0.5f) * Mathf.Clamp01(speed / 9); else rate = steer * TurnRate(speed) * (speed < -0.2f ? -1 : 1); if (!grounded) rate *= 0.45f;
            dir += rate * dt; float want = driftSide != 0 ? driftSide * (0.32f + 0.17f * steer * driftSide) : 0, ns = Mathf.Lerp(slip, want, 1 - Mathf.Exp(-dt * (driftSide != 0 ? 8 : 6))); if (driftSide == 0) dir += (slip - ns) * 0.5f; slip = ns; dir = Mathf.Repeat(dir + Mathf.PI, 2 * Mathf.PI) - Mathf.PI;

            // ---- move along the ground, then look where that is on the track ----
            if (back > 0.25f) { return; }
            Vector3 f = Forward; pos.x += (f.x * speed + push.x) * dt; pos.z += (f.z * speed + push.z) * dt; push *= Mathf.Exp(-5 * dt); float s0 = s; T.Locate(pos, ref near, out s, out lat); float ds = T.Delta(s0, s); progress += ds;
            float limit = edge - 0.45f; if (T.Walled(s) && !falling && Mathf.Abs(lat) > limit && Mathf.Abs(lat) < limit + 2.5f) Fence(limit);
            bool ground = !falling && !T.Missing(s) && Mathf.Abs(lat) < edge + 0.2f; float gy = T.Ground(s); if (grounded && ground) { float up = (gy - pos.y) / dt; groundUp = Mathf.Lerp(groundUp, Mathf.Clamp(up, -9, 9), 1 - Mathf.Exp(-dt * 40)); }
            float y = pos.y + vy * dt - 0.5f * Gravity * dt * dt; vy -= Gravity * dt; squash = Mathf.MoveTowards(squash, 0, dt * 3.5f);
            if (ground && y <= gy && pos.y > gy - 0.7f)
            {
                if (!grounded) { float v = groundUp > 0 ? -vy : -vy + groundUp; v = Mathf.Max(0, v); if (airTime > 0.12f) { squash = Mathf.Clamp01(v / 11); world.Raise(this, KartEvent.Land, v); } if (charge < 0 && spin <= 0) { Boost(0.9f); charge = i.drift ? -0.5f : 0; world.Raise(this, KartEvent.MiniTurbo, 2); } groundUp = 0; }
                pos.y = gy; vy = Mathf.Clamp(groundUp, -9, 9); grounded = true; airTime = 0; ramped = false; fallFor = 0;
            }
            else
            {
                if (grounded) { grounded = false; airTime = 0; ramped = groundUp > 2.2f; } pos.y = y; airTime += dt; if (y < gy - 0.7f) falling = true;
                if (falling) { fallFor += dt; if (fallFor > 0.9f) { falls++; world.Raise(this, KartEvent.Fell); fish = Mathf.Max(0, fish - 2); Rescue(); return; } }
            }
            if (started && !Finished && Mathf.Abs(speed) < 1.2f && back <= 0) stuck += dt; else stuck = 0;
        }

        /// <summary>Slide along the fence, lose speed by how straight it was hit.</summary>
        void Fence(float limit)
        {
            float side = Mathf.Sign(lat); Vector3 r = T.Right(s); float over = Mathf.Abs(lat) - limit; pos.x -= r.x * side * over; pos.z -= r.z * side * over; lat = side * limit; float rel = KartTrack.Turn(T.Heading(s), dir), a = speed >= 0 ? rel : KartTrack.Turn(0, rel + Mathf.PI);
            float into = Mathf.Sin(a) * side * Mathf.Abs(speed); if (into < 0.05f) return; float k = Mathf.Clamp01(into / Mathf.Max(4, Mathf.Abs(speed))); if (Mathf.Abs(a) < Mathf.PI * 0.5f) dir -= rel * Mathf.Min(1, 0.9f + k * 0.3f); speed *= 1 - 0.55f * k * k - 0.02f; push -= r * side * (0.6f + into * 0.28f);
            if (into > 3.2f) { bumps++; driftSide = 0; driftLevel = 0; charge = 0; squash = Mathf.Max(squash, 0.25f); world.Raise(this, KartEvent.Wall, into); }
        }
    }
}
