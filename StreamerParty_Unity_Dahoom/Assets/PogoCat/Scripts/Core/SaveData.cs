using System;
using System.IO;
using UnityEngine;

namespace PogoCat
{
    [Serializable] public class LevelRecord { public bool done; public float bestTime; public int fish; public int falls; public int paws; }

    [Serializable] public class KartRecord { public bool done; public float bestTime, bestLap; public int place = 9; /// <summary>Best time trial, most fish in a hunt, best place in a knockout.</summary>
        public float trial, trialLap; public int fish, outPlace = 9; }

    /// <summary>Progress and settings. Written atomically (temp file, then swap, with a backup) after every change.</summary>
    [Serializable]
    public class SaveData
    {
        public int version = 1; public string language = ""; public string character = "cat"; public LevelRecord[] levels = new LevelRecord[0]; public int lastLevel = 1; public bool tutorialDone;
        public string kartDriver = ""; public KartRecord[] karts = new KartRecord[0]; public int kartLevel = 0, lastTrack = 1, kartLaps = 3, kartItems = 1, kartMode = 0; /// <summary>Best place in every cup, 0 = never finished.</summary>
        public int[] cups = new int[0];
        public float master = 0.9f, music = 0.6f, sfx = 0.9f, sensitivity = 1f; public bool invertY, autoCamera = true, landingGuide = true, shake = true, vsync = true, fullscreen = true, unlockAll, post = true; public int quality = 2, fpsCap = 0; public int width, height;
        /// <summary>Changed buttons (empty = as delivered), how strongly the controller shakes, how much of the stick's middle is ignored, whose signs to show (0 = look at the controller, 1 = Xbox, 2 = PlayStation).</summary>
        public BindSave[] binds = new BindSave[0]; public float rumble = 1, deadzone = 0.16f; public int padSigns = 0;

        static SaveData cur; public static string Folder = null; static string Dir => Folder ?? Application.persistentDataPath; public static string FilePath => Path.Combine(Dir, "streamerparty_save.json");
        public static string InFolder(string name) => Path.Combine(Dir, name); public static SaveData I => cur ?? (cur = Load());

        /// <summary>The game used to be called "Pogo Cat: Sky Adventure" and kept its save in a folder with that name. The first start under the new name copies it over.</summary>
        public static string OldFolder = null; static void BringOldSave()
        {
            try { if (File.Exists(FilePath) || (Folder != null && OldFolder == null)) return; string old = Path.Combine(OldFolder ?? Path.Combine(Directory.GetParent(Application.persistentDataPath).FullName, "Pogo Cat Sky Adventure"), "pogocat_save.json"); if (!File.Exists(old)) return; Directory.CreateDirectory(Dir); File.Copy(old, FilePath); Debug.Log("Progress of the earlier version found and copied"); }
            catch (Exception e) { Debug.LogWarning("Earlier save not copied: " + e.Message); }
        }

        static SaveData Load()
        {
            BringOldSave();
            foreach (var f in new[] { FilePath, FilePath + ".bak" })
                try { if (File.Exists(f)) { var s = JsonUtility.FromJson<SaveData>(File.ReadAllText(f)); if (s != null && s.version > 0) return s.Fit(); } } catch (Exception e) { Debug.LogWarning("Save unreadable, trying backup: " + e.Message); }
            return new SaveData().Fit();
        }
        public static void Reload() => cur = null;

        SaveData Fit()
        {
            int n = LevelLibrary.All.Length; if (levels == null) levels = new LevelRecord[0]; int old = levels.Length; if (old < n) Array.Resize(ref levels, n); for (int i = 0; i < levels.Length; i++) if (levels[i] == null) levels[i] = new LevelRecord();
            int m = KartTrackDef.All.Length; if (karts == null) karts = new KartRecord[0]; if (karts.Length < m) Array.Resize(ref karts, m); for (int i = 0; i < karts.Length; i++) if (karts[i] == null) karts[i] = new KartRecord(); kartLevel = Mathf.Clamp(kartLevel, 0, 2); lastTrack = Mathf.Clamp(lastTrack, 1, m); kartLaps = Mathf.Clamp(kartLaps, 1, 5); kartItems = Mathf.Clamp(kartItems, 0, 2); kartMode = Mathf.Clamp(kartMode, 0, 3); rumble = Mathf.Clamp01(rumble); deadzone = Mathf.Clamp(deadzone, 0.05f, 0.4f); padSigns = Mathf.Clamp(padSigns, 0, 2); if (cups == null) cups = new int[0]; if (cups.Length < KartCupDef.All.Length) Array.Resize(ref cups, KartCupDef.All.Length);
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

        /// <summary>The other ways to race keep their own best. True when this one is better than before.</summary>
        public bool RecordTrial(int track, float time, float lap) { var r = karts[track - 1]; bool best = r.trial <= 0 || time < r.trial; if (best) r.trial = time; if (r.trialLap <= 0 || lap < r.trialLap) r.trialLap = lap; return best; }
        public bool RecordHunt(int track, int fish) { var r = karts[track - 1]; if (fish <= r.fish) return false; r.fish = fish; return true; }
        public bool RecordOut(int track, int place) { var r = karts[track - 1]; if (place >= r.outPlace) return false; r.outPlace = place; return true; }
        public bool RecordCup(int cup, int place) { if (cups[cup] > 0 && place >= cups[cup]) return false; cups[cup] = place; return true; }

        public bool Unlocked(int number) => number <= 1 || unlockAll || levels[number - 2].done;

        /// <summary>Returns true when the time is a new record.</summary>
        public bool Record(LevelDef d, float time, int fish, int falls, out int paws)
        {
            paws = 1 + (time <= d.silverTime ? 1 : 0) + (time <= d.goldTime ? 1 : 0); var r = levels[d.number - 1]; bool best = !r.done || time < r.bestTime; r.fish = Mathf.Max(r.fish, fish); r.paws = Mathf.Max(r.paws, paws); r.falls = r.done ? Mathf.Min(r.falls, falls) : falls; if (best) r.bestTime = time; r.done = true; lastLevel = Mathf.Min(d.number + 1, LevelLibrary.All.Length); Save(); return best;
        }
    }
}
