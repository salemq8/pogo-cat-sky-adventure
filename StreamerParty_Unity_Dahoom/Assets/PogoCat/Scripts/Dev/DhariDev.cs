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
    /// Checks of Dhari and of the three friends together, without a window (use with -batchmode).
    ///  -dhari folder [-ids 1,2] [-lang ar] [-char id]   shares of the checkpoints, reactions, one missed jump, the party at the finish, pictures
    /// </summary>
    public static partial class DevTools
    {
        /// <summary>Share of a character's pixels that nothing covers (0..1), measured in the current picture.</summary>
        static float Share(Camera cam, RenderTexture rt, Transform who)
        {
            Color32[] Shot(int mask) { int m0 = cam.cullingMask; cam.cullingMask = mask; cam.Render(); cam.cullingMask = m0; var o = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = o; var p = t.GetPixels32(); UnityEngine.Object.Destroy(t); return p; }
            var rs = who.GetComponentsInChildren<Renderer>().Where(r => r.enabled && !(r is ParticleSystemRenderer) && !(r is TrailRenderer)).ToArray(); var old = rs.Select(r => r.gameObject.layer).ToArray(); foreach (var r in rs) r.gameObject.layer = 30; Canvas.ForceUpdateCanvases(); var a = Shot(1 << 30); var none = Shot(0); var with = Shot(-1); var without = Shot(~(1 << 30)); for (int i = 0; i < rs.Length; i++) rs[i].gameObject.layer = old[i];
            int all = 0, seen = 0; bool Df(Color32 x, Color32 y) => Mathf.Abs(x.r - y.r) + Mathf.Abs(x.g - y.g) + Mathf.Abs(x.b - y.b) > 24; for (int i = 0; i < a.Length; i++) if (Df(a[i], none[i])) { all++; if (Df(with[i], without[i])) seen++; } return all == 0 ? 0 : seen / (float)all;
        }

        static IEnumerator Dhari(GameRoot g)
        {
            string dir = Arg("-dhari"); Directory.CreateDirectory(dir); var ids = Arg("-ids", "1,2,3,4,5").Split(',').Select(int.Parse).ToArray(); string tag = Arg("-char", "cat") + "_" + Arg("-lang", "ar"), log = Path.Combine(dir, $"dhari_{tag}_{string.Join("", ids)}.txt"); var sb = new StringBuilder(); void Check(string n, bool ok, string extra = "") { sb.AppendLine($"{(ok ? "PASS" : "FAIL")} {n} {extra}"); File.WriteAllText(log, sb.ToString()); }
            int errors = 0; string firstError = ""; Application.logMessageReceived += (m, s, t) => { if (t == LogType.Exception || t == LogType.Error || t == LogType.Assert) { errors++; if (firstError == "") firstError = m + " " + s.Split('\n').FirstOrDefault(); } };
            var rt = KartScreen(g, 1600, 900); Time.captureFramerate = 60; UseBot = true; void Grab(string n) { Canvas.ForceUpdateCanvases(); g.cam.cam.Render(); var o = RenderTexture.active; RenderTexture.active = rt; var t = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = o; File.WriteAllBytes(Path.Combine(dir, n + ".png"), t.EncodeToPNG()); UnityEngine.Object.Destroy(t); }
            void Close(Transform s, string n, float dist, float side) { Vector3 p0 = g.cam.transform.position; var q0 = g.cam.transform.rotation; float f0 = g.cam.cam.fieldOfView; g.ui.gameObject.SetActive(false); Vector3 c = s.position + Vector3.up * 1.05f; g.cam.transform.position = c + Quaternion.Euler(0, side, 0) * s.forward * dist + Vector3.up * 0.3f; g.cam.transform.LookAt(c); g.cam.cam.fieldOfView = 36; Grab(n); g.ui.gameObject.SetActive(true); g.cam.transform.SetPositionAndRotation(p0, q0); g.cam.cam.fieldOfView = f0; }
            bool OnScreen(Vector3 p, float m = 0.02f) { Vector3 v = g.cam.cam.WorldToViewportPoint(p); return v.z > 0 && v.x > m && v.x < 1 - m && v.y > m && v.y < 1 - m; }
            foreach (int id in ids)
            {
                string L = $"L{id}_{tag}_"; g.Play(id); while (g.state != GameRoot.State.Playing || g.level == null || g.level.def.number != id) yield return null; var lv = g.level; int n = lv.path.Count - 1;
                var all = lv.GetComponentsInChildren<DhariNpc>(); var road = all.Where(d => !d.AtGoal).OrderBy(d => d.Index).ToArray(); var omars = lv.GetComponentsInChildren<OmarNpc>(); var marks = lv.path.Where(p => p.checkpoint && !p.start && !p.goal).Select(p => p.index).ToList();
                var oc = omars.Where(o => !o.AtGoal).Select(o => o.Index).OrderBy(i => i).ToList(); var dc = road.Where(d => d.Spot.kind == DhariSpot.Kind.Checkpoint).Select(d => d.Index).ToList(); var jumps = road.Where(d => d.Spot.kind == DhariSpot.Kind.Jump).ToArray();
                Check($"L{id} checkpoints shared in turn", oc.SequenceEqual(marks.Where((m, k) => k % 2 == 0)) && dc.SequenceEqual(marks.Where((m, k) => k % 2 == 1)), $"Omar {string.Join(",", oc)} Dhari {string.Join(",", dc)}"); Check($"L{id} hard jumps with Dhari", jumps.Length >= 1, string.Join("  ", jumps.Select(d => $"{lv.path[d.Index].name} ({d.Spot.hardness:F1})")));
                Check($"L{id} finish: Salem, Omar and Dhari", omars.Count(o => o.AtGoal) == 1 && all.Count(d => d.AtGoal) == 1 && lv.GetComponentsInChildren<SalemNpc>().Count(s => s.role == SalemNpc.Role.Goal) == 1 && lv.GetComponentsInChildren<SalemNpc>().Count(s => s.role == SalemNpc.Role.Start) == 1);
                Check($"L{id} no collider or rigidbody on them", all.All(x => x.GetComponentsInChildren<Collider>(true).Length == 0 && x.GetComponentsInChildren<Rigidbody>(true).Length == 0)); Check($"L{id} islands clear of the road", road.All(d => d.Spot.clearance >= 0.85f), string.Join(" ", lv.dhariSpots.Select(s => $"{s.clearance:F2}")) + " m, Omar at the goal " + $"{lv.omarSpots.Last().clearance:F2}");
                // 0 nods, 1 head error, 2 smile, 3 frames on screen while nodding, 4 fists over the head, 5 happy face, 6 nearest hands while clapping, 7 idle again, 8 arms crossed while idle, 9 name, 10 frames cheering, 11 cheer on screen
                var st = all.ToDictionary(d => d, d => new[] { 0f, 99, 0, 0, -9, 0, 9, 0, 0, 0, 0, 0 }); var last = all.ToDictionary(d => d, d => d.HeadYaw); var friends = all.Select(d => d.transform).Concat(omars.Select(o => o.transform)).Concat(lv.GetComponentsInChildren<SalemNpc>().Select(s => s.transform)).ToArray(); float headStep = 0, hidden = 0, inCam = 9, limit = 0, t0 = Time.time; string pics = "", hiddenBy = "", nearName = "";
                var fd = jumps.Length > 0 ? jumps[id == 4 ? jumps.Length - 1 : id == 1 ? 0 : id % jumps.Length] : road[0]; int early = 0, thrown = 0, before = 0; int stage = 0; float wide = 0, palm = 9, palmLid = 0, calm = -1, back = 0, stageT = 0; float seenFall = 0; string fellAt = "", calmTo = ""; lv.Fell += () => fellAt += " " + lv.Progress;
                while (g.state != GameRoot.State.Won && Time.time - t0 < 170)
                {
                    yield return null; Vector3 cat = g.pogo.transform.position, eye = g.cam.transform.position; bool play = g.state == GameRoot.State.Playing;
                    foreach (var d in all)
                    {
                        var s = st[d]; float dy = Mathf.Abs(Mathf.DeltaAngle(last[d], d.HeadYaw)); last[d] = d.HeadYaw; if (d.Tracking && d.act != DhariNpc.Act.Oops) headStep = Mathf.Max(headStep, dy); limit = Mathf.Max(limit, Mathf.Abs(d.HeadYaw)); bool on = OnScreen(d.transform.position + Vector3.up); Vector3 hl = d.Bone("hand.L"), hr = d.Bone("hand.R");
                        if (d.act == DhariNpc.Act.Nod) { s[0]++; Vector3 to = cat - d.transform.position; s[1] = Mathf.Min(s[1], Mathf.Abs(Mathf.DeltaAngle(d.transform.eulerAngles.y + d.HeadYaw, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg))); s[2] = Mathf.Max(s[2], d.Shown("Smile")); if (on) s[3]++; if (s[0] == 14 && on) { Grab(L + $"p{d.Index}_nod"); Close(d.transform, L + $"p{d.Index}_nod_close", 3.6f, 0); } }
                        if (d.act == DhariNpc.Act.Idle && Vector2.Distance(new Vector2(hl.x, hl.y), new Vector2(hr.x, hr.y)) < 0.45f && hl.z > 0.2f && hr.z > 0.2f) s[8]++; if (d.TagShown) s[9] = 1;
                        if (d.act == DhariNpc.Act.Cheer) { s[4] = Mathf.Max(s[4], Mathf.Min(hl.y, hr.y) - d.Bone("head").y); s[5] = Mathf.Max(s[5], d.Shown("Happy")); if (on) s[11]++; if (++s[10] == 26 && !d.AtGoal) { Grab(L + $"p{d.Index}_cheer"); Close(d.transform, L + $"p{d.Index}_cheer_close", 3.6f, 0); } }
                        if (d.act == DhariNpc.Act.Clap) { s[6] = Mathf.Min(s[6], (hl - hr).magnitude); if (!pics.Contains(" c" + id) && s[6] < 0.2f && on) { pics += " c" + id; Close(d.transform, L + $"p{d.Index}_clap_close", 3.6f, 15); } } if (s[4] > 0 && d.act == DhariNpc.Act.Idle) s[7] = 1;
                    }
                    foreach (var f in friends) if (play && f.GetComponentsInChildren<SkinnedMeshRenderer>().Any(r => r.enabled)) { float cd = Vector3.Distance(eye, f.position + Vector3.up * Mathf.Clamp(eye.y - f.position.y, 0, 1.8f)); if (cd < inCam) { inCam = cd; nearName = f.name + " at progress " + lv.Progress; } Vector3 ab = cat + Vector3.up * 0.8f - eye; float u = Mathf.Clamp01(Vector3.Dot(f.position + Vector3.up - eye, ab) / ab.sqrMagnitude); Vector3 q = eye + ab * u - f.position; if (u < 0.97f && new Vector2(q.x, q.z).magnitude < 0.35f && q.y > 0 && q.y < 1.85f) { hidden += Time.deltaTime; if (!hiddenBy.Contains(f.name)) hiddenBy += " " + f.name; } }
                    // one missed jump on purpose, in front of him
                    if (stage == 0 && play && lv.Progress == fd.Index - 1 && fd.Near < 12 && (stageT += Time.deltaTime) > 0.2f) { stage = 1; thrown++; early = all.Sum(d => d.Shocks); before = lv.Falls; stageT = 0; Vector3 a = lv.path[fd.Index - 1].transform.position, b = lv.path[fd.Index].transform.position, side = (b + a) * 0.5f - fd.transform.position; side.y = 0; g.pogo.Teleport(OpenAir(Vector3.Lerp(a, b, 0.5f), side.normalized), g.pogo.transform.eulerAngles.y); g.bot = null; }
                    if (stage == 1) { stageT += Time.deltaTime; wide = Mathf.Max(wide, fd.Shown("Wide")); if (OnScreen(fd.transform.position + Vector3.up) && fd.act >= DhariNpc.Act.Oops && g.ui.InSight) seenFall += Time.deltaTime; if (fd.act == DhariNpc.Act.Oops && fd.Shown("Wide") > 0.9f && !pics.Contains("oops" + id)) { pics += " oops" + id; Grab(L + "miss"); Close(fd.transform, L + "miss_close", 3.6f, 0); } if (fd.act == DhariNpc.Act.Palm) { Vector3 pk = fd.Bone("middle1.R") - fd.Bone("head"); palm = Mathf.Min(palm, Vector3.Distance(new Vector3(Mathf.Abs(pk.x), pk.y, pk.z), new Vector3(0.09f, 0.20f, 0.37f))); /* knuckles to the skin of the forehead, 0.37 m in front of the neck */ palmLid = Mathf.Max(palmLid, fd.Shown("Blink")); if ((back += Time.deltaTime) > 0.25f && !pics.Contains("palm" + id)) { pics += " palm" + id; Grab(L + "palm"); Close(fd.transform, L + "palm_close", 3.4f, 0); } } if (play && stageT > 0.6f && (lv.Falls > before || stageT > 8)) { stage = 2; stageT = 0; g.bot = new AutoPilot(g.pogo, lv); } }
                    if (stage == 2 && fd.act >= DhariNpc.Act.Oops && g.ui.InSight && OnScreen(fd.transform.position + Vector3.up)) { seenFall += Time.deltaTime; if (stageT > 0.55f && !pics.Contains("back" + id)) { pics += " back" + id; Grab(L + "palm_after"); } }
                    if (stage == 2) { stageT += Time.deltaTime; if (calm < 0 && fd.act != DhariNpc.Act.Oops && fd.act != DhariNpc.Act.Palm) { calm = stageT; calmTo = fd.act.ToString(); } }
                }
                string By(int k, string f = "F2") => string.Join(" ", road.Select(o => st[o][k].ToString(f))); Check($"L{id} finished by {g.cat.Id}", g.state == GameRoot.State.Won, $"time={lv.RunTime:F1} falls={lv.Falls} (one on purpose) at{fellAt}");
                Check($"L{id} nods as the cat comes up, on screen", road.All(o => st[o][3] > 25), By(3, "F0") + " frames"); Check($"L{id} looks at the cat", road.All(o => st[o][1] < 10), By(1, "F0") + " deg off"); Check($"L{id} smiles", road.All(o => st[o][2] > 0.8f)); Check($"L{id} arms crossed while waiting", all.All(o => st[o][8] > 60), By(8, "F0") + " frames"); Check($"L{id} name shown", road.All(o => st[o][9] > 0));
                Check($"L{id} landing: both fists over the head, happy", road.All(o => st[o][4] > 0.05f && st[o][5] > 0.95f), By(4)); Check($"L{id} landing: seen by the player", road.All(o => st[o][11] > 10), By(11, "F0") + " frames"); Check($"L{id} landing: claps", road.All(o => st[o][6] < 0.25f), By(6)); Check($"L{id} back to idle", road.Take(road.Length - 1).All(o => st[o][7] > 0)); Check($"L{id} one celebration for each success", road.All(o => o.Cheers >= 1 && o.Cheers <= 1 + lv.Falls), string.Join(" ", road.Select(o => o.Cheers))); Check($"L{id} nods are not repeated", road.All(o => o.Nods <= 3 + lv.Falls), string.Join(" ", road.Select(o => o.Nods)));
                Check($"L{id} miss: shocked, then hand on the forehead", stage == 2 && lv.Falls > before && wide > 0.95f && palm > 0.03f && palm < 0.14f && palmLid > 0.4f, $"wide {wide:F2} hand {palm:F2} m"); Check($"L{id} shocks only for real misses", early <= before * all.Length && all.Sum(d => d.Shocks) <= lv.Falls * all.Length, $"{early} before the miss ({before} falls), {all.Sum(d => d.Shocks)} in all, {lv.Falls} falls"); Check($"L{id} miss: seen by the player", seenFall > (lv.path[fd.Index].transform.position.y - lv.path[fd.Index - 1].transform.position.y > 2 ? -1 : 0.4f), $"{seenFall:F2} s"); Check($"L{id} miss: normal again after the respawn", calm >= 0 && calm < 1.6f, $"{calm:F2} s, to {calmTo}"); Check($"L{id} heads turn smoothly within limits", headStep < 8 && limit <= 58.5f, $"largest step {headStep:F1} deg per frame, limit {limit:F0}"); Check($"L{id} nobody in front of the cat or in the lens", hidden < 0.25f && inCam > 0.8f, $"hidden {hidden:F2} s{hiddenBy}, nearest to camera {inCam:F1} m ({nearName})");
                // the party
                var three = new[] { lv.GetComponentsInChildren<SalemNpc>().First(s => s.role == SalemNpc.Role.Goal).transform, omars.First(o => o.AtGoal).transform, all.First(d => d.AtGoal).transform }; float w0 = Time.time; int shot = 0; float[] at = { 2.8f, 4.6f, 7.2f }; var seen = new int[3]; float dHappy = 0; bool oCheer = false, oThumb = false, dCheer = false, dClap = false; int frames = 0; string xs = "";
                while (Time.time - w0 < 8) { yield return null; var om = omars.First(o => o.AtGoal); var dh = all.First(d => d.AtGoal); oCheer |= om.act == OmarNpc.Act.Cheer; oThumb |= om.act == OmarNpc.Act.Double; dCheer |= dh.act == DhariNpc.Act.Cheer; dClap |= dh.act == DhariNpc.Act.Clap; if (Time.time - w0 > 2.6f) { frames++; if (dh.Shown("Happy") > 0.9f && om.Shown("Happy") > 0.9f) dHappy++; for (int k = 0; k < 3; k++) if (OnScreen(three[k].position + Vector3.up * 0.3f) && OnScreen(three[k].position + Vector3.up * 1.7f)) seen[k]++; } if (shot < 3 && Time.time - w0 > at[shot]) { Grab(L + "party" + shot); xs = string.Join(" ", three.Select(q => $"{g.cam.cam.WorldToViewportPoint(q.position + Vector3.up).x:F2}")) + $" cat {g.cam.cam.WorldToViewportPoint(cat0()).x:F2}"; shot++; } }
                Vector3 cat0() => g.pogo.transform.position + Vector3.up * 0.8f; float Vis(Transform t) => Share(g.cam.cam, rt, t); Check($"L{id} party: all three on screen", seen.All(k => k > frames * 0.9f), xs); Check($"L{id} party: happy faces the whole time", dHappy > frames * 0.95f, $"{dHappy / frames:P0}"); Check($"L{id} party: nobody covered", three.All(t => Vis(t) > 0.55f), string.Join(" ", three.Select(t => $"{Vis(t):P0}")) + $" cat {Vis(g.cat.transform):P0}"); Check($"L{id} party: Omar cheers with both thumbs, Dhari with fists and claps", oCheer && oThumb && dCheer && dClap); Check($"L{id} progress saved", SaveData.I.levels[id - 1].done);
            }
            Check("no errors in the log", errors == 0, firstError); Application.Quit();
        }

        /// <summary>A place beside a jump with nothing in it and nothing under it, so the cat really falls.</summary>
        static Vector3 OpenAir(Vector3 mid, Vector3 side)
        {
            for (float r = 1.8f; r < 6.5f; r += 0.4f) for (int k = 0; k < 9; k++)
            {
                Vector3 p = mid + Quaternion.Euler(0, (k % 2 == 0 ? 1 : -1) * ((k + 1) / 2) * 20, 0) * side * r + Vector3.down * 0.4f;
                if (!Physics.CheckCapsule(p + Vector3.up * 0.4f, p + Vector3.up * 2.2f, 0.75f, ~0, QueryTriggerInteraction.Ignore) && !Physics.SphereCast(p + Vector3.up, 0.75f, Vector3.down, out _, 60, ~0, QueryTriggerInteraction.Ignore)) return p;
            }
            Debug.Log("[Dhari] no open air here"); return mid + side * 3;
        }
    }
}
