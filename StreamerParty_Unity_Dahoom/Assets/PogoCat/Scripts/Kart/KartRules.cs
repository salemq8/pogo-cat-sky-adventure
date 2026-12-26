using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    public enum KartMode { Race, Trial, Knockout, Fish }

    /// <summary>What kind of race this is.</summary>
    public class KartRules
    {
        public KartMode mode = KartMode.Race; public int laps = 3, items = 1; /// <summary>0 = no items, 1 = normal, 2 = wild.</summary>
        public KartCup cup; public bool Rivals => mode != KartMode.Trial; public const float FirstOut = 28, NextOut = 20, FishTime = 90;
        public string Icon => IconOf(mode, cup != null); public static string IconOf(KartMode m, bool cup) => cup ? "cup" : m == KartMode.Trial ? "clock" : m == KartMode.Knockout ? "out" : m == KartMode.Fish ? "fish" : "flag";
        public string Name => cup != null ? cup.def.name : NameOf(mode); public static string NameOf(KartMode m) => m == KartMode.Trial ? "m_trial" : m == KartMode.Knockout ? "m_out" : m == KartMode.Fish ? "m_fish" : "m_race";
        /// <summary>Only a full race with the usual laps and items counts for the record list.</summary>
        public bool Counts => mode == KartMode.Race && laps == 3 && items < 2;
    }

    public class KartCupDef
    {
        public string id, name; public int[] tracks; public Color colour; public string model;
        public static readonly KartCupDef[] All =
        {
            new KartCupDef { id = "gulf", name = "cup_gulf", tracks = new[] { 4, 5, 6, 7 }, colour = UIKit.H("FFC63D") },
            new KartCupDef { id = "sky", name = "cup_sky", tracks = new[] { 1, 2, 3 }, colour = UIKit.H("6FC4F2") },
            new KartCupDef { id = "grand", name = "cup_grand", tracks = new[] { 1, 4, 2, 5, 6, 3, 7 }, colour = UIKit.H("FF6F91") },
        };
        public static int Index(string id) => System.Array.FindIndex(All, c => c.id == id);
    }

    /// <summary>A cup being played: which race is next and everybody's points.</summary>
    public class KartCup
    {
        public static readonly int[] Points = { 10, 8, 6, 4, 3, 2, 1 }; public readonly KartCupDef def; public int at; public readonly Dictionary<string, int> points = new Dictionary<string, int>(), gained = new Dictionary<string, int>(); public readonly int level;
        public KartCup(KartCupDef d, int level) { def = d; this.level = level; foreach (var k in KartDriver.All) { points[k.id] = 0; gained[k.id] = 0; } }
        public int Track => def.tracks[Mathf.Min(at, def.tracks.Length - 1)]; public bool Last => at >= def.tracks.Length - 1; public bool Over;
        public void Score(IList<Kart> order) { for (int i = 0; i < order.Count; i++) { int g = i < Points.Length ? Points[i] : 0; gained[order[i].who.id] = g; points[order[i].who.id] += g; } Over = Last; }
        /// <summary>Drivers with most points first; equal points go to who did better in the last race.</summary>
        public List<string> Table() => points.Keys.OrderByDescending(k => points[k]).ThenByDescending(k => gained[k]).ToList(); public int Place(string id) => Table().IndexOf(id) + 1;
    }
}
