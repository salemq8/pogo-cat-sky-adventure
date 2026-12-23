using System;
using System.IO;
using UnityEngine;

namespace PogoCat
{
    [Serializable] public class LevelRecord { public bool done; public float bestTime; public int fish; public int falls; public int paws; }

    [Serializable] public class KartRecord { public bool done; public float bestTime, bestLap; public int place = 9; }

    /// <summary>Progress and settings. Written atomically (temp file, then swap, with a backup) after every change.</summary>
    [Serializable]
    public class SaveData
    {
        public int version = 1; public string language = ""; public string character = "cat"; public LevelRecord[] levels = new LevelRecord[0]; public int lastLevel = 1; public bool tutorialDone;
        public string kartDriver = ""; public KartRecord[] karts = new KartRecord[0]; public int kartLevel = 0, lastTrack = 1;
        public float master = 0.9f, music = 0.6f, sfx = 0.9f, sensitivity = 1f; public bool invertY, autoCamera = true, landingGuide = true, shake = true, vsync = true, fullscreen = true, unlockAll, post = true; public int quality = 2, fpsCap = 0; public int width, height;

        static SaveData cur; public static string Folder = null; static string Dir => Folder ?? Application.persistentDataPath; public static string FilePath => Path.Combine(Dir, "pogocat_save.json");
        public static SaveData I => cur ?? (cur = Load());

        static SaveData Load()
        {
            foreach (var f in new[] { FilePath, FilePath + ".bak" })
                try { if (File.Exists(f)) { var s = JsonUtility.FromJson<SaveData>(File.ReadAllText(f)); if (s != null && s.version > 0) return s.Fit(); } } catch (Exception e) { Debug.LogWarning("Save unreadable, trying backup: " + e.Message); }
            return new SaveData().Fit();
        }
        public static void Reload() => cur = null;

        SaveData Fit()
        {
            int n = LevelLibrary.All.Length; if (levels == null) levels = new LevelRecord[0]; int old = levels.Length; if (old < n) Array.Resize(ref levels, n); for (int i = 0; i < levels.Length; i++) if (levels[i] == null) levels[i] = new LevelRecord();
            int m = KartTrackDef.All.Length; if (karts == null) karts = new KartRecord[0]; if (karts.Length < m) Array.Resize(ref karts, m); for (int i = 0; i < karts.Length; i++) if (karts[i] == null) karts[i] = new KartRecord(); kartLevel = Mathf.Clamp(kartLevel, 0, 2); lastTrack = Mathf.Clamp(lastTrack, 1, m);
            if (Character.Index(character) < 0) character = Character.All[0].id;
            if (string.IsNullOrEmpty(language)) language = Application.systemLanguage == SystemLanguage.Arabic || System.Globalization.CultureInfo.CurrentUICulture.Name.StartsWith("ar") || System.Globalization.CultureInfo.CurrentCulture.Name.StartsWith("ar") ? "ar" : "en"; return this;
        }

        public void Save()
        {
            try { Directory.CreateDirectory(Dir); string t = FilePath + ".tmp"; File.WriteAllText(t, JsonUtility.ToJson(this, true)); if (File.Exists(FilePath)) File.Replace(t, FilePath, FilePath + ".bak"); else File.Move(t, FilePath); }
            catch (Exception e) { Debug.LogError("Could not save: " + e.Message); }
        }

        /// <summary>Returns true when the race time is a new record on that track.</summary>
        public bool RecordRace(int track, float time, float lap, int place)
        {
            var r = karts[track - 1]; bool best = !r.done || time < r.bestTime; if (best) r.bestTime = time; r.bestLap = r.done ? Mathf.Min(r.bestLap, lap) : lap; r.place = r.done ? Mathf.Min(r.place, place) : place; r.done = true; return best;
        }

        public bool Unlocked(int number) => number <= 1 || unlockAll || levels[number - 2].done;

        /// <summary>Returns true when the time is a new record.</summary>
        public bool Record(LevelDef d, float time, int fish, int falls, out int paws)
        {
            paws = 1 + (time <= d.silverTime ? 1 : 0) + (time <= d.goldTime ? 1 : 0); var r = levels[d.number - 1]; bool best = !r.done || time < r.bestTime; r.fish = Mathf.Max(r.fish, fish); r.paws = Mathf.Max(r.paws, paws); r.falls = r.done ? Mathf.Min(r.falls, falls) : falls; if (best) r.bestTime = time; r.done = true; lastLevel = Mathf.Min(d.number + 1, LevelLibrary.All.Length); Save(); return best;
        }
    }
}
