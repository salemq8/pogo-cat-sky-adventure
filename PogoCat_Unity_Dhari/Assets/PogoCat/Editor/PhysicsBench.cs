using System.IO;
using System.Text;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace PogoCat.EditorTools
{
    /// <summary>Headless measurements of the pogo physics (no play mode): Unity -batchmode -executeMethod PogoCat.EditorTools.PhysicsBench.Run</summary>
    public static class PhysicsBench
    {
        static StringBuilder log;
        public static PogoPhysics NewPogo(Vector3 foot)
        {
            var go = new GameObject("Pogo"); go.layer = 8;
            go.AddComponent<Rigidbody>();
            var p = go.AddComponent<PogoPhysics>();
            p.groundMask = ~(1 << 8);
            p.Setup(); Sim.Add(p);
            p.Teleport(foot, 0);
            return p;
        }

        public static GameObject Floor(Vector3 top, Vector3 size, float mu = 1.15f)
        {
            var f = GameObject.CreatePrimitive(PrimitiveType.Cube);
            f.transform.position = top - Vector3.up * size.y * 0.5f; f.transform.localScale = size;
            f.AddComponent<Surface>().friction = mu;
            Physics.SyncTransforms();
            return f;
        }

        static void Reset()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            Sim.Clear(); LevelClock.Time = 0; WindZoneVolume.Active.Clear();
            Physics.simulationMode = SimulationMode.Script;
            Physics.gravity = new Vector3(0, -9.81f, 0);
        }

        static void Hop(string name, float dt, float seconds, System.Func<float, PogoPhysics, PogoInput> ctl, float mu = 1.15f, float drop = 0.7f)
        {
            Reset(); Floor(Vector3.zero, new Vector3(400, 1, 400), mu);
            var p = NewPogo(new Vector3(0, drop, 0));
            float apex = 0, tl = 0, maxTilt = 0, maxX = 0, slip = 0; int n = 0;
            var sb = new StringBuilder(); Vector3 want = default;
            float t = 0;
            p.Touchdown += i => { want = p.WantedVelocity; sb.Append($" [{apex:F2}m lean{p.Tilt:F0}/{Vector3.Angle(p.TargetUp, Vector3.up):F0}"); tl = t; slip = 0; };
            p.Liftoff += i => { sb.Append($" st{(t - tl) * 1000:F0}ms x{i.maxCompression:F2} vh{new Vector2(p.Body.linearVelocity.x, p.Body.linearVelocity.z).magnitude:F1}/{want.magnitude:F1}{(slip > 0.03f ? $" slip{slip:F2}" : "")}]"); apex = 0; n++; };
            for (; t < seconds; t += dt)
            {
                p.input = ctl(t, p);
                Sim.Step(dt); Physics.Simulate(dt);
                if (p.Slipping) slip += dt;
                apex = Mathf.Max(apex, p.Body.position.y); maxTilt = Mathf.Max(maxTilt, p.Tilt); maxX = Mathf.Max(maxX, p.SpringCompression);
            }
            Vector3 v = p.Body.linearVelocity;
            log.AppendLine($"== {name} dt={dt * 1000:F1}ms bounces={n} pos={p.Body.position} vh={new Vector2(v.x, v.z).magnitude:F2} maxTilt={maxTilt:F0} maxX={maxX:F2}\n  {sb}");
        }

        /// <summary>Scan steering constants: error between the velocity the cat asked for and the velocity it got.</summary>
        public static void Scan()
        {
            log = new StringBuilder();
            foreach (var shift in new[] { 0f, 0.012f, 0.03f })
            foreach (var swing in new[] { 12f, 15f, 19f })
            {
                int falls = 0; float e2 = 0, bias = 0, hErr = 0; int n = 0; string first = "";
                foreach (var jump in new[] { false, true })
                foreach (var spd in new[] { 0.4f, 0.7f, 1f })
                foreach (var seed in new[] { 1, 2, 3, 4, 5 })
                {
                    Reset(); Floor(Vector3.zero, new Vector3(400, 1, 400));
                    var p = NewPogo(new Vector3(0, jump ? 2f : 0.7f, 0));
                    p.tuning.balanceFrequency = swing; p.tuning.riderShift = shift;
                    Vector3 want = default, before = default; float apex = 0; bool prevStance = false; int b = 0;
                    var rnd = new System.Random(seed); Vector2 mv = Vector2.up * spd; float t = 0;
                    p.Touchdown += i => { if (b > 1) { hErr += Mathf.Abs(apex - (jump ? 2f : 0.7f)); } want = p.WantedVelocity; before = p.Body.linearVelocity; apex = 0; };
                    p.Liftoff += i => {
                        Vector3 v = p.Body.linearVelocity; v.y = 0; before.y = 0; Vector3 d = want - before;
                        Vector3 err = v - want; e2 += err.sqrMagnitude; if (d.magnitude > 0.8f) bias += Vector3.Dot(err, d.normalized); n++; b++;
                        if (b == 1 && spd == 1f) first += $" {v.magnitude:F1}/{want.magnitude:F1}";
                        if (b % 3 == 0) mv = Quaternion.Euler(0, 0, rnd.Next(0, 360)) * Vector2.up * spd;
                    };
                    for (; t < 14; t += 0.005f) { p.input = new PogoInput { move = mv, jump = jump }; Sim.Step(0.005f); Physics.Simulate(0.005f); apex = Mathf.Max(apex, p.Body.position.y); if (p.Tilt > 80f) { falls++; log.AppendLine($"   fell t={t:F2} jump={jump} spd={spd} v={p.Body.linearVelocity} want={want}"); break; } }
                }
                log.AppendLine($"shift={shift:F3} wn={swing:F0} rms={Mathf.Sqrt(e2 / n):F2} bias={bias / n:F2} heightErr={hErr / n:F2} n={n} FALLS={falls} first{first}");
            }
            File.WriteAllText("../Tools/physics_scan.txt", log.ToString());
        }

        /// <summary>Behaviour of the dynamic (tilting) platforms under a bouncing cat.</summary>
        public static void Plates()
        {
            log = new StringBuilder();
            foreach (var seesaw in new[] { false, true })
            foreach (var off in new[] { new Vector2(0, 0), new Vector2(0.5f, 0), new Vector2(0, 0.9f), new Vector2(0, -1.6f) })
            foreach (var jump in new[] { false, true })
            {
                if (!seesaw && off.magnitude > 1.3f) continue;
                Reset();
                var def = new LevelDef { number = 9, nameEn = "t", build = b => { b.Start(2); if (seesaw) b.Box(3, 0, 2.4f, 5f).Seesaw(); else b.Disc(3, 0, 1.7f).Tilt(); } };
                var lvl = Level.Build(def); var pl = lvl.path[1]; var p = NewPogo(pl.transform.position + new Vector3(off.x, 0.8f, off.y));
                float apex = -9, tilt = 0, sink = 0, t = 0; var sb = new StringBuilder(); Vector3 b0 = pl.transform.position;
                p.Touchdown += i => { sb.Append($" [{apex:F2}"); apex = -9; };
                p.Liftoff += i => sb.Append($" x{i.maxCompression:F2} vy{p.Body.linearVelocity.y:F1} tilt{Vector3.Angle(pl.transform.up, Vector3.up):F0} lean{p.Tilt:F0}]");
                for (; t < 7; t += 0.005f)
                {
                    Vector3 d = b0 + new Vector3(off.x, 0, off.y) - p.CenterOfMass; p.input = new PogoInput { jump = jump, move = Vector2.ClampMagnitude(new Vector2(d.x, d.z) * 0.35f, 0.6f) };
                    Sim.Step(0.005f); Physics.Simulate(0.005f); apex = Mathf.Max(apex, p.Body.position.y - b0.y); tilt = Mathf.Max(tilt, Vector3.Angle(pl.transform.up, Vector3.up)); sink = Mathf.Max(sink, b0.y - pl.transform.position.y);
                    if (p.Body.position.y < b0.y - 3) { sb.Append($" OFF at {t:F1}s"); break; }
                }
                log.AppendLine($"{(seesaw ? "seesaw" : "tilt")} off={off} jump={jump} maxTilt={tilt:F0} sink={sink:F2}\n  {sb}");
            }
            File.WriteAllText("../Tools/plates.txt", log.ToString());
        }

        public static void Run()
        {
            log = new StringBuilder();
            foreach (var dt in new[] { 0.0025f, 0.005f, 0.01f }) Hop("run and turn", dt, 9, (t, p) => new PogoInput { jump = t > 3, move = t < 5 ? Vector2.up : Vector2.right });
            Hop("drop 6m idle", 0.005f, 8, (t, p) => default, 1.15f, 6);
            Hop("jump then release", 0.005f, 14, (t, p) => new PogoInput { jump = t < 6 });
            Hop("jump then brake", 0.005f, 12, (t, p) => new PogoInput { jump = t < 6, brake = t > 6 });
            Hop("run idle height, stop at 5s", 0.005f, 9, (t, p) => new PogoInput { move = t < 5 ? Vector2.up : Vector2.zero });
            Hop("run + jump, stop at 7s", 0.005f, 12, (t, p) => new PogoInput { jump = true, move = t < 7 ? Vector2.up : Vector2.zero });
            Hop("reverse at 5s", 0.005f, 10, (t, p) => new PogoInput { jump = true, move = t < 5 ? Vector2.up : Vector2.down });
            Hop("ice run stop 5s", 0.005f, 10, (t, p) => new PogoInput { move = t < 5 ? Vector2.up : Vector2.zero }, 0.12f);
            Hop("half stick", 0.005f, 6, (t, p) => new PogoInput { move = Vector2.right * 0.5f });
            float last = -1; bool j = false;
            Hop("perfect timing", 0.005f, 9, (t, p) => { if (p.HasLanding && p.TimeToLand < 0.03f && !j) { j = true; last = t; } if (j && t - last > 0.3f) j = false; return new PogoInput { jump = j }; });
            File.WriteAllText("../Tools/physics_bench.txt", log.ToString());
            Debug.Log("BENCH DONE");
        }
    }
}
