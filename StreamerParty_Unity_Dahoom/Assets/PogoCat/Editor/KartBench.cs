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
            var args = System.Environment.GetCommandLineArgs(); string Arg(string n, string def) { int i = System.Array.IndexOf(args, n); return i >= 0 && i + 1 < args.Length ? args[i + 1] : def; } var only = Arg("-tracks", "").Split(',').Where(x => x != "").Select(int.Parse).ToArray(); if (Arg("-modes", "") != "") { Modes(only); return; }
            var sw = Stopwatch.StartNew(); foreach (var d in KartTrackDef.All.Where(d => only.Length == 0 || only.Contains(d.number)))
            {
                var t = new KartTrack(d); UnityEngine.Debug.Log($"[PC] track {d.number} {t.Length:F0} m, line radius min {1 / t.LineK.Max(x => Mathf.Abs(x)):F1} m, built in {sw.ElapsedMilliseconds} ms");
                foreach (var who in KartDriver.All) for (int diff = 0; diff < 3; diff++)
                {
                    var w = new KartWorld(t, who.id, diff, 11 + diff) { autopilot = true }; int turbo = 0, trick = 0, hit = 0, use = 0; w.Happened += (k, e, v) => { if (k == null || !k.human) return; if (e == KartEvent.MiniTurbo) turbo++; else if (e == KartEvent.Trick) trick++; else if (e == KartEvent.Hit) hit++; else if (e == KartEvent.Use) use++; };
                    float top = 0, off = 0; var hist = new StringBuilder(); var h = w.Human; w.Happened += (k, e, v) => { if (e == KartEvent.Fell || (e == KartEvent.Wall && v > 6)) hist.Append($" {k.who.id.Substring(0, 2)}{(e == KartEvent.Fell ? "fell" : "wall")}@{k.s:F0}"); };
                    while (w.clock < 260 && w.karts.Any(k => !k.Finished)) { w.Step(0.005f); if (h.speed > top) top = h.speed; if (Mathf.Abs(h.lat) > t.At(t.W, h.s)) off += 0.005f; }
                    UnityEngine.Debug.Log($"[PC] {(w.karts.All(k => k.Finished) ? "PASS" : "FAIL")} T{d.number} {who.id,-9} d{diff} me {h.finishTime:F1}s place {h.place} lap {h.bestLap:F1} | rivals {string.Join(" ", w.karts.Where(k => !k.human).Select(k => $"{k.finishTime:F1}"))} | falls {h.falls}/{w.karts.Sum(k => k.falls)} walls {h.bumps}/{w.karts.Sum(k => k.bumps)} turbo {turbo} trick {trick} hit {hit} used {use} top {top:F1} grass {off:F1}s |{hist}");
                }
            }
            UnityEngine.Debug.Log($"[PC] bench {sw.ElapsedMilliseconds} ms");
        }

        /// <summary>Knockout, fish hunt and time trial on every track, plus how often every item was used and hit somebody.</summary>
        static void Modes(int[] only)
        {
            var used = new int[16]; var got = new int[16]; foreach (var d in KartTrackDef.All.Where(d => only.Length == 0 || only.Contains(d.number)))
            {
                var t = new KartTrack(d); foreach (KartMode m in new[] { KartMode.Race, KartMode.Knockout, KartMode.Fish, KartMode.Trial }) for (int q = 0; q < 2; q++)
                {
                    var r = new KartRules { mode = m, laps = m == KartMode.Race || m == KartMode.Trial ? 3 : 99, items = m == KartMode.Race ? 2 : 1 }; var w = new KartWorld(t, KartDriver.All[(d.number + q) % KartDriver.All.Length].id, 1 + q, 31 + q, r) { autopilot = true }; int outs = 0, ticks = 0, steals = 0, cones = 0, stomps = 0, ends = 0; bool dup = false;
                    w.Happened += (k, e, v) => { if (e == KartEvent.Use) used[(int)v]++; else if (e == KartEvent.Hit || e == KartEvent.Blast || e == KartEvent.Dusty) got[(int)(e == KartEvent.Blast ? KartItem.Horn : e == KartEvent.Dusty ? KartItem.Dust : k.hitBy)]++; else if (e == KartEvent.Out) outs++; else if (e == KartEvent.Tick) ticks++; else if (e == KartEvent.Steal) steals++; else if (e == KartEvent.Cone) cones++; else if (e == KartEvent.Stomp) stomps++; else if (e == KartEvent.Finish && k.human) { ends++; if (ends > 1) dup = true; } };
                    bool bad = false; while (w.clock < 260 && !(m == KartMode.Race || m == KartMode.Trial ? w.karts.All(k => k.Finished) : w.over)) { w.Step(0.005f); foreach (var k in w.karts) if (float.IsNaN(k.pos.x) || k.pos.sqrMagnitude > 1e8f) bad = true; if (bad) break; }
                    var h = w.Human; bool ok = !bad && !dup && ends == 1 && w.clock < 260 && w.karts.Select(k => k.place).Distinct().Count() == w.karts.Count && (m != KartMode.Knockout || outs == w.karts.Count - 1) && (m != KartMode.Trial || w.karts.Count == 1);
                    UnityEngine.Debug.Log($"[PC] {(ok ? "PASS" : "FAIL")} T{d.number} {m,-8} {h.who.id,-9} at {w.clock:F1}s place {h.place} me {h.finishTime:F1} lap {h.bestLap:F1} fish {string.Join("/", w.karts.OrderBy(k => k.place).Select(k => k.fish))} outs {outs} ticks {ticks} steals {steals} cones {cones} stomps {stomps} hits {w.karts.Sum(k => k.hits)} falls {w.karts.Sum(k => k.falls)}");
                }
            }
            UnityEngine.Debug.Log("[PC] items used/hit: " + string.Join("  ", System.Enum.GetValues(typeof(KartItem)).Cast<KartItem>().Skip(1).Select(i => $"{i} {used[(int)i]}/{got[(int)i]}")));
        }
    }
}
