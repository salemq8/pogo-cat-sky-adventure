using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PogoCat
{
    /// <summary>Building blocks of the interface: colours, drawn-in-code sprites, woven Sadu bands, panels, buttons, sliders, choices.</summary>
    public static class UIKit
    {
        public static readonly Color Cream = H("FFF7E8"), CreamEdge = H("E6CFAE"), Ink = H("24133F"), InkSoft = H("7D6A9C"), Orange = H("FF8A3D"), OrangeEdge = H("C24E17"), Teal = H("21BFA8"), TealEdge = H("0E7C72"), Pink = H("FF5F8F"), PinkEdge = H("B82C5C"), Gold = H("FFCB45"), GoldEdge = H("C98812"), Sand = H("F3E2C7");
        public static readonly Color Night = H("2E1B58"), NightTop = H("452A80"), Deep = H("180C30"), Rim = H("7D5DD6"), Lilac = H("CDBEF6"), Violet = H("7450DC"), VioletEdge = H("43288F"), Red = H("F2455E"), RedEdge = H("A81F3C"), Dim = H("5D4A8C");
        public static Color H(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c; }
        public static Color A(this Color c, float a) { c.a = a; return c; }
        public static bool Ar => Loc.Ar;

        // ---- sprites --------------------------------------------------------------------------------------------------
        static readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
        static Sprite Paint(string key, int n, Func<float, float, float> alpha, float border = 0)
        {
            if (sprites.TryGetValue(key, out var s) && s != null) return s;
            var t = new Texture2D(n, n, TextureFormat.RGBA32, true) { name = key, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear }; var px = new Color32[n * n]; float w = 2f / n;
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) px[y * n + x] = new Color32(255, 255, 255, (byte)(255 * Mathf.Clamp01(alpha((x + 0.5f) * w - 1, (y + 0.5f) * w - 1))));
            t.SetPixels32(px); t.Apply(true, true); s = Sprite.Create(t, new Rect(0, 0, n, n), Vector2.one * 0.5f, 100, 0, SpriteMeshType.FullRect, Vector4.one * border); sprites[key] = s; return s;
        }
        /// <summary>Time since the last picture for the interface: runs on during a pause, and keeps step when a test records pictures.</summary>
        public static float Dt => Time.captureFramerate > 0 ? 1f / Time.captureFramerate : Mathf.Min(Time.unscaledDeltaTime, 0.05f);
        /// <summary>Colours mix in linear light, where a dark veil looks much thinner than its number says: this is the number that looks like a.</summary>
        public static float Dark(float a) => 1 - Mathf.Pow(1 - a, 2.2f);
        static Sprite Draw(string key, int n, Func<float, float, float> sdf, float border = 0) { float w = 2f / n; return Paint(key, n, (x, y) => 0.5f - sdf(x, y) / w, border); }
        static float Ell(float x, float y, float cx, float cy, float rx, float ry, float rot = 0) { float c = Mathf.Cos(rot), s = Mathf.Sin(rot); x -= cx; y -= cy; float u = (c * x + s * y) / rx, v = (-s * x + c * y) / ry; return (Mathf.Sqrt(u * u + v * v) - 1) * Mathf.Min(rx, ry); }
        static float Box(float x, float y, float cx, float cy, float hx, float hy, float r) { float qx = Mathf.Abs(x - cx) - hx + r, qy = Mathf.Abs(y - cy) - hy + r; return new Vector2(Mathf.Max(qx, 0), Mathf.Max(qy, 0)).magnitude + Mathf.Min(Mathf.Max(qx, qy), 0) - r; }
        static float Seg(float x, float y, float ax, float ay, float bx, float by, float r) { float px = x - ax, py = y - ay, dx = bx - ax, dy = by - ay, k = Mathf.Clamp01((px * dx + py * dy) / (dx * dx + dy * dy)); px -= dx * k; py -= dy * k; return Mathf.Sqrt(px * px + py * py) - r; }
        /// <summary>Convex shape from its corners, counterclockwise.</summary>
        static float Poly(float x, float y, params float[] p) { float d = -9; int n = p.Length / 2; for (int i = 0; i < n; i++) { float ax = p[i * 2], ay = p[i * 2 + 1], bx = p[(i + 1) % n * 2], by = p[(i + 1) % n * 2 + 1], ex = bx - ax, ey = by - ay, l = Mathf.Sqrt(ex * ex + ey * ey); d = Mathf.Max(d, ((x - ax) * ey - (y - ay) * ex) / l); } return d; }
        static float Len(float x, float y) => Mathf.Sqrt(x * x + y * y); static float Ring(float x, float y, float r, float w) => Mathf.Abs(Len(x, y) - r) - w;
        static float Min(params float[] v) => Mathf.Min(v);
        public static Sprite Round => Draw("round", 96, (x, y) => Box(x, y, 0, 0, 0.98f, 0.98f, 0.62f), 32);
        /// <summary>Only the rim of a rounded box.</summary>
        public static Sprite Frame => Draw("frame", 96, (x, y) => Mathf.Abs(Box(x, y, 0, 0, 0.92f, 0.92f, 0.56f)) - 0.05f, 32);
        /// <summary>Blurred rounded box: shadows and glows.</summary>
        public static Sprite Soft => Paint("soft", 96, (x, y) => { float k = Mathf.Clamp01(-(Box(x, y, 0, 0, 0.98f, 0.98f, 0.70f)) / 0.52f); return k * k * (3 - 2 * k); }, 40);
        public static Sprite Glow => Paint("glow", 64, (x, y) => { float k = Mathf.Clamp01(1 - Len(x, y)); return k * k; });
        public static Sprite Circle => Draw("circle", 96, (x, y) => Mathf.Sqrt(x * x + y * y) - 0.95f);
        public static Sprite RingThin => Draw("ring", 128, (x, y) => Ring(x, y, 0.88f, 0.075f));

        public static Sprite Icon(string n)
        {
            switch (n)
            {
                case "paw": return Draw("paw", 128, (x, y) => Min(Ell(x, y, 0, -0.32f, 0.46f, 0.38f), Ell(x, y, -0.64f, 0.12f, 0.17f, 0.24f, 0.45f), Ell(x, y, -0.25f, 0.50f, 0.18f, 0.27f, 0.12f), Ell(x, y, 0.25f, 0.50f, 0.18f, 0.27f, -0.12f), Ell(x, y, 0.64f, 0.12f, 0.17f, 0.24f, -0.45f)));
                case "fish": return Draw("fish", 128, (x, y) => { float body = Ell(x, y, 0.16f, 0, 0.68f, 0.40f), tail = Mathf.Max(Mathf.Abs(y) - (-(x + 0.30f)) * 0.86f, -(x + 0.90f)); float eye = 0.075f - new Vector2(x - 0.52f, y - 0.08f).magnitude; return Mathf.Max(Mathf.Min(body, tail), eye); });
                case "lock": return Draw("lock", 128, (x, y) => Min(Box(x, y, 0, -0.28f, 0.55f, 0.44f, 0.14f), Mathf.Max(Mathf.Abs(new Vector2(x, Mathf.Max(y - 0.30f, 0)).magnitude - 0.34f) - 0.10f, -(y + 0.1f))));
                case "flag": return Draw("flag", 128, (x, y) => { float pole = Box(x, y, -0.66f, 0, 0.09f, 0.88f, 0.08f), wave = 0.10f * Mathf.Sin(x * 3.4f + 0.6f), v = y - 0.38f - wave, cloth = Mathf.Max(Mathf.Abs(v) - 0.42f, Mathf.Abs(x - 0.12f) - 0.72f); int cx = Mathf.FloorToInt((x + 0.6f) / 0.36f), cy = Mathf.FloorToInt((v + 0.42f) / 0.28f); float hole = (cx + cy) % 2 == 0 ? Mathf.Max(Mathf.Abs(v) - 0.33f, Mathf.Abs(x - 0.12f) - 0.63f) : 9; return Min(pole, Mathf.Max(cloth, -hole)); });
                case "arrow": return Draw("arrow", 64, (x, y) => Mathf.Max(Mathf.Abs(y) - 0.62f * (0.62f - x) / 1.1f, -(x + 0.48f)) - 0.08f);
                case "back": return Draw("back", 128, (x, y) => Min(Seg(x, y, -0.62f, 0, 0.66f, 0, 0.15f), Seg(x, y, -0.62f, 0, -0.08f, 0.52f, 0.15f), Seg(x, y, -0.62f, 0, -0.08f, -0.52f, 0.15f)));
                case "bell": return Draw("bell", 128, (x, y) => Min(Mathf.Max(Ell(x, y, 0, 0.12f, 0.50f, 0.66f), -(y + 0.36f)), Box(x, y, 0, -0.42f, 0.72f, 0.10f, 0.09f), Ell(x, y, 0, -0.64f, 0.15f, 0.15f), Ell(x, y, 0, 0.84f, 0.11f, 0.11f)));
                case "play": return Draw("play", 128, (x, y) => Poly(x, y, -0.42f, -0.58f, 0.66f, 0, -0.42f, 0.58f) - 0.14f);
                case "car": return Draw("car", 128, (x, y) => { float body = Box(x, y, 0, -0.12f, 0.88f, 0.24f, 0.16f), top = Poly(x, y, -0.62f, 0, 0.52f, 0, 0.26f, 0.42f, -0.36f, 0.42f) - 0.07f, win = Min(Poly(x, y, -0.42f, 0.10f, -0.10f, 0.10f, -0.10f, 0.36f, -0.28f, 0.36f), Poly(x, y, 0.02f, 0.10f, 0.34f, 0.10f, 0.18f, 0.36f, 0.02f, 0.36f)); float a = Len(x + 0.48f, y + 0.36f), b = Len(x - 0.48f, y + 0.36f); return Min(Mathf.Max(Mathf.Min(body, top), Mathf.Max(-win, 0.28f - Mathf.Min(a, b))), Mathf.Min(a, b) - 0.20f); });
                case "person": return Draw("person", 128, (x, y) => Min(Ell(x, y, 0, 0.42f, 0.36f, 0.38f), Mathf.Max(Ell(x, y, 0, -0.86f, 0.78f, 0.78f), -(y + 0.84f))));
                case "levels": return Draw("levels", 128, (x, y) => Min(Box(x, y, -0.58f, -0.52f, 0.24f, 0.30f, 0.09f), Box(x, y, 0, -0.27f, 0.24f, 0.55f, 0.09f), Box(x, y, 0.58f, 0, 0.24f, 0.82f, 0.09f)));
                case "gear": return Draw("gear", 128, (x, y) => { float r = Len(x, y), a = Mathf.Atan2(y, x), t = Mathf.Clamp(Mathf.Cos(a * 8) * 2.4f, -1, 1); return Mathf.Max(r - 0.72f - 0.13f * t, 0.30f - r); });
                case "pad": return Draw("pad", 128, (x, y) => { float b = Min(Box(x, y, 0, 0.06f, 0.88f, 0.44f, 0.42f), Ell(x, y, -0.62f, -0.30f, 0.26f, 0.42f, 0.35f), Ell(x, y, 0.62f, -0.30f, 0.26f, 0.42f, -0.35f)); float cut = Min(Box(x, y, -0.42f, 0.10f, 0.20f, 0.065f, 0.02f), Box(x, y, -0.42f, 0.10f, 0.065f, 0.20f, 0.02f), Len(x - 0.34f, y - 0.02f) - 0.09f, Len(x - 0.56f, y - 0.20f) - 0.09f); return Mathf.Max(b, -cut); });
                case "power": return Draw("power", 128, (x, y) => { float a = Mathf.Abs(Mathf.Atan2(x, y)); return Min(Mathf.Max(Ring(x, y + 0.06f, 0.62f, 0.13f), (0.62f - a) * 0.6f), Seg(x, y, 0, 0.18f, 0, 0.78f, 0.13f)); });
                case "globe": return Draw("globe", 128, (x, y) => { float r = Len(x, y) - 0.84f; return Min(Mathf.Abs(r + 0.08f) - 0.08f, Mathf.Max(r, Mathf.Abs(Ell(x, y, 0, 0, 0.40f, 0.84f)) - 0.065f), Mathf.Max(r, Mathf.Abs(y) - 0.065f), Mathf.Max(r, Mathf.Abs(x) - 0.065f)); });
                case "loop": return Draw("loop", 128, (x, y) => { float a = Mathf.Atan2(y, x); return Min(Mathf.Max(Ring(x, y, 0.60f, 0.13f), -(Mathf.Abs(a - 0.45f) - 0.42f) * 0.6f), Poly(x, y, 0.30f, 0.30f, 0.86f, 0.10f, 0.80f, 0.70f) - 0.04f); });
                case "cup": return Draw("cup", 128, (x, y) => { float bowl = Mathf.Max(Ell(x, y, 0, 0.62f, 0.50f, 0.92f), y - 0.74f), ears = Mathf.Max(Mathf.Abs(Ell(x, y, 0, 0.42f, 0.74f, 0.32f)) - 0.075f, y - 0.74f), stem = Box(x, y, 0, -0.38f, 0.10f, 0.24f, 0.04f), foot = Min(Box(x, y, 0, -0.62f, 0.30f, 0.09f, 0.05f), Box(x, y, 0, -0.78f, 0.44f, 0.09f, 0.05f)); return Min(bowl, ears, stem, foot); });
                case "clock": return Draw("clock", 128, (x, y) => Min(Ring(x, y - 0.0f, 0.70f, 0.12f), Seg(x, y, 0, 0, 0, 0.40f, 0.085f), Seg(x, y, 0, 0, 0.28f, -0.14f, 0.085f)));
                case "out": return Draw("out", 128, (x, y) => { float r = Len(x, y) - 0.86f, c = Min(Seg(x, y, -0.34f, -0.34f, 0.34f, 0.34f, 0.12f), Seg(x, y, -0.34f, 0.34f, 0.34f, -0.34f, 0.12f)); return Mathf.Max(r, -c); });
                case "home": return Draw("home", 128, (x, y) => Mathf.Max(Min(Poly(x, y, -0.80f, 0.02f, 0.80f, 0.02f, 0, 0.74f) - 0.06f, Box(x, y, 0, -0.32f, 0.54f, 0.46f, 0.08f)), -Box(x, y, 0, -0.50f, 0.15f, 0.32f, 0.05f)));
                case "star": return Draw("star", 128, (x, y) => { float a = Mathf.Atan2(x, y), r = Len(x, y), s = Mathf.PI * 2 / 5; a = Mathf.Abs(Mathf.Repeat(a + s * 0.5f, s) - s * 0.5f); float px = r * Mathf.Sin(a), py = r * Mathf.Cos(a); float ax = 0, ay = 0.80f, bx = 0.40f * Mathf.Sin(s * 0.5f), by = 0.40f * Mathf.Cos(s * 0.5f), ex = bx - ax, ey = by - ay, l = Mathf.Sqrt(ex * ex + ey * ey); return ((py - ay) * ex - (px - ax) * ey) / l - 0.07f; });
                case "pogo": return Draw("pogo", 128, (x, y) => { float d = Min(Box(x, y, 0, 0.70f, 0.52f, 0.10f, 0.10f), Box(x, y, 0, 0.40f, 0.09f, 0.36f, 0.05f), Box(x, y, 0, 0.02f, 0.46f, 0.09f, 0.08f), Box(x, y, 0, -0.84f, 0.20f, 0.09f, 0.08f)); for (int i = 0; i < 3; i++) { float t = -0.12f - i * 0.21f; d = Min(d, Seg(x, y, -0.24f, t, 0.24f, t - 0.105f, 0.055f), Seg(x, y, 0.24f, t - 0.105f, -0.24f, t - 0.21f, 0.055f)); } return d; });
                case "bolt": return Draw("bolt", 128, (x, y) => Min(Poly(x, y, -0.52f, -0.06f, 0.18f, -0.06f, 0.36f, 0.86f, 0.06f, 0.86f), Poly(x, y, 0.52f, 0.12f, -0.18f, 0.12f, -0.36f, -0.86f, -0.10f, -0.86f)) - 0.02f);
                case "check": return Draw("check", 128, (x, y) => Min(Seg(x, y, -0.56f, -0.02f, -0.16f, -0.44f, 0.15f), Seg(x, y, -0.16f, -0.44f, 0.60f, 0.46f, 0.15f)));
                case "sound": return Draw("sound", 128, (x, y) => Min(Box(x, y, -0.62f, 0, 0.20f, 0.24f, 0.06f), Poly(x, y, -0.62f, -0.20f, -0.06f, -0.62f, -0.06f, 0.62f, -0.62f, 0.20f) - 0.03f, Mathf.Max(Ring(x + 0.06f, y, 0.44f, 0.075f), 0.30f - x * 1.1f + Mathf.Abs(y) * 0.3f - 0.12f), Mathf.Max(Ring(x + 0.06f, y, 0.76f, 0.075f), 0.42f - x * 1.1f + Mathf.Abs(y) * 0.45f - 0.10f)));
                case "screen": return Draw("screen", 128, (x, y) => Min(Mathf.Max(Box(x, y, 0, 0.16f, 0.88f, 0.60f, 0.14f), -Box(x, y, 0, 0.16f, 0.72f, 0.44f, 0.06f)), Box(x, y, 0, -0.62f, 0.12f, 0.16f, 0.02f), Box(x, y, 0, -0.78f, 0.42f, 0.08f, 0.07f)));
                case "warn": return Draw("warn", 128, (x, y) => Mathf.Max(Poly(x, y, -0.74f, -0.60f, 0.74f, -0.60f, 0, 0.68f) - 0.13f, -Min(Seg(x, y, 0, -0.06f, 0, 0.30f, 0.09f), Len(x, y + 0.40f) - 0.10f)));
                case "box": return Draw("box", 128, (x, y) => { float hook = Mathf.Max(Ring(x, y - 0.20f, 0.25f, 0.095f), Mathf.Min(0.20f - y, -x)); return Mathf.Max(Box(x, y, 0, 0, 0.78f, 0.78f, 0.22f), -Min(hook, Seg(x, y, 0, -0.05f, 0, -0.16f, 0.095f), Len(x, y + 0.42f) - 0.11f)); });
                case "speed": return Draw("speed", 128, (x, y) => Min(Mathf.Max(Ring(x, y + 0.16f, 0.72f, 0.11f), -(y + 0.42f)), Seg(x, y, 0, -0.16f, 0.36f, 0.26f, 0.10f), Len(x, y + 0.16f) - 0.17f));
                case "tuna": return Draw("tuna", 128, (x, y) => { float can = Min(Box(x, y, 0, 0, 0.80f, 0.52f, 0.16f), Box(x, y, 0, 0.52f, 0.86f, 0.10f, 0.09f), Box(x, y, 0, -0.52f, 0.86f, 0.10f, 0.09f)); return can; });
                // controller and mouse
                case "p_cross": return Draw("p_cross", 128, (x, y) => Min(Seg(x, y, -0.66f, -0.66f, 0.66f, 0.66f, 0.13f), Seg(x, y, -0.66f, 0.66f, 0.66f, -0.66f, 0.13f)));
                case "p_circle": return Draw("p_circle", 128, (x, y) => Ring(x, y, 0.74f, 0.125f));
                case "p_square": return Draw("p_square", 128, (x, y) => Mathf.Abs(Box(x, y, 0, 0, 0.72f, 0.72f, 0.06f)) - 0.12f);
                case "p_tri": return Draw("p_tri", 128, (x, y) => Mathf.Abs(Poly(x, y, -0.78f, -0.56f, 0.78f, -0.56f, 0, 0.78f)) - 0.12f);
                case "p_menu": return Draw("p_menu", 128, (x, y) => Min(Seg(x, y, -0.62f, 0.50f, 0.62f, 0.50f, 0.11f), Seg(x, y, -0.62f, 0, 0.62f, 0, 0.11f), Seg(x, y, -0.62f, -0.50f, 0.62f, -0.50f, 0.11f)));
                case "p_view": return Draw("p_view", 128, (x, y) => { float a = Mathf.Abs(Box(x, y, -0.22f, 0.20f, 0.46f, 0.36f, 0.06f)) - 0.08f, b = Box(x, y, 0.24f, -0.22f, 0.54f, 0.44f, 0.06f), c = Mathf.Abs(Box(x, y, 0.24f, -0.22f, 0.46f, 0.36f, 0.06f)) - 0.08f; return Mathf.Min(Mathf.Max(a, -b), c); });
                case "p_trigger": return Draw("p_trigger", 128, (x, y) => Mathf.Max(Box(x, y, 0, 0, 0.92f, 0.92f, 0.30f), Ell(x, y, 0.42f, -0.62f, 1.40f, 1.56f)));
                case "p_dpad": return Draw("p_dpad", 128, (x, y) => Min(Box(x, y, 0, 0, 0.94f, 0.34f, 0.12f), Box(x, y, 0, 0, 0.34f, 0.94f, 0.12f)));
                case "mouse": return Draw("mouse", 128, (x, y) => { float b = Box(x, y, 0, 0, 0.72f, 0.94f, 0.66f); return Min(Mathf.Abs(b + 0.07f) - 0.07f, Mathf.Max(b, Mathf.Abs(y - 0.08f) - 0.06f), Mathf.Max(Mathf.Max(b, Mathf.Abs(x) - 0.06f), 0.08f - y)); });
                case "mouse_left": return Draw("mouse_left", 128, (x, y) => Mathf.Max(Box(x, y, 0, 0, 0.56f, 0.78f, 0.52f), Mathf.Max(x + 0.09f, 0.18f - y)));
                case "mouse_right": return Draw("mouse_right", 128, (x, y) => Mathf.Max(Box(x, y, 0, 0, 0.56f, 0.78f, 0.52f), Mathf.Max(0.09f - x, 0.18f - y)));
                case "keyboard": return Draw("keyboard", 128, (x, y) => { float b = Box(x, y, 0, 0, 0.92f, 0.56f, 0.16f), h = 9; for (int j = 0; j < 2; j++) for (int i = 0; i < 5; i++) h = Mathf.Min(h, Box(x, y, -0.64f + i * 0.32f, 0.28f - j * 0.28f, 0.085f, 0.085f, 0.03f)); h = Mathf.Min(h, Box(x, y, 0, -0.29f, 0.44f, 0.075f, 0.04f)); return Mathf.Max(b, -h); });
                default: return Circle;
            }
        }

        // ---- woven bands ------------------------------------------------------------------------------------------------
        static Texture2D weave, lattice, sand;
        /// <summary>One repeat of a Sadu band: diamonds and triangles in the classic red, black, white and gold, built from square stitches.</summary>
        public static Texture2D WeaveTile
        {
            get
            {
                if (weave != null) return weave; const int W = 96, HH = 48, q = 3; weave = new Texture2D(W, HH, TextureFormat.RGBA32, true) { name = "Sadu", wrapModeU = TextureWrapMode.Repeat, wrapModeV = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear, anisoLevel = 4 }; Color red = H("B81F3A"), black = H("1D1030"), white = H("FFF3DE"), gold = H("FFC247"), teal = H("1FA597"); var px = new Color32[W * HH];
                for (int y = 0; y < HH; y++) for (int x = 0; x < W; x++)
                {
                    int ix = x / q, iy = y / q; int nx = W / q, ny = HH / q; Color c; int e = Mathf.Min(iy, ny - 1 - iy); if (e == 0) c = black; else if (e == 1) c = ix % 4 < 2 ? white : red; else if (e == 2) c = black;
                    else { float v = Mathf.Abs(iy - (ny - 1) * 0.5f), u = Mathf.Abs((ix % 16) - 7.5f), d = u + v * 1.45f; bool other = ix / 16 % 2 == 1; c = d < 2 ? gold : d < 3.6f ? black : d < 5.4f ? (other ? teal : red) : d < 6.8f ? white : d < 8.4f ? black : (other ? red : red); if (d >= 8.4f && v > 3) c = gold; }
                    float stitch = 0.93f + 0.07f * ((x % q) == 0 || (y % q) == 0 ? 0 : 1); px[y * W + x] = new Color(c.r * stitch, c.g * stitch, c.b * stitch, 1);
                }
                weave.SetPixels32(px); weave.Apply(true, true); return weave;
            }
        }
        /// <summary>Faint pattern of big diamonds for backgrounds.</summary>
        public static Texture2D LatticeTile
        {
            get
            {
                if (lattice != null) return lattice; const int n = 128; lattice = new Texture2D(n, n, TextureFormat.RGBA32, true) { name = "Lattice", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear }; var px = new Color32[n * n];
                for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float u = Mathf.Abs((x + 0.5f) / n * 2 - 1), v = Mathf.Abs((y + 0.5f) / n * 2 - 1), d = u + v; float a = Mathf.Clamp01(1.6f - Mathf.Abs(d - 1) * 60) + 0.8f * Mathf.Clamp01(1.6f - Mathf.Abs(d - 0.72f) * 60) + (d < 0.36f ? 0.75f : 0) + (2 - d < 0.36f ? 0.75f : 0); px[y * n + x] = new Color32(255, 255, 255, (byte)(255 * Mathf.Clamp01(a))); }
                lattice.SetPixels32(px); lattice.Apply(true, true); return lattice;
            }
        }
        /// <summary>Soft clouds that tile: blown sand over the picture.</summary>
        public static Texture2D SandTile
        {
            get
            {
                if (sand != null) return sand; const int n = 128; sand = new Texture2D(n, n, TextureFormat.RGBA32, true) { name = "Sand", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear }; var px = new Color32[n * n]; float P(float x, float y, int f) { float a = x * f, b = y * f; float N(float u, float v) => Mathf.PerlinNoise(u + 7.3f, v + 3.1f); float tx = x, ty = y; return Mathf.Lerp(Mathf.Lerp(N(a, b), N(a - f, b), tx), Mathf.Lerp(N(a, b - f), N(a - f, b - f), tx), ty); }
                for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float u = (float)x / n, v = (float)y / n, k = P(u, v, 4) * 0.55f + P(u, v, 9) * 0.3f + P(u, v, 21) * 0.15f; px[y * n + x] = new Color32(255, 255, 255, (byte)(255 * Mathf.Clamp01((k - 0.30f) * 2.6f))); }
                sand.SetPixels32(px); sand.Apply(true, true); return sand;
            }
        }
        public static Weave Sadu(Transform p, Vector2 anchor, Vector2 pos, Vector2 size, float drift = 0, Vector2? pivot = null) { var r = Rect(p, "Sadu", anchor, pos, size, pivot); return Sadu(r, drift); }
        public static Weave Sadu(RectTransform r, float drift = 0) { var i = r.gameObject.AddComponent<RawImage>(); i.texture = WeaveTile; i.raycastTarget = false; var w = r.gameObject.AddComponent<Weave>(); w.drift = drift; return w; }

        // ---- layout ---------------------------------------------------------------------------------------------------
        public static RectTransform Rect(Transform p, string n, Vector2 anchor, Vector2 pos, Vector2 size, Vector2? pivot = null)
        {
            var r = new GameObject(n, typeof(RectTransform)).GetComponent<RectTransform>(); r.SetParent(p, false); r.anchorMin = r.anchorMax = anchor; r.pivot = pivot ?? anchor; r.anchoredPosition = pos; r.sizeDelta = size; return r;
        }
        public static RectTransform Fill(Transform p, string n) { var r = Rect(p, n, Vector2.one * 0.5f, Vector2.zero, Vector2.zero); r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; return r; }
        public static RectTransform Fill(Transform p, string n, float l, float b, float r, float t) { var q = Fill(p, n); q.offsetMin = new Vector2(l, b); q.offsetMax = new Vector2(-r, -t); return q; }
        public static Image Img(RectTransform r, Sprite s, Color c, bool ray = false, float ppu = 1) { var i = r.gameObject.AddComponent<Image>(); i.sprite = s; i.color = c; i.raycastTarget = ray; if (s != null && s.border.sqrMagnitude > 0) { i.type = Image.Type.Sliced; i.pixelsPerUnitMultiplier = ppu; } return i; }
        public static RawImage Pic(RectTransform r, Texture t, Color? c = null) { var i = r.gameObject.AddComponent<RawImage>(); i.texture = t; i.raycastTarget = false; i.color = c ?? Color.white; if (t == null) i.enabled = false; return i; }
        /// <summary>A picture that fills its frame completely, cut to fit, with round corners.</summary>
        public static RawImage Photo(Transform p, Texture t, Vector2 anchor, Vector2 pos, Vector2 size, float ppu = 1.5f, Vector2? pivot = null)
        {
            var f = Rect(p, "Photo", anchor, pos, size, pivot); Img(f, Round, Night, false, ppu); f.gameObject.AddComponent<Mask>(); var q = Pic(Fill(f, "Picture"), t); Crop(q, size); return q;
        }
        public static void Crop(RawImage q, Vector2 size) { q.enabled = q.texture != null; if (q.texture == null) return; float asp = size.x / size.y / ((float)q.texture.width / q.texture.height); q.uvRect = asp < 1 ? new Rect((1 - asp) * 0.5f, 0, asp, 1) : new Rect(0, (1 - 1 / asp) * 0.5f, 1, 1 / asp); }
        public static T Grad<T>(this T g, Color top, Color bottom, bool across = false) where T : Graphic { var s = g.gameObject.AddComponent<Gradient2>(); s.top = top; s.bottom = bottom; s.across = across; return g; }
        static readonly Color GradLow = new Color(0.80f, 0.77f, 0.86f, 1);

        /// <summary>Dark card with a soft shadow and a thin bright rim.</summary>
        public static Image Panel(Transform p, string n, Vector2 anchor, Vector2 pos, Vector2 size, Color? c = null, Color? edge = null, Vector2? pivot = null, float alpha = 0.96f)
        {
            var r = Rect(p, n, anchor, pos, size, pivot); Img(Fill(r, "Shadow", -26, -38, -26, -14), Soft, new Color(0.05f, 0.01f, 0.12f, 0.55f), false, 0.8f); var back = Img(Fill(r, "Rim"), Round, edge ?? Rim, true); back.Grad(Color.white, new Color(0.62f, 0.55f, 0.72f, 1)); Color f = c ?? Night; var face = Img(Fill(r, "Face", 3, 3, 3, 3), Round, new Color(f.r, f.g, f.b, alpha), false, 1.06f); face.Grad(new Color(1.34f, 1.34f, 1.30f, 1), new Color(0.84f, 0.80f, 0.88f, 1)); return face;
        }
        public static TextMeshProUGUI Txt(Transform p, string text, float size, Color c, Vector2 anchor, Vector2 pos, Vector2 box, TextAlignmentOptions al = TextAlignmentOptions.Center, bool display = true, Vector2? pivot = null)
        {
            var r = Rect(p, "Text", anchor, pos, box, pivot); var t = r.gameObject.AddComponent<TextMeshProUGUI>(); t.font = display ? GameAssets.I.displayFont : GameAssets.I.textFont; t.text = text; t.fontSize = size; t.color = c; t.alignment = al; t.raycastTarget = false; t.fontFeatures = new List<UnityEngine.TextCore.OTL_FeatureTag>(); t.textWrappingMode = TextWrappingModes.NoWrap; t.overflowMode = TextOverflowModes.Overflow; t.enableAutoSizing = true; t.fontSizeMax = size; t.fontSizeMin = size * 0.5f; return t;
        }
        /// <summary>Thick soft outline so text stays readable over the sky.</summary>
        public static TextMeshProUGUI Outline(this TextMeshProUGUI t, Color c, float w = 0.25f) { var m = t.fontMaterial; m.EnableKeyword("OUTLINE_ON"); m.SetColor("_OutlineColor", c); m.SetFloat("_OutlineWidth", w); m.SetFloat("_FaceDilate", w * 0.9f); t.UpdateMeshPadding(); return t; }

        /// <summary>Round badge with an icon in it.</summary>
        public static RectTransform Badge(Transform p, string icon, Color c, Vector2 anchor, Vector2 pos, float size, Color? ink = null) { var b = Rect(p, "Badge", anchor, pos, Vector2.one * size, Vector2.one * 0.5f); Img(b, Circle, c).Grad(Color.white, GradLow); var i = Rect(b, "Icon", Vector2.one * 0.5f, Vector2.zero, Vector2.one * size * 0.60f); Img(i, Icon(icon), ink ?? Color.white); return b; }

        public static Button Btn(Transform p, string text, Vector2 anchor, Vector2 pos, Vector2 size, Color face, Color edge, Color ink, Action click, float font = 44, string sound = "ui_click", string icon = null)
        {
            var r = Rect(p, "Button", anchor, pos, size, Vector2.one * 0.5f); Img(Fill(r, "Shadow", -16, -26, -16, -6), Soft, new Color(0.05f, 0.01f, 0.12f, 0.50f), false, 1.1f); var gi = Img(Fill(r, "Focus", -7, -7, -7, -7), Round, Gold.A(0)); Img(Fill(r, "Edge"), Round, edge, true); var f = Fill(r, "Face", 0, 9, 0, 0); Img(f, Round, face).Grad(new Color(1.10f, 1.10f, 1.10f, 1), GradLow); if (text != null) { var gl = Fill(f, "Gloss", 7, 0, 7, 5); gl.anchorMin = new Vector2(0, 0.52f); Img(gl, Round, Color.white.A(0.13f), false, 1.5f); }
            float room = 0; if (icon != null) { float k = Mathf.Min(size.y * 0.50f, 58), x = text == null || text == "" ? 0 : size.y * 0.52f; var i = Rect(f, "Icon", x == 0 ? Vector2.one * 0.5f : new Vector2(Ar ? 1 : 0, 0.5f), new Vector2(x * (Ar ? -1 : 1), 0), Vector2.one * k, Vector2.one * 0.5f); Img(i, Icon(icon), ink); if (icon == "back" && !Ar) i.localScale = Vector3.one; else if (icon == "back" || icon == "play") i.localScale = new Vector3(Ar ? -1 : 1, 1, 1); room = x == 0 ? 0 : size.y * 0.62f; }
            if (!string.IsNullOrEmpty(text)) { var t = Txt(f, text, font, ink, Vector2.one * 0.5f, new Vector2(room * 0.5f * (Ar ? -1 : 1), 1), new Vector2(size.x - 40 - room, size.y - 14)); }
            var b = r.gameObject.AddComponent<Button>(); b.transition = Selectable.Transition.None; b.onClick.AddListener(() => { AudioHub.I.Play(sound, 0.9f); click(); }); var feel = r.gameObject.AddComponent<Feel>(); feel.face = f; feel.glow = gi; feel.lift = 4.5f; return b;
        }

        /// <summary>Lets a part of the screen come sliding in.</summary>
        public static T In<T>(this T c, float x, float y, float delay = 0) where T : Component { var s = c.gameObject.AddComponent<Slide>(); s.Begin(new Vector2(x, y), delay); return c; }

        // ---- settings rows ----------------------------------------------------------------------------------------------
        static RectTransform Row(Transform p, string label, float y, float w) { var r = Rect(p, "Row", new Vector2(0.5f, 1), new Vector2(0, y), new Vector2(w, 66)); Txt(r, label, 30, Cream, new Vector2(Ar ? 1 : 0, 0.5f), new Vector2(Ar ? -14 : 14, 0), new Vector2(w * 0.50f, 60), Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left, false); return r; }
        public static Slider SliderRow(Transform p, string label, float y, float w, float min, float max, float v, Action<float> set)
        {
            var row = Row(p, label, y, w); var r = Rect(row, "Slider", new Vector2(Ar ? 0 : 1, 0.5f), new Vector2(Ar ? 22 : -22, 0), new Vector2(w * 0.40f, 46)); var hitArea = Img(r, null, new Color(1, 1, 1, 0), true); var tr = Fill(r, "Track"); tr.anchorMin = new Vector2(0, 0.5f); tr.anchorMax = new Vector2(1, 0.5f); tr.sizeDelta = new Vector2(0, 16); Img(tr, Round, Deep, false, 3.8f);
            var fa = Fill(tr, "Fill area"); var fill = Fill(fa, "Fill"); Img(fill, Round, Teal, false, 3.8f); var ha = Fill(r, "Handle area"); var h = Rect(ha, "Handle", new Vector2(0, 0.5f), Vector2.zero, new Vector2(42, 0), Vector2.one * 0.5f); h.anchorMin = new Vector2(0, 0); h.anchorMax = new Vector2(0, 1); var k = Rect(h, "Knob", Vector2.one * 0.5f, Vector2.zero, new Vector2(40, 40)); var ki = Img(k, Circle, Cream);
            var s = r.gameObject.AddComponent<Slider>(); s.transition = Selectable.Transition.None; s.fillRect = fill; s.handleRect = h; s.minValue = min; s.maxValue = max; s.value = v; s.onValueChanged.AddListener(x => set(x)); var f = r.gameObject.AddComponent<Feel>(); f.tint = ki; f.on = Gold; f.off = Cream; f.scale = k; return s;
        }
        public static Choice ChoiceRow(Transform p, string label, float y, float w, string[] values, int v, Action<int> set, float part = 0.46f)
        {
            var row = Row(p, label, y, w); var r = Rect(row, "Choice", new Vector2(Ar ? 0 : 1, 0.5f), new Vector2(Ar ? 8 : -8, 0), new Vector2(w * part, 54)); var bg = Img(r, Round, Deep, true, 1.4f); var t = Txt(r, "", 28, Cream, Vector2.one * 0.5f, Vector2.zero, new Vector2(w * part - 88, 50), TextAlignmentOptions.Center, false);
            for (int i = 0; i < 2; i++) { var a = Rect(r, "Arrow", new Vector2(i, 0.5f), new Vector2(i == 0 ? 26 : -26, 0), new Vector2(20, 20), Vector2.one * 0.5f); Img(a, Icon("arrow"), Gold); if (i == 0) a.localScale = new Vector3(-1, 1, 1); }
            var c = r.gameObject.AddComponent<Choice>(); c.transition = Selectable.Transition.None; c.values = values; c.index = v; c.text = t; c.changed = set; c.Refresh(); var f = r.gameObject.AddComponent<Feel>(); f.tint = bg; f.off = Deep; f.on = Violet; return c;
        }
    }

    /// <summary>Colour that runs from the top to the bottom (or from the left to the right) of a picture.</summary>
    public class Gradient2 : BaseMeshEffect
    {
        public Color top = Color.white, bottom = Color.white; public bool across;
        public override void ModifyMesh(VertexHelper vh)
        {
            if (!IsActive()) return; var r = graphic.rectTransform.rect; UIVertex v = default; for (int i = 0; i < vh.currentVertCount; i++) { vh.PopulateUIVertex(ref v, i); float k = across ? Mathf.InverseLerp(r.xMin, r.xMax, v.position.x) : Mathf.InverseLerp(r.yMin, r.yMax, v.position.y); Color c = (Color)v.color * Color.Lerp(bottom, top, k); c.r = Mathf.Clamp01(c.r); c.g = Mathf.Clamp01(c.g); c.b = Mathf.Clamp01(c.b); v.color = c; vh.SetUIVertex(v, i); }
        }
    }

    /// <summary>Repeats the Sadu tile along a band of any length, and lets it drift.</summary>
    public class Weave : MonoBehaviour
    {
        public float drift; public bool upright; RawImage im; float at;
        void OnEnable() { im = GetComponent<RawImage>(); Fit(); } void Start() => Fit();
        void Update() { if (drift != 0) at = Mathf.Repeat(at + UIKit.Dt * drift, 1); Fit(); }
        void Fit() { var s = ((RectTransform)transform).rect.size; if (s.y < 1) return; im.uvRect = new Rect(at, 0, s.x / (s.y * 2), 1); }
    }

    /// <summary>Slides and fades its object in from an offset, once.</summary>
    public class Slide : MonoBehaviour
    {
        Vector2 to, from; float wait, t; CanvasGroup g; RectTransform r;
        public void Begin(Vector2 off, float delay) { r = (RectTransform)transform; to = r.anchoredPosition; from = off; wait = delay; g = GetComponent<CanvasGroup>(); if (g == null) g = gameObject.AddComponent<CanvasGroup>(); g.alpha = 0; r.anchoredPosition = to + from; }
        void Update()
        {
            wait -= UIKit.Dt; if (wait > 0) return; t = Mathf.Min(1, t + UIKit.Dt * 3.1f); float k = 1 - t, e = 1 - k * k * k * (1 - 1.1f * t); g.alpha = Mathf.Clamp01(t * 2.2f); r.anchoredPosition = to + from * (1 - e); if (t >= 1) { r.anchoredPosition = to; g.alpha = 1; Destroy(this); }
        }
    }

    /// <summary>Hover, focus and press animation; hovering selects, so mouse and pad share one highlight.</summary>
    public class Feel : MonoBehaviour, ISelectHandler, IDeselectHandler, IPointerEnterHandler, IPointerDownHandler, IPointerUpHandler
    {
        public RectTransform face, scale; public Image glow, tint; public Color on, off; public float lift = 5.5f, grow = 0.045f; public Action chosen; bool sel, down; float k, d;
        void Start() { if (scale == null) scale = (RectTransform)transform; }
        public void OnSelect(BaseEventData e) { if (!sel && AudioHub.I != null && Time.unscaledTime - GameUI.ShownAt > 0.15f) AudioHub.I.Play("ui_move", 0.7f); sel = true; chosen?.Invoke(); } public void OnDeselect(BaseEventData e) => sel = false;
        public void OnPointerEnter(PointerEventData e) { var s = GetComponent<Selectable>(); if (s != null && s.IsInteractable()) s.Select(); }
        public void OnPointerDown(PointerEventData e) => down = true; public void OnPointerUp(PointerEventData e) => down = false;
        void Update()
        {
            float dt = UIKit.Dt; k = Mathf.Lerp(k, sel ? 1 : 0, 1 - Mathf.Exp(-dt * 18)); d = Mathf.Lerp(d, down ? 1 : 0, 1 - Mathf.Exp(-dt * 30)); scale.localScale = Vector3.one * (1 + k * grow);
            if (face != null) face.anchoredPosition = new Vector2(0, lift - d * 8); if (glow != null) glow.color = Gold(k * (0.86f + 0.14f * Mathf.Sin(Time.unscaledTime * 5))); if (tint != null) tint.color = Color.Lerp(off, on, k);
        }
        static Color Gold(float a) => new Color(UIKit.Gold.r, UIKit.Gold.g, UIKit.Gold.b, a);
    }

    /// <summary>One value out of a few; left/right or click to change.</summary>
    public class Choice : Selectable, IPointerClickHandler, ISubmitHandler
    {
        public string[] values; public int index; public TextMeshProUGUI text; public Action<int> changed;
        public void Refresh() => text.text = values[index];
        void Go(int d) { index = (index + d + values.Length) % values.Length; Refresh(); AudioHub.I.Play("ui_click", 0.7f); changed(index); }
        public void OnPointerClick(PointerEventData e) { RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)transform, e.position, null, out var p); Go(p.x < ((RectTransform)transform).rect.center.x ? -1 : 1); }
        public void OnSubmit(BaseEventData e) => Go(1);
        public override void OnMove(AxisEventData e) { if (e.moveDir == MoveDirection.Left) Go(-1); else if (e.moveDir == MoveDirection.Right) Go(1); else base.OnMove(e); }
    }
}
