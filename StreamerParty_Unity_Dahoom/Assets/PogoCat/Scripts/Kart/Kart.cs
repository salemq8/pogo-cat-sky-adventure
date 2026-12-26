using UnityEngine;

namespace PogoCat
{
    public enum KartItem { None, Tuna, Yarn, Bubble, Dates, Karak, Falcon, Magnet, Horn, Dust, Pogo }
    public enum KartEvent { Hop, Land, DriftLevel, MiniTurbo, Boost, Pad, Wall, Bump, Hit, ShieldPop, Box, Item, Use, Fish, Fell, Back, Trick, Lap, FinalLap, Finish, Beep, Go, Stall, Draft, Spill, Swoop, Blast, Dusty, Stomp, Steal, Out, Tick, Cone }
    public struct KartInput { public float gas, steer; public bool drift, item; }

    /// <summary>The drivers. Small differences only: everybody can win with everybody. Their number is KartDriver.All.Length everywhere, so one more needs a line here, his model and his car.</summary>
    public class KartDriver
    {
        public string id, name, about; public Color paint, accent, ui; public bool gloss; public float voice = 1, top = 17, accel = 11.5f, turn = 1.76f, weight = 1, charge = 1; public string hurt, happy; public int[] bars; public KartCar car; /// <summary>How one of the people sits and steers; null for the cats.</summary>
        public KartHuman body;
        static Color H(string h) => UIKit.H(h); static Vector3 P(float x, float y, float z) => new Vector3(x, y, z);
        public static readonly KartDriver[] All =
        {
            new KartDriver { id = "cat", name = "char_cat", about = "kd_cat", paint = H("FF8A3D"), accent = H("2FB5AC"), ui = H("FF8A3D"), top = 17.0f, accel = 13.0f, turn = 1.78f, weight = 0.85f, hurt = "meow_ouch", happy = "meow_happy", bars = new[] { 3, 5, 4 }, car = new KartCar { front = P(0.53f, 0.27f, 0.60f), rear = P(0.555f, 0.315f, -0.56f), pipe = P(0.285f, 0.68f, -1.00f), pipeUp = 62, lean = 0.34f, dive = 0.30f, spring = 85, damp = 7.5f, tone = 0.95f } },
            new KartDriver { id = "basbousa", name = "char_basbousa", about = "kd_basbousa", paint = H("FF6F91"), accent = H("FFF0DC"), ui = H("FF6F91"), voice = 1.16f, top = 16.85f, accel = 12.0f, turn = 1.95f, weight = 0.8f, hurt = "meow_ouch", happy = "meow_happy", bars = new[] { 3, 4, 5 }, car = new KartCar { front = P(0.545f, 0.235f, 0.60f), rear = P(0.545f, 0.255f, -0.56f), pipe = P(0.115f, 0.15f, -1.09f), pipeUp = 4, lean = 0.26f, dive = 0.26f, spring = 110, damp = 10, tone = 1.10f } },
            new KartDriver { id = "salem", name = "npc_salem", about = "kd_salem", body = new KartHuman(), voice = 1.14f, paint = H("3E8FE0"), accent = H("FFC63D"), ui = H("3E8FE0"), top = 17.45f, accel = 10.8f, turn = 1.68f, weight = 1.1f, hurt = "bump", happy = "omar_cheer", bars = new[] { 5, 3, 3 }, car = new KartCar { front = P(0.54f, 0.235f, 0.60f), rear = P(0.55f, 0.280f, -0.56f), pipe = P(0.012f, 0.515f, -1.10f), pipeUp = 9, lean = 0.08f, dive = 0.12f, spring = 260, damp = 22, tone = 1.30f } },
            new KartDriver { id = "omar", name = "npc_omar", about = "kd_omar", body = new KartHuman(), paint = H("0E0F12"), accent = H("6C727C"), ui = H("33363E"), gloss = true, top = 17.2f, accel = 11.2f, turn = 1.73f, weight = 1.25f, charge = 1.15f, hurt = "bump", happy = "omar_cheer", bars = new[] { 4, 3, 4 }, car = new KartCar { front = P(0.575f, 0.245f, 0.60f), rear = P(0.59f, 0.275f, -0.56f), pipe = P(0.302f, 0.285f, -1.10f), pipeUp = 2, lean = 0.15f, dive = 0.20f, spring = 170, damp = 15, tone = 0.72f } },
            new KartDriver { id = "noni", name = "char_noni", about = "kd_noni", voice = 1.07f, paint = H("C5060F"), accent = H("F6B71C"), ui = H("D42A34"), gloss = true, top = 17.15f, accel = 11.9f, turn = 1.84f, weight = 0.95f, hurt = "meow_ouch", happy = "meow_happy", bars = new[] { 4, 4, 4 }, car = new KartCar { front = P(0.570f, 0.245f, 0.60f), rear = P(0.600f, 0.275f, -0.56f), pipe = P(0.328f, 0.222f, -1.10f), pipeUp = 2, lean = 0.13f, dive = 0.17f, spring = 200, damp = 17, tone = 1.16f } },
            new KartDriver { id = "dhari", name = "npc_dhari", about = "kd_dhari", body = new KartHuman(), voice = 1.0f, paint = H("FF4FA8"), accent = H("FF9ACB"), ui = H("F0489C"), gloss = true, top = 17.2f, accel = 12.0f, turn = 1.70f, weight = 1.35f, hurt = "dhari_oops", happy = "dhari_cheer", bars = new[] { 4, 4, 3 }, car = new KartCar { front = P(0.570f, 0.285f, 0.66f), rear = P(0.570f, 0.285f, -0.62f), pipe = P(0.745f, 0.185f, -0.24f), pipeUp = 3, lean = 0.27f, dive = 0.28f, spring = 105, damp = 9.5f, tone = 0.80f, seat = 0.06f } },
            new KartDriver { id = "dahoom", name = "npc_dahoom", about = "kd_dahoom", voice = 0.90f, paint = H("1B1817"), accent = H("5FB548"), ui = H("5FB548"), top = 17.3f, accel = 11.5f, turn = 1.75f, weight = 1.1f, hurt = "dhari_oops", happy = "omar_cheer", bars = new[] { 5, 3, 4 }, car = new KartCar { front = P(0.534f, 0.237f, 0.781f), rear = P(0.534f, 0.237f, -0.781f), pipe = P(0.422f, 0.179f, -1.224f), pipeUp = 2, seat = 0.043f, back = 0.10f, longer = 0.15f, lean = 0.16f, dive = 0.20f, spring = 165, damp = 14.5f, tone = 0.74f },
                body = new KartHuman { wheel = new Vector3(0, 0.650f, 0.145f), tilt = 20, turn = 27, gripIn = 0.078f, gripDown = -0.014f, roll = 25, follow = 0.35f, ankle = new Vector3(0.112f, 0.325f, 0.050f), elbow = new Vector3(0.9f, -1, -0.25f) } },   // fists with a hollow of their own and shorter arms: the wheel stands lower, closer and steeper and turns less, the rim runs above the palm
        };
        public static int Index(string id) => System.Array.FindIndex(All, d => d.id == id);
        public static KartDriver Get(string id) => All[Mathf.Max(0, Index(id))];
    }

    /// <summary>What only this driver's car has: wheel centres (the height is the radius), exhausts, how soft it stands on its springs, the note of its engine, and where the cabin stands: seat = how much higher, back = how much further back than in the other cars. Both may be negative. longer = how much further its nose and its tail reach when it touches something.</summary>
    public class KartCar { public Vector3 front, rear, pipe; public float pipeUp, lean, dive, spring, damp, tone, seat, back, longer; /// <summary>Moves the seat, the steering wheel, the pedals, the driver and everything that belongs to him.</summary>
        public Vector3 Cabin => new Vector3(0, seat, -back); }

    /// <summary>
    /// How one of the people sits at the wheel. All these numbers stand here and nowhere else; a hand or a leg of another shape gets its own. Places are metres of the cabin (x is for the right side, the left one is mirrored), angles are degrees.
    /// size: against his model in the levels. seat: his hips. lean: his back. wheel, tilt, rim, turn: where the steering wheel stands, how far it leans away from him, its radius and how far it turns.
    /// gripIn, gripDown: where the rim runs through the closed hand, in metres of the character, seen from the wrist: how far towards the fingers, and how far below it (negative: above it). roll: how far the hand lies over the rim. follow: how much of the turn of the wheel the hand gives back in the wrist.
    /// ankle, foot: on the pedals (x = toes outwards, y = turned about the axle, negative = toes up). elbow, knee: which way they point (outwards, up, ahead).
    /// </summary>
    public class KartHuman
    {
        public float size = 0.68f, lean = 4, tilt = 28, rim = SteerRim, turn = 33, gripIn = 0.072f, gripDown = 0.064f, roll = 34, follow = 0.55f; public Vector2 foot = new Vector2(10, -24);
        public Vector3 seat = new Vector3(0, 0.445f, -0.145f), wheel = new Vector3(0, 0.665f, 0.195f), ankle = new Vector3(0.118f, 0.300f, 0.095f), elbow = new Vector3(0.55f, -1, -0.25f), knee = new Vector3(0.45f, 1, 0.35f);
        /// <summary>Radius of the steering wheel mesh: another rim makes the wheel larger or smaller with it.</summary>
        public const float SteerRim = 0.135f;
    }

    /// <summary>One kart: arcade handling in the space of the track. No rigidbody, so every kart behaves the same on every computer.</summary>
    public class Kart
    {
        public const float Gravity = 22, HalfWide = 0.64f, HalfLong = 1.08f; public static readonly float[] Levels = { 0.60f, 1.30f, 2.20f }, Turbo = { 0.65f, 1.15f, 1.80f };
        public readonly KartWorld world; public readonly KartDriver who; public readonly int id; public bool human; public KartAI ai; public KartInput input;
        // motion: the kart travels along dir, its nose points along dir + slip. The front wheels turn the nose (with some inertia, more for heavy cars),
        // the grip of the tyres then pulls the direction of travel after it, but only as hard as the ground allows. That gap is what you see and hear as sliding.
        public float yawRate, slipRate, turnRate, settle, wallFor, grade, draft, sideAcc, slide, wheelspin, landed; float touchGrip = 1;
        // chosen by measuring: 36 computer races end with 0 falls and 10 hits on the fence
        const float GripRoad = 18, GripGrass = 5.5f, HoldRoad = 38, HoldGrass = 16, TauTurn = 0.035f, TauDrift = 0.080f, Scrub = 0.30f, Align = 9;
        /// <summary>Heavy cars win a push, and a car on a boost hits like a bigger one.</summary>
        public float Mass => Mathf.Pow(who.weight, 1.6f) * (boost > 0 ? 1.45f : 1); /// <summary>Half the length of this car, for everything it can touch.</summary>
        public float Long => HalfLong + who.car.longer; public float Inertia => Mass * (HalfWide * HalfWide + Long * Long) / 3; public Vector3 Velocity => Forward * speed + push;
        /// <summary>The last place this car was touched: where, which way it was pushed, how hard, and how long it is still scraping along something.</summary>
        public struct Contact { public Vector3 at, way; public float power, rub; } public Contact contact; public float loose, bumpWait;
        // items
        public float magnet, dusty, flat, blast; public int count; public KartItem hitBy; public Kart hitFrom; public bool pogo, gone; public float goneAt;
        public Vector3 pos, last, push; public float dir, slip, lastYaw, speed, vy, steer, s, lat, progress, airTime, groundUp; public int near; public bool grounded = true, falling;
        public int driftSide, driftLevel; public float charge, boost, spin, shield, stun, back, safe, trick, squash; public bool ramped; bool driftHeld, itemHeld, hopped; float fallFor;
        // race
        public int lap = 1, place = 1, fish, falls, bumps, hits; public float finishTime = -1, lapStart, bestLap = 999, stuck, handicap = 1; public KartItem item, rolling; public float roll; public float Yaw => dir + slip; public bool Finished => finishTime >= 0; public float Top => who.top * (1 + 0.006f * Mathf.Min(fish, 10)) * handicap;
        public Vector3 Forward => new Vector3(Mathf.Sin(dir), 0, Mathf.Cos(dir)); public Vector3 Nose => new Vector3(Mathf.Sin(Yaw), 0, Mathf.Cos(Yaw)); KartTrack T => world.track;

        public Kart(KartWorld w, KartDriver d, int n) { world = w; who = d; id = n; }

        public void PlaceAt(float at, float side, float up = 0)
        {
            s = T.Wrap(at); near = T.I((int)(s / T.Step)); lat = side; pos = last = T.Point(s, side, up); dir = T.Heading(s); slip = lastYaw = yawRate = slipRate = turnRate = settle = wallFor = grade = draft = sideAcc = slide = wheelspin = 0; touchGrip = 1; lastYaw = dir; speed = vy = steer = airTime = fallFor = stuck = charge = boost = spin = 0; push = Vector3.zero; driftSide = driftLevel = 0; grounded = up <= 0; falling = hopped = false; trick = 0; loose = flat = unwind = 0; pogo = false; contact = default;
        }
        /// <summary>Lowered back onto the road by a bubble.</summary>
        public void Rescue() { PlaceAt(T.Safe(s), 0, 2.4f); back = 1.0f; safe = 2.4f; world.Raise(this, KartEvent.Back); }

        /// <summary>
        /// Takes one blow: dv is the change of velocity it brings, turn the change of the spin. The part along the car becomes speed, the rest shoves it sideways,
        /// and after a hard one the tyres need a moment before they hold the road again.
        /// </summary>
        public void Struck(Vector3 dv, float turn, float power)
        {
            Vector3 f = Forward; float along = Vector3.Dot(dv, f), keep = Mathf.Clamp(along * 0.8f, -Mathf.Abs(speed) * 0.5f, 6); speed += keep; push = Vector3.ClampMagnitude(push + dv - f * along + f * (along - keep) * 0.35f, 9);
            turn = Mathf.Clamp(turn, -3.4f, 3.4f); yawRate = Mathf.Clamp(yawRate + turn, -4.8f, 4.8f); if (driftSide != 0) slipRate = Mathf.Clamp(slipRate + turn * 0.6f, -5, 5); settle = Mathf.Max(settle, 0.4f); if (power > 2.2f) loose = Mathf.Max(loose, Mathf.Clamp01((power - 1.5f) / 9) * 0.55f);
        }
        public void Boost(float seconds) { boost = Mathf.Max(boost, seconds); speed = Mathf.Max(speed, Top * 0.8f); }
        /// <summary>Hit by an item. Returns false when the shield took it.</summary>
        public bool Hit(KartItem by, Kart from)
        {
            if (safe > 0 || spin > 0 || back > 0 || gone) return false; hitBy = by; hitFrom = from; if (shield > 0) { shield = 0; safe = 0.6f; world.Raise(this, KartEvent.ShieldPop); return false; }
            if (driftSide != 0) unwind = 0.30f; spin = SpinTime; safe = 2.3f; speed *= by == KartItem.Karak ? 0.5f : 0.35f; boost = 0; dates(); driftSide = driftLevel = 0; charge = 0; int lose = Mathf.Min(3, fish); fish -= lose; hits++; if (by == KartItem.Falcon) { if (from != null) from.fish = Mathf.Min(world.FishCap, from.fish + lose); if (grounded) { vy = 5.2f; grounded = false; airTime = 0; ramped = false; } } world.Raise(this, KartEvent.Hit, lose); return true;
            void dates() { if (item == KartItem.Dates) { item = KartItem.None; count = 0; } }
        }
        public const float SpinTime = 1.05f;
        public void Jump(float v) { vy = v; grounded = false; airTime = 0; ramped = pogo = true; driftSide = driftLevel = 0; charge = 0; }

        public float TurnRate(float v) => who.turn * Mathf.Clamp01(Mathf.Abs(v) / 4.5f) * Mathf.Lerp(1.15f, 0.78f, Mathf.Abs(v) / 23);
        /// <summary>Drifting: how fast the direction of travel turns, by how far the wheel is turned into the corner (-1 countersteer .. 1 full lock).</summary>
        public float DriftTurn(float t) => who.turn * (t < 0 ? Mathf.Lerp(DriftMid, DriftOut, -t) : Mathf.Lerp(DriftMid, DriftIn + DriftDig * dig, t));
        /// <summary>The other way round: how far to turn the wheel for a wanted rate. For the computer drivers.</summary>
        public float DriftSteer(float rate) { rate /= who.turn; return rate < DriftMid ? -Mathf.InverseLerp(DriftMid, DriftOut, rate) : Mathf.InverseLerp(DriftMid, DriftIn + DriftDig * dig, rate); }
        const float SteerQuick = 6.5f, SteerIn = 4.5f, SteerBack = 14, SteerSlide = 9;
        const float DriftOut = 0.05f, DriftMid = 0.44f, DriftIn = 0.76f, DriftDig = 0.26f, DigFor = 0.6f, ChargeIn = 0.35f, ChargeOut = 0.65f, ChargeStraight = 0.25f, WallTurn = 0.2f; /// <summary>How far the tail hangs out while drifting.</summary>
        /// <summary>How much the road bends to this side around here (1 / radius). Sparks are for corners: swinging from side to side down a straight hardly fills the turbo.</summary>
        float Bend(int side) { float b = 0; for (int i = -8; i <= 14; i += 2) b = Mathf.Max(b, T.K[T.I(near + i)] * side); return b; }
        static float DriftAngle(float t) => 0.54f + 0.21f * t; public float driftFor, dig, unwind; public const float Unwind = 0.28f, Kick = 1.8f, Hold = 0.7f, Settle = 16;

        public void Step(float dt, bool started)
        {
            last = pos; lastYaw = Yaw; if (gone) { pos += Vector3.up * Mathf.Min(7, 1 + (world.clock - goneAt) * 4) * dt; return; } var i = input; loose = Mathf.Max(0, loose - dt); contact.rub = Mathf.Max(0, contact.rub - dt); bumpWait -= dt; magnet = Mathf.Max(0, magnet - dt); dusty = Mathf.Max(0, dusty - dt); flat = Mathf.Max(0, flat - dt); blast = Mathf.Max(0, blast - dt); if (!started) { i = default; }
            if (spin > 0) { spin -= dt; i = default; } if (back > 0) { back -= dt; i = default; } if (stun > 0) { stun -= dt; i.gas = 0; } safe = Mathf.Max(0, safe - dt); shield = Mathf.Max(0, shield - dt); boost = Mathf.Max(0, boost - dt); trick = Mathf.Max(0, trick - dt);
            steer = Mathf.MoveTowards(steer, Mathf.Clamp(i.steer, -1, 1), dt * (driftSide != 0 ? SteerSlide : Mathf.Abs(i.steer) < Mathf.Abs(steer) || i.steer * steer < 0 ? SteerBack : Mathf.Abs(steer) < 0.45f ? SteerQuick : SteerIn)); bool pressed = i.drift && !driftHeld; driftHeld = i.drift;

            // ---- items ----
            if (roll > 0) { roll -= dt; if (roll <= 0) { item = rolling; rolling = KartItem.None; count = item == KartItem.Dates ? 3 : 1; world.Raise(this, KartEvent.Item); } } if (i.item && !itemHeld && item != KartItem.None) { var u = item; if (u == KartItem.Dates && count > 1) count--; else { item = KartItem.None; count = 0; } world.Use(this, u); } itemHeld = i.item;

            // ---- engine ----
            float half = T.At(T.W, s), edge = half + T.At(T.G, s); bool rough = grounded && Mathf.Abs(lat) > half + 0.15f; grade = Mathf.Lerp(grade, grounded ? Mathf.Clamp(groundUp / Mathf.Max(5, Mathf.Abs(speed)), -0.5f, 0.5f) : 0, 1 - Mathf.Exp(-dt * 10)); float top = (Top + 1.5f * draft + (magnet > 0 ? 0.6f : 0)) * (flat > 0 ? 0.62f : 1) * (dusty > 0 && boost <= 0 ? 0.86f : 1); if (boost > 0) top += 6; else if (rough) top *= 0.62f; if (boost <= 0) top -= Mathf.Clamp(grade * 5, -1.6f, 1.0f); if (driftSide == 0) top *= 1 - 0.05f * Mathf.Abs(steer);
            if (spin > 0) speed = Mathf.MoveTowards(speed, 0, 6 * dt);
            else if (!grounded) speed = Mathf.MoveTowards(speed, Mathf.Min(speed, top), 2 * dt);
            else if (boost > 0) speed = Mathf.MoveTowards(speed, top, 30 * dt);
            else if (speed > top) speed = Mathf.MoveTowards(speed, top, (rough ? 17 : 7) * dt);
            else if (i.gas > 0.05f) speed = speed < 0 ? speed + 26 * dt : Mathf.Min(top, speed + (who.accel * (1 - Mathf.Pow(speed / top, 1.7f)) + 0.5f) * i.gas * dt);
            else if (i.gas < -0.05f) speed = speed > 0.3f ? speed - 25 * dt : Mathf.Max(-6, speed - 9 * dt);
            else speed = Mathf.MoveTowards(speed, 0, 5 * dt);
            if (grounded && spin <= 0 && Mathf.Abs(speed) > 0.6f) speed -= grade * 7 * dt; wheelspin = Mathf.MoveTowards(wheelspin, grounded && i.gas > 0.5f && speed > -0.5f && speed < 6.5f && started ? 1 - Mathf.Clamp01(speed / 6.5f) : 0, dt * 6);

            // ---- hop, drift, mini turbo ----
            if (pressed) { if (grounded && speed > 6 && driftSide == 0) { vy = groundUp + 1.6f; grounded = false; airTime = 0; ramped = false; hopped = T.RampAt(s) <= 0; /* on a ramp it is a plain hop: a full drift through the whole flight would end beside the landing */ world.Raise(this, KartEvent.Hop); } else if (!grounded && ramped && trick <= 0 && airTime < 0.6f) { trick = 0.62f; charge = -1; world.Raise(this, KartEvent.Trick); } }
            // the tail comes round with the hop already, nobody waits for the wheels to touch down
            if (driftSide == 0 && i.drift && (grounded || hopped) && speed > 6.5f && Mathf.Abs(i.steer) > 0.2f && spin <= 0 && charge >= 0) { driftSide = i.steer > 0 ? 1 : -1; charge = driftFor = dig = 0; driftLevel = 0; slipRate = driftSide * Kick; }
            if (driftSide != 0)
            {
                float t = steer * driftSide; driftFor += dt; dig = Mathf.MoveTowards(dig, t > 0.6f ? 1 : 0, dt / DigFor); charge += dt * who.charge * (t < 0 ? 1 + ChargeOut * t : 1 + ChargeIn * t) * Mathf.Lerp(ChargeStraight, 1, Bend(driftSide) / 0.026f); int lv = charge > Levels[2] ? 3 : charge > Levels[1] ? 2 : charge > Levels[0] ? 1 : 0; if (lv > driftLevel) { driftLevel = lv; world.Raise(this, KartEvent.DriftLevel, lv); }
                if (!i.drift || speed < 5 || spin > 0) { if (driftLevel > 0 && spin <= 0 && speed > 5) { Boost(Turbo[driftLevel - 1]); world.Raise(this, KartEvent.MiniTurbo, driftLevel); } driftSide = driftLevel = 0; charge = 0; unwind = 0.30f; yawRate = steer * TurnRate(speed) * Hold; }
            }
            if (!i.drift && charge < 0 && grounded) charge = 0;

            // ---- direction ----
            float w = Mathf.Sqrt(who.weight), v0 = Mathf.Max(2, Mathf.Abs(speed)), before = dir; settle = Mathf.Max(0, settle - dt); unwind = Mathf.Max(0, unwind - dt); wallFor = Mathf.Max(0, wallFor - dt); touchGrip = Mathf.MoveTowards(touchGrip, 1, dt * 5);
            if (driftSide != 0)
            {
                // the tail is out. The wheel decides how far, the body swings there like a weight on a spring, and the tyres pull the direction of travel round as far as the
                // nose really points into the corner: at first the car slides on, then it bites; countersteering stands it up and opens the arc
                float t = steer * driftSide, want = DriftAngle(t), f0 = 12.5f / w; slipRate += ((driftSide * want - slip) * f0 * f0 - 2 * 0.72f * f0 * slipRate) * dt; slip += slipRate * dt;
                float rate = driftSide * DriftTurn(t) * Mathf.Clamp(slip * driftSide / want, 0, 1.15f) * Mathf.Clamp01(speed / 9); if (!grounded && !hopped && airTime > 0.12f) rate *= 0.45f; if (wallFor > 0 && lat * driftSide > 0) rate *= WallTurn; /* leaning on the inner fence: slide along it instead of knocking against it again and again */ turnRate = Mathf.Lerp(turnRate, rate, 1 - Mathf.Exp(-dt / (TauDrift * w))); dir += turnRate * dt; yawRate = turnRate + slipRate;
            }
            else
            {
                float rate = steer * TurnRate(speed) * (speed < -0.2f ? -1 : 1); if (!grounded) rate *= 0.5f; yawRate = Mathf.Lerp(yawRate, rate, 1 - Mathf.Exp(-dt / (TauTurn * w * (loose > 0 ? 4.5f : 1))));
                float grip = !grounded ? 4 : (rough ? GripGrass : GripRoad) * touchGrip, hold = (!grounded ? 12 : rough ? HoldGrass : HoldRoad) * touchGrip / v0; if (wallFor > 0) grip *= 0.25f; if (loose > 0) { grip *= 0.40f; hold *= 0.55f; } turnRate = Mathf.Clamp(slip * grip, -hold, hold); float back2 = loose > 0 ? 0 : settle > 0 || wallFor > 0 ? Align : 0;
                if (unwind > 0 && loose <= 0) { float go = (slip - yawRate / GripRoad) * (1 - Mathf.Exp(-dt * Settle)); slip -= go; turnRate = yawRate; dir += go * Unwind + yawRate * dt; } else { dir += turnRate * dt; slip += (yawRate - turnRate - slip * back2) * dt; } slipRate = 0; if (grounded && spin <= 0) speed -= Mathf.Sign(speed) * Mathf.Min(Mathf.Abs(speed), Mathf.Max(0, Mathf.Abs(slip) - 0.22f) * 16 * dt);
            }
            slip = Mathf.Clamp(slip, -0.95f, 0.95f); sideAcc = Mathf.Lerp(sideAcc, grounded ? KartTrack.Turn(before, dir) / dt * speed : 0, 1 - Mathf.Exp(-dt * 25)); slide = Mathf.MoveTowards(slide, !grounded || Mathf.Abs(speed) < 4 ? 0 : Mathf.Max(driftSide != 0 ? 0.75f : 0, Mathf.Clamp01((Mathf.Abs(slip) - 0.17f) / 0.22f), i.gas < -0.1f && speed > 7 ? 0.8f : 0, wheelspin * 0.7f), dt * 9); dir = Mathf.Repeat(dir + Mathf.PI, 2 * Mathf.PI) - Mathf.PI;

            // ---- move along the ground, then look where that is on the track ----
            if (back > 0.25f) { return; }
            Vector3 f = Forward; pos.x += (f.x * speed + push.x) * dt; pos.z += (f.z * speed + push.z) * dt; push *= Mathf.Exp(-5 * dt); float s0 = s; T.Locate(pos, ref near, out s, out lat); float ds = T.Delta(s0, s); progress += ds;
            float nose = KartTrack.Turn(T.Heading(s), Yaw), limit = edge - HalfWide * Mathf.Abs(Mathf.Cos(nose)) - Long * 0.8f * Mathf.Abs(Mathf.Sin(nose)) + 0.04f; if (T.Walled(s) && !falling && Mathf.Abs(lat) > limit && Mathf.Abs(lat) < limit + 2.5f) Fence(limit);
            bool ground = !falling && !T.Missing(s) && Mathf.Abs(lat) < edge + 0.2f; float gy = T.Ground(s); if (grounded && ground) { float up = (gy - pos.y) / dt; groundUp = Mathf.Lerp(groundUp, Mathf.Clamp(up, -9, 9), 1 - Mathf.Exp(-dt * 40)); }
            float y = pos.y + vy * dt - 0.5f * Gravity * dt * dt; vy -= Gravity * dt; squash = Mathf.MoveTowards(squash, 0, dt * 3.5f);
            // the springs keep the wheels on the road where it only bends away gently; ramps and edges still throw the car into the air
            if (ground && ((y <= gy && pos.y > gy - 0.7f) || (grounded && vy < 2.2f && y - gy < 0.014f)))
            {
                if (!grounded) { float v = groundUp > 0 ? -vy : -vy + groundUp; v = Mathf.Max(0, v); if (pogo && spin <= 0) { Boost(0.8f); world.Raise(this, KartEvent.MiniTurbo, 1); } if (airTime > 0.12f) { squash = Mathf.Clamp01(v / 11); landed = v; touchGrip = Mathf.Min(touchGrip, 1 - 0.55f * squash); world.Raise(this, KartEvent.Land, v); } if (charge < 0 && spin <= 0) { Boost(0.9f); charge = 0; world.Raise(this, KartEvent.MiniTurbo, 2); } groundUp = 0; }
                pos.y = gy; vy = Mathf.Clamp(groundUp, -9, 9); grounded = true; airTime = 0; ramped = pogo = hopped = false; fallFor = 0;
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
            float into = Mathf.Sin(a) * side * Mathf.Abs(speed); if (into < 0.05f) return; float k = Mathf.Clamp01(into / Mathf.Max(4, Mathf.Abs(speed)));
            // the travel direction is thrown along the wall at once, the nose follows a moment later; rubbing costs as much speed as the car is pressed against the wall
            if (Mathf.Abs(a) < Mathf.PI * 0.5f) { float c = rel * Mathf.Min(1, 0.9f + k * 0.3f); dir -= c; slip = Mathf.Clamp(slip + c * 0.65f, -0.9f, 0.9f); yawRate *= 0.4f; } wallFor = 0.22f; speed = Mathf.MoveTowards(speed * (1 - 0.50f * k * k), 0, Mathf.Min(into, 1.5f) * Scrub); push -= r * side * (into > 1 ? 0.5f + into * 0.30f : into * 0.4f);
            contact.at = pos + r * side * HalfWide + Nose * (speed >= 0 ? 0.8f : -0.8f) + Vector3.up * 0.35f; contact.way = -r * side; contact.power = into; contact.rub = 0.09f; if (into > 3.2f) { bumps++; if (into > 6) { driftSide = 0; driftLevel = 0; charge = 0; } squash = Mathf.Max(squash, 0.25f); world.Raise(this, KartEvent.Wall, into); }
        }
    }
}
