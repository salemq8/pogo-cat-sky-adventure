using System;
using System.Collections;
using System.IO;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Checks of the updates screen, without a window (use with -batchmode).
    ///  -updates folder [-feed url] [-asversion 1.0.0] [-lang ar] [-go 1]   pictures of every state; with -go 1 the update is really installed
    ///  -updateprobe                                                          what the freshly installed game does in a test: writes probe.txt next to the exe and closes
    /// </summary>
    public static partial class DevTools
    {
        static IEnumerator UpdateProbe() { string room = Path.Combine(Directory.GetParent(Application.dataPath).FullName, "_update"); float t0 = Time.realtimeSinceStartup; while (Directory.Exists(room) && Time.realtimeSinceStartup - t0 < 15) yield return null; File.WriteAllText(Path.Combine(Directory.GetParent(Application.dataPath).FullName, "probe.txt"), $"version {Application.version} updated {Updater.JustUpdated} at {DateTime.Now:HH:mm:ss}"); Application.Quit(); }

        static IEnumerator Updates(GameRoot g)
        {
            string dir = Arg("-updates"), lang = Arg("-lang", "ar"); Directory.CreateDirectory(dir); SaveData.I.language = lang; var rt = KartScreen(g, 1600, 900); void Grab(string n) { Canvas.ForceUpdateCanvases(); g.cam.cam.Render(); var o = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = o; File.WriteAllBytes(Path.Combine(dir, $"up_{lang}_{n}.png"), t.EncodeToPNG()); UnityEngine.Object.Destroy(t); }
            void Log(string s) => File.AppendAllText(Path.Combine(dir, $"up_{lang}.txt"), s + "\n"); IEnumerator Real(float s) { yield return new WaitForSecondsRealtime(s); } var u = Updater.I; File.Delete(Path.Combine(dir, $"up_{lang}.txt")); g.PlaceMenuCamera(); g.ui.Show(Screens.Title); yield return Real(0.7f); Grab("0_title"); u.Check(); while (u.step == Updater.Step.Checking) yield return null; yield return Real(0.4f); Grab("1_title_checked"); Log($"version {Updater.Version} check {u.step} {u.trouble} newest {u.info?.version} has {u.HasUpdate}");
            g.ui.Show(Screens.Updates); yield return Real(1.2f); Grab("2_screen"); Log("status " + u.step + " " + u.trouble); if (Arg("-go") == null || !u.HasUpdate) { Application.Quit(); yield break; }
            g.ui.UpdateButton.onClick.Invoke(); bool half = false; while (u.Busy) { if (!half && u.step == Updater.Step.Downloading && u.progress > 0.35f) { half = true; yield return null; Grab("3_downloading"); Log($"downloading {u.progress:F2}"); } if (u.step == Updater.Step.Ready) { yield return null; Grab("4_ready"); Log("ready"); while (u.step == Updater.Step.Ready) yield return null; } yield return null; }
            yield return Real(0.4f); Grab("5_failed"); Log($"ended {u.step} {u.trouble}"); Application.Quit();
        }
    }
}
