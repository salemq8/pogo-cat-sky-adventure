using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace PogoCat
{
    /// <summary>A time trial as a list of places the car was at, twenty a second. The best one of every track is kept in the save folder.</summary>
    public class KartGhostRun
    {
        public const float Every = 0.05f; const int Version = 2; public string driver; public float time; struct At { public Vector3 p; public float yaw, steer, way; } readonly List<At> at = new List<At>(); public int Count => at.Count; int seek;
        static string FileOf(int track) => SaveData.InFolder($"ghost_{track}.bin");

        public void Add(Kart k, float clock) { while (at.Count * Every <= clock) at.Add(new At { p = k.pos, yaw = k.Yaw, steer = k.steer, way = k.progress }); }
        /// <summary>Puts a car where the run was at this moment.</summary>
        public void Pose(Kart k, float clock, float dt)
        {
            if (at.Count < 2) return; float f = Mathf.Clamp(clock / Every, 0, at.Count - 1.001f); int i = (int)f; f -= i; At a = at[i], b = at[i + 1]; k.last = k.pos; k.lastYaw = k.Yaw; k.pos = Vector3.Lerp(a.p, b.p, f); k.dir = a.yaw + KartTrack.Turn(a.yaw, b.yaw) * f; k.slip = 0; k.steer = Mathf.Lerp(a.steer, b.steer, f); k.s = k.world.track.Wrap(Mathf.Lerp(a.way, b.way, f)); k.speed = clock >= time ? 0 : (b.p - a.p).magnitude / Every; k.grounded = k.pos.y - k.world.track.Ground(k.s) < 0.12f; if ((k.pos - k.last).sqrMagnitude > 9) k.last = k.pos;
        }
        /// <summary>When this run had got as far as this.</summary>
        public float TimeAt(float way) { if (at.Count < 2) return 0; while (seek < at.Count - 2 && at[seek + 1].way < way) seek++; while (seek > 0 && at[seek].way > way) seek--; At a = at[seek], b = at[seek + 1]; return (seek + Mathf.Clamp01(Mathf.InverseLerp(a.way, b.way, way))) * Every; }

        public void Save(int track)
        {
            try { string f = FileOf(track); Directory.CreateDirectory(Path.GetDirectoryName(f)); using (var w = new BinaryWriter(File.Create(f + ".tmp"))) { w.Write(Version); w.Write(driver); w.Write(time); w.Write(at.Count); foreach (var a in at) { w.Write(a.p.x); w.Write(a.p.y); w.Write(a.p.z); w.Write(a.yaw); w.Write(a.steer); w.Write(a.way); } } if (File.Exists(f)) File.Delete(f); File.Move(f + ".tmp", f); }
            catch (Exception e) { Debug.LogWarning("Ghost not saved: " + e.Message); }
        }
        public static KartGhostRun Load(int track)
        {
            try
            {
                string f = FileOf(track); if (!File.Exists(f)) return null; using (var r = new BinaryReader(File.OpenRead(f))) { if (r.ReadInt32() != Version) return null; var g = new KartGhostRun { driver = r.ReadString(), time = r.ReadSingle() }; int n = r.ReadInt32(); if (n < 2 || n > 200000) return null; for (int i = 0; i < n; i++) g.at.Add(new At { p = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()), yaw = r.ReadSingle(), steer = r.ReadSingle(), way = r.ReadSingle() }); return g; }
            }
            catch (Exception e) { Debug.LogWarning("Ghost unreadable: " + e.Message); return null; }
        }
        public static bool Exists(int track) => File.Exists(FileOf(track));
    }
}
