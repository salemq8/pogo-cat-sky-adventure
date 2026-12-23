using System.Diagnostics;
using System.Linq;
using System.Text;
using UnityEngine;

namespace PogoCat.EditorTools
{
    /// <summary>Races without graphics: every driver on every track, driven by the computer.</summary>
    public static class KartBench
    {
        public static void Run()
        {
            var sw = Stopwatch.StartNew(); foreach (var d in KartTrackDef.All)
            {
                var t = new KartTrack(d); UnityEngine.Debug.Log($"[PC] track {d.number} {t.Length:F0} m, line radius min {1 / t.LineK.Max(x => Mathf.Abs(x)):F1} m, built in {sw.ElapsedMilliseconds} ms");
                foreach (var who in KartDriver.All) for (int diff = 0; diff < 3; diff++)
                {
                    var w = new KartWorld(t, who.id, diff, 11 + diff) { autopilot = true }; int turbo = 0, trick = 0, hit = 0, use = 0; w.Happened += (k, e, v) => { if (k == null || !k.human) return; if (e == KartEvent.MiniTurbo) turbo++; else if (e == KartEvent.Trick) trick++; else if (e == KartEvent.Hit) hit++; else if (e == KartEvent.Use) use++; };
                    float top = 0, off = 0; var hist = new StringBuilder(); var h = w.Human; w.Happened += (k, e, v) => { if (e == KartEvent.Fell || (e == KartEvent.Wall && v > 6)) hist.Append($" {k.who.id[0]}{(e == KartEvent.Fell ? "fell" : "wall")}@{k.s:F0}"); };
                    while (w.clock < 260 && w.karts.Any(k => !k.Finished)) { w.Step(0.005f); if (h.speed > top) top = h.speed; if (Mathf.Abs(h.lat) > t.At(t.W, h.s)) off += 0.005f; }
                    UnityEngine.Debug.Log($"[PC] {(w.karts.All(k => k.Finished) ? "PASS" : "FAIL")} T{d.number} {who.id,-9} d{diff} me {h.finishTime:F1}s place {h.place} lap {h.bestLap:F1} | rivals {string.Join(" ", w.karts.Where(k => !k.human).Select(k => $"{k.finishTime:F1}"))} | falls {h.falls}/{w.karts.Sum(k => k.falls)} walls {h.bumps}/{w.karts.Sum(k => k.bumps)} turbo {turbo} trick {trick} hit {hit} used {use} top {top:F1} grass {off:F1}s |{hist}");
                }
            }
            UnityEngine.Debug.Log($"[PC] bench {sw.ElapsedMilliseconds} ms");
        }
    }
}
