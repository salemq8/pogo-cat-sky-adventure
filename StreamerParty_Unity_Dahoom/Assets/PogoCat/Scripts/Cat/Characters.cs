using System;
using UnityEngine;

namespace PogoCat
{
    /// <summary>The playable characters. They only differ in looks, animation and voice: physics, collisions and controls belong to PogoPhysics and are shared.</summary>
    public class Character
    {
        public string id, name, about; public Color accent; public float voice = 1; public Func<GameObject, CatVisual> visual;
        public static readonly Character[] All =
        {
            new Character { id = "cat", name = "char_cat", about = "char_cat_about", accent = UIKit.Teal, visual = g => g.AddComponent<CatVisual>() },
            new Character { id = "basbousa", name = "char_basbousa", about = "char_basbousa_about", accent = UIKit.Pink, voice = 1.16f, visual = g => g.AddComponent<BasbousaVisual>() },
            new Character { id = "noni", name = "char_noni", about = "char_noni_about", accent = UIKit.H("D42A34"), voice = 1.07f, visual = g => g.AddComponent<NoniVisual>() },
        };
        public static int Index(string id) => Array.FindIndex(All, c => c.id == id);
        public static Character Get(string id) => All[Mathf.Max(0, Index(id))];
        public static Character Current => Get(SaveData.I.character);
    }
}
