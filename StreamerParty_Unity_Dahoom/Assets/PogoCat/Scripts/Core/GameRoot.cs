using System.Collections;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace PogoCat
{
    /// <summary>The whole game flow: menu, playing, falling, checkpoints, victory. The scene only contains this object.</summary>
    [DefaultExecutionOrder(-50)]
    public partial class GameRoot : MonoBehaviour
    {
        public enum State { Menu, Playing, Paused, Falling, Won, Loading }
        public static GameRoot I; public State state { get; private set; } = State.Menu;
        public Level level { get; private set; } public PogoPhysics pogo { get; private set; } public CatVisual cat { get; private set; } public ChaseCamera cam { get; private set; } public GameUI ui { get; private set; } public SkyEnvironment sky { get; private set; }
        public AutoPilot bot; public float botNoise; public bool testing;

        LandingGuide guide; Tutorial tutorial; GameObject menuStage; CatVisual menuCat; Transform menuCatRoot; CharacterStage stage; Hopper menuHop = new Hopper(); Vector3 camAt; Quaternion camRot; float skidLevel, wonAt, rumble; bool started; Coroutine flow; Quaternion menuRot; Vector3 menuPos;

        void Awake()
        {
            if (Updater.Applying) { Destroy(gameObject); return; }
            I = this; Physics.gravity = new Vector3(0, -9.81f, 0); Physics.simulationMode = SimulationMode.FixedUpdate; Time.fixedDeltaTime = Sim.Dt; Time.maximumDeltaTime = 0.05f; DevTools.Early(this);
            cam = ChaseCamera.Create(); AudioHub.Create(); sky = SkyEnvironment.Create(cam.transform);
            var p = new GameObject("Pogo cat") { layer = 8 }; p.AddComponent<Rigidbody>(); pogo = p.AddComponent<PogoPhysics>(); pogo.groundMask = ~(1 << 8); pogo.Setup(); cat = CatVisual.Create(p.transform, pogo); guide = LandingGuide.Create(pogo);
            pogo.Touchdown += OnTouch; pogo.Liftoff += OnLift; pogo.BodyHit += (v, at) => { if (state == State.Playing && v > 1.6f) { AudioHub.I.Play("bump", Mathf.Clamp01(v / 6)); if (v > 3) { Meow("meow_ouch", 0.6f); cam.Shake(0.35f); Rumble(0.4f); } } }; pogo.Recovered += () => { AudioHub.I.Play("boing2", 0.5f, 1.3f); Fx.Burst(Fx.Kind.Dust, pogo.transform.position, 8); };
            Updater.Create(testing); ui = GameUI.Create(this); tutorial = new Tutorial(this); ApplySettings(); ToMenu(true); ui.AfterUpdate(); DevTools.Late(this);
        }

        // ------------------------------------------------------------------------------------------------ settings
        int lastW, lastH;
        public void ApplySettings()
        {
            var s = SaveData.I; if (QualitySettings.GetQualityLevel() != s.quality) QualitySettings.SetQualityLevel(s.quality, true); QualitySettings.vSyncCount = s.vsync ? 1 : 0; Application.targetFrameRate = s.fpsCap > 0 ? s.fpsCap : -1;
            if (!testing) { bool full = Screen.fullScreenMode != FullScreenMode.Windowed; if (full != s.fullscreen) { if (s.fullscreen) { var r = Screen.currentResolution; Screen.SetResolution(r.width, r.height, FullScreenMode.FullScreenWindow); } else Screen.SetResolution(1600, 900, FullScreenMode.Windowed); } }
            sky.SetPost(s.post); cam.sensitivity = s.sensitivity; cam.invertY = s.invertY; cam.autoTurn = s.autoCamera; cam.shakeAmount = s.shake ? 1 : 0;
        }

        // ------------------------------------------------------------------------------------------------ menu
        public void ToMenu() => ToMenu(false);
        void ToMenu(bool first)
        {
            Stop(); Time.timeScale = 1; state = State.Menu; ClearLevel(); pogo.gameObject.SetActive(false); BuildMenuStage(); cam.mode = ChaseCamera.Mode.Menu; PlaceMenuCamera(); Cursor.lockState = CursorLockMode.None; Cursor.visible = true; ui.BuildHud(null); ui.Tip(null, null, null); ui.HudVisible(false); ui.Show(Screens.Title); AudioHub.I.Music("music_menu"); ui.Curtain(""); ui.FadeNow(1); ui.Fade(0, 0.6f); if (first) Meow("meow_hello", 0.6f);
        }

        void BuildMenuStage()
        {
            if (menuStage != null) Destroy(menuStage); var th = Theme.Get(World.Meadow); menuStage = new GameObject("Menu stage"); var t = menuStage.transform; var A = GameAssets.I; var std = A.Toon(); var leaf = A.Toon("leaf", 0.35f, 0, 0.04f, null, 0.7f); var cloud = A.Toon("cloud", 0.35f, 0, 0.06f, null, 1f, 1f);
            LevelArt.Mesh(t, MeshKit.Island(3.1f, 4, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), std, Vector3.zero, Quaternion.identity, Vector3.one);
            void P(string n, float x, float y, float z, float yaw, float s, Material m) => LevelArt.Mesh(t, A.Prop(n), m, new Vector3(x, y, z), Quaternion.Euler(0, yaw, 0), Vector3.one * s, n);
            P("Tree", -1.9f, -0.02f, -1.5f, 20, 1.5f, leaf); P("Pine", 2.0f, -0.02f, -1.3f, 0, 1.25f, leaf); P("FlagPole", 2.05f, 0, 0.9f, 0, 1, std); P("Flag", 2.05f, 1.92f, 0.9f, 200, 1, A.Toon("menu flag", 0.5f, 0, 0.3f, UIKit.Orange, 0.8f, 0, true)); P("Rock1", -2.3f, 0, 0.7f, 30, 0.8f, std); P("Mushroom", -1.6f, 0.34f, 1.2f, 0, 0.42f, A.Toon("shiny", 0.6f, 0.6f));
            var r = new System.Random(3); for (int i = 0; i < 26; i++) { float a = (float)r.NextDouble() * 360, q = 1.1f + (float)r.NextDouble() * 1.6f; var v = Quaternion.Euler(0, a, 0) * Vector3.forward * q; P(i % 4 == 0 ? "FlowerA" : i % 4 == 1 ? "FlowerB" : "Grass", v.x, -0.01f, v.z, a * 3, 0.9f + (float)r.NextDouble() * 0.4f, std); }
            string[] cl = { "Cloud1", "Cloud2", "Cloud3", "Cloud4" }; for (int i = 0; i < 26; i++) { float a = (float)r.NextDouble() * 360, q = 16 + (float)r.NextDouble() * 46; var v = Quaternion.Euler(0, a, 0) * Vector3.forward * q; var c = LevelArt.Mesh(t, A.Prop(cl[i % 4]), cloud, new Vector3(v.x, -9 + (float)r.NextDouble() * 17, v.z), Quaternion.Euler(0, a, 0), Vector3.one * (1.8f + (float)r.NextDouble() * 3), "Cloud", false); c.AddComponent<Drifter>().speed = 0.35f; }
            for (int i = 0; i < 5; i++) { float a = 130 + i * 25 + (float)r.NextDouble() * 12; var v = Quaternion.Euler(0, a, 0) * Vector3.forward * (15 + i * 5); var isl = LevelArt.Mesh(t, MeshKit.Island(1.8f + i * 0.35f, 60 + i, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), std, new Vector3(v.x, -3.5f + i * 1.4f, v.z), Quaternion.identity, Vector3.one, "Far island"); LevelArt.Mesh(isl.transform, A.Prop(i % 2 == 0 ? "Tree" : "Pine"), leaf, Vector3.zero, Quaternion.identity, Vector3.one * 1.5f, "Tree"); isl.AddComponent<Bobber>().phase = i; }
            P("Balloon", 9, 4.5f, -17, 0, 2.6f, std);
            menuCatRoot = new GameObject("Menu cat").transform; menuCatRoot.SetParent(t, false); menuCat = CatVisual.Create(menuCatRoot, null); menuHop = new Hopper(); stage = null; sky.Apply(World.Meadow, -8);
            // blob shadow and gentle bouncing are driven from Update
        }

        public void PlaceMenuCamera(bool snap = true)
        {
            float s = Loc.Ar ? -1 : 1; menuPos = new Vector3(s * 1.55f, 1.75f, 6.4f); Vector3 look = new Vector3(s * 1.75f, 1.15f, 0); menuRot = Quaternion.LookRotation(look - menuPos); cam.cam.fieldOfView = 42; if (snap) { camAt = menuPos; camRot = menuRot; cam.transform.SetPositionAndRotation(menuPos, menuRot); } if (menuCatRoot != null) menuCatRoot.localRotation = Quaternion.Euler(0, s * -14, 0);
        }

        // ------------------------------------------------------------------------------------------------ characters
        /// <summary>Opens the selection scene on the menu island; the camera glides over to it.</summary>
        public CharacterStage OpenStage()
        {
            if (stage == null) stage = CharacterStage.Create(menuStage.transform); stage.Open(Character.Index(SaveData.I.character)); StageClutter(false); menuCatRoot.gameObject.SetActive(false); menuPos = new Vector3(0, 1.45f, 4.95f); menuPos.z *= Mathf.Max(1, (CharacterStage.Half + 1.05f) / (4.95f * 0.384f * cam.cam.aspect)); menuRot = Quaternion.LookRotation(new Vector3(0, 0.84f, 0) - menuPos); return stage;
        }
        public void CloseStage() { if (stage == null || !stage.gameObject.activeSelf) return; stage.Close(); StageClutter(true); if (menuCatRoot != null) menuCatRoot.gameObject.SetActive(true); menuHop = new Hopper(); PlaceMenuCamera(false); }
        void StageClutter(bool on) { foreach (Transform c in menuStage.transform) if ((c.name == "Grass" || c.name.StartsWith("Flower") || c.name.StartsWith("Flag") || c.name.StartsWith("Rock") || c.name == "Mushroom") && c.localPosition.z > -1.0f && Mathf.Abs(c.localPosition.x) < CharacterStage.Half + 1.1f) c.gameObject.SetActive(on); }
        /// <summary>Saves the choice and swaps the rider in the menu and in the game. The physics object stays the same one.</summary>
        public void SetCharacter(string id)
        {
            id = Character.Get(id).id; if (SaveData.I.character != id) { SaveData.I.character = id; SaveData.I.Save(); }
            if (cat.Id != id) { cat.gameObject.SetActive(false); Destroy(cat.gameObject); cat = CatVisual.Create(pogo.transform, pogo); }
            if (menuCat != null && menuCat.Id != id) { menuCat.gameObject.SetActive(false); Destroy(menuCat.gameObject); menuCat = CatVisual.Create(menuCatRoot, null); }
        }
        public CatVisual MenuCat => menuCat; public CharacterStage Stage => stage;
        public void Meow(string n, float vol) => AudioHub.I.Play(n, vol, cat != null ? cat.voice : 1);

        /// <summary>Close-up used for the application icon.</summary>
        public void IconView() { Vector3 f = menuCatRoot.position + Vector3.up * 1.42f; menuPos = f + new Vector3(0.75f, 0.12f, 2.1f); menuRot = Quaternion.LookRotation(f - menuPos); cam.cam.fieldOfView = 34; camAt = menuPos; camRot = menuRot; cam.transform.SetPositionAndRotation(menuPos, menuRot); }

        // ------------------------------------------------------------------------------------------------ levels
        void ClearLevel()
        {
            CloseRace(); bot = null; if (level != null) { level.Detach(); Sim.Remove(level); level.gameObject.SetActive(false); Destroy(level.gameObject); level = null; } if (menuStage != null) { menuStage.SetActive(false); Destroy(menuStage); menuStage = null; menuCat = null; stage = null; } WindZoneVolume.Active.Clear(); tutorial.Stop();
        }
        void Stop() { if (flow != null) StopCoroutine(flow); flow = null; InputHub.StopRumble(); rumble = 0; }

        public void Play(int number) { Stop(); flow = StartCoroutine(PlayFlow(number)); }
        IEnumerator PlayFlow(int number)
        {
            state = State.Loading; Time.timeScale = 1; ui.Curtain(Loc.LevelName(LevelLibrary.All[number - 1])); ui.Fade(1, 0.38f); while (!ui.Faded) yield return null; Load(number); yield return null; yield return null; ui.Fade(0, 0.45f); flow = null;
        }

        public void Load(int number)
        {
            ClearLevel(); ui.Show(Screens.None); var def = LevelLibrary.All[number - 1]; pogo.gameObject.SetActive(true); pogo.controlsEnabled = true; level = Level.Build(def); level.Attach(pogo); LevelArt.Decorate(level, Theme.Get(def.world));
            level.clockRunning = false; started = false; level.CheckpointReached += OnCheckpoint; level.GoalReached += OnGoal; level.FishCollected += OnFish; level.Fell += OnFell;
            float low = float.MaxValue; foreach (var p in level.path) low = Mathf.Min(low, p.transform.position.y); sky.Apply(def.world, low); guide.color = def.world == World.Frost ? new Color(1f, 0.45f, 0.2f) : new Color(1f, 0.98f, 0.9f); cam.target = pogo; cam.level = level; cam.Snap(pogo.transform.eulerAngles.y); cam.cam.fieldOfView = 55; cat.SetMood(CatVisual.Mood.Ride); Physics.SyncTransforms(); cat.Enter(Physics.Raycast(pogo.transform.position + Vector3.up * 0.6f, Vector3.down, out RaycastHit under, 6, pogo.groundMask, QueryTriggerInteraction.Ignore) ? under.point.y : pogo.transform.position.y);
            SaveData.I.lastLevel = number; SaveData.I.Save(); state = State.Playing; Cursor.lockState = testing ? CursorLockMode.None : CursorLockMode.Locked; Cursor.visible = testing; ui.BuildHud(level); ui.HudVisible(true); ui.Toast(Loc.LevelName(def), Color.white, 2.2f, 330, 104); tutorial.Begin(level);
            AudioHub.I.Music(def.world == World.Night ? "music_night" : def.world == World.Sunset || def.world == World.Frost ? "music_dusk" : "music_day"); if (botNoise >= 0 && testing && DevTools.UseBot) bot = new AutoPilot(pogo, level) { sloppiness = botNoise };
        }

        public void Pause() { if (state != State.Playing) return; state = State.Paused; Time.timeScale = 0; Cursor.lockState = CursorLockMode.None; Cursor.visible = true; ui.Show(Screens.Pause); InputHub.StopRumble(); AudioHub.I.Play("ui_back", 0.7f); }
        public void Resume() { if (state != State.Paused) return; state = State.Playing; Time.timeScale = 1; Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; ui.Show(Screens.None); }
        public void ToCheckpoint() { if (race != null) { race.ResetMe(); return; } if (state == State.Playing) { Stop(); flow = StartCoroutine(RespawnFlow(0)); } }
        public void Quit() { SaveData.I.Save(); Application.Quit(); }

        void OnApplicationFocus(bool f) { if (!f && !testing) Pause(); }
        void OnApplicationQuit() { if (Updater.Applying) return; Pads.Quit(); SaveData.I.Save(); }

        // ------------------------------------------------------------------------------------------------ gameplay events
        void OnTouch(TouchInfo t)
        {
            var k = t.surface != null ? t.surface.kind : SurfaceKind.Grass; float v = Mathf.Clamp01(t.impactSpeed / 9f); string s = k == SurfaceKind.Wood || k == SurfaceKind.Cloth ? "land_wood" : k == SurfaceKind.Stone || k == SurfaceKind.Metal ? "land_stone" : k == SurfaceKind.Ice ? "land_ice" : k == SurfaceKind.Cookie ? "land_cookie" : "land_grass"; AudioHub.I.Play(s, 0.25f + v * 0.75f);
            Fx.Burst(Fx.Kind.Dust, t.point, Mathf.RoundToInt(4 + v * 12), t.normal); if (t.impactSpeed > 8.5f) cam.Shake(0.3f); Rumble(v * 0.35f);
        }
        void OnLift(LiftInfo l)
        {
            if (l.surface != null && l.surface.kind == SurfaceKind.Bouncy) { AudioHub.I.Play("boing_mushroom", 0.9f); Meow("meow_jump", 0.5f); Fx.Burst(Fx.Kind.Stars, l.point, 10); return; }
            if (l.perfect) { AudioHub.I.Play("boing_big", 0.8f, 1.12f); AudioHub.I.Play("perfect", 0.75f); Fx.Burst(Fx.Kind.Stars, l.point, 16); ui.Toast(Loc.T("perfect"), UIKit.Gold, 0.8f, 300, 72); return; }
            float v = Mathf.Clamp01(l.liftSpeed / 6.6f); AudioHub.I.Play(v > 0.85f ? "boing_big" : "boing" + Random.Range(1, 4), 0.22f + v * 0.5f, 0.85f + v * 0.3f);
        }
        void OnFish(FishPickup f) { f.visual.gameObject.SetActive(false); foreach (var p in f.GetComponentsInChildren<ParticleSystem>()) p.Stop(); Fx.Burst(Fx.Kind.FishPop, f.home, 22); AudioHub.I.Play("fish", 0.8f, 1 + level.FishTaken * 0.06f, 0); ui.FishGot(level.FishTaken); cat.Happy(1.2f); }
        void OnCheckpoint(Platform p) { AudioHub.I.Play("checkpoint", 0.8f); Fx.Burst(Fx.Kind.Confetti, p.transform.position + Vector3.up * 0.3f, 24); ui.Toast(Loc.T("checkpoint"), Color.white, 1.1f, 330, 70); cat.Happy(1.0f); }

        void OnFell() { if (state != State.Playing) return; Stop(); flow = StartCoroutine(RespawnFlow(0.75f)); }
        IEnumerator RespawnFlow(float fall)
        {
            state = State.Falling; if (fall > 0) { cat.SetMood(CatVisual.Mood.Fall); cam.WatchFall(); Meow("meow_fall", 0.7f); AudioHub.I.Play("fall", 0.7f); AudioHub.I.Duck(0.4f); ui.Toast(Loc.T("fell"), Color.white, 1.3f, 200, 62); yield return new WaitForSeconds(fall); }
            ui.Fade(1, 0.2f); while (!ui.Faded) yield return null; level.Respawn(); if (bot != null) bot.Restart(); cat.SetMood(CatVisual.Mood.Ride); cam.Snap(pogo.transform.eulerAngles.y); Fx.Burst(Fx.Kind.Poof, pogo.transform.position + Vector3.up * 0.7f, 14); AudioHub.I.Play("poof", 0.6f); state = State.Playing; ui.Fade(0, 0.3f); flow = null;
        }

        void OnGoal(Platform p) { if (state != State.Playing) return; Stop(); flow = StartCoroutine(WinFlow(p)); }
        IEnumerator WinFlow(Platform p)
        {
            state = State.Won; wonAt = Time.time; tutorial.Stop(); ui.Tip(null, null, null); bool rec = SaveData.I.Record(level.def, level.RunTime, level.FishTaken, level.Falls, out int paws); if (level.def.number == 1) SaveData.I.tutorialDone = true; SaveData.I.Save();
            AudioHub.I.Play("goal_bell", 1); Meow("meow_happy", 0.8f); AudioHub.I.Duck(0.35f); if (BellSwing.Last != null) BellSwing.Last.Ring(); cat.SetMood(CatVisual.Mood.Victory); cam.side = Loc.Ar ? -0.62f : 0.62f; cam.StartOrbit(SalemNpc.AtGoal != null ? SalemNpc.AtGoal.transform : null); Vector3 at = p.transform.position + Vector3.up * 0.5f; Fx.Burst(Fx.Kind.Confetti, at, 90); Rumble(0.8f); yield return new WaitForSeconds(0.7f); Fx.Burst(Fx.Kind.Confetti, at + Vector3.up, 60); yield return new WaitForSeconds(0.9f);
            ui.HudVisible(false); ui.result = new GameUI.ResultInfo { def = level.def, time = level.RunTime, best = SaveData.I.levels[level.def.number - 1].bestTime, fish = level.FishTaken, falls = level.Falls, paws = paws, record = rec }; Cursor.lockState = CursorLockMode.None; Cursor.visible = true; ui.Show(Screens.Result); flow = null;
        }
        void Rumble(float a) { rumble = Mathf.Max(rumble, a); }
        float tryRumble; /// <summary>A short shake, to feel the strength that was just set.</summary>
        public void TestRumble() => tryRumble = 0.7f;
        static Color LightOf(KartDriver d) => d.ui.maxColorComponent < 0.5f ? Color.white : d.ui;
        /// <summary>Tells the player when a controller comes or goes; losing the one in use stops the game until they are ready.</summary>
        void PadNews()
        {
            Pads.Light(race != null ? LightOf(KartDriver.Get(KartDriverId)) : Character.Get(SaveData.I.character).accent); if (!testing && Cursor.lockState != CursorLockMode.Locked) Cursor.visible = !InputHub.UsingGamepad;
            if (Pads.Gone) { Pads.Gone = false; if (state == State.Playing) Pause(); ui.Notice(Loc.Fix(Loc.Raw("pad_gone").Replace("{0}", Pads.LastName)), "pad", UIKit.Pink); } if (Pads.Came) { Pads.Came = false; if (Time.unscaledTime > 3) ui.Notice(Loc.Fix(Loc.Raw("pad_came").Replace("{0}", Pads.LastName)), "pad", UIKit.Teal); }
        }

        // ------------------------------------------------------------------------------------------------ loops
        void FixedUpdate()
        {
            if (race != null) { if (state == State.Playing || state == State.Won) race.Step(Time.fixedDeltaTime); return; } if (level == null) return; float dt = Time.fixedDeltaTime; PogoInput i = default;
            if (state == State.Playing) { if (bot != null) i = bot.Think(dt); else { Vector2 m = InputHub.Move; float y = cam.yaw * Mathf.Deg2Rad, c = Mathf.Cos(y), s = Mathf.Sin(y); i.move = new Vector2(m.x * c + m.y * s, -m.x * s + m.y * c); i.jump = InputHub.Jump; i.brake = InputHub.Brake; } if (DevTools.Script != null) i = DevTools.Script(level.RunTime); }
            else if (state == State.Won) { Vector3 d = level.path[level.path.Count - 1].transform.position - pogo.transform.position; i.move = Vector2.ClampMagnitude(new Vector2(d.x, d.z) * 0.5f, 0.35f); Vector3 c = cam.transform.position - pogo.transform.position; if (Time.time - wonAt > 0.8f) i.face = new Vector2(c.x, c.z).normalized; }
            if (!started && (i.move.sqrMagnitude > 0.02f || i.jump)) { started = true; level.clockRunning = true; }
            pogo.input = i; Sim.Step(dt);
        }

        void Update()
        {
            float dt = Time.deltaTime; InputHub.Poll(Time.unscaledDeltaTime, state == State.Playing);
            if (state == State.Playing) { cam.Look(InputHub.Look); if (InputHub.PausePressed) Pause(); else if (InputHub.RestartPressed) ToCheckpoint(); tutorial.Update(dt); }
            else if (state == State.Paused && InputHub.PausePressed && ui.Current == Screens.Pause) Resume(); else if (InputHub.BackPressed) ui.GoBack();
            if (level != null) { float w = 0; Vector3 c = pogo.CenterOfMass; foreach (var z in level.winds) { Vector3 l = z.transform.InverseTransformPoint(c); float d = Mathf.Max(0, Mathf.Abs(l.x) - z.size.x * 0.5f) + Mathf.Max(0, Mathf.Abs(l.z) - z.size.z * 0.5f); w = Mathf.Max(w, z.CurrentStrength * Mathf.Clamp01(1 - d / 7)); } if (pogo.Slipping && state == State.Playing) { skidLevel = 1; Fx.Burst(Fx.Kind.Skid, pogo.FootPoint, 1); } else skidLevel = Mathf.MoveTowards(skidLevel, 0, dt * 8); AudioHub.I.Ambience(0.12f + w * 0.88f, skidLevel); } else if (race == null) AudioHub.I.Ambience(0.14f, 0);
            if (race != null && !race.Over) rumble = Mathf.Max(rumble, race.Rumble); rumble = Mathf.MoveTowards(rumble, 0, dt * 2.4f); if (state != State.Paused || tryRumble > 0) InputHub.Rumble(Mathf.Max(state == State.Paused ? 0 : rumble, tryRumble), Mathf.Max(state == State.Paused ? 0 : rumble, tryRumble) * 0.6f); tryRumble = Mathf.MoveTowards(tryRumble, 0, Time.unscaledDeltaTime * 2.2f); PadNews();
            if (menuCat != null)
            {
                // the menu cat hops with the same spring maths, only vertically
                menuHop.Step(dt); menuCat.menuBounce = menuHop.Bounce; menuCatRoot.localPosition = new Vector3(0, menuHop.Height, 0);
                float s = Time.time, near = 1 - Mathf.Exp(-dt * 5.5f); bool picking = stage != null && stage.gameObject.activeSelf; camAt = Vector3.Lerp(camAt, menuPos + (picking ? Vector3.right * stage.CameraPan : Vector3.zero), near); camRot = Quaternion.Slerp(camRot, menuRot, near); cam.transform.SetPositionAndRotation(camAt + new Vector3(Mathf.Sin(s * 0.23f) * 0.25f, Mathf.Sin(s * 0.31f) * 0.1f, 0), camRot * Quaternion.Euler(Mathf.Sin(s * 0.31f) * 0.6f, Mathf.Sin(s * 0.23f) * 1.2f, 0));
            }
        }
    }

    /// <summary>Hands-on lessons in level 1 and one short hint at the start of the others.</summary>
    public class Tutorial
    {
        class Step { public string key; public string[] k, g; public int from, until; public System.Func<float, float> gain; }
        readonly GameRoot game; Step[] steps; int at; float done, age, gap; bool shown; Level level;
        static readonly string[] Wasd = { "@fwd", "@left", "@back", "@right" }, Stick = { "g:ls" }, Space = { "@jump" }, PadA = { "@jump" }, Shift = { "@brake" }, PadB = { "@brake" };
        public Tutorial(GameRoot g) => game = g;

        public void Begin(Level l)
        {
            level = l; at = 0; done = age = gap = 0; shown = false; PogoInput In() => game.pogo.input; float Moving(float dt) => In().move.magnitude > 0.3f ? dt : 0;
            if (l.def.number == 1) steps = new[]
            {
                new Step { key = "t_move", k = Wasd, g = Stick, from = 0, until = 2, gain = dt => Moving(dt) / 0.8f },
                new Step { key = "t_hop", from = 0, until = 3, gain = dt => dt / 5.5f },
                new Step { key = "t_ring", from = 1, until = 3, gain = dt => dt / 4.5f },
                new Step { key = "t_jump", k = Space, g = PadA, from = 3, until = 7, gain = dt => In().jump ? dt / 1.6f : 0 },
                new Step { key = "t_brake", k = Shift, g = PadB, from = 7, until = 10, gain = dt => In().brake ? dt / 1.6f : 0 },
                new Step { key = "t_perfect", k = Space, g = PadA, from = 10, until = 13, gain = dt => dt / 8f },
                new Step { key = "t_goal", from = 14, until = 99, gain = dt => dt / 5f },
            };
            else steps = new[] { new Step { key = "h" + l.def.number, from = 0, until = 4, gain = dt => dt / 6.5f } };
        }
        public void Stop() { steps = null; if (game.ui != null) game.ui.Tip(null, null, null); }

        public void Update(float dt)
        {
            if (steps == null || at >= steps.Length) return; var s = steps[at]; int p = level.Progress; if (gap > 0) { gap -= dt; return; } if (level.RunTime <= 0 && age < 1.2f && at == 0) { age += dt; return; }
            if (p >= s.until) { Next(false); return; } if (p < s.from) return; if (!shown) { shown = true; game.ui.Tip(s.key, s.k, s.g); } done += s.gain(dt); game.ui.TipProgress(done); if (done >= 1) Next(true);
        }
        void Next(bool ok) { if (shown) { game.ui.Tip(null, null, null); if (ok && steps[at].k != null) AudioHub.I.Play("fish", 0.45f, 1.2f, 0); } at++; done = 0; shown = false; gap = 0.5f; }
    }
}
