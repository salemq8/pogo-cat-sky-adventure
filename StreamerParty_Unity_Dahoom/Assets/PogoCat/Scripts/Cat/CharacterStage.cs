using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Endless little hops for a character that is not driven by the physics (menus only).</summary>
    public class Hopper
    {
        float t = 0.5f, v; public float Bounce => Mathf.Max(0, -t); public float Height => Mathf.Max(t, 0) - Mathf.Max(0, -t);
        public void Step(float dt) { v -= 9.81f * dt; t += v * dt; if (t < 0) v += -t * 330 * dt; if (t < 0 && v > 0 && v < 3.2f) v += 9 * dt; v = Mathf.Min(v, 3.45f); }
        public void Rest() { t = 0; v = 1.2f; }
    }

    /// <summary>The character selection scene: every character alive on a small turntable that can be spun with mouse, keys or stick.</summary>
    public class CharacterStage : MonoBehaviour
    {
        class Spot { public Character who; public Transform root, pivot; public CatVisual v; public Hopper hop = new Hopper(); public float yaw, spin, idle = 9, size = 1, shift; public bool held; }
        readonly List<Spot> spots = new List<Spot>(); public int Focused { get; private set; } = -1; const float Top = 0.16f; public static float Half => Character.All.Length < 3 ? 1.18f : 0.93f * (Character.All.Length - 1); float pan;

        public static CharacterStage Create(Transform parent)
        {
            var go = new GameObject("Character stage"); go.transform.SetParent(parent, false); var s = go.AddComponent<CharacterStage>(); var A = GameAssets.I;
            foreach (var c in Character.All)
            {
                var p = new Spot { who = c }; p.root = new GameObject(c.id).transform; p.root.SetParent(go.transform, false); LevelArt.Mesh(p.root, MeshKit.Disc(0.84f, 0.20f, UIKit.H("FFF3DC"), c.accent, UIKit.H("E9C79A")), A.Toon(), new Vector3(0, Top, 0), Quaternion.identity, Vector3.one, "Turntable");
                p.pivot = new GameObject("Pivot").transform; p.pivot.SetParent(p.root, false); p.pivot.localPosition = new Vector3(0, Top, 0); p.v = CatVisual.Create(p.pivot, null, c); s.spots.Add(p);
            }
            return s;
        }

        public void Open(int focus)
        {
            gameObject.SetActive(true); float side = Loc.Ar ? -1 : 1; for (int i = 0; i < spots.Count; i++) { var p = spots[i]; p.root.localPosition = new Vector3(side * Half * (1 - 2f * i / Mathf.Max(1, spots.Count - 1)), 0, 0); p.yaw = 0; p.spin = 0; p.v.Present(); p.shift = p.v.SideShift; p.hop.Rest(); }
            Focused = -1; Focus(focus, false); pan = Pan;
        }
        public void Close() => gameObject.SetActive(false);

        public Vector3 Spotlight(int i) => spots[i].root.position; public CatVisual Visual(int i) => spots[i].v; public float Yaw(int i) => spots[i].yaw; float Pan => Focused < 0 ? 0 : spots[Focused].root.localPosition.x * 0.10f; public float CameraPan => pan;
        public void Focus(int i, bool greet = true) { if (i == Focused || i < 0 || i >= spots.Count) return; Focused = i; if (greet) spots[i].v.Greet(); }
        public void Choose(int i) { var p = spots[i]; p.v.Chosen(); p.spin = 0; p.idle = 9; Fx.Burst(Fx.Kind.Confetti, p.root.position + Vector3.up * 1.7f, 40); for (int k = 0; k < spots.Count; k++) if (k != i) spots[k].v.StepDown(); }
        /// <summary>Mouse drag in pixels of a 1920 wide screen.</summary>
        public void Drag(int i, float dx, float dt) { var p = spots[i]; float d = -dx * 0.42f; p.yaw += d; p.spin = Mathf.Lerp(p.spin, Mathf.Clamp(d / Mathf.Max(dt, 0.004f), -900, 900), 0.4f); p.idle = 0; p.held = true; }
        public void Release(int i) => spots[i].held = false;
        public void Turn(float speed) { if (Focused < 0) return; var p = spots[Focused]; p.spin = Mathf.Lerp(p.spin, speed, 0.2f); p.idle = 0; }

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.04f); pan = Mathf.Lerp(pan, Pan, 1 - Mathf.Exp(-dt * 5));
            var g = UnityEngine.InputSystem.Gamepad.current; var k = UnityEngine.InputSystem.Keyboard.current; float turn = 0; if (g != null) { float x = g.rightStick.ReadValue().x; if (Mathf.Abs(x) > 0.2f) turn -= x * 260; } if (k != null) { if (k.qKey.isPressed) turn += 200; if (k.eKey.isPressed) turn -= 200; } if (turn != 0) Turn(turn);
            for (int i = 0; i < spots.Count; i++)
            {
                var p = spots[i]; p.idle += dt; if (!p.held) { p.yaw += p.spin * dt; p.spin *= Mathf.Exp(-dt * 2.6f); } else p.spin *= Mathf.Exp(-dt * 10);
                p.yaw = Mathf.Repeat(p.yaw + 180, 360) - 180; if (!p.held && p.idle > 2.6f) { float home = i == Focused ? Mathf.Sin(Time.time * 0.55f) * 16 : spots[i].root.localPosition.x * -9; p.yaw = Mathf.LerpAngle(p.yaw, home, 1 - Mathf.Exp(-dt * 2.4f * Mathf.Clamp01(p.idle - 2.6f))); }
                p.size = Mathf.Lerp(p.size, i == Focused ? 1.06f : 0.92f, 1 - Mathf.Exp(-dt * 7)); p.shift = Mathf.MoveTowards(p.shift, p.v.SideShift, dt * 1.6f);
                if (p.v.Hopping) p.hop.Step(dt); else p.hop.Rest(); p.v.menuBounce = p.v.Hopping ? p.hop.Bounce : 0; p.pivot.localRotation = Quaternion.Euler(0, p.yaw, 0); p.pivot.localScale = Vector3.one * p.size; p.v.transform.localPosition = new Vector3(0.34f * Mathf.SmoothStep(0, 1, p.shift), p.v.Hopping ? p.hop.Height : 0, 0);
            }
        }
    }
}
