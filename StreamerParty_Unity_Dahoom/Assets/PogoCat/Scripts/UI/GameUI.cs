using System;
using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;
using static PogoCat.UIKit;

namespace PogoCat
{
    public enum Screens { None, Title, Levels, Settings, Controls, Pause, Result, Characters, KartDrivers, KartTracks, KartResult, Updates, KartModes, KartCup, Binds }

    /// <summary>All screens. A screen is rebuilt from scratch whenever it is shown, so language changes need no extra work.</summary>
    public partial class GameUI : MonoBehaviour
    {
        public static float ShownAt; public GameRoot game; public Screens Current { get; private set; }
        Canvas canvas; RectTransform root, screen, hud, tips, toast, wipe; Image fade; CanvasGroup group; float shown; Screens back = Screens.Title; float fadeA, fadeTo, fadeSpeed = 4; bool wiping; TextMeshProUGUI wipeText; RectTransform wipePaw;
        TextMeshProUGUI clock; readonly List<Image> fishIcons = new List<Image>(); RectTransform runner; Image runnerFill; readonly List<Image> pips = new List<Image>(); float runnerX;

        static readonly Vector2 Mid = Vector2.one * 0.5f, Top = new Vector2(0.5f, 1), Low = new Vector2(0.5f, 0);

        public static GameUI Create(GameRoot g)
        {
            var go = new GameObject("UI"); var u = go.AddComponent<GameUI>(); u.game = g; u.canvas = go.AddComponent<Canvas>(); u.canvas.renderMode = RenderMode.ScreenSpaceOverlay; var s = go.AddComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; s.referenceResolution = new Vector2(1920, 1080); s.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand; go.AddComponent<GraphicRaycaster>();
            var A = GameAssets.I; if (A.displayFont.fallbackFontAssetTable == null) A.displayFont.fallbackFontAssetTable = new List<TMP_FontAsset>(); if (!A.displayFont.fallbackFontAssetTable.Contains(A.textFont)) A.displayFont.fallbackFontAssetTable.Add(A.textFont);
            var es = new GameObject("Event system"); es.AddComponent<EventSystem>(); var m = es.AddComponent<InputSystemUIInputModule>(); m.AssignDefaultActions(); m.deselectOnBackgroundClick = false; { var mv = m.move.action; for (int i = 0; i < mv.bindings.Count; i++) if (mv.bindings[i].path.Contains("rightStick")) UnityEngine.InputSystem.InputActionRebindingExtensions.ApplyBindingOverride(mv, i, ""); }   // the right stick spins the characters, it must not move the highlight too
            u.root = Fill(go.transform, "Root"); u.hud = Fill(u.root, "Hud"); u.tips = Fill(u.root, "Tips"); u.toast = Fill(u.root, "Toast"); var f = Fill(u.root, "Fade"); u.fade = Img(f, null, Deep.A(0)); u.BuildWipe(); return u;
        }

        // ------------------------------------------------------------------------------------------------ screens
        public void Show(Screens s)
        {
            if (screen != null) Destroy(screen.gameObject); AskDrop(); if (s == Screens.Settings || s == Screens.Controls) { if (Current != Screens.Settings && Current != Screens.Controls && Current != Screens.Binds) back = Current; } if (s == Screens.Binds && Current != Screens.Binds) { bindBack = Current; bindTab = game.race != null || (Current == Screens.Controls && helpTab == 1) ? 1 : 0; }
            if (Current == Screens.Characters && s != Screens.Characters) { game.CloseStage(); cards.Clear(); }
            if (s != Screens.KartDrivers) drivers.Clear(); if (s != Screens.KartDrivers && s != Screens.KartTracks) game.CloseKartStage(); if (s == Screens.Controls && Current != Screens.Controls && Current != Screens.Binds) helpTab = game.race != null || Current == Screens.KartModes ? 1 : 0; if (game.race != null) HudVisible(s == Screens.None && game.state == GameRoot.State.Playing);
            footer = null; Current = s; screen = Fill(root, "Screen " + s); screen.SetSiblingIndex(3); group = screen.gameObject.AddComponent<CanvasGroup>(); shown = 0; ShownAt = Time.unscaledTime; Selectable first = null;
            switch (s) { case Screens.Title: first = Title(); break; case Screens.Levels: first = Levels(); break; case Screens.Settings: first = Settings(); break; case Screens.Controls: first = Controls(); break; case Screens.Pause: first = Pause(); break; case Screens.Result: first = Result(); break; case Screens.Characters: first = Characters(); break; case Screens.KartModes: first = KartModes(); break; case Screens.KartDrivers: first = KartDrivers(); break; case Screens.KartTracks: first = KartTracks(); break; case Screens.KartResult: first = KartResult(); break; case Screens.KartCup: first = CupTable(); break; case Screens.Updates: first = Updates(); break; case Screens.Binds: first = BindPage(); break; }
            if (first != null && isActiveAndEnabled) StartCoroutine(Focus(first));
        }
        IEnumerator Focus(Selectable s) { yield return null; if (s != null) { EventSystem.current.SetSelectedGameObject(null); s.Select(); } }

        public void GoBack()
        {
            if (Listening) return; switch (Current) { case Screens.Binds: SaveData.I.Save(); Show(bindBack); break; case Screens.Settings: SaveData.I.Save(); Show(back); break; case Screens.Controls: Show(back); break; case Screens.Levels: case Screens.Characters: case Screens.KartModes: case Screens.Updates: if (Current == Screens.Updates && Updater.I.Busy && Updater.I.step != Updater.Step.Checking) return; Show(Screens.Title); break; case Screens.KartDrivers: Show(Screens.KartModes); break; case Screens.KartTracks: Show(Screens.KartDrivers); break; case Screens.Pause: game.Resume(); break; default: return; }
            AudioHub.I.Play("ui_back", 0.8f);
        }

        // ------------------------------------------------------------------------------------------------ common parts
        /// <summary>Side of the screen that carries the menu: left in English, right in Arabic.</summary>
        float Side => Ar ? 1 : 0; float Dir => Ar ? -1 : 1; TextAlignmentOptions Near => Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left; TextAlignmentOptions Far => Ar ? TextAlignmentOptions.Left : TextAlignmentOptions.Right;
        /// <summary>Dark violet veil with a faint woven pattern over the 3D scene.</summary>
        void Veil(float a, bool pattern = true)
        {
            Img(Fill(screen, "Veil"), null, Night.A(Dark(a)), true).Grad(new Color(1.25f, 1.2f, 1.15f, 0.97f), new Color(0.55f, 0.5f, 0.7f, 1)); if (!pattern) return; var l = Pic(Fill(screen, "Pattern"), LatticeTile, new Color(0.75f, 0.62f, 1, 0.055f)); l.uvRect = new Rect(0, 0, 12, 6.75f);
        }
        /// <summary>Title bar with an icon and a woven band under it.</summary>
        void Header(string title, string icon, Color c, string sub = null)
        {
            var bar = Rect(screen, "Header", Top, Vector2.zero, new Vector2(0, 104)); bar.anchorMin = new Vector2(0, 1); bar.anchorMax = Vector2.one; Img(bar, null, Deep.A(Dark(0.93f))).Grad(new Color(1.5f, 1.45f, 1.4f, 1), Color.white); var w = Rect(bar, "Band", Low, Vector2.zero, new Vector2(0, 26), Top); w.anchorMin = Vector2.zero; w.anchorMax = new Vector2(1, 0); Sadu(w, 0.05f * Dir); var sh = Rect(bar, "Shade", Low, new Vector2(0, -26), new Vector2(0, 34), Top); sh.anchorMin = Vector2.zero; sh.anchorMax = new Vector2(1, 0); Img(sh, null, Deep).Grad(Color.white.A(0.45f), Color.white.A(0));
            Badge(bar, icon, c, new Vector2(Side, 0.5f), new Vector2(92 * Dir, -2), 78).In(-60 * Dir, 0); var t = Txt(bar, title, 60, Color.white, new Vector2(Side, 0.5f), new Vector2(150 * Dir, 0), new Vector2(760, 88), Near); t.In(-90 * Dir, 0, 0.04f); if (sub != null) subText = Txt(bar, sub, 30, Lilac, new Vector2(1 - Side, 0.5f), new Vector2(-54 * Dir, 0), new Vector2(880, 60), Far, false);
        }
        TextMeshProUGUI subText; RectTransform footer; (string[] k, string[] g, string text)[] hints; int hintsRev;
        /// <summary>Bar along the bottom: the way back and what the keys do here.</summary>
        Button Footer(bool goBack, params (string[] k, string[] g, string text)[] h)
        {
            var bar = Rect(screen, "Footer", Low, Vector2.zero, new Vector2(0, 88)); bar.anchorMin = Vector2.zero; bar.anchorMax = new Vector2(1, 0); Img(bar, null, Deep.A(Dark(0.86f))); var ln = Rect(bar, "Line", Top, Vector2.zero, new Vector2(0, 3)); ln.anchorMin = new Vector2(0, 1); ln.anchorMax = Vector2.one; Img(ln, null, Rim.A(0.8f)); hints = h; footer = Fill(bar, "Hints"); Hints();
            return goBack ? Btn(bar, Loc.T("back"), new Vector2(Side, 0.5f), new Vector2(158 * Dir, 0), new Vector2(236, 66), Violet, VioletEdge, Color.white, GoBack, 34, "ui_back", "back") : null;
        }
        void Hints()
        {
            Clear(footer); hintsRev = Binds.Revision; bool hintsPad = InputHub.UsingGamepad; float x = 46; for (int i = hints.Length - 1; i >= 0; i--) { var h = hints[i]; var t = Txt(footer, Loc.T(h.text), 27, Lilac, new Vector2(1 - Side, 0.5f), new Vector2(-x * Dir, 0), new Vector2(420, 50), Far, false); float tw = Mathf.Min(420, t.preferredWidth); x += tw + 14; var ks = Expand(hintsPad ? h.g : h.k, hintsPad); float kw = KeysWidth(ks, 44); Keys(footer, ks, new Vector2(1 - Side, 0.5f), new Vector2(-(x + kw * 0.5f) * Dir, 0), 44); x += kw + 40; }
        }
        static readonly (string[], string[], string) HMove = (new[] { "k_arrows" }, new[] { "g:ls" }, "h_pick"), HOk = (new[] { "Enter" }, new[] { "g:south" }, "h_ok"), HBack = (new[] { "Esc" }, new[] { "g:east" }, "back");
        void Section(Transform p, string text, float x, float y, string icon, Color c) { var i = Rect(p, "Icon", new Vector2(Side, 1), new Vector2((x + 20) * Dir, y - 22), new Vector2(38, 38), Mid); Img(i, Icon(icon), c); Txt(p, text, 36, c, new Vector2(Side, 1), new Vector2((x + 52) * Dir, y), new Vector2(760, 46), Near); }

        // ---- title ------------------------------------------------------------------------------------------------------------
        Button Tile(Transform p, Texture2D pic, string icon, Color c, Color edge, string title, string sub, Vector2 anchor, Vector2 pos, Vector2 size, Action go)
        {
            var b = Btn(p, null, anchor, pos, size, c, edge, Color.white, go); var face = b.transform.Find("Face"); var ph = Photo(face, pic, Mid, Vector2.zero, new Vector2(size.x - 10, size.y - 19), 1.15f); var over = Fill(ph.transform.parent, "Tint"); Img(over, null, c).Grad(Ar ? Color.white : Color.white.A(0.02f), Ar ? Color.white.A(0.02f) : Color.white, true); Img(Fill(ph.transform.parent, "Tint 2"), null, c).Grad(Ar ? Color.white : Color.white.A(0), Ar ? Color.white.A(0) : Color.white, true);
            Badge(face, icon, Deep.A(0.85f), new Vector2(Side, 0.5f), new Vector2(size.y * 0.50f * Dir, 0), size.y * 0.56f); float x = size.y * 0.92f; Txt(face, title, size.y * 0.30f, Color.white, new Vector2(Side, 0.5f), new Vector2(x * Dir, size.y * 0.13f), new Vector2(size.x - x - 24, size.y * 0.42f), Near).Outline(edge * 0.75f, 0.12f); Txt(face, sub, size.y * 0.165f, Cream, new Vector2(Side, 0.5f), new Vector2(x * Dir, -size.y * 0.19f), new Vector2(size.x - x - 30, size.y * 0.25f), Near, false); return b;
        }

        Selectable Title()
        {
            var a = new Vector2(Side, 0.5f); var g = Rect(screen, "Shade", a, Vector2.zero, new Vector2(1150, 0)); g.anchorMin = new Vector2(Side, 0); g.anchorMax = new Vector2(Side, 1); Img(g, null, Deep).Grad(Ar ? Color.white.A(0.94f) : Color.white.A(0), Ar ? Color.white.A(0) : Color.white.A(0.94f), true); var ed = Rect(screen, "Band", new Vector2(Side, 0.5f), Vector2.zero, new Vector2(1500, 44), Mid); ed.localRotation = Quaternion.Euler(0, 0, 90); ed.anchoredPosition = new Vector2(22 * Dir, 0); Sadu(ed, 0.04f);
            var logo = Rect(screen, "Logo", a, new Vector2(112 * Dir, 338), new Vector2(760, 300)); Txt(logo, Loc.T("title1"), 158, Color.white, new Vector2(Side, 1), new Vector2(0, 6), new Vector2(760, 180), Near).Outline(Ink, 0.22f); var t2 = Txt(logo, Loc.T("title2"), 158, Color.white, new Vector2(Side, 1), new Vector2(0, -134), new Vector2(760, 180), Near).Outline(Ink, 0.24f); t2.enableVertexGradient = true; t2.colorGradient = new VertexGradient(H("FFE58A"), H("FFE58A"), H("FF8A3D"), H("FF8A3D")); logo.In(-160 * Dir, 0);
            int n = Mathf.Clamp(SaveData.I.lastLevel, 1, LevelLibrary.All.Length); if (!SaveData.I.Unlocked(n)) n = 1; bool any = SaveData.I.levels[0].done; var A = GameAssets.I; Texture2D P(Texture2D[] l, int i) => l != null && i < l.Length ? l[i] : null; int tr = Mathf.Clamp(SaveData.I.lastTrack, 1, KartTrackDef.All.Length); if (P(A.kartPreviews, tr - 1) == null) tr = 1; float x = 112 + 330;
            var f = Tile(screen, P(A.levelPreviews, n - 1), "pogo", Teal, TealEdge, Loc.T("m_pogo"), Loc.Fix(Loc.Raw(any ? "continue" : "play") + "  ·  " + (Ar ? LevelLibrary.All[n - 1].nameAr : LevelLibrary.All[n - 1].nameEn)), a, new Vector2(x * Dir, 92), new Vector2(660, 158), () => game.Play(n)).In(-240 * Dir, 0, 0.06f);
            var k = Tile(screen, P(A.kartPreviews, tr - 1), "car", Pink, PinkEdge, Loc.T("karts"), Loc.T("karts_sub"), a, new Vector2(x * Dir, -80), new Vector2(660, 158), () => Show(Screens.KartModes)).In(-240 * Dir, 0, 0.12f);
            (string t, string i, Action go)[] s = { ("characters", "person", () => Show(Screens.Characters)), ("levels", "levels", () => Show(Screens.Levels)), ("settings", "gear", () => Show(Screens.Settings)), ("controls", "pad", () => Show(Screens.Controls)) };
            for (int i = 0; i < 4; i++) Btn(screen, Loc.T(s[i].t), a, new Vector2((112 + 161 + (i % 2) * 338) * Dir, -218 - i / 2 * 96), new Vector2(322, 82), Violet, VioletEdge, Color.white, s[i].go, 35, "ui_click", s[i].i).In(-240 * Dir, 0, 0.18f + 0.04f * i);
            Btn(screen, Loc.T("quit"), a, new Vector2((112 + 110) * Dir, -404), new Vector2(220, 68), Dim, Night, Cream, () => game.Quit(), 30, "ui_back", "power").In(-240 * Dir, 0, 0.36f); Btn(screen, Loc.Fix(Loc.Raw("lang")), a, new Vector2((112 + 348) * Dir, -404), new Vector2(236, 68), Dim, Night, Cream, () => { SaveData.I.language = Loc.Ar ? "en" : "ar"; SaveData.I.Save(); game.PlaceMenuCamera(); Show(Screens.Title); }, 30, "ui_click", "globe").In(-240 * Dir, 0, 0.40f); UpdateCorner(); return f;
        }

        // ---- character selection ----------------------------------------------------------------------------------------
        class CardParts { public RectTransform area, plate; public Image face, rim, badge; public Character who; }
        readonly List<CardParts> cards = new List<CardParts>(); TextMeshProUGUI chooseText, charHint; Image chooseFace, chooseEdge; float hintHold; bool hintPad;
        public string ChooseLabel => chooseText != null ? chooseText.text : ""; public string CharacterHint => charHint != null ? charHint.text : "";

        Selectable Characters()
        {
            var st = game.OpenStage(); cards.Clear(); Selectable first = null; Header(Loc.T("characters"), "person", Teal, " "); charHint = subText; hintHold = 0; hintPad = !InputHub.UsingGamepad;
            for (int i = 0; i < Character.All.Length; i++)
            {
                int k = i; var c = Character.All[i]; var r = Rect(screen, "Card " + c.id, Vector2.zero, Vector2.zero, new Vector2(520, 600), Mid); Img(r, null, new Color(1, 1, 1, 0), true); var card = r.gameObject.AddComponent<CharacterCard>(); card.transition = Selectable.Transition.None;
                card.focus = () => { st.Focus(k); RefreshCharacters(); }; card.drag = dx => st.Drag(k, dx, Dt); card.release = () => st.Release(k); card.choose = () => { st.Focus(k); Choose(); };
                var plate = Panel(screen, "Plate " + c.id, Vector2.zero, Vector2.zero, new Vector2(470, 128), null, c.accent, Top); plate.raycastTarget = false; var pr = (RectTransform)plate.transform.parent; Txt(pr, Loc.T(c.name), 52, Color.white, Mid, new Vector2(0, 24), new Vector2(420, 70)); Txt(pr, Loc.T(c.about), 27, Lilac, Mid, new Vector2(0, -30), new Vector2(430, 44), TextAlignmentOptions.Center, false);
                var bd = Badge(pr, "check", c.accent, new Vector2(Ar ? 0 : 1, 1), new Vector2(Ar ? 14 : -14, -4), 66); bd.name = "Chosen"; cards.Add(new CardParts { area = r, plate = pr, face = plate, rim = pr.Find("Rim").GetComponent<Image>(), badge = bd.GetComponent<Image>(), who = c }); if (k == st.Focused) first = card;
            }
            Footer(true, HMove, HBack); var b = Btn(screen, " ", Low, new Vector2(0, 62), new Vector2(400, 98), Orange, OrangeEdge, Color.white, Choose, 46); chooseText = b.GetComponentInChildren<TextMeshProUGUI>(); chooseFace = b.transform.Find("Face").GetComponent<Image>(); chooseEdge = b.transform.Find("Edge").GetComponent<Image>(); RefreshCharacters(); PlaceCards(); return first;
        }

        void Choose()
        {
            int i = game.Stage.Focused; var c = Character.All[i]; if (SaveData.I.character == c.id && game.cat.Id == c.id && hintHold > 0) return; if (game.Stage.Visual(i).Busy) return;
            game.SetCharacter(c.id); game.Stage.Choose(i); game.Meow("meow_happy", 0.7f); AudioHub.I.Play("perfect", 0.6f); hintHold = 3.5f; charHint.text = Loc.F("char_ok", Loc.Raw(c.name)); charHint.color = Gold; RefreshCharacters(); StartCoroutine(Pop(cards[i].badge.rectTransform, 0, null, 1));
        }

        void RefreshCharacters()
        {
            int f = game.Stage.Focused; for (int i = 0; i < cards.Count; i++) { bool on = i == f; cards[i].face.color = (on ? Night : Deep).A(0.96f); cards[i].rim.color = on ? Gold : cards[i].who.accent * 0.75f; cards[i].plate.localScale = Vector3.one * (on ? 1.06f : 0.92f); cards[i].badge.gameObject.SetActive(cards[i].who.id == SaveData.I.character); }
            if (chooseText == null || f < 0) return; bool mine = Character.All[f].id == SaveData.I.character; chooseText.text = Loc.T(mine ? "chosen" : "choose"); chooseFace.color = mine ? Teal : Orange; chooseEdge.color = mine ? TealEdge : OrangeEdge;
        }

        /// <summary>Keeps the clickable areas and name plates on the 3D characters for every window shape.</summary>
        void PlaceCards()
        {
            if (cards.Count == 0 || game.Stage == null) return; var cam = game.cam.cam; Vector2 size = root.rect.size; for (int i = 0; i < cards.Count; i++) { Vector3 at = game.Stage.Spotlight(i), lo = cam.WorldToViewportPoint(at + new Vector3(0, -0.02f, 0.86f)), hi = cam.WorldToViewportPoint(at + new Vector3(0, 2.25f, 0)); float y0 = lo.y * size.y, y1 = hi.y * size.y; cards[i].area.anchoredPosition = new Vector2(lo.x * size.x, (y0 + y1) * 0.5f); cards[i].area.sizeDelta = new Vector2(520, y1 - y0); cards[i].plate.anchoredPosition = new Vector2(lo.x * size.x, Mathf.Max(y0 - 8, 286)); }
            if (hintHold > 0) { hintHold -= Time.deltaTime; if (hintHold <= 0) hintPad = !InputHub.UsingGamepad; } if (hintHold <= 0 && hintPad != InputHub.UsingGamepad) { hintPad = InputHub.UsingGamepad; charHint.text = Loc.T(hintPad ? "char_hint_pad" : "char_hint"); charHint.color = Lilac; }
        }

        // ---- levels ---------------------------------------------------------------------------------------------------------------
        Selectable Levels()
        {
            Veil(0.72f); int n = LevelLibrary.All.Length, paws = 0, fish = 0; foreach (var r in SaveData.I.levels) { paws += r.paws; fish += r.fish; } Header(Loc.T("levels"), "levels", Teal, " "); { var b = subText.transform.parent; Destroy(subText.gameObject); var pi = Rect(b, "Paw", new Vector2(1 - Side, 0.5f), new Vector2(-86 * Dir, 0), new Vector2(48, 48), Mid); Img(pi, Icon("paw"), Orange); Txt(b, $"{paws}/{n * 3}", 40, Color.white, new Vector2(1 - Side, 0.5f), new Vector2(-122 * Dir, 0), new Vector2(120, 60), Far); var fi = Rect(b, "Fish", new Vector2(1 - Side, 0.5f), new Vector2(-300 * Dir, 0), new Vector2(54, 54), Mid); Pic(fi, GameAssets.I.ItemIcon("fish")); Txt(b, $"{fish}/{n * 3}", 40, Color.white, new Vector2(1 - Side, 0.5f), new Vector2(-340 * Dir, 0), new Vector2(120, 60), Far); }
            Selectable first = null; float w = 338, gap = 26, x0 = -(n - 1) * (w + gap) * 0.5f; var path = Rect(screen, "Path", Mid, new Vector2(0, 196), new Vector2((n - 1) * (w + gap), 10), Mid); Img(path, Round, Rim.A(0.55f), false, 6);
            for (int i = 0; i < n; i++)
            {
                var d = LevelLibrary.All[i]; var rec = SaveData.I.levels[i]; bool open = SaveData.I.Unlocked(d.number); int num = d.number; int col = Ar ? n - 1 - i : i;
                var b = Btn(screen, null, Mid, new Vector2(x0 + col * (w + gap), -26), new Vector2(w, 620), open ? NightTop : H("2A2140"), open ? (rec.done ? Teal : Rim) : H("3B3055"), Color.white, () => game.Play(num)); b.interactable = open; b.In(0, -120, 0.05f * i); var face = b.transform.Find("Face"); var tex = i < GameAssets.I.levelPreviews.Length ? GameAssets.I.levelPreviews[i] : null;
                var ph = Photo(face, tex, Top, new Vector2(0, -14), new Vector2(w - 28, 262), 1.3f); ph.color = open ? Color.white : new Color(0.35f, 0.31f, 0.45f); var sd = Rect(face, "Sadu", Top, new Vector2(0, -276), new Vector2(w - 28, 18)); Sadu(sd); if (!open) sd.GetComponent<RawImage>().color = new Color(0.45f, 0.4f, 0.55f);
                Badge(face, "none", open ? (rec.done ? Teal : Orange) : Dim, new Vector2(Ar ? 1 : 0, 1), new Vector2(Ar ? -52 : 52, -54), 74).Find("Icon").gameObject.SetActive(false); Txt(face, d.number.ToString(), 46, Color.white, new Vector2(Ar ? 1 : 0, 1), new Vector2(Ar ? -52 : 52, -53), new Vector2(70, 70), TextAlignmentOptions.Center, true, Mid); Txt(face, Loc.LevelName(d), 40, open ? Color.white : Lilac.A(0.6f), Top, new Vector2(0, -306), new Vector2(w - 36, 58));
                if (open)
                {
                    for (int k = 0; k < 3; k++) { var p = Rect(face, "Paw", Top, new Vector2((k - 1) * 78, -410), new Vector2(62, 62), Mid); Img(p, Icon("paw"), k < rec.paws ? Orange : Deep); }
                    for (int k = 0; k < 3; k++) { var p = Rect(face, "Fish", Top, new Vector2((k - 1) * 62, -486), new Vector2(54, 54), Mid); Pic(p, GameAssets.I.ItemIcon("fish"), k < rec.fish ? Color.white : new Color(0.10f, 0.05f, 0.2f, 0.8f)); }
                    var bar = Rect(face, "Best", Low, new Vector2(0, 18), new Vector2(w - 40, 54)); Img(bar, Round, Deep.A(0.8f), false, 1.4f); Txt(bar, rec.done ? Loc.Fix(Loc.Raw("best") + "  " + Loc.Clock(rec.bestTime)) : Loc.T("notplayed"), 27, rec.done ? Gold : Lilac, Mid, Vector2.zero, new Vector2(w - 60, 44), TextAlignmentOptions.Center, false);
                }
                else { var l = Rect(face, "Lock", Top, new Vector2(0, -446), new Vector2(92, 92), Mid); Img(l, Icon("lock"), Dim); Txt(face, Loc.T("locked"), 25, Lilac.A(0.7f), Low, new Vector2(0, 30), new Vector2(w - 40, 60), TextAlignmentOptions.Center, false); }
                if (open && (first == null || d.number == SaveData.I.lastLevel)) first = b;
            }
            Footer(true, HMove, HOk, HBack); return first;
        }

        // ---- settings -------------------------------------------------------------------------------------------------------------
        Selectable Settings()
        {
            Veil(game.state == GameRoot.State.Paused ? 0.80f : 0.72f); Header(Loc.T("settings"), "gear", Violet); var s = SaveData.I; float w = 740; string[] yn = { Loc.T("off"), Loc.T("on") }; void Ap() => game.ApplySettings(); int B(bool b) => b ? 1 : 0;
            Transform Card(int col, float y, float h, string key, string icon, Color c) { var p = Panel(screen, "Card", Mid, new Vector2((Ar ? -1 : 1) * (col == 0 ? -412 : 412), y), new Vector2(790, h), null, null, Top).transform.parent; ((RectTransform)p).In((col == 0 ? -1 : 1) * Dir * 120, 0, 0.05f); Section(p, Loc.T(key), 26, -18, icon, c); return p; } const float r = 62;
            var a = Card(0, 372, 268, "s_audio", "sound", Pink); var first = SliderRow(a, Loc.T("s_master"), -68, w, 0, 1, s.master, v => s.master = v); SliderRow(a, Loc.T("s_music"), -68 - r, w, 0, 1, s.music, v => s.music = v); SliderRow(a, Loc.T("s_sfx"), -68 - r * 2, w, 0, 1, s.sfx, v => { s.sfx = v; AudioHub.I.Play("boing1", 0.6f); });
            var c1 = Card(0, 80, 402, "s_video", "screen", Teal); ChoiceRow(c1, Loc.T("s_quality"), -68, w, new[] { Loc.T("q0"), Loc.T("q1"), Loc.T("q2") }, s.quality, v => { s.quality = v; Ap(); }); ChoiceRow(c1, Loc.T("s_full"), -68 - r, w, yn, B(s.fullscreen), v => { s.fullscreen = v == 1; Ap(); }); ChoiceRow(c1, Loc.T("s_vsync"), -68 - r * 2, w, yn, B(s.vsync), v => { s.vsync = v == 1; Ap(); });
            int[] caps = { 0, 30, 60, 120, 144 }; ChoiceRow(c1, Loc.T("s_fps"), -68 - r * 3, w, new[] { Loc.T("nolimit"), "30", "60", "120", "144" }, Mathf.Max(0, Array.IndexOf(caps, s.fpsCap)), v => { s.fpsCap = caps[v]; Ap(); }); ChoiceRow(c1, Loc.T("s_post"), -68 - r * 4, w, yn, B(s.post), v => { s.post = v == 1; Ap(); });
            var b2 = Card(1, 372, 530, "s_game", "pad", Orange); SliderRow(b2, Loc.T("s_sens"), -70, w, 0.3f, 2.5f, s.sensitivity, v => { s.sensitivity = v; Ap(); }); ChoiceRow(b2, Loc.T("s_invert"), -70 - r, w, yn, B(s.invertY), v => { s.invertY = v == 1; Ap(); }); ChoiceRow(b2, Loc.T("s_auto"), -70 - r * 2, w, yn, B(s.autoCamera), v => { s.autoCamera = v == 1; Ap(); }); ChoiceRow(b2, Loc.T("s_guide"), -70 - r * 3, w, yn, B(s.landingGuide), v => s.landingGuide = v == 1); ChoiceRow(b2, Loc.T("s_shake"), -70 - r * 4, w, yn, B(s.shake), v => { s.shake = v == 1; Ap(); }); ChoiceRow(b2, Loc.T("s_unlock"), -70 - r * 5, w, yn, B(s.unlockAll), v => s.unlockAll = v == 1);
            var c2 = Card(1, -182, 140, "s_lang", "globe", Gold); ChoiceRow(c2, Loc.Fix("Language / اللغة"), -64, w, new[] { "English", Loc.Fix("العربية") }, Ar ? 1 : 0, v => { s.language = v == 1 ? "ar" : "en"; game.PlaceMenuCamera(); Show(Screens.Settings); });
            Btn(screen, Loc.T("b_open"), Mid, new Vector2(0, -394), new Vector2(1614, 92), Orange, OrangeEdge, Color.white, () => Show(Screens.Binds), 40, "ui_click", "pad"); Footer(true, (new[] { "k_arrows" }, new[] { "g:ls" }, "h_change"), HBack); return first;
        }

        // ---- how to play ------------------------------------------------------------------------------------------------------------
        /// <summary>All icons on one page, to look at them.</summary>
        public void IconSheet() { Clear(screen); Veil(0.9f); string[] all = "paw fish lock flag arrow back bell play car person levels gear pad power globe loop cup clock out home star bolt check sound screen warn box speed tuna pogo".Split(' '); for (int i = 0; i < all.Length; i++) { var p = new Vector2((i % 8 - 3.5f) * 210, 330 - i / 8 * 230); Img(Rect(screen, all[i], Mid, p, new Vector2(150, 150), Mid), Icon(all[i]), Color.white); Txt(screen, all[i], 28, Lilac, Mid, p - new Vector2(0, 100), new Vector2(200, 40)); } }
        int helpTab, ctrlRev; public void HelpTab(int i) { helpTab = i; Show(Screens.Controls); }
        Selectable Controls()
        {
            Veil(0.76f); Header(Loc.T("controls"), "pad", Orange); Selectable first = null; (string t, string i)[] tabs = { ("kc_pogo", "pogo"), ("kc_kart", "car"), ("kc_items", "box") }; for (int i = 0; i < 3; i++) { int q = i; bool on = helpTab == i; var tb = Btn(screen, Loc.T(tabs[i].t), new Vector2(0.5f, 1), new Vector2((i - 1) * 470 * Dir, -196), new Vector2(440, 82), on ? Orange : NightTop, on ? OrangeEdge : Deep, on ? Color.white : Lilac, () => { helpTab = q; Show(Screens.Controls); }, 34, "ui_click", tabs[i].i); if (on) first = tb; }
            var card = Panel(screen, "Card", Mid, new Vector2(0, -56), new Vector2(1500, 650)).transform.parent; ((RectTransform)card).In(0, -60); float sx = Dir; Footer(true, HMove, HBack); ctrlRev = Binds.Revision; Btn(screen, Loc.T("b_open"), Low, new Vector2(0, 44), new Vector2(520, 66), Teal, TealEdge, Color.white, () => Show(Screens.Binds), 31, "ui_click", "pad"); if (helpTab == 2) { ItemGuide(card); return first; }
            Txt(card, Loc.T("c_key"), 32, Gold, Top, new Vector2(130 * sx, -20), new Vector2(360, 46), TextAlignmentOptions.Center, true, Top); Txt(card, Loc.T("c_pad"), 32, Gold, Top, new Vector2(530 * sx, -20), new Vector2(360, 46), TextAlignmentOptions.Center, true, Top);
            (string t, string[] k, string[] g)[] rows = helpTab == 1 ? new (string t, string[] k, string[] g)[] { ("kc_gas", new[] { "@gas", "@slow" }, new[] { "@gas", "@slow" }), ("kc_steer", new[] { "@kleft", "@kright" }, new[] { "g:ls" }), ("kc_drift", new[] { "@drift+" }, new[] { "@drift+" }), ("kc_item", new[] { "@item+" }, new[] { "@item+" }), ("kc_back", new[] { "@behind+" }, new[] { "@behind+" }), ("kc_reset", new[] { "@reset+" }, new[] { "@reset+" }), ("c_pause", new[] { "Esc", "@pause+" }, new[] { "@pause+" }) } : new (string t, string[] k, string[] g)[] { ("c_move", new[] { "@fwd", "@left", "@back", "@right" }, new[] { "g:ls" }), ("c_jump", new[] { "@jump+" }, new[] { "@jump+" }), ("c_perfect", new[] { "@jump+" }, new[] { "@jump+" }), ("c_brake", new[] { "@brake+" }, new[] { "@brake+" }), ("c_look", new[] { "k_mouse" }, new[] { "g:rs" }), ("c_restart", new[] { "@reset+" }, new[] { "@reset+" }), ("c_pause", new[] { "Esc", "@pause+" }, new[] { "@pause+" }) };
            for (int i = 0; i < rows.Length; i++)
            {
                float y = -74 - i * 79; if (i % 2 == 0) { var bg = Rect(card, "Stripe", Top, new Vector2(0, y), new Vector2(1450, 76)); Img(bg, Round, Deep.A(0.5f), false, 1.4f); }
                Txt(card, Loc.T(rows[i].t), 32, Cream, Top, new Vector2(-700 * sx, y - 38), new Vector2(600, 60), Near, false, new Vector2(Ar ? 1 : 0, 0.5f)); Keys(card, Expand(rows[i].k, false), Top, new Vector2(130 * sx, y - 38), 54); Keys(card, Expand(rows[i].g, true), Top, new Vector2(530 * sx, y - 38), 54);
            }
            return first;
        }
        /// <summary>What every item does, with its picture.</summary>
        void ItemGuide(Transform card)
        {
            for (int i = 1; i <= 10; i++) { int c = (i - 1) % 2, r = (i - 1) / 2; float x = (c == 0 ? -1 : 1) * 366 * Dir, y = -22 - r * 122; var row = Rect(card, "Item", Top, new Vector2(x, y), new Vector2(712, 112)); Img(row, Round, Deep.A(0.55f), false, 1.2f); var gl = Rect(row, "Glow", new Vector2(Side, 0.5f), new Vector2(66 * Dir, 0), new Vector2(128, 128), Mid); Img(gl, Glow, ItemColor((KartItem)i).A(0.55f)); var im = Rect(row, "Picture", new Vector2(Side, 0.5f), new Vector2(66 * Dir, 0), new Vector2(98, 98), Mid); Pic(im, GameAssets.I.ItemIcon(ItemFile((KartItem)i))); Txt(row, Loc.T("ki" + i), 34, Color.white, new Vector2(Side, 0.5f), new Vector2(134 * Dir, 24), new Vector2(560, 46), Near); Txt(row, Loc.T("kx" + i), 24, Lilac, new Vector2(Side, 0.5f), new Vector2(134 * Dir, -22), new Vector2(560, 38), Near, false); }
        }

        // ---- pause ------------------------------------------------------------------------------------------------------------------
        Selectable Pause()
        {
            Veil(0.55f); var a = new Vector2(Side, 0.5f); var p = Rect(screen, "Panel", a, Vector2.zero, new Vector2(700, 0)); p.anchorMin = new Vector2(Side, 0); p.anchorMax = new Vector2(Side, 1); Img(p, null, Deep.A(0.93f)).Grad(new Color(1.9f, 1.8f, 1.7f, 1), Color.white); var ed = Rect(p, "Band", new Vector2(1 - Side, 0.5f), Vector2.zero, new Vector2(1500, 40), Mid); ed.localRotation = Quaternion.Euler(0, 0, 90); Sadu(ed, 0.04f); p.In(-300 * Dir, 0);
            Txt(p, Loc.T("paused"), 104, Color.white, new Vector2(0.5f, 0.5f), new Vector2(-16 * Dir, 366), new Vector2(600, 140)); bool race = game.race != null; var R = race ? game.race.world.rules : null; string sub = race ? Loc.Raw(KartTrackDef.Get(game.race.Track).name) + "  ·  " + Loc.Raw(R.Name) : Ar ? game.level.def.nameAr : game.level.def.nameEn; Txt(p, Loc.Fix(sub), 32, Lilac, Mid, new Vector2(-16 * Dir, 286), new Vector2(600, 48), TextAlignmentOptions.Center, false);
            var l = new List<(string t, string i, Action go)> { ("resume", "play", () => game.Resume()) }; if (race) { l.Add(("kreset", "flag", () => { game.Resume(); game.race.ResetMe(); })); if (R.cup == null) l.Add(("kagain", "loop", () => game.PlayKart(game.race.Track))); } else { l.Add(("checkpoint_restart", "flag", () => { game.Resume(); game.ToCheckpoint(); })); l.Add(("restart", "loop", () => game.Play(game.level.def.number))); } l.Add(("settings", "gear", () => Show(Screens.Settings))); l.Add(("controls", "pad", () => Show(Screens.Controls))); l.Add((race && R.cup != null ? "cup_quit" : "menu", "home", () => game.ToMenu()));
            Selectable f = null; float y = 186; for (int i = 0; i < l.Count; i++) { bool m = i == 0; float h = m ? 108 : 80; var b = Btn(p, Loc.T(l[i].t), Mid, new Vector2(-16 * Dir, y - h * 0.5f), new Vector2(540, h), m ? Orange : Violet, m ? OrangeEdge : VioletEdge, Color.white, l[i].go, m ? 50 : 38, m ? "ui_click" : "ui_click", l[i].i); y -= h + 16; if (m) f = b; } return f;
        }

        // ---- after a level ------------------------------------------------------------------------------------------------------------
        public struct ResultInfo { public LevelDef def; public float time, best; public int fish, falls, paws; public bool record; }
        public ResultInfo result;
        void Line(Transform card, string k, string v, float y, Color col, float w = 560) { var r = Rect(card, "Line", Top, new Vector2(0, y), new Vector2(w, 56)); Img(r, Round, Deep.A(0.55f), false, 1.5f); Txt(r, Loc.T(k), 30, Lilac, new Vector2(Side, 0.5f), new Vector2(22 * Dir, 0), new Vector2(w * 0.55f, 50), Near, false); Txt(r, v, 38, col, new Vector2(1 - Side, 0.5f), new Vector2(-22 * Dir, 0), new Vector2(w * 0.45f, 54), Far); }
        Selectable Result()
        {
            var R = result; bool last = R.def.number == LevelLibrary.All.Length; var card = Panel(screen, "Card", new Vector2(1 - Side, 0.5f), new Vector2(-90 * Dir, 0), new Vector2(680, 900)).transform.parent; ((RectTransform)card).In(200 * Dir, 0); Sadu(card, Top, new Vector2(0, -132), new Vector2(620, 26));
            Txt(card, Loc.T(last ? "victory_all" : "victory"), 56, Gold, Top, new Vector2(0, -14), new Vector2(620, 78)); Txt(card, Loc.LevelName(R.def), 32, Lilac, Top, new Vector2(0, -86), new Vector2(580, 44), TextAlignmentOptions.Center, false);
            for (int k = 0; k < 3; k++) { var p = Rect(card, "Paw", Top, new Vector2((k - 1) * 158, -250 + (k == 1 ? 14 : 0)), new Vector2(134, 134), Mid); Img(p, Icon("paw"), Deep); if (k < R.paws) { var q = Rect(p, "On", Mid, Vector2.zero, new Vector2(134, 134)); Img(q, Icon("paw"), Orange).Grad(new Color(1.1f, 1.15f, 1.1f), new Color(0.95f, 0.78f, 0.8f)); StartCoroutine(Pop(q, 0.35f + k * 0.28f, "fish", 1 + k * 0.12f)); } }
            Line(card, "time", Loc.Clock(R.time), -346, Color.white); Line(card, R.record ? "newbest" : "best", Loc.Clock(R.best), -410, R.record ? Teal : Cream); Line(card, "fish", R.fish + " / 3", -474, Gold); Line(card, "falls", R.falls.ToString(), -538, Color.white);
            if (R.paws < 3) Txt(card, Loc.F("nextpaw", Loc.Clock(R.paws == 1 ? R.def.silverTime : R.def.goldTime)), 27, Lilac, Top, new Vector2(0, -604), new Vector2(580, 42), TextAlignmentOptions.Center, false);
            Selectable f = !last ? Btn(card, Loc.T("next"), Low, new Vector2(0, 186), new Vector2(560, 106), Orange, OrangeEdge, Color.white, () => game.Play(R.def.number + 1), 48, "ui_click", "play") : Btn(card, Loc.T("menu"), Low, new Vector2(0, 186), new Vector2(560, 106), Orange, OrangeEdge, Color.white, () => game.ToMenu(), 48, "ui_click", "home");
            Btn(card, Loc.T("replay"), Low, new Vector2(-144 * Dir, 74), new Vector2(272, 84), Violet, VioletEdge, Color.white, () => game.Play(R.def.number), 30, "ui_click", "loop"); Btn(card, Loc.T("levels"), Low, new Vector2(144 * Dir, 74), new Vector2(272, 84), Violet, VioletEdge, Color.white, () => { game.ToMenu(); Show(Screens.Levels); }, 30, "ui_click", "levels"); return f;
        }
        IEnumerator Pop(RectTransform r, float delay, string sound, float pitch) { r.localScale = Vector3.zero; for (; delay > 0; delay -= Dt) yield return null; if (r == null) yield break; if (sound != null) AudioHub.I.Play(sound, 0.8f, pitch, 0); for (float t = 0; t < 1; t += Dt * 3.2f) { if (r == null) yield break; float k = 1 - t; r.localScale = Vector3.one * (1 - k * k * k * Mathf.Cos(t * 9)); yield return null; } if (r != null) r.localScale = Vector3.one; }

        // ------------------------------------------------------------------------------------------------ HUD
        static readonly Color HudBack = new Color(0.10f, 0.05f, 0.20f, 0.86f);
        /// <summary>See-through dark plate for everything shown during play.</summary>
        static RectTransform Plate(Transform p, string n, Vector2 anchor, Vector2 pos, Vector2 size, Vector2? pivot = null, float ppu = 1.2f) { var r = Rect(p, n, anchor, pos, size, pivot); Img(r, Round, HudBack, false, ppu); var f = Fill(r, "Rim"); Img(f, Frame, Color.white.A(0.16f), false, ppu); return r; }
        public void BuildHud(Level l)
        {
            Clear(hud); ForgetRace(); fishIcons.Clear(); pips.Clear(); clock = null; if (l == null) return; float side = Side, d = Dir;
            var card = Plate(hud, "Clock", new Vector2(side, 1), new Vector2(32 * d, -26), new Vector2(262, 78)); var ci = Rect(card, "Icon", new Vector2(side, 0.5f), new Vector2(42 * d, 0), new Vector2(44, 44), Mid); Img(ci, Icon("clock"), Gold); clock = Txt(card, "0:00.00", 44, Color.white, Mid, new Vector2(26 * d, 1), new Vector2(180, 66));
            var fc = Plate(hud, "Fish card", new Vector2(side, 1), new Vector2(310 * d, -26), new Vector2(26 + l.fish.Count * 62, 78)); for (int i = 0; i < l.fish.Count; i++) { var r = Rect(fc, "Fish", new Vector2(side, 0.5f), new Vector2((44 + i * 62) * d, 0), new Vector2(54, 54), Mid); var im = Img(r, Icon("fish"), Color.white.A(0.22f)); r.localScale = new Vector3(d, 1, 1); fishIcons.Add(im); }
            var track = Rect(hud, "Track", Top, new Vector2(60 * d, -60), new Vector2(520, 18), Mid); Img(track, Round, HudBack, false, 3.6f); var fl = Rect(track, "Fill", new Vector2(side, 0.5f), Vector2.zero, new Vector2(0, 18)); runnerFill = Img(fl, Round, Gold, false, 3.6f);
            for (int i = 1; i < l.path.Count; i++) if (l.path[i].checkpoint || l.path[i].goal) { var r = Rect(track, "Pip", new Vector2(side, 0.5f), new Vector2(520f * i / (l.path.Count - 1) * d, l.path[i].goal ? 4 : 12), new Vector2(l.path[i].goal ? 50 : 38, l.path[i].goal ? 50 : 38), Mid); var im = Img(r, Icon(l.path[i].goal ? "bell" : "flag"), Color.white); pips.Add(im); r.name = i.ToString(); }
            runner = Rect(track, "Runner", new Vector2(side, 0.5f), Vector2.zero, new Vector2(50, 50), Mid); Img(runner, Circle, Orange); var pw = Rect(runner, "Paw", Mid, Vector2.zero, new Vector2(34, 34)); Img(pw, Icon("paw"), Color.white); runnerX = 0;
        }
        static void Clear(Transform t) { for (int i = t.childCount - 1; i >= 0; i--) Destroy(t.GetChild(i).gameObject); }

        public void HudVisible(bool v) { hud.gameObject.SetActive(v); tips.gameObject.SetActive(v); }
        public void FishGot(int n) { if (n - 1 < fishIcons.Count) { fishIcons[n - 1].color = Gold; StartCoroutine(Pop(fishIcons[n - 1].rectTransform, 0, null, 1)); } }

        public void Toast(string text, Color c, float hold = 1.3f, float y = 250, float size = 84) => StartCoroutine(ToastRun(text, c, hold, y, size));
        IEnumerator ToastRun(string text, Color c, float hold, float y, float size)
        {
            Clear(toast); var t = Txt(toast, text, size, c, Mid, new Vector2(0, y), new Vector2(1500, 260)).Outline(Ink, 0.25f); var r = t.rectTransform; for (float k = 0; k < hold; k += Time.deltaTime) { if (r == null) yield break; float a = Mathf.Clamp01(k * 5), o = Mathf.Clamp01((hold - k) * 4); r.localScale = Vector3.one * (a < 1 ? 1.15f - 0.15f * Mathf.Cos(a * 3.14f) - 0.3f * (1 - a) : 1); t.alpha = Mathf.Min(a * 2, o); r.anchoredPosition = new Vector2(0, y + k * 14); yield return null; } if (r != null) Destroy(r.gameObject);
        }

        // ---- tips -----------------------------------------------------------------------------------------------------
        Image tipFill; RectTransform tipRoot; string tipKey; int tipRev; bool tipAr; float tipIn; string[] tipKeysK, tipKeysG;
        public void Tip(string key, string[] keys, string[] pad)
        {
            tipKey = key; tipKeysK = keys; tipKeysG = pad; Clear(tips); tipFill = null; tipRoot = null; if (key == null) return; bool tipPad = InputHub.UsingGamepad; tipRev = Binds.Revision; tipAr = Ar; string text = Loc.T(key); int lines = text.Split('\n').Length; var ks = Expand(tipPad ? pad : keys, tipPad); bool hasKeys = ks != null && ks.Length > 0;
            int longest = 0; foreach (var l in text.Split('\n')) longest = Mathf.Max(longest, l.Length); float kw = hasKeys ? KeysWidth(ks, 56) + 30 : 0, h = 80 + lines * 34; var card = (RectTransform)Panel(tips, "Tip", Low, new Vector2(0, 60), new Vector2(400, h), null, null, null, 0.92f).transform.parent; var t = Txt(card, text, 32, Cream, Mid, Vector2.zero, new Vector2(960, h - 24), hasKeys ? Near : TextAlignmentOptions.Center, false); float tw = Mathf.Clamp(t.preferredWidth + 10, 320, 960), w = tw + kw + 84; card.sizeDelta = new Vector2(w, h);
            tipRoot = card; tipIn = 0; float s = Dir; if (hasKeys) Keys(card, ks, Mid, new Vector2(-(w * 0.5f - 40 - (kw - 30) * 0.5f) * s, 4), 56); t.rectTransform.sizeDelta = new Vector2(tw, h - 24); t.rectTransform.anchoredPosition = new Vector2(kw * 0.5f * s, 4); var f = Rect(card, "Progress", Low, new Vector2(0, 12), new Vector2(0, 7)); tipFill = Img(f, Round, Gold, false, 7);
        }
        public void TipProgress(float k) { if (tipFill != null) tipFill.rectTransform.sizeDelta = new Vector2((tipRoot.sizeDelta.x - 70) * Mathf.Clamp01(k), 7); }

        // ---- fade -----------------------------------------------------------------------------------------------------
        /// <summary>A curtain with woven edges runs across the picture when the place changes; short stops (falling) only fade.</summary>
        void BuildWipe()
        {
            wipe = Rect(root, "Wipe", Mid, Vector2.zero, new Vector2(100, 100), Mid); Img(Fill(wipe, "Back"), null, Night).Grad(new Color(1.3f, 1.25f, 1.2f, 1), new Color(0.6f, 0.55f, 0.75f, 1)); var l = Pic(Fill(wipe, "Pattern"), LatticeTile, new Color(0.75f, 0.62f, 1, 0.09f)); l.uvRect = new Rect(0, 0, 12, 6.75f); for (int i = 0; i < 2; i++) { var e = Rect(wipe, "Edge", new Vector2(i, 0.5f), Vector2.zero, new Vector2(2200, 74), Mid); e.localRotation = Quaternion.Euler(0, 0, 90); Sadu(e, 0.12f); }
            wipePaw = Rect(wipe, "Wheel", Mid, new Vector2(0, 40), new Vector2(150, 150), Mid); Img(wipePaw, Circle, Orange).Grad(Color.white, new Color(0.8f, 0.7f, 0.8f)); var pw = Rect(wipePaw, "Paw", Mid, Vector2.zero, new Vector2(100, 100)); Img(pw, Icon("paw"), Color.white); wipeText = Txt(wipe, "", 46, Cream, Mid, new Vector2(0, -90), new Vector2(1300, 70)); wipe.gameObject.SetActive(false);
        }
        public void Curtain(string text) { wiping = true; wipeText.text = text; }
        public void Fade(float to, float seconds) { fadeTo = to; fadeSpeed = 1 / Mathf.Max(0.01f, seconds); }
        public void FadeNow(float a) { fadeA = fadeTo = a; Cover(); }
        public bool Faded => fadeA >= 0.999f; public bool InSight => fadeA < 0.4f;
        void Cover()
        {
            float e = fadeA * fadeA * (3 - 2 * fadeA); fade.color = Deep.A(wiping ? 0 : e); bool on = wiping && fadeA > 0.0005f; if (wipe.gameObject.activeSelf != on) wipe.gameObject.SetActive(on); if (!on) { if (wiping && fadeA <= 0 && fadeTo <= 0) wiping = false; return; }
            Vector2 s = root.rect.size; float w = s.x + 180; wipe.sizeDelta = new Vector2(w, s.y + 8); wipe.anchoredPosition = new Vector2((fadeTo >= 0.5f ? 1 : -1) * -Dir * (1 - e) * (w + 40), 0); wipePaw.localRotation = Quaternion.Euler(0, 0, -Time.unscaledTime * 240 * Dir);
        }

        void Update()
        {
            float dt = Dt; fadeA = Mathf.MoveTowards(fadeA, fadeTo, Mathf.Min(dt, 0.05f) * fadeSpeed); Cover(); if (group != null) { shown = Mathf.MoveTowards(shown, 1, dt * 5); group.alpha = shown; }
            TickUpdates(); if (Current == Screens.Characters) PlaceCards(); if (Current == Screens.KartDrivers) PlaceDrivers(); if (footer != null && hintsRev != Binds.Revision) Hints(); TickBinds(); TickNotice(); if (Current == Screens.Controls && ctrlRev != Binds.Revision) Show(Screens.Controls); if (InputHub.Page != 0 && !Listening && Time.unscaledTime - ShownAt > 0.12f) { int pg = InputHub.Page * (int)Dir; if (Current == Screens.Controls) { helpTab = (helpTab + pg + 3) % 3; AudioHub.I.Play("ui_click", 0.7f); Show(Screens.Controls); } else if (Current == Screens.Binds) { AudioHub.I.Play("ui_click", 0.7f); SetBindTab((bindTab + pg + 3) % 3); } } var l = game.level;
            if (l != null && clock != null)
            {
                clock.text = Loc.Clock(l.RunTime); float want = 520f * l.Progress / (l.path.Count - 1); runnerX = Mathf.Lerp(runnerX, want, dt * 7); float d = Ar ? -1 : 1; runner.anchoredPosition = new Vector2(runnerX * d, 0); runnerFill.rectTransform.sizeDelta = new Vector2(Mathf.Max(18, runnerX), 18);
                foreach (var p in pips) p.color = int.Parse(p.name) <= l.CheckpointIndex ? Orange : Color.white;
            }
            if (tipRoot != null) { tipIn = Mathf.MoveTowards(tipIn, 1, dt * 4); float e = 1 - Mathf.Pow(1 - tipIn, 3); tipRoot.anchoredPosition = new Vector2(0, Mathf.Lerp(-160, 60, e)); }
            if (tipKey != null && (tipRev != Binds.Revision || tipAr != Ar)) Tip(tipKey, tipKeysK, tipKeysG);
            if (Current != Screens.None && !Listening && EventSystem.current != null && EventSystem.current.currentSelectedGameObject == null && InputHub.Move.sqrMagnitude > 0.2f) { var s = screen.GetComponentInChildren<Selectable>(); if (s != null) s.Select(); }
        }
    }
}
