using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;
using UnityEngine.InputSystem.DualShock;

namespace PogoCat
{
    [Serializable] public class BindSave { public string id = "", k1 = "", k2 = "", g1 = "", g2 = ""; }

    /// <summary>
    /// What every key and button does. Each action has two places for the keyboard or mouse and two for the controller, and the player can change
    /// all of them. A button is written as a short word: "W", "Space", "m:left" (mouse), "g:south" (controller).
    /// </summary>
    public static class Binds
    {
        [Flags] public enum Group { Pogo = 1, Kart = 2, Both = 3 }
        public class Act
        {
            public string id, name; public Group group; public string[] def; public readonly string[] key = new string[4]; public readonly int[] code = new int[4];
            /// <summary>Directions are always on the stick and the d-pad as well, so they have no places of their own for the controller.</summary>
            public bool stick;
        }
        static Act A(string id, string name, Group g, string k1, string k2, string g1 = "", string g2 = "", bool stick = false) => new Act { id = id, name = name, group = g, def = new[] { k1, k2, g1, g2 }, stick = stick };
        public static readonly Act
            Fwd = A("fwd", "a_fwd", Group.Pogo, "W", "UpArrow", stick: true), Back = A("back", "a_back", Group.Pogo, "S", "DownArrow", stick: true), Left = A("left", "a_left", Group.Pogo, "A", "LeftArrow", stick: true), Right = A("right", "a_right", Group.Pogo, "D", "RightArrow", stick: true),
            Jump = A("jump", "a_jump", Group.Pogo, "Space", "m:left", "g:south", "g:rt"), Brake = A("brake", "a_brake", Group.Pogo, "Shift", "m:right", "g:east", "g:lt"),
            Gas = A("gas", "a_gas", Group.Kart, "W", "UpArrow", "g:rt", "g:south"), Slow = A("slow", "a_slow", Group.Kart, "S", "DownArrow", "g:lt", "g:east"), KLeft = A("kleft", "a_kleft", Group.Kart, "A", "LeftArrow", stick: true), KRight = A("kright", "a_kright", Group.Kart, "D", "RightArrow", stick: true),
            Drift = A("drift", "a_drift", Group.Kart, "Space", "Shift", "g:rb", "g:lb"), Item = A("item", "a_item", Group.Kart, "E", "Ctrl", "g:west", ""), Behind = A("behind", "a_behind", Group.Kart, "Q", "", "g:north", ""),
            Reset = A("reset", "a_reset", Group.Both, "R", "", "g:select", ""), Pause = A("pause", "a_pause", Group.Both, "P", "", "g:start", "");
        public static readonly Act[] All = { Fwd, Back, Left, Right, Jump, Brake, Gas, Slow, KLeft, KRight, Drift, Item, Behind, Reset, Pause };
        /// <summary>Goes up whenever anything drawn with keys has to be drawn again.</summary>
        public static int Revision;

        // ------------------------------------------------------------------------------------------------ saving
        static bool loaded; static readonly string[] Words = { "k1", "k2", "g1", "g2" };
        public static void Load()
        {
            loaded = true; foreach (var a in All) for (int i = 0; i < 4; i++) a.key[i] = a.def[i]; var s = SaveData.I.binds; if (s != null) foreach (var b in s) { var a = b == null ? null : Array.Find(All, x => x.id == b.id); if (a == null) continue; var v = new[] { b.k1, b.k2, b.g1, b.g2 }; for (int i = 0; i < 4; i++) if (string.IsNullOrEmpty(v[i])) a.key[i] = ""; else if (Code(v[i]) != 0 && Pad(v[i]) == i >= 2) a.key[i] = v[i]; }
            foreach (var a in All) for (int d = 0; d < 2; d++) if (!(a.stick && d == 1) && a.key[d * 2] == "" && a.key[d * 2 + 1] == "") { a.key[d * 2] = a.def[d * 2]; a.key[d * 2 + 1] = a.def[d * 2 + 1]; }   // a damaged file must never leave an action without a button
            Refresh();
        }
        static void Refresh() { foreach (var a in All) for (int i = 0; i < 4; i++) a.code[i] = Code(a.key[i]); Revision++; }
        static void Keep() { var l = new List<BindSave>(); foreach (var a in All) l.Add(new BindSave { id = a.id, k1 = a.key[0], k2 = a.key[1], g1 = a.key[2], g2 = a.key[3] }); SaveData.I.binds = l.ToArray(); SaveData.I.Save(); Refresh(); }
        public static void Ready() { if (!loaded) Load(); }
        public static void Defaults(Group g) { foreach (var a in All) if (a.group == g) for (int i = 0; i < 4; i++) a.key[i] = a.def[i]; Untangle(g); Keep(); }
        /// <summary>Going back to the first buttons of one page may meet a changed button of another page.</summary>
        static void Untangle(Group g) { foreach (var a in All) if (a.group == g) foreach (var b in All) if (b != a && (b.group & a.group) != 0 && b.group != g) for (int i = 0; i < 4; i++) for (int k = 0; k < 4; k++) if (a.key[i] != "" && b.key[k] == a.key[i]) for (int q = 0; q < 4; q++) b.key[q] = b.def[q]; }
        public static bool Changed(Group g) { foreach (var a in All) if (a.group == g) for (int i = 0; i < 4; i++) if (a.key[i] != a.def[i]) return true; return false; }

        // ------------------------------------------------------------------------------------------------ changing
        /// <summary>Puts a button in one place of an action. When another action of the same game already has it, the two trade. Returns false (and that action) when it cannot be taken away from it.</summary>
        public static bool Set(Act a, int slot, string key, out Act other)
        {
            other = null; string old = a.key[slot]; if (old == key) return true; int lo = slot < 2 ? 0 : 2, mate = slot ^ 1; if (a.key[mate] == key) { a.key[mate] = old; a.key[slot] = key; Keep(); return true; }
            foreach (var b in All) if (b != a && (b.group & a.group) != 0) for (int i = lo; i < lo + 2; i++) if (b.key[i] == key) { other = b; if (old == "" && b.key[i ^ 1] == "") return false; }
            foreach (var b in All) if (b != a && (b.group & a.group) != 0) for (int i = lo; i < lo + 2; i++) if (b.key[i] == key) b.key[i] = old; a.key[slot] = key; Keep(); return true;
        }
        /// <summary>Empties a place, but never the last one an action has.</summary>
        public static bool Clear(Act a, int slot) { int mate = slot ^ 1; if (a.key[mate] == "") return false; a.key[slot] = ""; if (slot % 2 == 0) { a.key[slot] = a.key[mate]; a.key[mate] = ""; } Keep(); return true; }
        /// <summary>True when nothing in that game uses the button.</summary>
        static bool Free(int code, Group g) { foreach (var a in All) if ((a.group & g) != 0) for (int i = 0; i < 4; i++) if (a.code[i] == code) return false; return true; }

        // ------------------------------------------------------------------------------------------------ words and codes
        const int Shift = 1001, Ctrl = 1002, Alt = 1003, Enter = 1004, MouseBase = 2000, PadBase = 3000;
        static readonly string[] MouseWords = { "m:left", "m:right", "m:middle", "m:back", "m:forward" }, PadWords = { "g:south", "g:east", "g:west", "g:north", "g:lb", "g:rb", "g:lt", "g:rt", "g:l3", "g:r3", "g:start", "g:select", "g:up", "g:down", "g:left", "g:right", "g:touch" };
        public static bool Pad(string w) => w.StartsWith("g:");
        static int Code(string w)
        {
            if (string.IsNullOrEmpty(w)) return 0; if (w == "Shift") return Shift; if (w == "Ctrl") return Ctrl; if (w == "Alt") return Alt; if (w == "Enter") return Enter; int i = Array.IndexOf(MouseWords, w); if (i >= 0) return MouseBase + i; i = Array.IndexOf(PadWords, w); if (i >= 0) return PadBase + i; return Enum.TryParse(w, out Key k) && k != Key.None && Enum.IsDefined(typeof(Key), k) ? (int)k : 0;
        }
        static string Word(Key k) { switch (k) { case Key.LeftShift: case Key.RightShift: return "Shift"; case Key.LeftCtrl: case Key.RightCtrl: return "Ctrl"; case Key.LeftAlt: case Key.RightAlt: return "Alt"; case Key.Enter: case Key.NumpadEnter: return "Enter"; default: return k.ToString(); } }

        static ButtonControl MouseButton(int i) { var m = Mouse.current; if (m == null) return null; switch (i) { case 0: return m.leftButton; case 1: return m.rightButton; case 2: return m.middleButton; case 3: return m.backButton; default: return m.forwardButton; } }
        static ButtonControl PadButton(Gamepad g, int i)
        {
            if (g == null) return null; switch (i) { case 0: return g.buttonSouth; case 1: return g.buttonEast; case 2: return g.buttonWest; case 3: return g.buttonNorth; case 4: return g.leftShoulder; case 5: return g.rightShoulder; case 6: return g.leftTrigger; case 7: return g.rightTrigger; case 8: return g.leftStickButton; case 9: return g.rightStickButton; case 10: return g.startButton; case 11: return g.selectButton; case 12: return g.dpad.up; case 13: return g.dpad.down; case 14: return g.dpad.left; case 15: return g.dpad.right; case 16: return (g as DualShockGamepad)?.touchpadButton; default: return null; }
        }
        static ButtonControl Control(int code, bool second)
        {
            if (code >= PadBase) return second ? null : PadButton(Pads.Now, code - PadBase); if (code >= MouseBase) return second ? null : MouseButton(code - MouseBase); var k = Keyboard.current; if (k == null || code == 0) return null;
            switch (code) { case Shift: return second ? k.rightShiftKey : k.leftShiftKey; case Ctrl: return second ? k.rightCtrlKey : k.leftCtrlKey; case Alt: return second ? k.rightAltKey : k.leftAltKey; case Enter: return second ? k.numpadEnterKey : k.enterKey; default: return second ? null : k[(Key)code]; }
        }

        // ------------------------------------------------------------------------------------------------ reading
        /// <summary>Mouse buttons only count while playing, in the menus they click.</summary>
        public static bool MouseOn;
        static float Value(int code) { if (code == 0 || (code >= MouseBase && code < PadBase && !MouseOn)) return 0; var c = Control(code, false); float v = c == null ? 0 : code == PadBase + 6 || code == PadBase + 7 ? c.ReadValue() : c.isPressed ? 1 : 0; if (code > 1000 && code < MouseBase) { c = Control(code, true); if (c != null && c.isPressed) v = 1; } return v; }
        /// <summary>How far an action is pressed, 0 to 1. Triggers give everything in between.</summary>
        public static float Get(Act a) { float v = 0; for (int i = 0; i < 4; i++) v = Mathf.Max(v, Value(a.code[i])); return v; }
        public static bool Held(Act a) => Get(a) > 0.45f;
        public static bool Pressed(Act a) { for (int i = 0; i < 4; i++) { int c = a.code[i]; if (c == 0 || (c >= MouseBase && c < PadBase && !MouseOn)) continue; var b = Control(c, false); if (b != null && b.wasPressedThisFrame) return true; if (c > 1000 && c < MouseBase) { b = Control(c, true); if (b != null && b.wasPressedThisFrame) return true; } } return false; }
        /// <summary>For the settings page: is the button in this place held right now?</summary>
        public static bool Lit(Act a, int slot) { bool m = MouseOn; MouseOn = false; bool on = Value(a.code[slot]) > 0.4f; MouseOn = m; return on; }
        /// <summary>Buttons that also do something as long as the player has not given them another job.</summary>
        public static bool Extra(string w, Group g) { int c = Code(w); return Free(c, g) && Value(c) > 0.45f; }
        /// <summary>The d-pad steers too, except the directions that got a job of their own.</summary>
        public static Vector2 Dpad(Group g) { var p = Pads.Now; if (p == null) return Vector2.zero; float V(int i) => Free(PadBase + i, g) && PadButton(p, i).isPressed ? 1 : 0; return new Vector2(V(15) - V(14), V(12) - V(13)); }

        /// <summary>The button that went down in this frame, for the page where buttons are changed.</summary>
        public static string Caught(bool pad)
        {
            if (pad) { var g = Pads.Now; for (int i = 0; i < PadWords.Length; i++) { var c = PadButton(g, i); if (c == null) continue; if (i == 6 || i == 7 ? c.ReadValue() > 0.6f : c.wasPressedThisFrame) return PadWords[i]; } return null; }
            var k = Keyboard.current; if (k != null) foreach (var c in k.allKeys) if (c != null && c.wasPressedThisFrame && c.keyCode != Key.Escape && c.keyCode != Key.Delete && Code(Word(c.keyCode)) != 0) return Word(c.keyCode); for (int i = 0; i < 5; i++) { var c = MouseButton(i); if (c != null && c.wasPressedThisFrame) return MouseWords[i]; } return null;
        }
        /// <summary>Nothing at all is held down.</summary>
        public static bool Quiet { get { for (int i = 0; i < PadWords.Length; i++) { var c = PadButton(Pads.Now, i); if (c != null && c.ReadValue() > 0.3f) return false; } if (Keyboard.current != null && Keyboard.current.anyKey.isPressed) return false; for (int i = 0; i < 5; i++) { var c = MouseButton(i); if (c != null && c.isPressed) return false; } return true; } }
    }
}
