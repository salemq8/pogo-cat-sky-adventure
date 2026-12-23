using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>A race on screen: steps the world, moves the karts, camera, sounds and the race HUD.</summary>
    public class KartRace : MonoBehaviour
    {
        public KartWorld world; public KartTrackArt art; public readonly List<KartVisual> cars = new List<KartVisual>(); GameRoot game; public Kart me; public KartVisual mine; float camYaw, camY, fov = 62, shake, orbit, behind, wrong, wrongSay, overFor; Vector3 look; bool snap = true; AudioSource engine; readonly List<AudioSource> others = new List<AudioSource>(); readonly List<Transform> balls = new List<Transform>(); readonly List<Vector3> spinAxis = new List<Vector3>();
        public bool Over { get; private set; } public float Rumble; public int Track => world.track.def.number; bool resultShown, said; public float GoSince => world.time; int hint; float hintFor; public Vector3 CameraLook => look;

        public static KartRace Create(GameRoot g, int track, string driver, int difficulty, int seed)
        {
            var o = new GameObject("Kart race"); var r = o.AddComponent<KartRace>(); r.game = g; r.world = new KartWorld(new KartTrack(KartTrackDef.Get(track)), driver, difficulty, seed); r.Build(); return r;
        }

        void Build()
        {
            art = KartTrackArt.Create(world); art.transform.SetParent(transform, false); me = world.Human; foreach (var k in world.karts) { var v = KartVisual.Create(transform, k.who, k); cars.Add(v); if (k.human) mine = v; } world.Happened += On; engine = Src(); foreach (var k in world.karts) if (!k.human) others.Add(Src());
        }
        AudioSource Src() { var s = gameObject.AddComponent<AudioSource>(); s.clip = GameAssets.I.Sound("kart_engine"); s.loop = true; s.playOnAwake = false; s.spatialBlend = 0; s.volume = 0; if (s.clip != null) s.Play(); return s; }
        public void Close() { world.Happened -= On; AudioHub.I.Ambience(0, 0); gameObject.SetActive(false); Destroy(gameObject); }

        /// <summary>One physics step, called from the fixed update of the game.</summary>
        public void Step(float dt) { if (!me.Finished && !world.autopilot) me.input = new KartInput { gas = InputHub.Gas, steer = InputHub.Steer, drift = InputHub.Drift, item = InputHub.Item }; world.Step(dt); }
        public void ResetMe() { if (world.Started && !me.Finished && me.back <= 0) me.Rescue(); }

        void On(Kart k, KartEvent e, float v)
        {
            var au = AudioHub.I; var ui = game.ui; if (e == KartEvent.Beep) { au.Play("kart_beep", 0.8f, 1, 0); ui.KartCount(((int)v).ToString()); return; } if (e == KartEvent.Go) { au.Play("kart_go", 0.9f, 1, 0); ui.KartCount(Loc.T("kgo")); return; }
            bool mineNow = k == me; float near = mineNow ? 1 : Mathf.Clamp01(1.15f - Vector3.Distance(k.pos, me.pos) / 26) * 0.6f; var vis = cars.Find(c => c.kart == k);
            switch (e)
            {
                case KartEvent.Hop: au.Play("boing1", near * 0.35f, 1.25f); break;
                case KartEvent.Land: au.Play("land_wood", near * Mathf.Clamp01(v / 9) * 0.7f, 0.9f); if (v > 4) { Fx.Burst(Fx.Kind.Dust, k.pos, 10); if (mineNow) { Shake(0.25f); Rumble = Mathf.Max(Rumble, 0.4f); } } break;
                case KartEvent.DriftLevel: au.Play("kart_spark", near * 0.55f, 0.85f + v * 0.18f, 0); if (mineNow) Rumble = Mathf.Max(Rumble, 0.25f); break;
                case KartEvent.MiniTurbo: au.Play("kart_boost", near * (0.35f + 0.15f * v), 1.1f); if (mineNow) Rumble = Mathf.Max(Rumble, 0.4f); break;
                case KartEvent.Boost: au.Play("kart_boost", near * 0.8f); if (mineNow) { ui.Toast(Loc.T("krocket"), UIKit.Gold, 1.1f, 250, 64); Rumble = 0.6f; } break;
                case KartEvent.Pad: au.Play("kart_boost", near * 0.7f, 1.05f); if (mineNow) Rumble = Mathf.Max(Rumble, 0.4f); break;
                case KartEvent.Stall: if (mineNow) { au.Play("bump", 0.6f, 0.8f); ui.Toast(Loc.T("kstall"), Color.white, 1.1f, 250, 60); } Fx.Burst(Fx.Kind.Poof, k.pos + Vector3.up * 0.5f - k.Nose, 10); break;
                case KartEvent.Trick: au.Play("perfect", near * 0.6f, 1.1f); Fx.Burst(Fx.Kind.Stars, k.pos + Vector3.up * 0.5f, 10); if (mineNow) ui.Toast(Loc.T("ktrick"), UIKit.Gold, 0.7f, 250, 56); break;
                case KartEvent.Wall: au.Play("bump", near * Mathf.Clamp01(v / 9)); Fx.Burst(Fx.Kind.Dust, k.pos + Vector3.up * 0.3f, 6); if (mineNow) { Shake(Mathf.Clamp01(v / 16)); Rumble = Mathf.Max(Rumble, 0.5f); } break;
                case KartEvent.Bump: au.Play("bump", near * Mathf.Clamp01(v / 7) * 0.8f, 1.15f); if (mineNow) { Shake(0.12f); Rumble = Mathf.Max(Rumble, 0.3f); } break;
                case KartEvent.Hit: au.Play("kart_hit", near); vis.rig.SetFace(KartDriverRig.Face.Hurt, 1.1f); Fx.Burst(Fx.Kind.Stars, k.pos + Vector3.up, 14); if (v > 0) Fx.Burst(Fx.Kind.FishPop, k.pos + Vector3.up * 0.8f, 10); if (k.who.hurt != "bump") au.Play(k.who.hurt, near * 0.6f, k.who.voice); if (mineNow) { Shake(0.45f); Rumble = 0.9f; } break;
                case KartEvent.ShieldPop: au.Play("poof", near * 0.8f, 1.3f); Fx.Burst(Fx.Kind.Sparkle, k.pos + Vector3.up * 0.7f, 24); break;
                case KartEvent.Box: Fx.Burst(Fx.Kind.FishPop, world.boxes[(int)v].p, 16); au.Play("poof", near * 0.6f, 1.2f); if (mineNow && k.rolling != KartItem.None) au.Play("kart_roll", 0.6f); break;
                case KartEvent.Item: if (mineNow) au.Play("kart_item", 0.6f, 1, 0); break;
                case KartEvent.Use: { var i = (KartItem)(int)v; if (i == KartItem.Tuna) { au.Play("kart_boost", near); vis.rig.SetFace(KartDriverRig.Face.Happy, 1.2f); } else if (i == KartItem.Yarn) au.Play("kart_throw", near * 0.9f); else au.Play("kart_shield", near * 0.8f); break; }
                case KartEvent.Fish: if (mineNow) { au.Play("fish", 0.5f, 0.95f + k.fish * 0.04f, 0); ui.KartFish(k.fish); } Fx.Burst(Fx.Kind.FishPop, world.fish[(int)v].p, mineNow ? 10 : 4); break;
                case KartEvent.Fell: if (mineNow) { au.Play("fall", 0.6f); if (k.who.hurt != "bump") au.Play("meow_fall", 0.5f, k.who.voice); } break;
                case KartEvent.Back: au.Play("poof", near * 0.6f); Fx.Burst(Fx.Kind.Poof, k.pos + Vector3.up * 0.6f, 12); if (mineNow) snap = true; break;
                case KartEvent.Lap: if (mineNow) { au.Play("kart_lap", 0.7f, 1, 0); ui.Toast($"{Loc.Clock(v)}", Color.white, 1.4f, 250, 62); } break;
                case KartEvent.FinalLap: if (mineNow) { au.Play("kart_final", 0.8f, 1, 0); ui.Toast(Loc.T("kfinal"), UIKit.Gold, 1.6f, 250, 84); } break;
                case KartEvent.Finish: if (k.place <= 3 || mineNow) vis.rig.Cheer(true); if (mineNow) Finish(); break;
            }
        }
        void Shake(float a) => shake = Mathf.Min(1, shake + a * game.cam.shakeAmount);

        public GameUI.KartResultInfo Result; public bool Record { get; private set; }
        void Finish()
        {
            Over = true; int place = 1; foreach (var k in world.karts) if (k != me && k.Finished && k.finishTime < me.finishTime) place++; Record = SaveData.I.RecordRace(Track, me.finishTime, me.bestLap, place); SaveData.I.Save(); var table = world.Table(); AudioHub.I.Play("kart_finish", 0.9f, 1, 0); AudioHub.I.Duck(0.3f); if (place == 1) AudioHub.I.Play(me.who.happy, 0.7f, me.who.voice);
            Fx.Burst(Fx.Kind.Confetti, me.pos + me.Forward * 6 + Vector3.up * 1.5f, place == 1 ? 160 : 70); game.ui.Toast(Loc.T("kfinish"), UIKit.Gold, 1.8f, 230, 110); Result = new GameUI.KartResultInfo { track = Track, place = place, time = me.finishTime, lap = me.bestLap, record = Record, table = table }; orbit = 0;
        }

        // ---- everything you see -------------------------------------------------------------------------------------------------
        public void Frame(float dt, float a)
        {
            foreach (var c in cars) c.Tick(dt, a, world.track); art.Tick(world, game.cam.transform.position); Balls(a); Cam(dt, a); Sound(dt); game.ui.KartHud(this, dt); Rumble = Mathf.MoveTowards(Rumble, 0, dt * 2.6f); Hints(dt);
            if (Over) { overFor += dt; if (overFor > 3.0f && !resultShown) { resultShown = true; game.RaceOver(); } } if (world.Started && !Over && me.back <= 0 && Mathf.Abs(me.speed) > 3 && me.grounded) { float d = Mathf.Cos(KartTrack.Turn(world.track.Heading(me.s), me.dir)) * Mathf.Sign(me.speed); wrong = d < -0.35f && me.speed > 0 ? wrong + dt : 0; wrongSay -= dt; if (wrong > 0.8f && wrongSay <= 0) { wrongSay = 1.6f; game.ui.Toast(Loc.T("kwrong"), UIKit.Pink, 1.3f, 180, 72); } }
        }

        void LateUpdate() { if (game.race == this) Frame(Mathf.Min(Time.deltaTime, 0.05f), Mathf.Clamp01((Time.time - Time.fixedTime) / Time.fixedDeltaTime)); }

        void Balls(float a)
        {
            while (balls.Count < world.yarn.Count) { balls.Add(LevelArt.Mesh(transform, GameAssets.I.Prop("Yarn"), GameAssets.I.Toon(), Vector3.zero, Quaternion.identity, Vector3.one * 0.45f, "Yarn ball").transform); }
            for (int i = 0; i < balls.Count; i++) { bool on = i < world.yarn.Count; if (balls[i].gameObject.activeSelf != on) balls[i].gameObject.SetActive(on); if (!on) continue; var y = world.yarn[i]; Vector3 p = Vector3.Lerp(y.last, y.pos, a), d = y.pos - y.last; balls[i].position = p; if (d.sqrMagnitude > 1e-6f) balls[i].rotation = Quaternion.AngleAxis(Time.deltaTime * 29 / 0.45f * Mathf.Rad2Deg, Vector3.Cross(Vector3.up, d.normalized)) * balls[i].rotation; }
        }

        void Cam(float dt, float a)
        {
            var c = game.cam; Vector3 p = Vector3.Lerp(me.last, me.pos, a); float want = me.dir + me.slip * 0.45f; if (snap) { camYaw = want; camY = p.y; behind = 0; }
            camYaw += KartTrack.Turn(camYaw, want) * (1 - Mathf.Exp(-dt * (me.driftSide != 0 ? 5.0f : 6.8f))); camY = Mathf.Lerp(camY, p.y, 1 - Mathf.Exp(-dt * (me.grounded ? 14 : 5))); if (me.falling) camY = Mathf.Max(camY, p.y + 1.5f); behind = me.Finished ? 0 : InputHub.Behind && game.state == GameRoot.State.Playing ? 1 : 0; shake = Mathf.MoveTowards(shake, 0, dt * 2.2f);
            float fast = Mathf.Clamp01(me.speed / 23), yaw = camYaw + (behind > 0 ? Mathf.PI : 0), dist = 4.35f + fast * 0.55f, high = 2.05f; Vector3 f = new Vector3(Mathf.Sin(yaw), 0, Mathf.Cos(yaw)); Vector3 at = new Vector3(p.x, camY, p.z); float wantFov = 60 + fast * 7 + (me.boost > 0 ? 9 : 0);
            Vector3 from, to; if (me.Finished) { orbit += dt; float k = Mathf.SmoothStep(0, 1, orbit / 1.6f), oy = camYaw + Mathf.Lerp(0, 2.55f, k) + orbit * 0.10f; f = new Vector3(Mathf.Sin(oy), 0, Mathf.Cos(oy)); float sd = (Loc.Ar ? -1 : 1) * 1.05f * k; Vector3 r = new Vector3(f.z, 0, -f.x); from = at - f * Mathf.Lerp(dist, 3.7f, k) + Vector3.up * Mathf.Lerp(high, 1.55f, k) + r * sd; to = at + Vector3.up * 0.95f + r * sd + f * Mathf.Lerp(3, 0, k); wantFov = Mathf.Lerp(wantFov, 52, k); }
            else { from = at - f * dist + Vector3.up * high; to = at + f * 3.4f + Vector3.up * 0.75f; float intro = Mathf.Clamp01((-0.6f - world.time) / 2.4f); if (intro > 0) { intro = Mathf.SmoothStep(0, 1, intro); from += Vector3.up * 2.4f * intro - f * 3.5f * intro + new Vector3(f.z, 0, -f.x) * 3.2f * intro; } }
            if (shake > 0) { float n = Time.time * 38; from += new Vector3(Mathf.PerlinNoise(n, 0) - 0.5f, Mathf.PerlinNoise(0, n) - 0.5f, 0) * shake * 0.5f; } fov = snap ? wantFov : Mathf.Lerp(fov, wantFov, 1 - Mathf.Exp(-dt * 5)); snap = false; look = to; c.transform.SetPositionAndRotation(from, Quaternion.LookRotation(to - from)); c.cam.fieldOfView = fov;
        }

        void Sound(float dt)
        {
            float sfx = SaveData.I.sfx, run = Time.timeScale == 0 ? 0 : 1; engine.volume = Mathf.Lerp(engine.volume, sfx * run * (0.16f + 0.13f * Mathf.Abs(me.input.gas)) * (Over ? 0.4f : 1), 0.2f); engine.pitch = Mathf.Lerp(engine.pitch, 0.75f + Mathf.Abs(me.speed) / 17 * 1.15f + (me.boost > 0 ? 0.35f : 0) + (me.grounded ? 0 : 0.18f), 1 - Mathf.Exp(-dt * 7));
            int i = 0; foreach (var k in world.karts) { if (k == me) continue; var s = others[i++]; float d = Vector3.Distance(k.pos, me.pos); s.volume = sfx * run * 0.15f * Mathf.Clamp01(1 - d / 20); s.pitch = 0.8f + Mathf.Abs(k.speed) / 17 * 1.1f + k.id * 0.05f; s.panStereo = Mathf.Clamp(Vector3.Dot(k.pos - me.pos, game.cam.transform.right) / 10, -0.7f, 0.7f); }
            AudioHub.I.Ambience(Mathf.Clamp01((me.speed - 12) / 14) * 0.5f, me.driftSide != 0 && me.grounded ? 0.8f : 0);
        }

        /// <summary>Three short lessons during the very first race.</summary>
        void Hints(float dt)
        {
            if (SaveData.I.karts[0].done || SaveData.I.karts[1].done || SaveData.I.karts[2].done || Over || hint > 2 || !world.Started) return; hintFor += dt;
            if (hint == 0) { if (!said) { said = true; hintFor = 0; game.ui.Tip("kh_drive", new[] { "W", "A", "D" }, new[] { "RT", "k_lstick" }); } if (hintFor > 5) { Next(); } } else if (hint == 1) { if (!said && hintFor > 3 && me.speed > 8) { said = true; hintFor = 0; game.ui.Tip("kh_drift", new[] { "k_space" }, new[] { "RB" }); } if (said && hintFor > 8) Next(); } else if (hint == 2) { if (!said && me.item != KartItem.None) { said = true; hintFor = 0; game.ui.Tip("kh_item", new[] { "E" }, new[] { "X" }); } if (said && (hintFor > 6 || me.item == KartItem.None)) Next(); }
        }
        void Next() { hint++; hintFor = 0; said = false; game.ui.Tip(null, null, null); }
    }

    /// <summary>Driver selection: four karts on a floating stage, the one you look at turns and its driver cheers.</summary>
    public class KartStage : MonoBehaviour
    {
        public readonly List<KartVisual> cars = new List<KartVisual>(); readonly List<Transform> spots = new List<Transform>(); public int Focused { get; private set; } = -1; readonly float[] yaw = new float[4], size = { 1, 1, 1, 1 }; public const float Gap = 2.35f; float cheerFor;
        public static KartStage Create(Transform parent, Vector3 at)
        {
            var g = new GameObject("Kart stage"); g.transform.SetParent(parent, false); g.transform.position = at; var s = g.AddComponent<KartStage>(); var A = GameAssets.I; var th = Theme.Get(World.Meadow); LevelArt.Mesh(g.transform, MeshKit.Island(6.2f, 12, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), A.Toon(), new Vector3(0, -0.12f, -0.6f), Quaternion.identity, Vector3.one, "Stage island");
            var leaf = A.Toon("leaf", 0.35f, 0, 0.04f, null, 0.7f); void P(string n, float x, float z, float k, Material m) => LevelArt.Mesh(g.transform, A.Prop(n), m, new Vector3(x, -0.14f, z), Quaternion.Euler(0, x * 77, 0), Vector3.one * k, n); P("Tree", -4.6f, -3.4f, 2.1f, leaf); P("Pine", 4.4f, -3.7f, 2.2f, leaf); P("Tree", 2.2f, -5.0f, 1.8f, leaf); P("Pine", -2.4f, -5.1f, 1.9f, leaf); P("Kart_Tyres", -5.3f, -1.4f, 1.2f, A.Toon()); P("Kart_Tyres", 5.3f, -1.5f, 1.2f, A.Toon());
            var cl = A.Toon("cloud", 0.35f, 0, 0.06f, null, 1f, 1f); for (int i = 0; i < 9; i++) LevelArt.Mesh(g.transform, A.Prop("Cloud" + (i % 4 + 1)), cl, new Vector3((i - 4) * 9, -3 + (i * 5 % 7) * 1.1f, -20 - (i * 7 % 5) * 5), Quaternion.Euler(0, i * 50, 0), Vector3.one * (1.6f + i % 3 * 0.6f), "Cloud", false); LevelArt.Mesh(g.transform, A.Prop("Balloon"), A.Toon(), new Vector3(-9.5f, 3.2f, -13), Quaternion.identity, Vector3.one * 1.7f, "Balloon");
            for (int i = 0; i < 4; i++) { var d = KartDriver.All[i]; var t = new GameObject(d.id).transform; t.SetParent(g.transform, false); LevelArt.Mesh(t, MeshKit.Disc(1.13f, 0.16f, UIKit.H("FFF3DC"), d.ui, UIKit.H("E9C79A")), A.Toon(), new Vector3(0, 0.02f, 0), Quaternion.identity, Vector3.one, "Turntable"); var p = new GameObject("Pivot").transform; p.SetParent(t, false); p.localPosition = new Vector3(0, 0.02f, 0); s.spots.Add(p); s.cars.Add(KartVisual.Create(p, d, null)); }
            s.Order(); return s;
        }
        /// <summary>First driver on the reading side: left in English, right in Arabic.</summary>
        public void Order() { float side = Loc.Ar ? -1 : 1; for (int i = 0; i < 4; i++) { spots[i].parent.localPosition = new Vector3(side * Gap * (1.5f - i), 0, Mathf.Abs(i - 1.5f) > 1 ? 0.35f : 0); yaw[i] = 0; } }
        public Vector3 Spot(int i) => spots[i].parent.position; public void Focus(int i) { if (i == Focused || i < 0) return; Focused = i; cheerFor = 1.5f; } public void Choose() => cheerFor = 3;
        void Update() { float dt = Mathf.Min(Time.deltaTime, 0.04f); cheerFor -= dt; for (int i = 0; i < 4; i++) { bool on = i == Focused; yaw[i] = Mathf.LerpAngle(yaw[i], on ? 28 * Mathf.Sin(Time.time * 0.8f) : -spots[i].parent.localPosition.x * 4, 1 - Mathf.Exp(-dt * 4)); size[i] = Mathf.Lerp(size[i], on ? 1.08f : 0.94f, 1 - Mathf.Exp(-dt * 8)); spots[i].localRotation = Quaternion.Euler(0, yaw[i], 0); spots[i].localScale = Vector3.one * size[i]; cars[i].cheer = on && cheerFor > 0; } }
        void LateUpdate() { float dt = Mathf.Min(Time.deltaTime, 0.04f); foreach (var c in cars) c.Tick(dt, 1, null); }
    }
}
