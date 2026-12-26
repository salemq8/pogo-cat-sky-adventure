using System;
using System.Collections.Generic;
using UnityEngine;
using TMPro;

namespace PogoCat
{
    /// <summary>Everything the runtime needs, filled automatically by the editor tool "Streamer Party / Set up project".</summary>
    public class GameAssets : ScriptableObject
    {
        [Serializable] public class NamedMesh { public string name; public Mesh mesh; }
        [Serializable] public class NamedClip { public string name; public AudioClip clip; }

        public GameObject catModel, pogoModel, salemModel, basModel, basPogoModel, noniModel, noniPogoModel, omarPrefab, dhariPrefab, dahoomPrefab;
        /// <summary>Paint of Dahoom's race car: the painted bodywork, the parts with colours in the mesh, lamps, deep openings.</summary>
        public Material dahoomCarPaint, dahoomCarTrim, dahoomCarLight, dahoomCarDark;
        public AnimationClip[] catClips, salemClips, basClips, noniClips;
        public Texture2D salemColor, salemEyes, basColor, basEyes, noniColor, noniEyes;
        public List<NamedMesh> props = new List<NamedMesh>();
        public List<NamedClip> sounds = new List<NamedClip>();
        public Shader toon, sky, cloudSea, particle, shield, ground, ghost, facade;
        public TMP_FontAsset displayFont, textFont;
        public Texture2D[] levelPreviews, kartPreviews, itemIcons;
        Dictionary<string, Texture2D> iconMap; /// <summary>Little picture of an item: tuna, yarn, karak ...</summary>
        public Texture2D ItemIcon(string n) { if (iconMap == null) { iconMap = new Dictionary<string, Texture2D>(); foreach (var t in itemIcons) if (t != null) iconMap[t.name.Substring(t.name.IndexOf('_') + 1)] = t; } return iconMap.TryGetValue(n, out var r) ? r : null; }

        static GameAssets instance;
        public static GameAssets I => instance != null ? instance : instance = Resources.Load<GameAssets>("GameAssets");

        Dictionary<string, Mesh> meshMap; Dictionary<string, AudioClip> clipMap;
        public Mesh Prop(string n)
        {
            if (meshMap == null) { meshMap = new Dictionary<string, Mesh>(); foreach (var m in props) meshMap[m.name] = m.mesh; }
            return meshMap.TryGetValue(n, out var r) ? r : null;
        }
        public AudioClip Sound(string n)
        {
            if (clipMap == null) { clipMap = new Dictionary<string, AudioClip>(); foreach (var m in sounds) clipMap[m.name] = m.clip; }
            return clipMap.TryGetValue(n, out var r) ? r : null;
        }

        readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();
        public Material Toon(string key = "std", float rim = 0.45f, float gloss = 0, float emission = 0, Color? tint = null, float softness = 0.45f, float cloud = 0, bool twoSided = false)
        {
            if (mats.TryGetValue(key, out var m) && m != null) return m;
            m = new Material(toon) { name = "Toon " + key, enableInstancing = true, hideFlags = HideFlags.DontSave };
            m.SetFloat("_Rim", rim); m.SetFloat("_Gloss", gloss); m.SetFloat("_Emission", emission); m.SetColor("_Color", tint ?? Color.white); m.SetFloat("_Softness", softness); m.SetFloat("_Cloud", cloud); m.SetFloat("_Cull", twoSided ? 0 : 2);
            mats[key] = m; return m;
        }
        /// <summary>A copy of a material asset for somebody who changes it while the game runs (lamps that light up); the asset stays as it is.</summary>
        public Material Copy(string key, Material of) { if (mats.TryGetValue(key, out var m) && m != null) return m; m = new Material(of) { name = "Copy " + key, hideFlags = HideFlags.DontSave }; mats[key] = m; return m; }
        /// <summary>Glass, stone and lattice of the city buildings; night 0..1 lights the windows.</summary>
        public Material Facade(float night, float flood = 0, Color? tint = null)
        {
            string key = "facade " + night + " " + flood + " " + tint; if (mats.TryGetValue(key, out var m) && m != null) return m; m = new Material(facade) { name = key, enableInstancing = true, hideFlags = HideFlags.DontSave }; m.SetFloat("_Night", night); m.SetFloat("_Flood", flood); m.SetColor("_Tint", tint ?? Color.white); mats[key] = m; return m;
        }
        /// <summary>Sails and flags: thin cloth that lets the light through and moves in the wind. The mesh says in its UV how far.</summary>
        public Material Cloth(string key, float speed, float emission = 0, Color? tint = null) { var m = Toon(key, 0.30f, 0, emission, tint, 0.80f, 0.55f, true); m.SetFloat("_Wave", speed); m.EnableKeyword("_WAVE"); return m; }
        /// <summary>Same lighting as Toon, colours from a painted texture instead of vertex colours.</summary>
        public Material Textured(string key, Texture2D tex, float rim, float gloss, float emission) { var m = Toon(key, rim, gloss, emission); if (m.GetTexture("_MainTex") != tex) { m.SetTexture("_MainTex", tex); m.SetFloat("_VertexColor", 0); m.EnableKeyword("_ALBEDO_MAP"); } return m; }
        public Material Particle(string key, int shape, bool additive = false, Color? tint = null, bool onTop = false)
        {
            if (mats.TryGetValue(key, out var m) && m != null) return m;
            m = new Material(particle) { name = "Fx " + key, hideFlags = HideFlags.DontSave }; m.SetFloat("_Shape", shape); m.SetFloat("_Dst", additive ? 1 : 10); m.SetColor("_Color", tint ?? Color.white); m.SetFloat("_ZT", onTop ? 8 : 4);
            mats[key] = m; return m;
        }
    }
}
