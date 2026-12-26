using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>A race on screen: steps the world, moves the karts, camera, sounds and the race HUD.</summary>
    public class KartRace : MonoBehaviour
    {
        public KartWorld world; public KartTrackArt art; public readonly List<KartVisual> cars = new List<KartVisual>(); GameRoot game; public Kart me; public KartVisual mine; readonly int[] gear = new int[KartDriver.All.Length]; readonly float[] shift = new float[KartDriver.All.Length]; float camYaw, camY, fov = 62, shake, orbit, behind, wrong, wrongSay, overFor; Vector3 look; bool snap = true; AudioSource engine; readonly List<AudioSource> others = new List<AudioSource>(); public KartItemFx items; public KartGhostRun ghost, taping; Kart ghostKart; KartVisual ghostCar; public float GhostGap { get; private set; } readonly float[] wasY = new float[KartDriver.All.Length];
        public bool Over { get; private set; } public float Rumble; public int Track => world.track.def.number; bool resultShown, said; public float GoSince => world.time; int hint; float hintFor; public Vector3 CameraLook => look;

        public static KartRace Create(GameRoot g, int track, string driver, int difficulty, int seed, KartRules rules = null)
        {
            var o = new GameObject("Kart race"); var r = o.AddComponent<KartRace>(); r.game = g; r.world = new KartWorld(new KartTrack(KartTrackDef.Get(track)), driver, difficulty, seed, rules); r.Build(); return r;
        }

        void Build()
        {
            art = KartTrackArt.Create(world); art.transform.SetParent(transform, false); me = world.Human; foreach (var k in world.karts) { var v = KartVisual.Create(transform, k.who, k); cars.Add(v); if (k.human) mine = v; } items = KartItemFx.Create(this); if (world.rules.mode == KartMode.Trial) Ghost(); world.Happened += On; engine = Src(); foreach (var k in world.karts) if (!k.human) others.Add(Src());
        }
        AudioSource Src() { var s = gameObject.AddComponent<AudioSource>(); s.clip = GameAssets.I.Sound("kart_engine"); s.loop = true; s.playOnAwake = false; s.spatialBlend = 0; s.volume = 0; if (s.clip != null) s.Play(); return s; }
        public void Close() { world.Happened -= On; AudioHub.I.Ambience(0, 0); gameObject.SetActive(false); Destroy(gameObject); }

        /// <summary>One physics step, called from the fixed update of the game.</summary>
        public void Step(float dt) { if (!me.Finished && !world.autopilot) me.input = new KartInput { gas = InputHub.Gas, steer = InputHub.Steer, drift = InputHub.Drift, item = InputHub.Item }; world.Step(dt); if (taping != null && world.Started && !me.Finished) { taping.Add(me, world.clock); if (ghost != null) GhostGap = world.clock - ghost.TimeAt(me.progress); } if (ghostKart != null) ghost.Pose(ghostKart, Mathf.Max(0, world.clock), dt); }

        /// <summary>Time trial: this run is taped, the best one so far drives along as a car of light.</summary>
        void Ghost()
        {
            taping = new KartGhostRun { driver = me.who.id }; ghost = KartGhostRun.Load(Track); if (ghost == null) return; var who = KartDriver.Get(ghost.driver); ghostKart = new Kart(world, who, KartDriver.All.Length); ghost.Pose(ghostKart, 0, 0); ghostKart.last = ghostKart.pos; ghostCar = KartVisual.Create(transform, who, ghostKart); ghostCar.name = "Ghost"; var m = new Material(GameAssets.I.ghost) { name = "Ghost" };
            foreach (var r in ghostCar.GetComponentsInChildren<Renderer>(true)) { if (r is ParticleSystemRenderer || r is TrailRenderer) { r.enabled = false; continue; } var ms = r.sharedMaterials; for (int i = 0; i < ms.Length; i++) ms[i] = m; r.sharedMaterials = ms; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; }
        }
        public void ResetMe() { if (world.Started && !me.Finished && me.back <= 0) me.Rescue(); }

        void On(Kart k, KartEvent e, float v)
        {
            var au = AudioHub.I; var ui = game.ui; if (e == KartEvent.Beep) { au.Play("kart_beep", 0.8f, 1, 0); ui.KartCount(((int)v).ToString()); return; } if (e == KartEvent.Go) { au.Play("kart_go", 0.9f, 1, 0); ui.KartCount(Loc.T("kgo")); return; }
            items.On(k, e, v); if (k == null) { if (e == KartEvent.Tick) { au.Play("kart_beep", 0.6f, 1.2f, 0); ui.KartTick((int)v); } return; }
            bool mineNow = k == me; float near = mineNow ? (Over ? 0.4f : 1) : Mathf.Clamp01(1.15f - Vector3.Distance(k.pos, me.pos) / 26) * 0.6f; var vis = cars.Find(c => c.kart == k);
            switch (e)
            {
                case KartEvent.Hop: au.Play("boing1", near * 0.35f, 1.25f); break;
                case KartEvent.Land: au.Play("land_wood", near * Mathf.Clamp01(v / 9) * 0.7f, 0.9f); if (v > 4) { Fx.Burst(Fx.Kind.Dust, k.pos, 10); if (mineNow) { Shake(0.25f); Rumble = Mathf.Max(Rumble, 0.4f); } } break;
                case KartEvent.DriftLevel: au.Play("kart_spark", near * 0.65f, 0.80f + v * 0.20f, 0); vis.Spark((int)v); if (mineNow) Rumble = Mathf.Max(Rumble, 0.22f + 0.10f * v); break;
                case KartEvent.MiniTurbo: au.Play("kart_boost", near * (0.35f + 0.15f * v), 1.16f - 0.06f * v); vis.Kick((int)v); if (mineNow) { Rumble = Mathf.Max(Rumble, 0.3f + 0.15f * v); fov += 1.5f * v; } break;
                case KartEvent.Boost: au.Play("kart_boost", near * 0.8f); if (mineNow) { ui.Toast(Loc.T("krocket"), UIKit.Gold, 1.1f, 250, 64); Rumble = 0.6f; } break;
                case KartEvent.Pad: au.Play("kart_boost", near * 0.7f, 1.05f); if (mineNow) Rumble = Mathf.Max(Rumble, 0.4f); break;
                case KartEvent.Stall: if (mineNow) { au.Play("bump", 0.6f, 0.8f); ui.Toast(Loc.T("kstall"), Color.white, 1.1f, 250, 60); } Fx.Burst(Fx.Kind.Poof, k.pos + Vector3.up * 0.5f - k.Nose, 10); break;
                case KartEvent.Trick: au.Play("perfect", near * 0.6f, 1.1f); Fx.Burst(Fx.Kind.Stars, k.pos + Vector3.up * 0.5f, 10); if (mineNow) ui.Toast(Loc.T("ktrick"), UIKit.Gold, 0.7f, 250, 56); break;
                case KartEvent.Wall: au.Play("kart_crash", near * Mathf.Clamp01(v / 10), 1.1f); vis.Struck(k.contact.way, v * 0.8f); if (mineNow) { Shake(Mathf.Clamp01(v / 16)); Rumble = Mathf.Max(Rumble, 0.5f); } break;
                case KartEvent.Draft: if (mineNow) au.Play("kart_throw", 0.45f, 0.8f, 0); break;
                case KartEvent.Bump: if (k.id % 2 == 0 || mineNow) au.Play(v > 4.5f ? "kart_crash" : "bump", near * Mathf.Clamp01(v / 8), v > 4.5f ? 0.95f + 0.02f * k.id : 1.15f); vis.Struck(k.contact.way, v); if (v > 6) vis.rig.SetFace(KartDriverRig.Face.Hurt, 0.5f); if (mineNow) { Shake(Mathf.Clamp01(v / 22)); Rumble = Mathf.Max(Rumble, Mathf.Clamp01(v / 12)); } break;
                case KartEvent.Hit: au.Play(k.hitBy == KartItem.Karak ? "kart_slip" : "kart_hit", near); if (mineNow) ui.KartHitBy(k.hitBy, k.hitFrom); else if (k.hitFrom == me) ui.KartGot(k.hitBy, k); vis.rig.SetFace(KartDriverRig.Face.Hurt, 1.1f); Fx.Burst(Fx.Kind.Stars, k.pos + Vector3.up, 14); if (v > 0) Fx.Burst(Fx.Kind.FishPop, k.pos + Vector3.up * 0.8f, 10); if (k.who.hurt != "bump") au.Play(k.who.hurt, near * 0.6f, k.who.voice); if (mineNow) { Shake(0.45f); Rumble = 0.9f; } break;
                case KartEvent.ShieldPop: au.Play("shield_break", near); if (mineNow) { Shake(0.2f); Rumble = Mathf.Max(Rumble, 0.5f); } break;
                case KartEvent.Box: Fx.Burst(Fx.Kind.FishPop, world.boxes[(int)v].p, 16); au.Play("poof", near * 0.6f, 1.2f); if (mineNow && k.rolling != KartItem.None) au.Play("kart_roll", 0.6f); break;
                case KartEvent.Item: if (mineNow) au.Play("kart_item", 0.6f, 1, 0); break;
                case KartEvent.Use: { var i = (KartItem)(int)v; string snd = i == KartItem.Tuna || i == KartItem.Dates ? "kart_boost" : i == KartItem.Yarn || i == KartItem.Karak ? "kart_throw" : i == KartItem.Bubble ? "shield_on" : i == KartItem.Horn ? "horn" : i == KartItem.Falcon ? "falcon" : i == KartItem.Magnet ? "magnet" : i == KartItem.Dust ? "sandstorm" : "boing2"; au.Play(snd, near * (i == KartItem.Horn ? 1 : 0.85f)); if (i == KartItem.Tuna) vis.rig.SetFace(KartDriverRig.Face.Happy, 1.2f); if (i == KartItem.Horn) { float d = Vector3.Distance(k.pos, me.pos); if (d < 16) Shake(0.5f * (1 - d / 18)); if (mineNow) Rumble = 0.8f; } break; }
                case KartEvent.Spill: au.Play("splat", near * 0.7f); break;
                case KartEvent.Swoop: if (mineNow || k.place == 1) au.Play("falcon", near, 1.1f); if (mineNow) ui.KartWarn(KartItem.Falcon); break;
                case KartEvent.Blast: vis.Struck(k.contact.way, 8); vis.rig.SetFace(KartDriverRig.Face.Hurt, 0.8f); if (mineNow) { Shake(0.6f); Rumble = 1; ui.KartHitBy(KartItem.Horn, k.hitFrom); } else if (k.hitFrom == me) ui.KartGot(KartItem.Horn, k); break;
                case KartEvent.Dusty: if (mineNow) { au.Play("sandstorm", 0.8f, 1.15f, 0); ui.KartHitBy(KartItem.Dust, k.hitFrom); } break;
                case KartEvent.Stomp: au.Play("kart_crash", near, 0.8f); au.Play("boing1", near * 0.7f, 0.8f); vis.rig.SetFace(KartDriverRig.Face.Hurt, 1.2f); if (mineNow) { Shake(0.5f); Rumble = 0.9f; ui.KartHitBy(KartItem.Pogo, k.hitFrom); } else if (k.hitFrom == me) ui.KartGot(KartItem.Pogo, k); break;
                case KartEvent.Steal: if (mineNow) ui.KartFish(k.fish); if (k.hitFrom == me || Vector3.Distance(k.pos, me.pos) < 4) ui.KartFish(me.fish); Fx.Burst(Fx.Kind.FishPop, k.pos + Vector3.up * 0.8f, 12); au.Play("fish", near * 0.7f, 0.8f); break;
                case KartEvent.Cone: au.Play("cone", near * 0.8f, world.cones[(int)v].kind == 1 ? 0.8f : world.cones[(int)v].kind == 2 ? 0.65f : 1.1f); if (mineNow) { Rumble = Mathf.Max(Rumble, 0.2f); Shake(0.06f); } break;
                case KartEvent.Out: au.Play("poof", Mathf.Max(0.35f, near)); au.Play("kart_final", mineNow ? 0 : 0.35f, 0.8f, 0); ui.KartOut(k); break;
                case KartEvent.Fish: if (mineNow) { au.Play("fish", 0.5f, 0.95f + k.fish * 0.04f, 0); ui.KartFish(k.fish); } Fx.Burst(Fx.Kind.FishPop, world.fish[(int)v].p, mineNow ? 10 : 4); break;
                case KartEvent.Fell: if (mineNow) { au.Play("fall", 0.6f); string cry = k.who.body == null ? "meow_fall" : k.who.hurt; if (cry != "bump") au.Play(cry, 0.5f, k.who.voice); } break;
                case KartEvent.Back: au.Play("poof", near * 0.6f); Fx.Burst(Fx.Kind.Poof, k.pos + Vector3.up * 0.6f, 12); if (mineNow) snap = true; break;
                case KartEvent.Lap: if (mineNow) { au.Play("kart_lap", 0.7f, 1, 0); ui.Toast($"{Loc.Clock(v)}", Color.white, 1.4f, 250, 62); } break;
                case KartEvent.FinalLap: if (mineNow) { au.Play("kart_final", 0.8f, 1, 0); ui.Toast(Loc.T("kfinal"), UIKit.Gold, 1.6f, 250, 84); } break;
                case KartEvent.Finish: if ((k.place <= 3 || mineNow) && !k.gone) { vis.rig.winkAt = mineNow ? 1.5f : 0; vis.rig.Cheer(true); } if (mineNow) Finish(); break;
            }
        }
        void Shake(float a) => shake = Mathf.Min(1, shake + a * game.cam.shakeAmount);

        public GameUI.KartResultInfo Result; public bool Record { get; private set; }
        void Finish()
        {
            Over = true; var R = world.rules; var S = SaveData.I; var table = world.Table(); int place = R.mode == KartMode.Race || R.mode == KartMode.Trial ? 1 + world.karts.Count(k => k != me && k.Finished && k.finishTime < me.finishTime) : me.place; float before = R.mode == KartMode.Trial ? S.karts[Track - 1].trial : S.karts[Track - 1].bestTime;
            Record = R.mode == KartMode.Trial ? S.RecordTrial(Track, me.finishTime, me.bestLap) : R.mode == KartMode.Fish ? S.RecordHunt(Track, me.fish) : R.mode == KartMode.Knockout ? S.RecordOut(Track, place) : R.Counts && S.RecordRace(Track, me.finishTime, me.bestLap, place); if (R.mode == KartMode.Trial && Record && taping != null) { taping.time = me.finishTime; taping.Save(Track); }
            if (R.cup != null) { R.cup.Score(table.Select(t => t.kart).ToList()); if (R.cup.Over) S.RecordCup(KartCupDef.Index(R.cup.def.id), R.cup.Place(me.who.id)); } S.Save(); bool lost = R.mode == KartMode.Knockout && me.gone; AudioHub.I.Play(lost ? "kart_final" : "kart_finish", 0.9f, lost ? 0.7f : 1, 0); AudioHub.I.Duck(0.3f); if (place == 1 && !lost) AudioHub.I.Play(me.who.happy, 0.7f, me.who.voice);
            if (!lost) Fx.Burst(Fx.Kind.Confetti, me.pos + me.Forward * 6 + Vector3.up * 1.5f, place == 1 ? 160 : 70); game.ui.Toast(Loc.T(lost ? "kout_you" : R.mode == KartMode.Fish ? "ktimeup" : R.mode == KartMode.Knockout ? "klast" : "kfinish"), lost ? UIKit.Pink : UIKit.Gold, 1.8f, 230, 110); Result = new GameUI.KartResultInfo { track = Track, place = place, time = me.finishTime, lap = me.bestLap, record = Record, table = table, rules = R, before = before, fish = me.fish, who = me.who }; orbit = 0;
        }

        Transform cup; float cupIn; /// <summary>The trophy floats down over the car after the last race of a cup.</summary>
        public void Trophy(int place)
        {
            if (cup != null) return; var A = GameAssets.I; Color c = place == 1 ? UIKit.H("FFC63D") : place == 2 ? UIKit.H("D3DCEB") : UIKit.H("E0884A"); cup = LevelArt.Mesh(transform, A.Prop("Cup_Trophy"), A.Toon("trophy" + place, 0.7f, 0.9f, 0.18f, c, 0.6f), me.pos + Vector3.up * 5, Quaternion.identity, Vector3.one * 0.62f, "Trophy").transform; cupIn = 0; mine.rig.Cheer(true); AudioHub.I.Play("goal_bell", 0.8f); AudioHub.I.Play(me.who.happy, 0.8f, me.who.voice); Fx.Burst(Fx.Kind.Confetti, me.pos + Vector3.up * 2.4f, 140);
        }

        // ---- everything you see -------------------------------------------------------------------------------------------------
        public void Frame(float dt, float a)
        {
            foreach (var c in cars) c.Tick(dt, a, world.track); if (ghostCar != null) ghostCar.Tick(dt, a, world.track); items.Tick(dt, a); if (cup != null) { cupIn += dt; float e = 1 - Mathf.Exp(-cupIn * 2.4f); cup.position = me.pos + Vector3.up * (Mathf.Lerp(5, 1.75f, e) + Mathf.Sin(Time.time * 2) * 0.06f); cup.rotation = Quaternion.Euler(0, Time.time * 70, 0); if (cupIn % 1.6f < dt) Fx.Burst(Fx.Kind.Confetti, me.pos + Vector3.up * 2.6f, 40); } Splash(); art.Tick(world, game.cam.transform.position); Cam(dt, a); foreach (var c in cars) c.Watch(game.cam.cam); Sound(dt); game.ui.KartHud(this, dt); Rumble = Mathf.MoveTowards(Rumble, 0, dt * 2.6f); Hints(dt);
            if (Over) { overFor += dt; if (overFor > 3.0f && !resultShown) { resultShown = true; game.RaceOver(); } } if (world.Started && !Over && me.back <= 0 && Mathf.Abs(me.speed) > 3 && me.grounded) { float d = Mathf.Cos(KartTrack.Turn(world.track.Heading(me.s), me.dir)) * Mathf.Sign(me.speed); wrong = d < -0.35f && me.speed > 0 ? wrong + dt : 0; wrongSay -= dt; if (wrong > 0.8f && wrongSay <= 0) { wrongSay = 1.6f; game.ui.Toast(Loc.T("kwrong"), UIKit.Pink, 1.3f, 180, 72); } }
        }

        void LateUpdate() { if (game.race == this) Frame(Mathf.Min(Time.deltaTime, 0.05f), Mathf.Clamp01((Time.time - Time.fixedTime) / Time.fixedDeltaTime)); }

        /// <summary>Falling into the sea or into the sand beside a city track.</summary>
        void Splash()
        {
            if (art.city == null) return; float sea = art.city.Sea; foreach (var k in world.karts) { float y = k.pos.y; if (k.falling && y < sea && wasY[k.id] >= sea) { bool sand = world.track.def.city == "riyadh"; Fx.Burst(sand ? Fx.Kind.Sand : Fx.Kind.Splash, new Vector3(k.pos.x, sea + 0.1f, k.pos.z), sand ? 36 : 60); float near = k == me ? 1 : Mathf.Clamp01(1.15f - Vector3.Distance(k.pos, me.pos) / 30) * 0.7f; AudioHub.I.Play(sand ? "poof" : "splash", near); } wasY[k.id] = y; }
        }

        /// <summary>The camera of the race: behind and above the car, looking past it down the road. at = the car on the ground, f = where the view goes, fast = 0 standing .. 1 at 23 m/s.</summary>
        public static void Chase(Vector3 at, Vector3 f, float fast, out Vector3 from, out Vector3 to) { from = at - f * ChaseDist(fast) + Vector3.up * ChaseHigh; to = at + f * 3.4f + Vector3.up * 0.75f; }
        public const float ChaseHigh = 2.05f; public static float ChaseDist(float fast) => 4.35f + fast * 0.55f; public static float ChaseFov(float fast, bool boost) => 60 + fast * 7 + (boost ? 9 : 0); public static float Fast(float speed) => Mathf.Clamp01(speed / 23);

        float lead, tip;
        void Cam(float dt, float a)
        {
            var c = game.cam; Vector3 p = Vector3.Lerp(me.last, me.pos, a); bool sliding = me.driftSide != 0; lead = Mathf.Lerp(lead, sliding ? me.turnRate * 0.12f : 0, 1 - Mathf.Exp(-dt * 7)); tip = Mathf.Lerp(tip, sliding && !me.Finished ? -me.turnRate * 1.5f * Mathf.Min(1, c.shakeAmount) : 0, 1 - Mathf.Exp(-dt * 5)); if (snap) lead = tip = 0; float want = me.dir + me.slip * Kart.Unwind + lead; if (snap) { camYaw = want; camY = p.y; behind = 0; }
            camYaw += KartTrack.Turn(camYaw, want) * (1 - Mathf.Exp(-dt * 6.8f)); camY = Mathf.Lerp(camY, p.y, 1 - Mathf.Exp(-dt * (me.grounded ? 14 : 5))); if (me.falling) camY = Mathf.Max(camY, p.y + 1.5f); behind = me.Finished ? 0 : InputHub.Behind && game.state == GameRoot.State.Playing ? 1 : 0; shake = Mathf.MoveTowards(shake, 0, dt * 2.2f);
            float fast = Fast(me.speed), yaw = camYaw + (behind > 0 ? Mathf.PI : 0); Vector3 f = new Vector3(Mathf.Sin(yaw), 0, Mathf.Cos(yaw)); Vector3 at = new Vector3(p.x, camY, p.z); float wantFov = ChaseFov(fast, me.boost > 0);
            Vector3 from, to; if (me.Finished) { orbit += dt; float k = Mathf.SmoothStep(0, 1, orbit / 1.6f), oy = camYaw + Mathf.Lerp(0, 2.55f, k) + orbit * 0.10f; f = new Vector3(Mathf.Sin(oy), 0, Mathf.Cos(oy)); float sd = (Loc.Ar ? -1 : 1) * 1.05f * k; Vector3 r = new Vector3(f.z, 0, -f.x); from = at - f * Mathf.Lerp(ChaseDist(fast), 3.7f, k) + Vector3.up * Mathf.Lerp(ChaseHigh, 1.55f, k) + r * sd; to = at + Vector3.up * 0.95f + r * sd + f * Mathf.Lerp(3, 0, k); wantFov = Mathf.Lerp(wantFov, 52, k); }
            else { Chase(at, f, fast, out from, out to); float intro = Mathf.Clamp01((-0.6f - world.time) / 2.4f); if (intro > 0) { intro = Mathf.SmoothStep(0, 1, intro); from += Vector3.up * 2.4f * intro - f * 3.5f * intro + new Vector3(f.z, 0, -f.x) * 3.2f * intro; } }
            if (shake > 0) { float n = Time.time * 38; from += new Vector3(Mathf.PerlinNoise(n, 0) - 0.5f, Mathf.PerlinNoise(0, n) - 0.5f, 0) * shake * 0.5f; } fov = snap ? wantFov : Mathf.Lerp(fov, wantFov, 1 - Mathf.Exp(-dt * (wantFov > fov ? 9 : 4))); snap = false; look = to; c.transform.SetPositionAndRotation(from, Quaternion.LookRotation(to - from) * Quaternion.Euler(0, 0, behind > 0 ? -tip : tip)); c.cam.fieldOfView = fov;
        }

        static readonly float[] gearTop = { 6.2f, 10.8f, 15.2f, 19.0f, 26 };
        public int Gear => gear[me.id];
        /// <summary>Engine note of one car: revs climb through every gear and drop when it shifts. Each car has its own voice.</summary>
        float Revs(Kart k, float dt)
        {
            int g = gear[k.id]; float v = Mathf.Abs(k.speed) + k.wheelspin * 5, lo = g == 0 ? 0 : gearTop[g - 1] * 0.60f, r = (v - lo) / (gearTop[g] - lo); shift[k.id] = Mathf.Max(0, shift[k.id] - dt); if (r > 1 && g < gearTop.Length - 1) { gear[k.id]++; shift[k.id] = 0.13f; } else if (g > 0 && v < gearTop[g - 1] * 0.86f) { gear[k.id]--; shift[k.id] = 0.06f; }
            return (0.62f + 0.95f * Mathf.Clamp(r, 0, 1.1f) + g * 0.07f + (k.boost > 0 ? 0.22f : 0) + (k.grounded ? 0 : 0.16f) + (world.Started ? 0 : 0.5f * Mathf.Max(0, k.input.gas))) * k.who.car.tone;
        }
        void Sound(float dt)
        {
            float sfx = SaveData.I.sfx, run = Time.timeScale == 0 ? 0 : 1; engine.volume = Mathf.Lerp(engine.volume, sfx * run * (0.15f + 0.15f * Mathf.Abs(me.input.gas)) * (Over ? 0.4f : 1) * (shift[me.id] > 0 ? 0.45f : 1), 0.3f); engine.pitch = Mathf.Lerp(engine.pitch, Revs(me, dt), 1 - Mathf.Exp(-dt * 16));
            int i = 0; foreach (var k in world.karts) { if (k == me) continue; var s = others[i++]; float d = Vector3.Distance(k.pos, me.pos); s.volume = sfx * run * 0.16f * Mathf.Clamp01(1 - d / 20); s.pitch = Mathf.Lerp(s.pitch, Revs(k, dt) * (1 + Mathf.Clamp((me.speed - k.speed) * Mathf.Sign(world.track.Delta(me.s, k.s)), -14, 14) * 0.006f), 1 - Mathf.Exp(-dt * 16)); s.panStereo = Mathf.Clamp(Vector3.Dot(k.pos - me.pos, game.cam.transform.right) / 10, -0.7f, 0.7f); }
            AudioHub.I.Ambience(Mathf.Clamp01((me.speed - 12) / 14 + me.draft * 0.35f) * 0.5f, me.grounded ? me.slide * (Over ? 0.4f : 1) : 0, me.driftSide != 0 ? 0.90f + 0.34f * Mathf.Abs(me.slip) + 0.03f * me.driftLevel : 1); if (me.driftSide != 0 && me.grounded) Rumble = Mathf.Max(Rumble, 0.07f + 0.03f * me.driftLevel + 5 * dt);
        }

        /// <summary>Three short lessons during the very first race.</summary>
        void Hints(float dt)
        {
            if (SaveData.I.karts[0].done || SaveData.I.karts[1].done || SaveData.I.karts[2].done || Over || hint > 2 || !world.Started) return; hintFor += dt;
            if (hint == 0) { if (!said) { said = true; hintFor = 0; game.ui.Tip("kh_drive", new[] { "@gas", "@kleft", "@kright" }, new[] { "@gas", "g:ls" }); } if (hintFor > 5) { Next(); } } else if (hint == 1) { if (!said && hintFor > 3 && me.speed > 8) { said = true; hintFor = 0; game.ui.Tip("kh_drift", new[] { "@drift" }, new[] { "@drift" }); } if (said && hintFor > 8) Next(); } else if (hint == 2) { if (!said && me.item != KartItem.None) { said = true; hintFor = 0; game.ui.Tip("kh_item", new[] { "@item" }, new[] { "@item" }); } if (said && (hintFor > 6 || me.item == KartItem.None)) Next(); }
        }
        void Next() { hint++; hintFor = 0; said = false; game.ui.Tip(null, null, null); }
    }

    /// <summary>Driver selection: every kart on a floating stage, the one you look at turns and its driver cheers. The row, the camera and the island follow from the number of drivers.</summary>
    public class KartStage : MonoBehaviour
    {
        static readonly int Count = KartDriver.All.Length; static float Half => Gap * (Count - 1) * 0.5f; /// <summary>From one car to the next: the two widest, turned towards the middle, just do not cover each other. For the one in focus, who is larger and turns, the others move over by Room.</summary>
        public const float Gap = 1.90f, Room = 0.25f; /// <summary>How far the camera stands: the last car of the row, enlarged and turned, still has air to the edge of a 16:9 picture that is 42 degrees high.</summary>
        public static float Far => (Half + 1.80f) / (Mathf.Tan(21 * Mathf.Deg2Rad) * 16 / 9);
        public readonly List<KartVisual> cars = new List<KartVisual>(); readonly List<Transform> spots = new List<Transform>(); public int Focused { get; private set; } = -1; readonly float[] yaw = new float[Count], slide = new float[Count], size = Enumerable.Repeat(1f, Count).ToArray(); float cheerFor, turned; int only = -1; bool glad;
        public static KartStage Create(Transform parent, Vector3 at)
        {
            var g = new GameObject("Kart stage"); g.transform.SetParent(parent, false); g.transform.position = at; var s = g.AddComponent<KartStage>(); var A = GameAssets.I; var th = Theme.Get(World.Meadow); LevelArt.Mesh(g.transform, MeshKit.Island(Half + 2.3f, 12, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), A.Toon(), new Vector3(0, -0.12f, -0.6f), Quaternion.identity, Vector3.one, "Stage island");
            // what stands behind the row shows between two cars: spot counts the steps of the row from the middle, to the right of the picture
            var leaf = A.Toon("leaf", 0.35f, 0, 0.04f, null, 0.7f); void P(string n, float spot, float z, float k, float turn, Material m) => LevelArt.Mesh(g.transform, A.Prop(n), m, new Vector3(-spot * Gap * (Far - z) / Far, -0.14f, z), Quaternion.Euler(0, turn, 0), Vector3.one * k, n); float end = (Count - 1) * 0.5f, near = end - 0.5f - Mathf.Floor(end - 0.5f); P("Tree", near + 1, -3.4f, 2.1f, 6, leaf); P("Pine", -near - 1, -3.7f, 2.2f, 339, leaf); P("Tree", -near, -5.0f, 1.8f, 169, leaf); P("Pine", near, -5.1f, 1.9f, 175, leaf); P("Kart_Tyres", end - 0.5f, -2.1f, 1.2f, 296, A.Toon()); P("Kart_Tyres", 0.5f - end, -2.2f, 1.2f, 64, A.Toon());
            var cl = A.Toon("cloud", 0.35f, 0, 0.06f, null, 1f, 1f); for (int i = 0; i < 9; i++) LevelArt.Mesh(g.transform, A.Prop("Cloud" + (i % 4 + 1)), cl, new Vector3((i - 4) * 9, -3 + (i * 5 % 7) * 1.1f, -20 - (i * 7 % 5) * 5), Quaternion.Euler(0, i * 50, 0), Vector3.one * (1.6f + i % 3 * 0.6f), "Cloud", false); LevelArt.Mesh(g.transform, A.Prop("Balloon"), A.Toon(), new Vector3(-9.5f, 3.2f, -13), Quaternion.identity, Vector3.one * 1.7f, "Balloon");
            for (int i = 0; i < Count; i++) { var d = KartDriver.All[i]; var t = new GameObject(d.id).transform; t.SetParent(g.transform, false); float reach = Mathf.Max(new Vector2(d.car.front.x + 0.07f, d.car.front.z).magnitude, new Vector2(d.car.rear.x + 0.07f, d.car.rear.z).magnitude); LevelArt.Mesh(t, MeshKit.Disc(Mathf.Max(0.99f, reach + 0.04f), 0.18f, UIKit.H("FFF3DC"), d.ui, UIKit.H("E9C79A")), A.Toon(), new Vector3(0, 0.02f, 0), Quaternion.identity, Vector3.one, "Turntable"); var p = new GameObject("Pivot").transform; p.SetParent(t, false); p.localPosition = new Vector3(0, 0.02f, 0); s.spots.Add(p); s.cars.Add(KartVisual.Create(p, d, null)); }
            s.Order(); return s;
        }
        /// <summary>First driver on the reading side: left in English, right in Arabic.</summary>
        public void Order() { for (int i = 0; i < Count; i++) { yaw[i] = slide[i] = 0; spots[i].parent.localPosition = Home(i); } }
        Vector3 Home(int i) { float off = (Count - 1) * 0.5f - i; return new Vector3((Loc.Ar ? -1 : 1) * Gap * off, 0, off * off * 0.02f); }
        /// <summary>Where a car stands right now, and the place in the row it belongs to.</summary>
        public Vector3 Spot(int i) => spots[i].parent.position; public Vector3 Place(int i) => transform.TransformPoint(Home(i));
        public void Focus(int i) { if (i == Focused || i < 0) return; Focused = i; cheerFor = 1.5f; } public void Choose() => cheerFor = 3;
        /// <summary>For pictures: one car alone in the middle, as large as in the race, turned by hand (0 = nose to the camera). -1 brings the row back.</summary>
        public void Only(int i, float turn = 0, bool cheer = false) { only = i; turned = turn; glad = cheer; for (int k = 0; k < Count; k++) spots[k].parent.gameObject.SetActive(i < 0 || k == i); }
        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.04f), middle = Focused < 0 ? 0 : Home(Focused).x; cheerFor -= dt; for (int i = 0; i < Count; i++)
            {
                bool on = i == Focused; Transform t = spots[i].parent; Vector3 home = Home(i); if (only >= 0) { if (i != only) continue; t.localPosition = Vector3.zero; t.localScale = Vector3.one; spots[i].localRotation = Quaternion.Euler(0, turned, 0); cars[i].cheer = glad; continue; }
                yaw[i] = Mathf.LerpAngle(yaw[i], -home.x * 4 + (on ? 28 * Mathf.Sin(Time.time * 0.8f) : 0), 1 - Mathf.Exp(-dt * (on ? 4 : 8))); float ease = 1 - Mathf.Exp(-dt * 8); size[i] = Mathf.Lerp(size[i], on ? 1.08f : 0.94f, ease); slide[i] = Mathf.Lerp(slide[i], on || Focused < 0 ? 0 : Mathf.Sign(home.x - middle) * Room, ease);
                t.localPosition = home + Vector3.right * slide[i]; t.localScale = Vector3.one * size[i]; spots[i].localRotation = Quaternion.Euler(0, yaw[i], 0); cars[i].cheer = on && cheerFor > 0;
            }
        }
        void LateUpdate() { float dt = Mathf.Min(Time.deltaTime, 0.04f); foreach (var c in cars) if (c.isActiveAndEnabled) c.Tick(dt, 1, null); }
    }
}
