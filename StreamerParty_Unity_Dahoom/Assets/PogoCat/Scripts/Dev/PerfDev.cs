using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using Unity.Profiling;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Where the time of a race frame goes.
    ///  -kartlab file.csv [-track 5] [-secs 40] [-off "smoke,streak,..."] [-awake 1] [-film folder -every 120]   the same race picture by picture (60 to the second of the race), one drawing per frame, waits for the graphics card: compares versions and parts at the same place
    ///  -kartlab file.csv -real                                            the game as it is played, in its window: true frames per second
    /// </summary>
    public static partial class DevTools
    {
        static IEnumerator KartLab(GameRoot g)
        {
            bool real = Array.IndexOf(args, "-real") >= 0; float secs = float.Parse(Arg("-secs", "40")); var off = Arg("-off", "").Split(new[] { ',' }, StringSplitOptions.RemoveEmptyEntries); RenderTexture rt = null; if (!real) { rt = KartScreen(g, 1920, 1080); Time.captureFramerate = 60; } QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; Application.runInBackground = true;
            UseBot = true; g.LoadKart(int.Parse(Arg("-track", "5")), 5); yield return null; var r = g.race; var sys = r.GetComponentsInChildren<ParticleSystem>(true); var car = r.cars.SelectMany(c => c.GetComponentsInChildren<ParticleSystem>(true)).ToArray();
            foreach (var o in off) { if (o == "hud") { g.ui.GetComponent<Canvas>().enabled = false; continue; } if (o == "marks") { foreach (var t in r.GetComponentsInChildren<TrailRenderer>(true)) t.enabled = false; continue; } if (o == "cars") { foreach (var c in r.cars) if (c != r.mine) foreach (var q in c.GetComponentsInChildren<Renderer>(true)) if (!(q is ParticleSystemRenderer)) q.enabled = false; continue; } foreach (var p in car) if (p.name.ToLowerInvariant().Contains(o)) p.gameObject.SetActive(false); }
            KartVisual.Rest = Arg("-awake") == null;
            string film = Arg("-film"); int shot = 0, every = int.Parse(Arg("-every", "120")); if (film != null) Directory.CreateDirectory(film);
            var px = new Texture2D(1, 1); var row = new StringBuilder("clock,s,yaw,fov,total,draw,wait,drifting,near,parts,boost,batches,tris,setpass,awake\n"); var sw = Stopwatch.StartNew(); var one = new Stopwatch(); double last = 0; var bat = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Batches Count"); var tri = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count"); var set = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls Count");
            while (r.world.clock < secs)
            {
                yield return null; double now = sw.Elapsed.TotalMilliseconds, total = now - last; last = now; double draw = 0, wait = 0;
                if (!real) { one.Restart(); SeaMirror.Now(); g.cam.cam.Render(); draw = one.Elapsed.TotalMilliseconds; one.Restart(); RenderTexture.active = rt; px.ReadPixels(new Rect(0, 0, 1, 1), 0, 0); RenderTexture.active = null; wait = one.Elapsed.TotalMilliseconds; if (film != null && shot++ % every == 0) { RenderTexture.active = rt; var t = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = null; File.WriteAllBytes(Path.Combine(film, $"f{shot / every:D3}.png"), t.EncodeToPNG()); UnityEngine.Object.Destroy(t); last = sw.Elapsed.TotalMilliseconds; } }
                if (!r.world.Started) continue; int slide = 0, near = 0, parts = 0, up = 0; foreach (var c in r.cars) if (!c.rig.Asleep) up++; foreach (var k in r.world.karts) { if (k.driftSide != 0) slide++; if (k != r.me && Vector3.Distance(k.pos, g.cam.transform.position) < 40 && Vector3.Dot(k.pos - g.cam.transform.position, g.cam.transform.forward) > 0) near++; } if (!real) foreach (var p in car) parts += p.particleCount;
                row.Append(FormattableString.Invariant($"{r.world.clock:F3},{r.me.s:F2},{g.cam.transform.eulerAngles.y:F1},{g.cam.cam.fieldOfView:F1},{total:F3},{draw:F3},{wait:F3},{slide},{near},{parts},{(r.me.boost > 0 ? 1 : 0)},{bat.LastValue},{tri.LastValue},{set.LastValue},{up}\n"));
            }
            bat.Dispose(); tri.Dispose(); set.Dispose(); File.WriteAllText(Arg("-kartlab"), row.ToString()); File.WriteAllText(Arg("-kartlab") + ".txt", $"{SystemInfo.graphicsDeviceName} {SystemInfo.graphicsDeviceType}, screen {Screen.width}x{Screen.height}, camera {g.cam.cam.pixelWidth}x{g.cam.cam.pixelHeight}, quality {QualitySettings.names[QualitySettings.GetQualityLevel()]}, vsync {QualitySettings.vSyncCount}\n"); Application.Quit();
        }
    }
}
