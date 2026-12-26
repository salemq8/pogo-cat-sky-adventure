using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Checks of the Gulf version, without a window (use with -batchmode).
    ///  -gulf folder -part menus|results|items|modes|shots [-lang ar] [-track 4] [-driver salem]
    ///  menus = every screen, results = every end screen and a whole cup, items = every item in action, modes = trial with ghost, knockout, hunt, shots = pictures for the track cards
    /// </summary>
    public static partial class DevTools
    {
        static IEnumerator GulfTest(GameRoot g)
        {
            string dir = Arg("-gulf"), part = Arg("-part", "menus"), lang = Arg("-lang", "ar"), who = Arg("-driver", "salem"); int track = int.Parse(Arg("-track", "4")); Directory.CreateDirectory(dir); string tag = part + "_" + lang, log = Path.Combine(dir, $"gulf_{tag}.txt"); var sb = new StringBuilder(); void Check(string n, bool ok, string extra = "") { sb.AppendLine($"{(ok ? "PASS" : "FAIL")} {n} {extra}"); File.WriteAllText(log, sb.ToString()); }
            int errors = 0; string firstError = ""; Application.logMessageReceived += (m, s, t) => { if (t == LogType.Exception || t == LogType.Error || t == LogType.Assert) { errors++; if (firstError == "") firstError = m + " " + s.Split('\n').FirstOrDefault(); } };
            var size = Arg("-size", "1600x900").Split('x'); var rt = KartScreen(g, int.Parse(size[0]), int.Parse(size[1])); void Grab(string n) { Canvas.ForceUpdateCanvases(); SeaMirror.Now(); g.cam.cam.Render(); var o = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = o; File.WriteAllBytes(Path.Combine(dir, (part == "shots" || part == "marks" || part == "map" ? "" : tag + "_") + n + ".png"), t.EncodeToPNG()); UnityEngine.Object.Destroy(t); }
            void Shot(string n, Vector3 from, Vector3 to, float fov, bool ui = false) { Vector3 p0 = g.cam.transform.position; var q0 = g.cam.transform.rotation; float f0 = g.cam.cam.fieldOfView; if (!ui) g.ui.gameObject.SetActive(false); g.cam.transform.position = from; g.cam.transform.LookAt(to); g.cam.cam.fieldOfView = fov; Grab(n); g.ui.gameObject.SetActive(true); g.cam.transform.SetPositionAndRotation(p0, q0); g.cam.cam.fieldOfView = f0; }
            SaveData.I.language = lang; SaveData.I.kartDriver = who; Time.captureFramerate = 60; IEnumerator Wait(float s) { float t = Time.time + s; while (Time.time < t) yield return null; } void Fast(float until) { var w = g.race.world; int guard = 0; while (w.clock < until && !g.race.me.Finished && guard++ < 60000) g.race.Step(0.005f); }
            bool Inside() { var cv = (RectTransform)g.ui.GetComponent<Canvas>().transform; var c = new Vector3[4]; foreach (var t in g.ui.GetComponentsInChildren<TMPro.TextMeshProUGUI>()) { if (t.text.Trim() == "" || t.textInfo.characterCount == 0) continue; t.rectTransform.GetWorldCorners(c); var a = cv.InverseTransformPoint(c[0]); var b = cv.InverseTransformPoint(c[2]); var m = t.textBounds; float half = m.size.x * 0.5f, mid = (a.x + b.x) * 0.5f; var r = cv.rect; if (t.alignment == TMPro.TextAlignmentOptions.Center && (mid - half < r.xMin - 2 || mid + half > r.xMax + 2)) { sb.AppendLine("  outside: " + t.text); return false; } if (m.size.x > t.rectTransform.rect.width + 3) { sb.AppendLine($"  too wide: '{t.text}' {m.size.x:F0} > {t.rectTransform.rect.width:F0}"); return false; } } return true; }

            if (part == "pads") yield return PadTest(g, Check, Grab, Inside, track);
            else if (part == "menus")
            {
                var S = SaveData.I; for (int i = 0; i < 7; i++) if (i != 2 && i != 5) { S.karts[i].done = true; S.karts[i].bestTime = 84.3f + i * 4.7f; S.karts[i].place = 1 + i % 4; S.karts[i].trial = i % 2 == 0 ? 78 + i : 0; } S.cups[0] = 1; S.cups[1] = 3; S.levels[0] = new LevelRecord { done = true, bestTime = 42.4f, fish = 3, falls = 1, paws = 3 }; S.levels[1] = new LevelRecord { done = true, bestTime = 77, fish = 1, falls = 2, paws = 2 }; S.lastLevel = 3; S.lastTrack = track;
                g.PlaceMenuCamera(); foreach (var x in new[] { Screens.Title, Screens.KartModes, Screens.KartDrivers, Screens.KartTracks, Screens.Levels, Screens.Characters, Screens.Settings, Screens.Updates }) { g.ui.Show(x); yield return Wait(1.9f); Grab(x.ToString()); Check(x + " shown, texts fit", g.ui.Current == x && Inside()); }
                g.ui.Show(Screens.Title); yield return Wait(0.2f); g.ui.Show(Screens.Controls); for (int i = 0; i < 3; i++) { g.ui.HelpTab(i); yield return Wait(1); Grab("Controls" + i); Check("Controls " + i + " texts fit", Inside()); }
                g.ui.IconSheet(); yield return Wait(0.4f); Grab("Icons"); g.ui.Curtain(Loc.T("kt5")); g.ui.Fade(1, 0.38f); yield return Wait(0.17f); Grab("Curtain1"); yield return Wait(0.5f); Grab("Curtain2"); g.ui.Fade(0, 0.5f); yield return Wait(1); g.Load(2); yield return Wait(2.5f); Grab("PogoHud"); g.Pause(); yield return WaitReal(0.8f); Grab("PausePogo"); g.Resume(); g.ui.result = new GameUI.ResultInfo { def = LevelLibrary.All[1], time = 61.2f, best = 61.2f, fish = 2, falls = 1, paws = 2, record = true }; g.ui.HudVisible(false); g.ui.Show(Screens.Result); yield return Wait(1.6f); Grab("Result"); Check("result texts fit", Inside());
                g.rules = g.NewRules(KartMode.Race); g.LoadKart(track, 4); yield return Wait(1); g.Pause(); yield return WaitReal(0.8f); Grab("PauseKart"); g.Resume();
            }
            else if (part == "results")
            {
                UseBot = true; foreach (KartMode m in new[] { KartMode.Race, KartMode.Trial, KartMode.Knockout, KartMode.Fish }) { g.rules = g.NewRules(m); g.LoadKart(track, 21); Fast(400); Check(m + " ends", g.race.me.Finished, $"{g.race.world.clock:F1}s"); yield return Wait(0.7f); Grab("End_" + m); yield return Wait(5.2f); Check(m + " result shown", g.ui.Current == Screens.KartResult && Inside()); Grab("Result_" + m); }
                Check("ghost saved", KartGhostRun.Exists(track) && SaveData.I.karts[track - 1].trial > 0); g.StartCup("sky"); yield return Wait(1.4f); int n = 0; var c = g.rules.cup; while (n < 3) { while (g.race == null || g.race.Over || !g.ui.InSight) yield return null; Check("cup race " + (n + 1), g.race.Track == c.def.tracks[n]); Fast(400); yield return Wait(4.2f); if (n == 0) Grab("Cup_race"); g.ui.Show(Screens.KartCup); yield return Wait(2.6f); Grab("Cup_table" + (n + 1)); Check("standings fit", Inside()); n++; if (n < 3) { Check("not over yet", !c.Over); g.NextCupRace(); yield return Wait(1.6f); } }
                Check("cup over, points add up", c.Over && c.points.Values.Sum() == 3 * KartCup.Points.Sum(), string.Join(" ", c.Table().Select(k => k + ":" + c.points[k]))); Check("cup place saved", SaveData.I.cups[1] == c.Place(who)); yield return Wait(2); Grab("Cup_trophy"); g.ToMenu(); yield return Wait(1.2f); Check("back in the menu", g.ui.Current == Screens.Title && g.race == null); Grab("Title_after");
            }
            else if (part == "items")
            {
                UseBot = true; g.rules = g.NewRules(KartMode.Race); g.rules.laps = 9; g.LoadKart(track, 5); var r = g.race; Fast(9); yield return Wait(0.4f); var k = r.me; Kart Other(bool ahead) => r.world.karts.Where(q => q != k && !q.gone && q.back <= 0).OrderBy(q => { float d = r.world.track.Delta(k.s, q.s); return ahead ? (d > 2 ? d : 999 + Mathf.Abs(d)) : (d < -2 ? -d : 999 + Mathf.Abs(d)); }).First();
                void Side(string n, Kart q, float back, float side, float high, float fov = 48) => Shot(n, q.pos - q.Nose * back + new Vector3(q.Nose.z, 0, -q.Nose.x) * side + Vector3.up * high, q.pos + Vector3.up * 0.6f, fov);
                IEnumerator Calm() { float t = 0; while (t < 6 && (k.spin > 0 || k.back > 0 || !k.grounded || k.stun > 0 || k.falling || k.flat > 0)) { t += Time.deltaTime; yield return null; } foreach (var q in r.world.karts) if (q != k) { q.item = q.rolling = KartItem.None; } }
                foreach (KartItem i in Enum.GetValues(typeof(KartItem))) { if (i == KartItem.None) continue; yield return Calm(); k.rolling = KartItem.None; k.shield = 0; k.item = i; k.count = i == KartItem.Dates ? 3 : 0; yield return Wait(0.45f); Side(i + "_1_held", k, 3.4f, 2.4f, 1.7f); Grab(i + "_1_hud"); if (i == KartItem.Yarn || i == KartItem.Horn || i == KartItem.Pogo) { var o = Other(true); o.PlaceAt(k.s + (i == KartItem.Yarn ? 9 : 4.5f), i == KartItem.Horn ? 1.6f : k.lat); o.speed = k.speed; } if (i == KartItem.Karak) { var o = Other(false); o.PlaceAt(k.s - 14, k.lat); o.speed = k.speed; }
                    r.world.Use(k, i); if (i != KartItem.Dates || --k.count <= 0) k.item = KartItem.None; yield return Wait(0.16f); Side(i + "_2_use", k, 4.2f, 3.6f, 2.1f, 54); Grab(i + "_2_hud"); yield return Wait(0.45f); Side(i + "_3_after", k, 5.4f, 3.0f, 2.6f, 58); Grab(i + "_3_hud"); if (i == KartItem.Bubble) { yield return Wait(0.8f); Side("Bubble_4_full", k, 3.6f, 2.6f, 1.6f, 44); r.world.Use(Other(true), KartItem.Horn); var h = Other(true); Shot("Bubble_5_break", k.pos - k.Nose * 4 + Vector3.up * 2 + new Vector3(k.Nose.z, 0, -k.Nose.x) * 2.5f, k.pos + Vector3.up * 0.7f, 50); }
                    if (i == KartItem.Falcon) { var b = r.world.birds.FirstOrDefault(); float t = 0; int ph = -1; while (b != null && !b.dead && t < 9) { yield return null; t += Time.deltaTime; if (b.phase != ph) { ph = b.phase; yield return Wait(0.2f); var q = b.target; Shot("Falcon_ph" + ph, q.pos - q.Nose * 5 + Vector3.up * 2.6f + new Vector3(q.Nose.z, 0, -q.Nose.x) * 3, q.pos + Vector3.up * 1.2f, 56); } } }
                    if (i == KartItem.Karak || i == KartItem.Yarn) { float t = 0; Kart v = null; while (t < 3 && v == null) { yield return null; t += Time.deltaTime; v = r.world.karts.Find(q => q.spin > 0.4f && q.hitBy == i); } Check(i + " hits somebody", v != null); if (v != null) Side(i + "_4_hit", v, 4, 2.6f, 2, 50); } else yield return Wait(0.6f); }
                // what it looks like from the receiving end
                yield return Calm(); k.dusty = 4.6f; k.hitBy = KartItem.Dust; k.hitFrom = Other(true); r.world.Raise(k, KartEvent.Dusty); yield return Wait(0.7f); Grab("Me_dusty"); yield return Wait(3.5f); yield return Calm(); var y = Other(false); y.PlaceAt(k.s - 12, k.lat); y.speed = k.speed; r.world.Use(y, KartItem.Yarn); if (r.world.yarn.Count > 0) r.world.yarn[r.world.yarn.Count - 1].target = k; yield return Wait(0.35f); Grab("Me_warned"); yield return Wait(1.2f); Grab("Me_hit"); k.rolling = KartItem.Falcon; k.roll = 1; yield return Wait(0.3f); Grab("Me_rolling");
                // crashes
                yield return Calm(); for (int q = 0; q < 3; q++) { yield return Calm(); var o = Other(true); o.PlaceAt(k.s + 1.2f, Mathf.Clamp(k.lat + (q == 0 ? 2.4f : -2.4f), -3, 3)); o.speed = k.speed * 0.8f; o.push = new Vector3(k.Nose.z, 0, -k.Nose.x) * (q == 0 ? -7 : 7); yield return Wait(0.16f); Side("Crash" + q, k, 3.8f, 2.8f, 2.0f, 52); yield return Wait(0.6f); }
            }
            else if (part == "modes")
            {
                UseBot = true; g.rules = g.NewRules(KartMode.Trial); g.LoadKart(track, 7); Fast(400); yield return Wait(0.3f); Check("trial taped", KartGhostRun.Exists(track)); g.LoadKart(track, 8); var r = g.race; Check("ghost loaded", r.ghost != null && r.ghost.Count > 100, r.ghost != null ? r.ghost.Count + " places" : ""); r.me.count = 0; r.me.item = KartItem.None; yield return Wait(7.5f); Grab("Trial1"); Shot("Trial_ghost", r.me.pos - r.me.Nose * 5 + Vector3.up * 3, r.me.pos + r.me.Nose * 6, 60); yield return Wait(5); Grab("Trial2");
                g.rules = g.NewRules(KartMode.Knockout); g.LoadKart(track, 9); r = g.race; Fast(21); yield return Wait(4); Grab("Out1"); yield return Wait(3.2f); Grab("Out2"); var gone = r.world.karts.Find(k => k.gone); Check("somebody is out", gone != null); if (gone != null) { Shot("Out_balloon", gone.pos + new Vector3(5, 3, -5), gone.pos + Vector3.up * 1.8f, 55); }
                g.rules = g.NewRules(KartMode.Fish); g.LoadKart(track, 10); r = g.race; Fast(20); yield return Wait(2); Grab("Fish1"); r.me.magnet = 6; yield return Wait(1.2f); Grab("Fish2"); Fast(84); yield return Wait(2.5f); Grab("Fish3");
            }
            else if (part == "shots")
            {
                // pictures for the track cards: 960x540, no interface, no cars in the way
                UseBot = true; g.rules = new KartRules { items = 0 }; foreach (int n in Arg("-ids", "4,5,6,7").Split(',').Select(int.Parse)) { g.LoadKart(n, 3); var r = g.race; Fast(float.Parse(Arg("-at", "8"))); yield return Wait(0.7f); var T = r.world.track; int q = 0;
                    float at = new Dictionary<int, float> { [4] = 0.02f, [5] = 0.26f, [6] = 0.02f, [7] = 0.03f }.TryGetValue(n, out var z) ? z * T.Length : 0; float[] ahead = { 7.5f, 11, 15, 19, 24, 29, 34.5f }, off = { 1.5f, -1.4f, 2.0f, -1.9f, 0.8f, -0.6f, 1.2f }; for (int i = 0; i < Mathf.Min(ahead.Length, r.world.karts.Count); i++) { var k = r.world.karts[i]; k.PlaceAt(at + ahead[i], off[i]); k.speed = 15; k.shield = 0; } yield return Wait(0.12f); { float s = r.world.karts.Min(k => (k.pos - T.Point(at, 0)).sqrMagnitude) > 0 ? at + 1.6f : at; Vector3 p = T.Point(s, 0), f = new Vector3(Mathf.Sin(T.Heading(s)), 0, Mathf.Cos(T.Heading(s))); Shot("Kart" + n, p + Vector3.up * 2.9f - f * 1.5f, p + f * 14 + Vector3.up * 3.1f, 56); }
                    if (Arg("-only") != null) continue; for (int i = 0; i < 12; i++) { float s = T.Length * i / 12; Vector3 p = T.Point(s, 0), f = new Vector3(Mathf.Sin(T.Heading(s)), 0, Mathf.Cos(T.Heading(s))); foreach (var h in new[] { 3.2f, 9f }) Shot($"T{n}_{q++:00}", p + Vector3.up * h - f * 3, p + f * 14 + Vector3.up * (h * 0.55f), 58); } }
            }
            else if (part == "marks")
            {
                // every landmark by itself, high above its own city: -ids KW_Hamra:4,DO_Burj:5 (model:track)
                UseBot = true; g.rules = new KartRules { items = 0 }; int now = 0, turn = 0; foreach (var it in Arg("-ids").Split(',')) { turn++; var q = it.Split(':'); int n = int.Parse(q[1]); if (n != now) { g.LoadKart(n, 3); now = n; yield return Wait(0.6f); } var c = UnityEngine.Object.FindAnyObjectByType<KartCity>(); var o = c.Show(q[0], new Vector3(0, 300, 0), out var b); o.rotation = Quaternion.Euler(0, 180, 0); b.center = new Vector3(-b.center.x, b.center.y, -b.center.z); /* its front to the south, where the sun stands */ yield return Wait(0.1f); float yaw = (q.Length > 2 ? float.Parse(q[2]) : 25) * Mathf.Deg2Rad, h = b.size.y, w = Mathf.Max(b.size.x, b.size.z), d = Mathf.Max(h * 1.12f, w * 0.95f) / (2 * Mathf.Tan(17 * Mathf.Deg2Rad)); if (q.Length > 3) d *= float.Parse(q[3]); Vector3 mid = b.center + Vector3.up * (q.Length > 4 ? float.Parse(q[4]) * h : 0); Shot(Arg("-many") != null ? q[0] + "_" + turn : q[0], mid + new Vector3(Mathf.Sin(yaw) * d, d * (q.Length > 5 ? float.Parse(q[5]) : 0.02f) + h * 0.05f, -Mathf.Cos(yaw) * d), mid, 34); UnityEngine.Object.Destroy(o.gameObject); }
            }
            else if (part == "map")
            {
                // straight down on every city, with a list of what stands where
                UseBot = true; g.rules = new KartRules { items = 0 }; foreach (int n in Arg("-ids", "4,5,6,7").Split(',').Select(int.Parse)) { g.LoadKart(n, 3); yield return Wait(0.5f); var c = UnityEngine.Object.FindAnyObjectByType<KartCity>(); Shader.SetGlobalVector("_PogoFogParams", new Vector4(5000, 0.001f, -500, 0.1f)); var cam = g.cam.cam; cam.orthographic = true; cam.orthographicSize = c.Size * 0.5f; float far = cam.farClipPlane; cam.farClipPlane = 900; g.ui.gameObject.SetActive(false); g.cam.transform.SetPositionAndRotation(new Vector3(c.Mid.x, 400, c.Mid.y), Quaternion.Euler(90, 0, 0)); Grab("Map" + n); g.ui.gameObject.SetActive(true); cam.orthographic = false; cam.farClipPlane = far; File.WriteAllText(Path.Combine(dir, $"Map{n}.txt"), $"{c.Mid.x} {c.Mid.y} {c.Size}\n" + c.Listing); Check("map " + n, true, $"count {c.Count} moved {c.Moved} blocked {c.Blocked}"); }
            }
            Check("no errors in the log", errors == 0, errors + " " + firstError); sb.AppendLine("DONE"); File.WriteAllText(log, sb.ToString()); Application.Quit();
        }
        static IEnumerator WaitReal(float s) { for (int i = 0; i < s * 60; i++) yield return null; }
    }
}
