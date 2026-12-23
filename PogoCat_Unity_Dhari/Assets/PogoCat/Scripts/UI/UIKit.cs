using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace PogoCat
{
    /// <summary>Building blocks of the interface: colours, drawn-in-code sprites, buttons, sliders, choices.</summary>
    public static class UIKit
    {
        public static readonly Color Cream = H("FFF7E8"), CreamEdge = H("E6CFAE"), Ink = H("43293B"), InkSoft = H("8A6E7E"), Orange = H("FF8A3D"), OrangeEdge = H("CF5B22"), Teal = H("35B6A8"), TealEdge = H("1E857B"), Pink = H("FF6F91"), Gold = H("FFC63D"), Sand = H("F3E2C7");
        public static Color H(string h) { ColorUtility.TryParseHtmlString("#" + h, out var c); return c; }
        public static bool Ar => Loc.Ar;

        // ---- sprites --------------------------------------------------------------------------------------------------
        static readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
        static Sprite Draw(string key, int n, Func<float, float, float> sdf, float border = 0)
        {
            if (sprites.TryGetValue(key, out var s) && s != null) return s;
            var t = new Texture2D(n, n, TextureFormat.RGBA32, true) { name = key, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear }; var px = new Color32[n * n]; float w = 2f / n;
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) { float d = sdf((x + 0.5f) * w - 1, (y + 0.5f) * w - 1); px[y * n + x] = new Color32(255, 255, 255, (byte)(255 * Mathf.Clamp01(0.5f - d / w))); }
            t.SetPixels32(px); t.Apply(true, true); s = Sprite.Create(t, new Rect(0, 0, n, n), Vector2.one * 0.5f, 100, 0, SpriteMeshType.FullRect, Vector4.one * border); sprites[key] = s; return s;
        }
        static float Ell(float x, float y, float cx, float cy, float rx, float ry, float rot = 0) { float c = Mathf.Cos(rot), s = Mathf.Sin(rot); x -= cx; y -= cy; float u = (c * x + s * y) / rx, v = (-s * x + c * y) / ry; return (Mathf.Sqrt(u * u + v * v) - 1) * Mathf.Min(rx, ry); }
        static float Box(float x, float y, float cx, float cy, float hx, float hy, float r) { float qx = Mathf.Abs(x - cx) - hx + r, qy = Mathf.Abs(y - cy) - hy + r; return new Vector2(Mathf.Max(qx, 0), Mathf.Max(qy, 0)).magnitude + Mathf.Min(Mathf.Max(qx, qy), 0) - r; }
        static float Min(params float[] v) => Mathf.Min(v);
        public static Sprite Round => Draw("round", 96, (x, y) => Box(x, y, 0, 0, 0.98f, 0.98f, 0.62f), 32);
        public static Sprite Circle => Draw("circle", 64, (x, y) => Mathf.Sqrt(x * x + y * y) - 0.95f);
        public static Sprite Icon(string n)
        {
            switch (n)
            {
                case "paw": return Draw("paw", 128, (x, y) => Min(Ell(x, y, 0, -0.32f, 0.46f, 0.38f), Ell(x, y, -0.64f, 0.12f, 0.17f, 0.24f, 0.45f), Ell(x, y, -0.25f, 0.50f, 0.18f, 0.27f, 0.12f), Ell(x, y, 0.25f, 0.50f, 0.18f, 0.27f, -0.12f), Ell(x, y, 0.64f, 0.12f, 0.17f, 0.24f, -0.45f)));
                case "fish": return Draw("fish", 128, (x, y) => { float body = Ell(x, y, 0.16f, 0, 0.68f, 0.40f), tail = Mathf.Max(Mathf.Abs(y) - (-(x + 0.30f)) * 0.86f, -(x + 0.90f)); float eye = 0.075f - new Vector2(x - 0.52f, y - 0.08f).magnitude; return Mathf.Max(Mathf.Min(body, tail), eye); });
                case "lock": return Draw("lock", 128, (x, y) => Min(Box(x, y, 0, -0.28f, 0.55f, 0.44f, 0.14f), Mathf.Max(Mathf.Abs(new Vector2(x, Mathf.Max(y - 0.30f, 0)).magnitude - 0.34f) - 0.10f, -(y + 0.1f))));
                case "flag": return Draw("flag", 128, (x, y) => Min(Box(x, y, -0.55f, 0, 0.09f, 0.88f, 0.08f), Mathf.Max(Mathf.Abs(y - 0.40f) - 0.40f * (1 - (x + 0.5f) / 1.35f), -(x + 0.5f))));
                case "arrow": return Draw("arrow", 64, (x, y) => Mathf.Max(Mathf.Abs(y) - 0.62f * (0.62f - x) / 1.1f, -(x + 0.48f)) - 0.08f);
                case "bell": return Draw("bell", 128, (x, y) => Min(Mathf.Max(Ell(x, y, 0, 0.12f, 0.50f, 0.66f), -(y + 0.36f)), Box(x, y, 0, -0.42f, 0.72f, 0.10f, 0.09f), Ell(x, y, 0, -0.64f, 0.15f, 0.15f), Ell(x, y, 0, 0.84f, 0.11f, 0.11f)));
                case "tuna": return Draw("tuna", 128, (x, y) => { float can = Min(Box(x, y, 0, 0, 0.80f, 0.52f, 0.16f), Box(x, y, 0, 0.52f, 0.86f, 0.10f, 0.09f), Box(x, y, 0, -0.52f, 0.86f, 0.10f, 0.09f)); float gapA = 0.035f - Mathf.Abs(Mathf.Abs(y) - 0.385f), body = Ell(x, y, 0.10f, 0, 0.36f, 0.20f), tail = Mathf.Max(Mathf.Abs(y) - (-(x + 0.16f)) * 0.80f, -(x + 0.50f)); return Mathf.Max(can, Mathf.Max(gapA, -Mathf.Min(body, tail))); });
                case "yarn": return Draw("yarn", 128, (x, y) => { float ball = Mathf.Sqrt(x * x + y * y) - 0.86f, cut = -9; for (int i = 0; i < 3; i++) { float r1 = Mathf.Sqrt((x + 1.0f) * (x + 1.0f) + (y - 0.9f) * (y - 0.9f)) - (0.80f + i * 0.28f), r2 = Mathf.Sqrt((x - 1.1f) * (x - 1.1f) + (y + 0.8f) * (y + 0.8f)) - (0.55f + i * 0.26f); cut = Mathf.Max(cut, Mathf.Max(0.035f - Mathf.Abs(r1), x + y > 0.15f ? 0.035f - Mathf.Abs(r2) : -9)); } return Mathf.Max(ball, cut); });
                case "bubble": return Draw("bubble", 128, (x, y) => { float r = Mathf.Sqrt(x * x + y * y), ring = Mathf.Abs(r - 0.78f) - 0.09f, a = Mathf.Atan2(y, x), arc = Mathf.Max(Mathf.Abs(r - 0.50f) - 0.075f, Mathf.Abs(a - 2.2f) - 0.55f); return Min(ring, arc, Mathf.Sqrt((x - 0.30f) * (x - 0.30f) + (y + 0.34f) * (y + 0.34f)) - 0.09f); });
                default: return Circle;
            }
        }

        // ---- layout ---------------------------------------------------------------------------------------------------
        public static RectTransform Rect(Transform p, string n, Vector2 anchor, Vector2 pos, Vector2 size, Vector2? pivot = null)
        {
            var r = new GameObject(n, typeof(RectTransform)).GetComponent<RectTransform>(); r.SetParent(p, false); r.anchorMin = r.anchorMax = anchor; r.pivot = pivot ?? anchor; r.anchoredPosition = pos; r.sizeDelta = size; return r;
        }
        public static RectTransform Fill(Transform p, string n) { var r = Rect(p, n, Vector2.one * 0.5f, Vector2.zero, Vector2.zero); r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = r.offsetMax = Vector2.zero; return r; }
        public static Image Img(RectTransform r, Sprite s, Color c, bool ray = false, float ppu = 1) { var i = r.gameObject.AddComponent<Image>(); i.sprite = s; i.color = c; i.raycastTarget = ray; if (s != null && s.border.sqrMagnitude > 0) { i.type = Image.Type.Sliced; i.pixelsPerUnitMultiplier = ppu; } return i; }
        public static Image Panel(Transform p, string n, Vector2 anchor, Vector2 pos, Vector2 size, Color c, Color? edge = null, Vector2? pivot = null)
        {
            var r = Rect(p, n, anchor, pos, size, pivot); var back = Img(r, Round, edge ?? CreamEdge, true); var f = Fill(r, "Face"); f.offsetMin = new Vector2(0, 10); Img(f, Round, c); return back;
        }
        public static TextMeshProUGUI Txt(Transform p, string text, float size, Color c, Vector2 anchor, Vector2 pos, Vector2 box, TextAlignmentOptions al = TextAlignmentOptions.Center, bool display = true, Vector2? pivot = null)
        {
            var r = Rect(p, "Text", anchor, pos, box, pivot); var t = r.gameObject.AddComponent<TextMeshProUGUI>(); t.font = display ? GameAssets.I.displayFont : GameAssets.I.textFont; t.text = text; t.fontSize = size; t.color = c; t.alignment = al; t.raycastTarget = false; t.fontFeatures = new List<UnityEngine.TextCore.OTL_FeatureTag>(); t.textWrappingMode = TextWrappingModes.NoWrap; t.overflowMode = TextOverflowModes.Overflow; t.enableAutoSizing = true; t.fontSizeMax = size; t.fontSizeMin = size * 0.5f; return t;
        }
        /// <summary>Thick soft outline so text stays readable over the sky.</summary>
        public static TextMeshProUGUI Outline(this TextMeshProUGUI t, Color c, float w = 0.25f) { var m = t.fontMaterial; m.EnableKeyword("OUTLINE_ON"); m.SetColor("_OutlineColor", c); m.SetFloat("_OutlineWidth", w); m.SetFloat("_FaceDilate", w * 0.9f); t.UpdateMeshPadding(); return t; }

        public static Button Btn(Transform p, string text, Vector2 anchor, Vector2 pos, Vector2 size, Color face, Color edge, Color ink, Action click, float font = 44, string sound = "ui_click")
        {
            var r = Rect(p, "Button", anchor, pos, size, Vector2.one * 0.5f); var glow = Fill(r, "Focus"); glow.offsetMin = Vector2.one * -9; glow.offsetMax = Vector2.one * 9; var gi = Img(glow, Round, new Color(1, 1, 1, 0)); var back = Fill(r, "Edge"); Img(back, Round, edge, true); var f = Fill(r, "Face"); f.offsetMin = new Vector2(0, 11); Img(f, Round, face);
            if (text != null) { var t = Txt(f, text, font, ink, Vector2.one * 0.5f, new Vector2(0, 1), new Vector2(size.x - 44, size.y - 14)); }
            var b = r.gameObject.AddComponent<Button>(); b.transition = Selectable.Transition.None; b.onClick.AddListener(() => { AudioHub.I.Play(sound, 0.9f); click(); }); var feel = r.gameObject.AddComponent<Feel>(); feel.face = f; feel.glow = gi; return b;
        }

        // ---- settings rows ----------------------------------------------------------------------------------------------
        static RectTransform Row(Transform p, string label, float y, float w) { var r = Rect(p, "Row", new Vector2(0.5f, 1), new Vector2(0, y), new Vector2(w, 66)); Txt(r, label, 31, Ink, new Vector2(Ar ? 1 : 0, 0.5f), new Vector2(Ar ? -14 : 14, 0), new Vector2(w * 0.52f, 60), Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left, false); return r; }
        public static Slider SliderRow(Transform p, string label, float y, float w, float min, float max, float v, Action<float> set)
        {
            var row = Row(p, label, y, w); var r = Rect(row, "Slider", new Vector2(Ar ? 0 : 1, 0.5f), new Vector2(Ar ? 18 : -18, 0), new Vector2(w * 0.40f, 46)); var hitArea = Img(r, null, new Color(1, 1, 1, 0), true); var tr = Fill(r, "Track"); tr.anchorMin = new Vector2(0, 0.5f); tr.anchorMax = new Vector2(1, 0.5f); tr.sizeDelta = new Vector2(0, 18); Img(tr, Round, CreamEdge, false, 3.4f);
            var fa = Fill(tr, "Fill area"); var fill = Fill(fa, "Fill"); Img(fill, Round, Teal, false, 3.4f); var ha = Fill(r, "Handle area"); var h = Rect(ha, "Handle", new Vector2(0, 0.5f), Vector2.zero, new Vector2(42, 0), Vector2.one * 0.5f); h.anchorMin = new Vector2(0, 0); h.anchorMax = new Vector2(0, 1); var k = Rect(h, "Knob", Vector2.one * 0.5f, Vector2.zero, new Vector2(42, 42)); var ki = Img(k, Circle, Orange);
            var s = r.gameObject.AddComponent<Slider>(); s.transition = Selectable.Transition.None; s.fillRect = fill; s.handleRect = h; s.minValue = min; s.maxValue = max; s.value = v; s.onValueChanged.AddListener(x => set(x)); var f = r.gameObject.AddComponent<Feel>(); f.tint = ki; f.on = Pink; f.off = Orange; f.scale = k; return s;
        }
        public static Choice ChoiceRow(Transform p, string label, float y, float w, string[] values, int v, Action<int> set)
        {
            var row = Row(p, label, y, w); var r = Rect(row, "Choice", new Vector2(Ar ? 0 : 1, 0.5f), new Vector2(Ar ? 8 : -8, 0), new Vector2(w * 0.43f, 56)); var bg = Img(r, Round, Sand, true, 1.4f); var t = Txt(r, "", 29, Ink, Vector2.one * 0.5f, Vector2.zero, new Vector2(w * 0.43f - 96, 52), TextAlignmentOptions.Center, false);
            for (int i = 0; i < 2; i++) { var a = Rect(r, "Arrow", new Vector2(i, 0.5f), new Vector2(i == 0 ? 26 : -26, 0), new Vector2(22, 22), Vector2.one * 0.5f); Img(a, Icon("arrow"), OrangeEdge); if (i == 0) a.localScale = new Vector3(-1, 1, 1); }
            var c = r.gameObject.AddComponent<Choice>(); c.transition = Selectable.Transition.None; c.values = values; c.index = v; c.text = t; c.changed = set; c.Refresh(); var f = r.gameObject.AddComponent<Feel>(); f.tint = bg; f.off = Sand; f.on = H("FFD9A8"); return c;
        }
    }

    /// <summary>Hover, focus and press animation; hovering selects, so mouse and pad share one highlight.</summary>
    public class Feel : MonoBehaviour, ISelectHandler, IDeselectHandler, IPointerEnterHandler, IPointerDownHandler, IPointerUpHandler
    {
        public RectTransform face, scale; public Image glow, tint; public Color on, off; bool sel, down; float k, d;
        void Start() { if (scale == null) scale = (RectTransform)transform; }
        public void OnSelect(BaseEventData e) { if (!sel && AudioHub.I != null && Time.unscaledTime - GameUI.ShownAt > 0.15f) AudioHub.I.Play("ui_move", 0.7f); sel = true; } public void OnDeselect(BaseEventData e) => sel = false;
        public void OnPointerEnter(PointerEventData e) { var s = GetComponent<Selectable>(); if (s != null && s.IsInteractable()) s.Select(); }
        public void OnPointerDown(PointerEventData e) => down = true; public void OnPointerUp(PointerEventData e) => down = false;
        void Update()
        {
            float dt = Time.unscaledDeltaTime; k = Mathf.Lerp(k, sel ? 1 : 0, 1 - Mathf.Exp(-dt * 18)); d = Mathf.Lerp(d, down ? 1 : 0, 1 - Mathf.Exp(-dt * 30)); scale.localScale = Vector3.one * (1 + k * 0.045f);
            if (face != null) face.anchoredPosition = new Vector2(0, 5.5f - d * 8); if (glow != null) glow.color = new Color(1, 1, 1, k * 0.95f); if (tint != null) tint.color = Color.Lerp(off, on, k);
        }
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
