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
    public enum Screens { None, Title, Levels, Settings, Controls, Pause, Result, Characters, KartDrivers, KartTracks, KartResult }

    /// <summary>All screens. A screen is rebuilt from scratch whenever it is shown, so language changes need no extra work.</summary>
    public partial class GameUI : MonoBehaviour
    {
        public static float ShownAt; public GameRoot game; public Screens Current { get; private set; }
        Canvas canvas; RectTransform root, screen, hud, tips, toast; Image fade; CanvasGroup group; float shown; Screens back = Screens.Title; float fadeA, fadeTo, fadeSpeed = 4;
        TextMeshProUGUI clock; readonly List<Image> fishIcons = new List<Image>(); RectTransform runner; Image runnerFill; readonly List<Image> pips = new List<Image>(); float runnerX;

        static readonly Vector2 Mid = Vector2.one * 0.5f;

        public static GameUI Create(GameRoot g)
        {
            var go = new GameObject("UI"); var u = go.AddComponent<GameUI>(); u.game = g; u.canvas = go.AddComponent<Canvas>(); u.canvas.renderMode = RenderMode.ScreenSpaceOverlay; var s = go.AddComponent<CanvasScaler>(); s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; s.referenceResolution = new Vector2(1920, 1080); s.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand; go.AddComponent<GraphicRaycaster>();
            var A = GameAssets.I; if (A.displayFont.fallbackFontAssetTable == null) A.displayFont.fallbackFontAssetTable = new List<TMP_FontAsset>(); if (!A.displayFont.fallbackFontAssetTable.Contains(A.textFont)) A.displayFont.fallbackFontAssetTable.Add(A.textFont);
            var es = new GameObject("Event system"); es.AddComponent<EventSystem>(); var m = es.AddComponent<InputSystemUIInputModule>(); m.AssignDefaultActions(); m.deselectOnBackgroundClick = false; { var mv = m.move.action; for (int i = 0; i < mv.bindings.Count; i++) if (mv.bindings[i].path.Contains("rightStick")) UnityEngine.InputSystem.InputActionRebindingExtensions.ApplyBindingOverride(mv, i, ""); }   // the right stick spins the characters, it must not move the highlight too
            u.root = Fill(go.transform, "Root"); u.hud = Fill(u.root, "Hud"); u.tips = Fill(u.root, "Tips"); u.toast = Fill(u.root, "Toast"); var f = Fill(u.root, "Fade"); u.fade = Img(f, null, new Color(1, 0.97f, 0.91f, 0)); return u;
        }

        // ------------------------------------------------------------------------------------------------ screens
        public void Show(Screens s)
        {
            if (screen != null) Destroy(screen.gameObject); if (s == Screens.Settings || s == Screens.Controls) { if (Current != Screens.Settings && Current != Screens.Controls) back = Current; }
            if (Current == Screens.Characters && s != Screens.Characters) { game.CloseStage(); cards.Clear(); }
            if (s != Screens.KartDrivers) drivers.Clear(); if (s != Screens.KartDrivers && s != Screens.KartTracks) game.CloseKartStage(); if (s == Screens.Controls && Current != Screens.Controls) kartControls = game.race != null; if (game.race != null) HudVisible(s == Screens.None && game.state == GameRoot.State.Playing);
            Current = s; screen = Fill(root, "Screen " + s); screen.SetSiblingIndex(3); group = screen.gameObject.AddComponent<CanvasGroup>(); shown = 0; ShownAt = Time.unscaledTime; Selectable first = null;
            switch (s) { case Screens.Title: first = Title(); break; case Screens.Levels: first = Levels(); break; case Screens.Settings: first = Settings(); break; case Screens.Controls: first = Controls(); break; case Screens.Pause: first = Pause(); break; case Screens.Result: first = Result(); break; case Screens.Characters: first = Characters(); break; case Screens.KartDrivers: first = KartDrivers(); break; case Screens.KartTracks: first = KartTracks(); break; case Screens.KartResult: first = KartResult(); break; }
            if (first != null) StartCoroutine(Focus(first));
        }
        IEnumerator Focus(Selectable s) { yield return null; if (s != null) { EventSystem.current.SetSelectedGameObject(null); s.Select(); } }

        public void GoBack()
        {
            switch (Current) { case Screens.Settings: SaveData.I.Save(); Show(back); break; case Screens.Controls: Show(back); break; case Screens.Levels: case Screens.Characters: case Screens.KartDrivers: Show(Screens.Title); break; case Screens.KartTracks: Show(Screens.KartDrivers); break; case Screens.Pause: game.Resume(); break; default: return; }
            AudioHub.I.Play("ui_back", 0.8f);
        }

        void Shade(float a) { var r = Fill(screen, "Shade"); Img(r, null, new Color(0.17f, 0.10f, 0.24f, a), true); }
        /// <summary>Side of the screen that carries the menu: left in English, right in Arabic.</summary>
        float Side => Ar ? 1 : 0; float Dir => Ar ? -1 : 1;
        Selectable Column(float x, float y, float w, params (string text, bool main, Action go)[] items) => Column(x, y, w, 118, 92, 18, items);
        Selectable Column(float x, float y, float w, float big, float small, float gap, params (string text, bool main, Action go)[] items)
        {
            Selectable f = null; foreach (var i in items) { float h = i.main ? big : small; var b = Btn(screen, i.text, new Vector2(Side, 0.5f), new Vector2(x * Dir, y - h * 0.5f), new Vector2(w, h), i.main ? Orange : Cream, i.main ? OrangeEdge : CreamEdge, i.main ? Color.white : Ink, i.go, i.main ? 56 : 42); y -= h + gap; if (f == null) f = b; } return f;
        }

        Selectable Title()
        {
            var al = Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left; var a = new Vector2(Side, 0.5f);
            Txt(screen, Loc.T("title1"), 176, Color.white, a, new Vector2(120 * Dir, 330), new Vector2(980, 210), al).Outline(Ink, 0.22f); Txt(screen, Loc.T("title2"), 74, Gold, a, new Vector2(128 * Dir, 200), new Vector2(900, 100), al).Outline(Ink, 0.26f);
            bool any = SaveData.I.levels[0].done; int n = Mathf.Clamp(SaveData.I.lastLevel, 1, LevelLibrary.All.Length); if (!SaveData.I.Unlocked(n)) n = 1;
            var f = Column(330, 130, 430, 108, 76, 11, (Loc.T(any ? "continue" : "play"), true, () => game.Play(n)), (Loc.T("karts"), false, () => Show(Screens.KartDrivers)), (Loc.T("characters"), false, () => Show(Screens.Characters)), (Loc.T("levels"), false, () => Show(Screens.Levels)), (Loc.T("settings"), false, () => Show(Screens.Settings)), (Loc.T("controls"), false, () => Show(Screens.Controls)), (Loc.T("quit"), false, () => game.Quit()));
            Btn(screen, Loc.Fix(Loc.Raw("lang")), new Vector2(1 - Side, 1), new Vector2(-150 * Dir, -80), new Vector2(220, 80), Cream, CreamEdge, Ink, () => { SaveData.I.language = Loc.Ar ? "en" : "ar"; SaveData.I.Save(); game.PlaceMenuCamera(); Show(Screens.Title); }, 34); return f;
        }

        // ---- character selection ----------------------------------------------------------------------------------------
        class CardParts { public RectTransform area, plate; public Image face, badge; public Character who; }
        readonly List<CardParts> cards = new List<CardParts>(); TextMeshProUGUI chooseText, charHint; Image chooseFace, chooseEdge; float hintHold; bool hintPad;
        public string ChooseLabel => chooseText != null ? chooseText.text : ""; public string CharacterHint => charHint != null ? charHint.text : "";

        Selectable Characters()
        {
            var st = game.OpenStage(); cards.Clear(); Selectable first = null; Txt(screen, Loc.T("characters"), 92, Color.white, new Vector2(0.5f, 1), new Vector2(0, -30), new Vector2(1100, 124)).Outline(Ink, 0.22f); charHint = Txt(screen, "", 34, Color.white, new Vector2(0.5f, 1), new Vector2(0, -146), new Vector2(1100, 54)).Outline(Ink, 0.24f); hintHold = 0; hintPad = !InputHub.UsingGamepad;
            for (int i = 0; i < Character.All.Length; i++)
            {
                int k = i; var c = Character.All[i]; var r = Rect(screen, "Card " + c.id, Vector2.zero, Vector2.zero, new Vector2(560, 600), Mid); Img(r, null, new Color(1, 1, 1, 0), true); var card = r.gameObject.AddComponent<CharacterCard>(); card.transition = Selectable.Transition.None;
                card.focus = () => { st.Focus(k); RefreshCharacters(); }; card.drag = dx => st.Drag(k, dx, Time.unscaledDeltaTime); card.release = () => st.Release(k); card.choose = () => { st.Focus(k); Choose(); };
                var plate = Panel(screen, "Plate " + c.id, Vector2.zero, Vector2.zero, new Vector2(470, 132), Cream, Color.Lerp(c.accent, Ink, 0.25f), new Vector2(0.5f, 1)); plate.raycastTarget = false; Txt(plate.transform, Loc.T(c.name), 56, Ink, Mid, new Vector2(0, 28), new Vector2(420, 70)); Txt(plate.transform, Loc.T(c.about), 28, InkSoft, Mid, new Vector2(0, -26), new Vector2(430, 44), TextAlignmentOptions.Center, false);
                var bd = Rect(plate.transform, "Chosen", new Vector2(Ar ? 0 : 1, 1), new Vector2(Ar ? 10 : -10, 6), new Vector2(72, 72), Mid); Img(bd, Circle, c.accent); var pw = Rect(bd, "Paw", Mid, new Vector2(0, 1), new Vector2(50, 50)); Img(pw, Icon("paw"), Color.white); cards.Add(new CardParts { area = r, plate = plate.rectTransform, face = plate.transform.Find("Face").GetComponent<Image>(), badge = bd.GetComponent<Image>(), who = c }); if (k == st.Focused) first = card;
            }
            var b = Btn(screen, " ", new Vector2(0.5f, 0), new Vector2(0, 92), new Vector2(440, 108), Orange, OrangeEdge, Color.white, Choose, 50); chooseText = b.GetComponentInChildren<TextMeshProUGUI>(); chooseFace = b.transform.Find("Face").GetComponent<Image>(); chooseEdge = b.transform.Find("Edge").GetComponent<Image>();
            Btn(screen, Loc.T("back"), new Vector2(Side, 0), new Vector2(190 * Dir, 92), new Vector2(260, 88), Teal, TealEdge, Color.white, GoBack, 40, "ui_back"); RefreshCharacters(); PlaceCards(); return first;
        }

        void Choose()
        {
            int i = game.Stage.Focused; var c = Character.All[i]; if (SaveData.I.character == c.id && game.cat.Id == c.id && hintHold > 0) return; if (game.Stage.Visual(i).Busy) return;
            game.SetCharacter(c.id); game.Stage.Choose(i); game.Meow("meow_happy", 0.7f); AudioHub.I.Play("perfect", 0.6f); hintHold = 3.5f; charHint.text = Loc.F("char_ok", Loc.Raw(c.name)); charHint.color = Gold; RefreshCharacters(); StartCoroutine(Pop(cards[i].badge.rectTransform, 0, null, 1));
        }

        void RefreshCharacters()
        {
            int f = game.Stage.Focused; for (int i = 0; i < cards.Count; i++) { bool on = i == f; cards[i].face.color = on ? Color.white : Sand; cards[i].plate.localScale = Vector3.one * (on ? 1.06f : 0.94f); cards[i].badge.gameObject.SetActive(cards[i].who.id == SaveData.I.character); }
            if (chooseText == null || f < 0) return; bool mine = Character.All[f].id == SaveData.I.character; chooseText.text = Loc.T(mine ? "chosen" : "choose"); chooseFace.color = mine ? Teal : Orange; chooseEdge.color = mine ? TealEdge : OrangeEdge;
        }

        /// <summary>Keeps the clickable areas and name plates on the 3D characters for every window shape.</summary>
        void PlaceCards()
        {
            if (cards.Count == 0 || game.Stage == null) return; var cam = game.cam.cam; Vector2 size = root.rect.size; for (int i = 0; i < cards.Count; i++) { Vector3 at = game.Stage.Spotlight(i), lo = cam.WorldToViewportPoint(at + new Vector3(0, -0.02f, 0.86f)), hi = cam.WorldToViewportPoint(at + new Vector3(0, 2.25f, 0)); float y0 = lo.y * size.y, y1 = hi.y * size.y; cards[i].area.anchoredPosition = new Vector2(lo.x * size.x, (y0 + y1) * 0.5f); cards[i].area.sizeDelta = new Vector2(560, y1 - y0); cards[i].plate.anchoredPosition = new Vector2(lo.x * size.x, Mathf.Max(y0 - 8, 296)); }
            if (hintHold > 0) { hintHold -= Time.deltaTime; if (hintHold <= 0) hintPad = !InputHub.UsingGamepad; } if (hintHold <= 0 && hintPad != InputHub.UsingGamepad) { hintPad = InputHub.UsingGamepad; charHint.text = Loc.T(hintPad ? "char_hint_pad" : "char_hint"); charHint.color = Color.white; }
        }

        Selectable Levels()
        {
            Shade(0.38f); Txt(screen, Loc.T("levels"), 96, Color.white, new Vector2(0.5f, 1), new Vector2(0, -70), new Vector2(1000, 130)).Outline(Ink, 0.22f); int n = LevelLibrary.All.Length; Selectable first = null; float w = 330, gap = 24, x0 = -(n - 1) * (w + gap) * 0.5f;
            for (int i = 0; i < n; i++)
            {
                var d = LevelLibrary.All[i]; var rec = SaveData.I.levels[i]; bool open = SaveData.I.Unlocked(d.number); int num = d.number; int col = Ar ? n - 1 - i : i;
                var b = Btn(screen, null, Mid, new Vector2(x0 + col * (w + gap), 10), new Vector2(w, 560), open ? Cream : H("D9CBD0"), open ? CreamEdge : H("B7A4AE"), Ink, () => game.Play(num)); b.interactable = open; var face = b.transform.Find("Face");
                var frame = Rect(face, "Preview", new Vector2(0.5f, 1), new Vector2(0, -16), new Vector2(w - 32, 224)); Img(frame, Round, open ? Color.white : H("8D7F8A"), false, 1.5f); frame.gameObject.AddComponent<Mask>(); var tex = i < GameAssets.I.levelPreviews.Length ? GameAssets.I.levelPreviews[i] : null;
                if (tex != null) { var pr = Fill(frame, "Picture"); var ri = pr.gameObject.AddComponent<RawImage>(); ri.texture = tex; ri.raycastTarget = false; float asp = (w - 32) / 224f / ((float)tex.width / tex.height); ri.uvRect = asp < 1 ? new Rect((1 - asp) * 0.5f, 0, asp, 1) : new Rect(0, (1 - 1 / asp) * 0.5f, 1, 1 / asp); ri.color = open ? Color.white : new Color(0.45f, 0.42f, 0.5f); }
                var badge = Rect(face, "Number", new Vector2(Ar ? 1 : 0, 1), new Vector2(Ar ? 6 : -6, 10), new Vector2(78, 78)); Img(badge, Circle, open ? Orange : H("8D7F8A")); Txt(badge, d.number.ToString(), 50, Color.white, Mid, new Vector2(0, 2), new Vector2(70, 70));
                Txt(face, Loc.LevelName(d), 40, Ink, new Vector2(0.5f, 1), new Vector2(0, -252), new Vector2(w - 36, 56));
                if (open)
                {
                    for (int k = 0; k < 3; k++) { var p = Rect(face, "Paw", new Vector2(0.5f, 1), new Vector2((k - 1) * 76, -346), new Vector2(60, 60), Mid); Img(p, Icon("paw"), k < rec.paws ? Orange : CreamEdge); }
                    for (int k = 0; k < 3; k++) { var p = Rect(face, "Fish", new Vector2(0.5f, 1), new Vector2((k - 1) * 56, -412), new Vector2(46, 46), Mid); Img(p, Icon("fish"), k < rec.fish ? H("F2A81D") : CreamEdge); }
                    Txt(face, rec.done ? Loc.Fix(Loc.Raw("best") + "  " + Loc.Clock(rec.bestTime)) : Loc.T("notplayed"), 28, InkSoft, new Vector2(0.5f, 0), new Vector2(0, 30), new Vector2(w - 40, 44), TextAlignmentOptions.Center, false);
                }
                else { var l = Rect(face, "Lock", new Vector2(0.5f, 1), new Vector2(0, -362), new Vector2(84, 84), Mid); Img(l, Icon("lock"), H("8D7F8A")); Txt(face, Loc.T("locked"), 25, H("6F5F6B"), new Vector2(0.5f, 0), new Vector2(0, 46), new Vector2(w - 40, 60), TextAlignmentOptions.Center, false); }
                if (open && (first == null || d.number == SaveData.I.lastLevel)) first = b;
            }
            Btn(screen, Loc.T("back"), new Vector2(0.5f, 0), new Vector2(0, 100), new Vector2(300, 90), Teal, TealEdge, Color.white, GoBack, 42, "ui_back"); return first;
        }

        Selectable Settings()
        {
            Shade(0.45f); var s = SaveData.I; var card = Panel(screen, "Card", Mid, new Vector2(0, 14), new Vector2(1560, 860), Cream).transform; Txt(card, Loc.T("settings"), 72, Ink, new Vector2(0.5f, 1), new Vector2(0, -22), new Vector2(900, 92)); float w = 700;
            RectTransform Col(int i) => Rect(card, "Column", new Vector2(0.5f, 1), new Vector2((Ar ? -1 : 1) * (i == 0 ? -376 : 376), -118), new Vector2(w, 700)); void Head(Transform c, string k, float y) { Txt(c, Loc.T(k), 40, OrangeEdge, new Vector2(Ar ? 1 : 0, 1), new Vector2(Ar ? -14 : 14, y), new Vector2(500, 54), Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left); }
            string[] yn = { Loc.T("off"), Loc.T("on") }; void Ap() => game.ApplySettings(); int B(bool b) => b ? 1 : 0; var a = Col(0); var b2 = Col(1); float r = 64;
            Head(a, "s_audio", 0); var first = SliderRow(a, Loc.T("s_master"), -54, w, 0, 1, s.master, v => s.master = v); SliderRow(a, Loc.T("s_music"), -54 - r, w, 0, 1, s.music, v => s.music = v); SliderRow(a, Loc.T("s_sfx"), -54 - r * 2, w, 0, 1, s.sfx, v => { s.sfx = v; AudioHub.I.Play("boing1", 0.6f); });
            Head(a, "s_video", -262); ChoiceRow(a, Loc.T("s_quality"), -316, w, new[] { Loc.T("q0"), Loc.T("q1"), Loc.T("q2") }, s.quality, v => { s.quality = v; Ap(); }); ChoiceRow(a, Loc.T("s_full"), -316 - r, w, yn, B(s.fullscreen), v => { s.fullscreen = v == 1; Ap(); }); ChoiceRow(a, Loc.T("s_vsync"), -316 - r * 2, w, yn, B(s.vsync), v => { s.vsync = v == 1; Ap(); });
            int[] caps = { 0, 30, 60, 120, 144 }; ChoiceRow(a, Loc.T("s_fps"), -316 - r * 3, w, new[] { Loc.T("nolimit"), "30", "60", "120", "144" }, Mathf.Max(0, Array.IndexOf(caps, s.fpsCap)), v => { s.fpsCap = caps[v]; Ap(); }); ChoiceRow(a, Loc.T("s_post"), -316 - r * 4, w, yn, B(s.post), v => { s.post = v == 1; Ap(); });
            Head(b2, "s_game", 0); SliderRow(b2, Loc.T("s_sens"), -54, w, 0.3f, 2.5f, s.sensitivity, v => { s.sensitivity = v; Ap(); }); ChoiceRow(b2, Loc.T("s_invert"), -54 - r, w, yn, B(s.invertY), v => { s.invertY = v == 1; Ap(); }); ChoiceRow(b2, Loc.T("s_auto"), -54 - r * 2, w, yn, B(s.autoCamera), v => { s.autoCamera = v == 1; Ap(); }); ChoiceRow(b2, Loc.T("s_guide"), -54 - r * 3, w, yn, B(s.landingGuide), v => s.landingGuide = v == 1); ChoiceRow(b2, Loc.T("s_shake"), -54 - r * 4, w, yn, B(s.shake), v => { s.shake = v == 1; Ap(); }); ChoiceRow(b2, Loc.T("s_unlock"), -54 - r * 5, w, yn, B(s.unlockAll), v => s.unlockAll = v == 1);
            ChoiceRow(b2, Loc.Fix("Language / اللغة"), -54 - r * 6, w, new[] { "English", Loc.Fix("العربية") }, Ar ? 1 : 0, v => { s.language = v == 1 ? "ar" : "en"; game.PlaceMenuCamera(); Show(Screens.Settings); });
            Btn(card, Loc.T("back"), new Vector2(0.5f, 0), new Vector2((Ar ? -1 : 1) * 376, 86), new Vector2(320, 92), Teal, TealEdge, Color.white, GoBack, 42, "ui_back"); return first;
        }

        Selectable Controls()
        {
            Shade(0.45f); var card = Panel(screen, "Card", Mid, new Vector2(0, 14), new Vector2(1440, 850), Cream).transform; Txt(card, Loc.T("controls"), 72, Ink, new Vector2(0.5f, 1), new Vector2(0, -22), new Vector2(900, 92)); float sx = Ar ? -1 : 1;
            Txt(card, Loc.T("c_key"), 36, OrangeEdge, new Vector2(0.5f, 1), new Vector2(110 * sx, -120), new Vector2(360, 50), TextAlignmentOptions.Center, true, new Vector2(0.5f, 1)); Txt(card, Loc.T("c_pad"), 36, OrangeEdge, new Vector2(0.5f, 1), new Vector2(500 * sx, -120), new Vector2(360, 50), TextAlignmentOptions.Center, true, new Vector2(0.5f, 1));
            (string t, string[] k, string[] g)[] rows = kartControls ? new (string t, string[] k, string[] g)[] { ("kc_gas", new[] { "W", "S" }, new[] { "RT", "LT" }), ("kc_steer", new[] { "A", "D" }, new[] { "k_lstick" }), ("kc_drift", new[] { "k_space" }, new[] { "RB", "LB" }), ("kc_item", new[] { "E", "Ctrl" }, new[] { "X" }), ("kc_back", new[] { "Q" }, new[] { "Y" }), ("kc_reset", new[] { "R" }, new[] { "View" }), ("c_pause", new[] { "Esc" }, new[] { "Menu" }) } : new (string t, string[] k, string[] g)[] { ("c_move", new[] { "W", "A", "S", "D" }, new[] { "k_lstick" }), ("c_jump", new[] { "k_space" }, new[] { "A", "RT" }), ("c_perfect", new[] { "k_space" }, new[] { "A", "RT" }), ("c_brake", new[] { "Shift" }, new[] { "B", "LT" }), ("c_look", new[] { "k_mouse" }, new[] { "k_rstick" }), ("c_restart", new[] { "R" }, new[] { "View" }), ("c_pause", new[] { "Esc" }, new[] { "Menu" }) };
            for (int i = 0; i < rows.Length; i++)
            {
                float y = -186 - i * 74; if (i % 2 == 0) { var bg = Rect(card, "Stripe", new Vector2(0.5f, 1), new Vector2(0, y), new Vector2(1370, 70)); Img(bg, Round, Sand, false, 1.4f); }
                Txt(card, Loc.T(rows[i].t), 32, Ink, new Vector2(0.5f, 1), new Vector2(-660 * sx, y - 35), new Vector2(570, 60), Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left, false, new Vector2(Ar ? 1 : 0, 0.5f)); Keys(card, rows[i].k, new Vector2(0.5f, 1), new Vector2(110 * sx, y - 35), 52); Keys(card, rows[i].g, new Vector2(0.5f, 1), new Vector2(500 * sx, y - 35), 52);
            }
            Btn(card, Loc.T(kartControls ? "kc_pogo" : "kc_kart"), new Vector2(0.5f, 0), new Vector2(200 * sx, 72), new Vector2(380, 92), Sand, CreamEdge, Ink, () => { kartControls = !kartControls; Show(Screens.Controls); }, 38);
            return Btn(card, Loc.T("back"), new Vector2(0.5f, 0), new Vector2(-200 * sx, 72), new Vector2(320, 92), Teal, TealEdge, Color.white, GoBack, 42, "ui_back");
        }

        /// <summary>Row of key caps centred on pos.</summary>
        static float Keys(Transform p, string[] keys, Vector2 anchor, Vector2 pos, float h)
        {
            float W(string k) { string s = Loc.T(k); return Mathf.Max(h, s.Length * h * 0.27f + h * 0.5f); } float total = -8; foreach (var k in keys) total += W(k) + 8; float x = pos.x - total * 0.5f;
            foreach (var k in keys) { float w = W(k); var r = Rect(p, "Key", anchor, new Vector2(x + w * 0.5f, pos.y), new Vector2(w, h), new Vector2(0.5f, 0.5f)); Img(r, Round, InkSoft, false, 2f); var f = Fill(r, "Cap"); f.offsetMin = new Vector2(3, 8); f.offsetMax = new Vector2(-3, -3); Img(f, Round, Color.white, false, 2.2f); Txt(f, Loc.T(k), h * 0.5f, Ink, Vector2.one * 0.5f, Vector2.zero, new Vector2(w - 12, h), TextAlignmentOptions.Center, false); x += w + 8; } return total;
        }

        Selectable Pause()
        {
            Shade(0.42f); var al = Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left; Txt(screen, Loc.T("paused"), 128, Color.white, new Vector2(Side, 0.5f), new Vector2(120 * Dir, 340), new Vector2(900, 170), al).Outline(Ink, 0.22f);
            if (game.race != null) return Column(350, 230, 460, (Loc.T("resume"), true, () => game.Resume()), (Loc.T("kreset"), false, () => { game.Resume(); game.race.ResetMe(); }), (Loc.T("kagain"), false, () => game.PlayKart(game.race.Track)), (Loc.T("settings"), false, () => Show(Screens.Settings)), (Loc.T("controls"), false, () => Show(Screens.Controls)), (Loc.T("menu"), false, () => game.ToMenu()));
            return Column(350, 230, 460, (Loc.T("resume"), true, () => game.Resume()), (Loc.T("checkpoint_restart"), false, () => { game.Resume(); game.ToCheckpoint(); }), (Loc.T("restart"), false, () => game.Play(game.level.def.number)), (Loc.T("settings"), false, () => Show(Screens.Settings)), (Loc.T("controls"), false, () => Show(Screens.Controls)), (Loc.T("menu"), false, () => game.ToMenu()));
        }

        public struct ResultInfo { public LevelDef def; public float time, best; public int fish, falls, paws; public bool record; }
        public ResultInfo result;
        Selectable Result()
        {
            var R = result; bool last = R.def.number == LevelLibrary.All.Length; var card = Panel(screen, "Card", new Vector2(1 - Side, 0.5f), new Vector2(-110 * Dir, 0), new Vector2(640, 860), Cream).transform; var c = new Vector2(0.5f, 1);
            Txt(card, Loc.T(last ? "victory_all" : "victory"), 60, OrangeEdge, c, new Vector2(0, -26), new Vector2(580, 84)); Txt(card, Loc.LevelName(R.def), 34, InkSoft, c, new Vector2(0, -108), new Vector2(560, 48), TextAlignmentOptions.Center, false);
            for (int k = 0; k < 3; k++) { var p = Rect(card, "Paw", c, new Vector2((k - 1) * 150, -236 + (k == 1 ? 16 : 0)), new Vector2(128, 128), Mid); Img(p, Icon("paw"), CreamEdge); if (k < R.paws) { var q = Rect(p, "On", Mid, Vector2.zero, new Vector2(128, 128)); Img(q, Icon("paw"), Orange); StartCoroutine(Pop(q, 0.35f + k * 0.28f, "fish", 1 + k * 0.12f)); } }
            void Line(string k, string v, float y, Color col) { var r = Rect(card, "Line", c, new Vector2(0, y), new Vector2(540, 58)); Txt(r, Loc.T(k), 34, Ink, new Vector2(Side, 0.5f), Vector2.zero, new Vector2(330, 56), Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left, false); Txt(r, v, 42, col, new Vector2(1 - Side, 0.5f), Vector2.zero, new Vector2(240, 58), Ar ? TextAlignmentOptions.Left : TextAlignmentOptions.Right); }
            Line("time", Loc.Clock(R.time), -326, Ink); if (R.record) Line("newbest", Loc.Clock(R.best), -386, TealEdge); else Line("best", Loc.Clock(R.best), -386, InkSoft); Line("fish", R.fish + " / 3", -446, H("D98A10")); Line("falls", R.falls.ToString(), -506, Ink);
            if (R.paws < 3) Txt(card, Loc.F("nextpaw", Loc.Clock(R.paws == 1 ? R.def.silverTime : R.def.goldTime)), 28, InkSoft, c, new Vector2(0, -566), new Vector2(560, 42), TextAlignmentOptions.Center, false);
            Selectable f; var a = new Vector2(0.5f, 0); if (!last) { f = Btn(card, Loc.T("next"), a, new Vector2(0, 186), new Vector2(520, 106), Orange, OrangeEdge, Color.white, () => game.Play(R.def.number + 1), 50); } else f = Btn(card, Loc.T("menu"), a, new Vector2(0, 186), new Vector2(520, 106), Orange, OrangeEdge, Color.white, () => game.ToMenu(), 50);
            Btn(card, Loc.T("replay"), a, new Vector2(-136 * (Ar ? -1 : 1), 74), new Vector2(252, 88), Sand, CreamEdge, Ink, () => game.Play(R.def.number), 32); Btn(card, Loc.T("levels"), a, new Vector2(136 * (Ar ? -1 : 1), 74), new Vector2(252, 88), Sand, CreamEdge, Ink, () => { game.ToMenu(); Show(Screens.Levels); }, 32); return f;
        }
        IEnumerator Pop(RectTransform r, float delay, string sound, float pitch) { r.localScale = Vector3.zero; yield return new WaitForSecondsRealtime(delay); if (sound != null) AudioHub.I.Play(sound, 0.8f, pitch, 0); for (float t = 0; t < 1; t += Time.unscaledDeltaTime * 3.2f) { if (r == null) yield break; float k = 1 - t; r.localScale = Vector3.one * (1 - k * k * k * Mathf.Cos(t * 9)); yield return null; } if (r != null) r.localScale = Vector3.one; }

        // ------------------------------------------------------------------------------------------------ HUD
        public void BuildHud(Level l)
        {
            Clear(hud); fishIcons.Clear(); pips.Clear(); clock = null; if (l == null) return; float side = Ar ? 1 : 0, d = Ar ? -1 : 1;
            var card = Rect(hud, "Clock", new Vector2(side, 1), new Vector2(36 * d, -30), new Vector2(236, 76)); Img(card, Round, new Color(0.26f, 0.16f, 0.23f, 0.62f), false, 1.2f); clock = Txt(card, "0:00.00", 44, Color.white, Mid, new Vector2(0, 1), new Vector2(200, 66));
            for (int i = 0; i < l.fish.Count; i++) { var r = Rect(hud, "Fish", new Vector2(side, 1), new Vector2((312 + i * 66) * d, -68), new Vector2(58, 58), Mid); var im = Img(r, Icon("fish"), new Color(0.26f, 0.16f, 0.23f, 0.42f)); r.localScale = new Vector3(d, 1, 1); fishIcons.Add(im); }
            var track = Rect(hud, "Track", new Vector2(0.5f, 1), new Vector2(0, -60), new Vector2(520, 16), Mid); Img(track, Round, new Color(0.26f, 0.16f, 0.23f, 0.5f), false, 4); var fl = Rect(track, "Fill", new Vector2(side, 0.5f), Vector2.zero, new Vector2(0, 16)); runnerFill = Img(fl, Round, Gold, false, 4);
            for (int i = 1; i < l.path.Count; i++) if (l.path[i].checkpoint || l.path[i].goal) { var r = Rect(track, "Pip", new Vector2(side, 0.5f), new Vector2(520f * i / (l.path.Count - 1) * d, l.path[i].goal ? 4 : 12), new Vector2(l.path[i].goal ? 50 : 38, l.path[i].goal ? 50 : 38), Mid); var im = Img(r, Icon(l.path[i].goal ? "bell" : "flag"), Color.white); pips.Add(im); r.name = i.ToString(); }
            runner = Rect(track, "Runner", new Vector2(side, 0.5f), Vector2.zero, new Vector2(46, 46), Mid); Img(runner, Circle, Color.white); var pw = Rect(runner, "Paw", Mid, Vector2.zero, new Vector2(34, 34)); Img(pw, Icon("paw"), Orange); runnerX = 0;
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
        Image tipFill; RectTransform tipRoot; string tipKey; bool tipPad, tipAr; float tipIn; string[] tipKeysK, tipKeysG;
        public void Tip(string key, string[] keys, string[] pad)
        {
            tipKey = key; tipKeysK = keys; tipKeysG = pad; Clear(tips); tipFill = null; tipRoot = null; if (key == null) return; tipPad = InputHub.UsingGamepad; tipAr = Ar; string text = Loc.T(key); int lines = text.Split('\n').Length; var ks = tipPad ? pad : keys; bool hasKeys = ks != null && ks.Length > 0;
            int longest = 0; foreach (var l in text.Split('\n')) longest = Mathf.Max(longest, l.Length); float tw = Mathf.Clamp(longest * 17f, 380, 960), kw = hasKeys ? 290 : 0, h = 86 + lines * 34; float w = tw + kw + 80;
            var card = Panel(tips, "Tip", new Vector2(0.5f, 0), new Vector2(0, 60), new Vector2(w, h), Cream).rectTransform; tipRoot = card; tipIn = 0; float s = Ar ? -1 : 1; if (hasKeys) Keys(card, ks, Mid, new Vector2(-(w * 0.5f - 40 - kw * 0.5f) * s, 6), 58);
            var t = Txt(card, text, 34, Ink, Mid, new Vector2(kw * 0.5f * s, 6), new Vector2(tw, h - 24), hasKeys ? (Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left) : TextAlignmentOptions.Center, false); var f = Rect(card, "Progress", new Vector2(0.5f, 0), new Vector2(0, 18), new Vector2(0, 8)); tipFill = Img(f, Round, Teal, false, 6);
        }
        public void TipProgress(float k) { if (tipFill != null) tipFill.rectTransform.sizeDelta = new Vector2((tipRoot.sizeDelta.x - 70) * Mathf.Clamp01(k), 8); }

        // ---- fade -----------------------------------------------------------------------------------------------------
        public void Fade(float to, float seconds) { fadeTo = to; fadeSpeed = 1 / Mathf.Max(0.01f, seconds); }
        public void FadeNow(float a) { fadeA = fadeTo = a; fade.color = new Color(1, 0.97f, 0.91f, a); }
        public bool Faded => fadeA >= 0.999f; public bool InSight => fadeA < 0.4f;

        void Update()
        {
            float dt = Time.unscaledDeltaTime; fadeA = Mathf.MoveTowards(fadeA, fadeTo, dt * fadeSpeed); fade.color = new Color(1, 0.97f, 0.91f, fadeA * fadeA * (3 - 2 * fadeA)); if (group != null) { shown = Mathf.MoveTowards(shown, 1, dt * 5); group.alpha = shown; }
            if (Current == Screens.Characters) PlaceCards(); if (Current == Screens.KartDrivers) PlaceDrivers(); var l = game.level;
            if (l != null && clock != null)
            {
                clock.text = Loc.Clock(l.RunTime); float want = 520f * l.Progress / (l.path.Count - 1); runnerX = Mathf.Lerp(runnerX, want, dt * 7); float d = Ar ? -1 : 1; runner.anchoredPosition = new Vector2(runnerX * d, 0); runnerFill.rectTransform.sizeDelta = new Vector2(Mathf.Max(16, runnerX), 16);
                foreach (var p in pips) p.color = int.Parse(p.name) <= l.CheckpointIndex ? Orange : Color.white;
            }
            if (tipRoot != null) { tipIn = Mathf.MoveTowards(tipIn, 1, dt * 4); float e = 1 - Mathf.Pow(1 - tipIn, 3); tipRoot.anchoredPosition = new Vector2(0, Mathf.Lerp(-160, 60, e)); }
            if (tipKey != null && (tipPad != InputHub.UsingGamepad || tipAr != Ar)) Tip(tipKey, tipKeysK, tipKeysG);
            if (Current != Screens.None && EventSystem.current != null && EventSystem.current.currentSelectedGameObject == null && InputHub.Move.sqrMagnitude > 0.2f) { var s = screen.GetComponentInChildren<Selectable>(); if (s != null) s.Select(); }
        }
    }
}
