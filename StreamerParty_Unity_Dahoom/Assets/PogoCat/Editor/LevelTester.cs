using System.IO;
using System.Linq;
using System.Text;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace PogoCat.EditorTools
{
    /// <summary>Plays every level with the auto-pilot, without rendering. -levels 1,2 -noise 0.15 -limit 200</summary>
    public static class LevelTester
    {
        static string Arg(string n, string d) { var a = System.Environment.GetCommandLineArgs(); int i = System.Array.IndexOf(a, n); return i >= 0 ? a[i + 1] : d; }

        public static void Run()
        {
            var ids = Arg("-levels", string.Join(",", LevelLibrary.All.Select(l => l.number))).Split(',').Select(int.Parse);
            float limit = float.Parse(Arg("-limit", "200")); var noises = Arg("-noise", "0,0.12").Split(',').Select(float.Parse).ToArray();
            var sb = new StringBuilder();
            foreach (int id in ids) foreach (float n in noises) for (int seed = 1; seed <= int.Parse(Arg("-seeds", "1")); seed++) Play(LevelLibrary.All[id - 1], n, limit, sb, seed);
            File.WriteAllText("../Tools/level_test.txt", sb.ToString());
        }

        static void Play(LevelDef def, float noise, float limit, StringBuilder sb, int seed)
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            Sim.Clear(); WindZoneVolume.Active.Clear(); Physics.simulationMode = SimulationMode.Script; Physics.gravity = new Vector3(0, -9.81f, 0);
            var level = Level.Build(def); var pogo = PhysicsBench.NewPogo(Vector3.zero); level.Attach(pogo);
            var bot = new AutoPilot(pogo, level) { sloppiness = noise }; bot.Seed(seed);
            var log = new StringBuilder(); int last = 0, tumbles = 0; float t = 0, respawn = -1; float enter = 0;
            pogo.Touchdown += i => { int k = i.surface ? i.surface.pathIndex : -1; if (k >= 0 && k != last) { log.Append($" {k}@{t:F0}s"); last = k; enter = t; } };
            level.Fell += () => { log.Append($" FELL({bot.Debug} at {pogo.CenterOfMass - level.path[last].transform.position} foot after {t - enter:F1}s)"); respawn = t + 0.4f; };
            pogo.Recovered += () => { tumbles++; };
            while (t < limit && !level.Finished)
            {
                pogo.input = bot.Think(Sim.Dt); Sim.Step(Sim.Dt); Physics.Simulate(Sim.Dt); t += Sim.Dt;
                if (respawn > 0 && t > respawn) { respawn = -1; level.Respawn(); bot.Restart(); last = level.CheckpointIndex; }
                if (level.Falls > 25) break;
                if (t - enter > 40 && t - enter < 43 && Mathf.Repeat(t, 0.25f) < Sim.Dt) log.Append($"\n     stuck t={t:F2} foot={pogo.Body.position - level.path[last].transform.position} v={pogo.Body.linearVelocity} tilt={pogo.Tilt:F0} stance={pogo.InStance} land={pogo.HasLanding}/{pogo.TimeToLand:F2} {bot.Debug} move={pogo.input.move}");
            }
            sb.AppendLine($"{(level.Finished ? "PASS" : "FAIL")} L{def.number} {def.nameEn} noise={noise:F2} seed={seed} time={level.RunTime:F1}s falls={level.Falls} fish={level.FishTaken}/{level.fish.Count} reached={last}/{level.path.Count - 1}\n   {log}");
        }
    }
}
