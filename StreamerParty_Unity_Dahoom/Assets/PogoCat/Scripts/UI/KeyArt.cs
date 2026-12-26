using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using static PogoCat.UIKit;

namespace PogoCat
{
    /// <summary>
    /// Pictures of keys, mouse buttons and controller buttons. "W" or "Space" = a key, "m:left" = a mouse button, "g:south" = a controller button drawn the way it
    /// looks on the controller in use, "@jump" = whatever the player has put on that action ("@jump+" = everything on it).
    /// </summary>
    public partial class GameUI
    {
        static readonly Color PadBody = H("2C2347"), PadRim = H("8E7BD0");
        static bool Sony => Pads.Signs == Pads.Maker.Sony;

        /// <summary>Puts the player's own buttons in the place of the action names.</summary>
        static string[] Expand(string[] keys, bool pad)
        {
            if (keys == null) return null; Binds.Ready(); bool any = false; foreach (var k in keys) any |= k.StartsWith("@"); if (!any) return keys; var l = new List<string>();
            foreach (var k in keys) { if (!k.StartsWith("@")) { l.Add(k); continue; } bool all = k.EndsWith("+"); string id = k.Substring(1).TrimEnd('+'); var a = System.Array.Find(Binds.All, x => x.id == id); if (a == null) continue; int o = pad ? 2 : 0; for (int i = 0; i < 2; i++) if (a.key[o + i] != "") { l.Add(a.key[o + i]); if (!all) break; } } return l.ToArray();
        }

        /// <summary>What is written on a key.</summary>
        public static string KeyName(string w)
        {
            switch (w)
            {
                case "Space": return Loc.T("k_space"); case "Escape": return "Esc"; case "Backspace": return "Back"; case "CapsLock": return "Caps"; case "PageUp": return "PgUp"; case "PageDown": return "PgDn"; case "Insert": return "Ins"; case "PrintScreen": return "PrtSc"; case "ScrollLock": return "ScrLk"; case "NumLock": return "NumLk"; case "ContextMenu": return "Menu"; case "LeftMeta": case "RightMeta": return "Win";
                case "Comma": return ","; case "Period": return "."; case "Slash": return "/"; case "Backslash": return "\\"; case "Semicolon": return ";"; case "Quote": return "'"; case "LeftBracket": return "["; case "RightBracket": return "]"; case "Minus": return "-"; case "Equals": return "="; case "Backquote": return "`"; case "NumpadPlus": return "Num +"; case "NumpadMinus": return "Num -"; case "NumpadMultiply": return "Num *"; case "NumpadDivide": return "Num /"; case "NumpadPeriod": return "Num ."; case "NumpadEquals": return "Num =";
            }
            if (w.StartsWith("Digit") && w.Length == 6) return w.Substring(5); if (w.StartsWith("Numpad") && w.Length == 7) return "Num " + w.Substring(6); return Loc.T(w);
        }

        static float KeyWidth(string k, float h)
        {
            if (k.StartsWith("m:")) return h * 0.86f; if (k.EndsWith("Arrow")) return h; if (k.StartsWith("g:")) { switch (k) { case "g:lb": case "g:rb": return h * 1.30f; case "g:lt": case "g:rt": return h * 1.10f; case "g:start": case "g:select": return Sony ? h * 1.75f : h; case "g:touch": return h * 1.9f; default: return h; } }
            string s = KeyName(k); return Mathf.Max(h, s.Length * h * 0.27f + h * 0.5f);
        }
        static float KeysWidth(string[] keys, float h) { float t = -8; foreach (var k in keys) t += KeyWidth(k, h) + 8; return t; }

        /// <summary>Row of keys and buttons centred on pos.</summary>
        static float Keys(Transform p, string[] keys, Vector2 anchor, Vector2 pos, float h)
        {
            float total = KeysWidth(keys, h), x = pos.x - total * 0.5f; foreach (var k in keys) { float w = KeyWidth(k, h); var r = Rect(p, "Key", anchor, new Vector2(x + w * 0.5f, pos.y), new Vector2(w, h), Mid); Cap(r, k, w, h); x += w + 8; } return total;
        }

        static void Cap(RectTransform r, string k, float w, float h)
        {
            if (k.StartsWith("g:")) { PadCap(r, k.Substring(2), w, h); return; }
            if (k.StartsWith("m:"))
            {
                Img(r, Icon("mouse"), Cream); string part = k.Substring(2); if (part == "left" || part == "right") Img(Fill(r, "On"), Icon("mouse_" + part), Orange); else if (part == "middle") Img(Rect(r, "On", Mid, new Vector2(0, h * 0.24f), new Vector2(h * 0.15f, h * 0.30f), Mid), Round, Orange, false, 6); else Txt(r, part == "back" ? "4" : "5", h * 0.42f, Orange, Mid, new Vector2(0, -h * 0.16f), new Vector2(w, h * 0.6f)); return;
            }
            Img(r, Round, H("9C86D8"), false, 2f); var f = Fill(r, "Cap", 2, 7, 2, 1); Img(f, Round, Cream, false, 2.2f).Grad(Color.white, new Color(0.90f, 0.87f, 0.95f));
            if (k.EndsWith("Arrow")) { var a = Rect(f, "Arrow", Mid, Vector2.zero, Vector2.one * h * 0.36f, Mid); Img(a, Icon("arrow"), Ink); a.localRotation = Quaternion.Euler(0, 0, k[0] == 'U' ? 90 : k[0] == 'L' ? 180 : k[0] == 'D' ? 270 : 0); return; }
            Txt(f, KeyName(k), h * 0.5f, Ink, Mid, Vector2.zero, new Vector2(w - 12, h), TMPro.TextAlignmentOptions.Center, false);
        }

        /// <summary>One button of a controller.</summary>
        static void PadCap(RectTransform r, string k, float w, float h)
        {
            void Disc(Color c) { Img(r, Circle, PadRim); Img(Fill(r, "Body", h * 0.05f, h * 0.05f, h * 0.05f, h * 0.05f), Circle, c).Grad(new Color(1.25f, 1.25f, 1.25f), new Color(0.75f, 0.72f, 0.82f)); }
            void Sign(string icon, Color c, float size) => Img(Rect(r, "Sign", Mid, Vector2.zero, Vector2.one * h * size, Mid), Icon(icon), c);
            void Word(string s, float size, Color c, float y = 0) => Txt(r, s, h * size, c, Mid, new Vector2(0, y * h), new Vector2(w, h));
            void Pill(float high) { var b = Rect(r, "Rim", Mid, Vector2.zero, new Vector2(w, h * high), Mid); Img(b, Round, PadRim, false, 56 / h); Img(Fill(b, "Body", h * 0.05f, h * 0.05f, h * 0.05f, h * 0.05f), Round, PadBody, false, 62 / h).Grad(new Color(1.3f, 1.3f, 1.3f), new Color(0.75f, 0.72f, 0.82f)); }
            switch (k)
            {
                case "south": Disc(PadBody); if (Sony) Sign("p_cross", H("8DB6FF"), 0.56f); else Word("A", 0.62f, H("7BD65A")); break;
                case "east": Disc(PadBody); if (Sony) Sign("p_circle", H("FF6F82"), 0.60f); else Word("B", 0.62f, H("FF6A5E")); break;
                case "west": Disc(PadBody); if (Sony) Sign("p_square", H("F29ADB"), 0.54f); else Word("X", 0.62f, H("6BA8FF")); break;
                case "north": Disc(PadBody); if (Sony) Sign("p_tri", H("62E0BC"), 0.60f); else Word("Y", 0.62f, H("FFD046")); break;
                case "lb": Pill(0.70f); Word(Sony ? "L1" : "LB", 0.42f, Color.white); break; case "rb": Pill(0.70f); Word(Sony ? "R1" : "RB", 0.42f, Color.white); break;
                case "lt": case "rt": { bool left = k == "lt"; var b = Fill(r, "Rim"); Img(b, Icon("p_trigger"), PadRim); var c = Fill(r, "Body", h * 0.05f, h * 0.05f, h * 0.05f, h * 0.05f); Img(c, Icon("p_trigger"), PadBody).Grad(new Color(1.4f, 1.4f, 1.4f), new Color(0.75f, 0.72f, 0.82f)); if (!left) { b.localScale = c.localScale = new Vector3(-1, 1, 1); } Word(left ? (Sony ? "L2" : "LT") : (Sony ? "R2" : "RT"), 0.42f, Color.white, -0.10f); break; }
                case "ls": case "rs": Disc(PadBody); Img(Fill(r, "Ring", h * 0.15f, h * 0.15f, h * 0.15f, h * 0.15f), RingThin, Lilac); Word(k == "ls" ? "L" : "R", 0.42f, Color.white); break;
                case "l3": case "r3": Disc(H("4A3A7C")); Img(Fill(r, "Ring", h * 0.10f, h * 0.10f, h * 0.10f, h * 0.10f), RingThin, Gold); Word(k == "l3" ? "L3" : "R3", 0.40f, Color.white); break;
                case "start": if (Sony) { Pill(0.62f); Word("Options", 0.32f, Color.white); } else { Disc(PadBody); Sign("p_menu", Color.white, 0.56f); } break;
                case "select": if (Sony) { Pill(0.62f); Word(Pads.Ps5 ? "Create" : "Share", 0.32f, Color.white); } else { Disc(PadBody); Sign("p_view", Color.white, 0.58f); } break;
                case "touch": Pill(0.80f); Word("Touchpad", 0.30f, Color.white); break;
                case "up": case "down": case "left": case "right": case "dpad": { Img(r, Icon("p_dpad"), PadRim); Img(Fill(r, "Body", h * 0.05f, h * 0.05f, h * 0.05f, h * 0.05f), Icon("p_dpad"), PadBody); if (k == "dpad") break; Vector2 v = k == "up" ? Vector2.up : k == "down" ? Vector2.down : k == "left" ? Vector2.left : Vector2.right; var a = Rect(r, "On", Mid, v * h * 0.29f, Vector2.one * h * 0.27f, Mid); Img(a, Icon("arrow"), Gold); a.localRotation = Quaternion.Euler(0, 0, k == "up" ? 90 : k == "down" ? 270 : k == "left" ? 180 : 0); break; }
                default: Disc(PadBody); Word("?", 0.5f, Color.white); break;
            }
        }
    }
}
