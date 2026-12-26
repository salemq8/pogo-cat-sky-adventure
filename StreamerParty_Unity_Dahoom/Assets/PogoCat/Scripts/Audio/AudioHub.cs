using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Sound effects (pooled voices, small random pitch), looping wind and ice skid, cross-fading music.</summary>
    public class AudioHub : MonoBehaviour
    {
        public static AudioHub I; readonly List<AudioSource> voices = new List<AudioSource>(); int next; AudioSource a, b, wind, skid; string track; float windT, skidT, skidP = 1, duck = 1; readonly Dictionary<string, float> last = new Dictionary<string, float>();
        public static AudioHub Create() { var g = new GameObject("Audio"); DontDestroyOnLoad(g); return g.AddComponent<AudioHub>(); }

        void Awake()
        {
            I = this; for (int i = 0; i < 18; i++) voices.Add(Src(false)); a = Src(true); b = Src(true); wind = Src(true); skid = Src(true); wind.clip = GameAssets.I.Sound("wind_loop"); skid.clip = GameAssets.I.Sound("skid_loop"); wind.volume = skid.volume = 0; if (wind.clip) wind.Play(); if (skid.clip) skid.Play(); GameEvents.Sound += OnEvent;
        }
        void OnDestroy() => GameEvents.Sound -= OnEvent;
        void OnEvent(string n, Vector3 p) { var c = Camera.main; float d = c ? Vector3.Distance(c.transform.position, p) : 0; Play(n, Mathf.Clamp01(1.3f - d / 24)); }
        AudioSource Src(bool loop) { var s = gameObject.AddComponent<AudioSource>(); s.playOnAwake = false; s.loop = loop; s.spatialBlend = 0; s.ignoreListenerPause = true; return s; }

        public void Play(string n, float vol = 1, float pitch = 1, float vary = 0.05f)
        {
            var c = GameAssets.I.Sound(n); if (c == null || vol <= 0.01f) return; if (last.TryGetValue(n, out float t) && Time.unscaledTime - t < 0.04f) return; last[n] = Time.unscaledTime;
            var s = voices[next]; next = (next + 1) % voices.Count; s.clip = c; s.pitch = pitch * Random.Range(1 - vary, 1 + vary); s.volume = vol * SaveData.I.sfx; s.Play();
        }

        public void Music(string n) { if (track == n) return; track = n; var t = a; a = b; b = t; a.clip = GameAssets.I.Sound(n); a.volume = 0; if (a.clip) a.Play(); }
        public void Ambience(float windLevel, float skidLevel, float skidPitch = 1) { windT = windLevel; skidT = skidLevel; skidP = skidPitch; }
        public void Duck(float v) => duck = v;

        void Update()
        {
            float dt = Time.unscaledDeltaTime; var s = SaveData.I; AudioListener.volume = s.master; float m = s.music * 0.75f; float pause = Time.timeScale == 0 ? 0.45f : 1; duck = Mathf.MoveTowards(duck, 1, dt * 0.35f);
            a.volume = Mathf.MoveTowards(a.volume, m * pause * duck, dt * 0.9f); b.volume = Mathf.MoveTowards(b.volume, 0, dt * 0.9f); if (b.volume <= 0 && b.isPlaying) b.Stop();
            wind.volume = Mathf.Lerp(wind.volume, windT * s.sfx * 0.55f * (Time.timeScale == 0 ? 0 : 1), dt * 5); wind.pitch = 0.85f + windT * 0.35f; skid.pitch = Mathf.Lerp(skid.pitch, skidP, dt * 9); skid.volume = Mathf.Lerp(skid.volume, skidT * s.sfx * 0.5f * (Time.timeScale == 0 ? 0 : 1), dt * 16);
        }
    }
}
