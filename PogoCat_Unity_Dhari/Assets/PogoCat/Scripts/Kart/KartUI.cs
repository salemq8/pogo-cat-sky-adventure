using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static PogoCat.UIKit;

namespace PogoCat
{
    /// <summary>Screens and HUD of the kart races.</summary>
    public partial class GameUI
    {
        public struct KartResultInfo { public int track, place; public float time, lap; public bool record; public List<(Kart kart, float time, bool real)> table; }
        public KartResultInfo kartResult; class DriverCard { public RectTransform area, plate; public Image face; } readonly List<DriverCard> drivers = new List<DriverCard>(); TextMeshProUGUI driverHint; bool kartControls; bool driverPad;
        static Color PlaceColor(int p) => p == 1 ? Gold : p == 2 ? H("C9D3E6") : p == 3 ? H("E59A5E") : H("B9A6B2");

        // ---- who drives ---------------------------------------------------------------------------------------------------------
        Selectable KartDrivers()
        {
            var st = game.OpenKartStage(); drivers.Clear(); Selectable first = null; int now = KartDriver.Index(GameRoot.KartDriverId); Txt(screen, Loc.T("kd_title"), 92, Color.white, new Vector2(0.5f, 1), new Vector2(0, -26), new Vector2(1200, 124)).Outline(Ink, 0.22f); driverHint = Txt(screen, "", 34, Color.white, new Vector2(0.5f, 1), new Vector2(0, -142), new Vector2(1200, 54)).Outline(Ink, 0.22f); driverPad = !InputHub.UsingGamepad;
            var order = new List<Selectable>(); for (int i = 0; i < KartDriver.All.Length; i++)
            {
                int k = i; var d = KartDriver.All[i]; var r = Rect(screen, "Driver " + d.id, Vector2.zero, Vector2.zero, new Vector2(400, 420), Mid); Img(r, null, new Color(1, 1, 1, 0), true); var card = r.gameObject.AddComponent<CharacterCard>(); card.transition = Selectable.Transition.None; card.focus = () => { st.Focus(k); RefreshDrivers(); }; card.choose = () => { st.Focus(k); PickDriver(); };
                var plate = Panel(screen, "Plate " + d.id, Vector2.zero, Vector2.zero, new Vector2(396, 236), Cream, Color.Lerp(d.ui, Ink, 0.25f), new Vector2(0.5f, 1)); plate.raycastTarget = false; Txt(plate.transform, Loc.T(d.name), 48, Ink, new Vector2(0.5f, 1), new Vector2(0, -6), new Vector2(370, 62)); Txt(plate.transform, Loc.T(d.about), 25, InkSoft, new Vector2(0.5f, 1), new Vector2(0, -64), new Vector2(370, 36), TextAlignmentOptions.Center, false);
                string[] ks = { "ks_speed", "ks_accel", "ks_turn" }; float sx = Ar ? -1 : 1; for (int b = 0; b < 3; b++) { float y = -120 - b * 34; Txt(plate.transform, Loc.T(ks[b]), 24, Ink, new Vector2(Ar ? 1 : 0, 1), new Vector2(20 * sx, y + 17), new Vector2(150, 34), Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left, false); for (int q = 0; q < 5; q++) { var pip = Rect(plate.transform, "Pip", new Vector2(Ar ? 1 : 0, 1), new Vector2((176 + q * 42) * sx, y), new Vector2(36, 15), new Vector2(Ar ? 1 : 0, 0.5f)); Img(pip, Round, q < d.bars[b] ? d.ui : Sand, false, 5); } }
                drivers.Add(new DriverCard { area = r, plate = plate.rectTransform, face = plate.transform.Find("Face").GetComponent<Image>() }); order.Add(card); if (i == now) first = card;
            }
            var go = Btn(screen, Loc.T("kd_go"), new Vector2(0.5f, 0), new Vector2(0, 84), new Vector2(420, 104), Orange, OrangeEdge, Color.white, PickDriver, 50); var bk = Btn(screen, Loc.T("back"), new Vector2(Side, 0), new Vector2(190 * Dir, 84), new Vector2(260, 88), Teal, TealEdge, Color.white, GoBack, 40, "ui_back");
            for (int i = 0; i < 4; i++) { var n = new Navigation { mode = Navigation.Mode.Explicit, selectOnDown = go }; Selectable a = i > 0 ? order[i - 1] : null, b = i < 3 ? order[i + 1] : null; n.selectOnLeft = Ar ? b : a; n.selectOnRight = Ar ? a : b; order[i].navigation = n; } go.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnUp = first, selectOnLeft = bk, selectOnRight = bk }; bk.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnUp = first, selectOnLeft = go, selectOnRight = go };
            st.Focus(now); RefreshDrivers(); PlaceDrivers(); return first;
        }
        void PickDriver() { SaveData.I.kartDriver = KartDriver.All[game.KartStage.Focused].id; SaveData.I.Save(); var d = KartDriver.Get(SaveData.I.kartDriver); AudioHub.I.Play(d.happy, 0.6f, d.voice); Show(Screens.KartTracks); }
        void RefreshDrivers() { for (int i = 0; i < drivers.Count; i++) { bool on = i == game.KartStage.Focused; drivers[i].face.color = on ? Color.white : Sand; drivers[i].plate.localScale = Vector3.one * (on ? 1.05f : 0.93f); } }
        void PlaceDrivers()
        {
            if (drivers.Count == 0 || game.KartStage == null) return; var c = game.cam.cam; Vector2 size = root.rect.size; for (int i = 0; i < drivers.Count; i++) { Vector3 v = c.WorldToViewportPoint(game.KartStage.Spot(i) + Vector3.up * 0.75f); float x = v.x * size.x; drivers[i].area.anchoredPosition = new Vector2(x, v.y * size.y); drivers[i].plate.anchoredPosition = new Vector2(x, 412); }
            if (driverPad != InputHub.UsingGamepad) { driverPad = InputHub.UsingGamepad; driverHint.text = Loc.T(driverPad ? "kd_hint_pad" : "kd_hint"); }
        }

        // ---- where to -----------------------------------------------------------------------------------------------------------
        static readonly Dictionary<int, Texture2D> maps = new Dictionary<int, Texture2D>();
        public struct MapFit { public Vector2 mid; public float scale; public Vector2 At(Vector3 p, float size) => new Vector2((p.x - mid.x) * scale, (p.z - mid.y) * scale) * size; } readonly Dictionary<int, KartTrack> mapTracks = new Dictionary<int, KartTrack>();
        public static MapFit Fit(KartTrack t) { Bounds b = new Bounds(t.C[0], Vector3.zero); foreach (var c in t.C) b.Encapsulate(c); return new MapFit { mid = new Vector2(b.center.x, b.center.z), scale = 0.86f / Mathf.Max(b.size.x, b.size.z) }; }
        /// <summary>Drawing of the road: cream line with a dark rim, transparent around it.</summary>
        static Texture2D Map(KartTrack t)
        {
            if (maps.TryGetValue(t.def.number, out var m) && m != null) return m; const int n = 256; var f = Fit(t); var pts = new Vector2[t.N]; for (int i = 0; i < t.N; i++) pts[i] = (f.At(t.C[i], 1) + Vector2.one * 0.5f) * n; var d = new float[n * n]; for (int i = 0; i < d.Length; i++) d[i] = 99;
            for (int i = 0; i < t.N; i++) { if (t.Hole[i]) continue; Vector2 a = pts[i], b = pts[t.I(i + 1)]; for (int y = Mathf.Max(0, (int)a.y - 12); y <= Mathf.Min(n - 1, (int)a.y + 12); y++) for (int x = Mathf.Max(0, (int)a.x - 12); x <= Mathf.Min(n - 1, (int)a.x + 12); x++) { Vector2 p = new Vector2(x + 0.5f, y + 0.5f), ab = b - a; float k = Mathf.Clamp01(Vector2.Dot(p - a, ab) / Mathf.Max(1e-4f, ab.sqrMagnitude)), q = (p - a - ab * k).magnitude; if (q < d[y * n + x]) d[y * n + x] = q; } }
            var px = new Color32[n * n]; Color inn = H("FFF7E8"), rim = H("43293B"); for (int i = 0; i < px.Length; i++) { Color c = Color.Lerp(inn, rim, Mathf.Clamp01(d[i] - 4.2f)); c.a = Mathf.Clamp01(8.6f - d[i]); px[i] = c; } m = new Texture2D(n, n, TextureFormat.RGBA32, true) { name = "Map", wrapMode = TextureWrapMode.Clamp }; m.SetPixels32(px); m.Apply(true, true); maps[t.def.number] = m; return m;
        }
        KartTrack MapTrack(int n) { if (!mapTracks.TryGetValue(n, out var t)) mapTracks[n] = t = new KartTrack(KartTrackDef.Get(n)); return t; }

        Selectable KartTracks()
        {
            game.OpenKartStage(); Shade(0.42f); Txt(screen, Loc.T("kt_title"), 96, Color.white, new Vector2(0.5f, 1), new Vector2(0, -34), new Vector2(1200, 130)).Outline(Ink, 0.22f); Selectable first = null; const float w = 460, gap = 44; int n = KartTrackDef.All.Length; float x0 = -(n - 1) * (w + gap) * 0.5f;
            for (int i = 0; i < n; i++)
            {
                var d = KartTrackDef.All[i]; var t = MapTrack(d.number); var rec = SaveData.I.karts[i]; int num = d.number, col = Ar ? n - 1 - i : i; var b = Btn(screen, null, Mid, new Vector2(x0 + col * (w + gap), 42), new Vector2(w, 640), Cream, CreamEdge, Ink, () => game.PlayKart(num)); var face = b.transform.Find("Face"); var th = Theme.Get(d.world);
                var frame = Rect(face, "Preview", new Vector2(0.5f, 1), new Vector2(0, -18), new Vector2(w - 36, 300)); Img(frame, Round, th.mid.gamma, false, 1.5f); frame.gameObject.AddComponent<Mask>(); var tex = GameAssets.I.kartPreviews != null && i < GameAssets.I.kartPreviews.Length ? GameAssets.I.kartPreviews[i] : null;
                if (tex != null) { var pr = Fill(frame, "Picture"); var ri = pr.gameObject.AddComponent<RawImage>(); ri.texture = tex; ri.raycastTarget = false; float asp = (w - 36) / 300f / ((float)tex.width / tex.height); ri.uvRect = asp < 1 ? new Rect((1 - asp) * 0.5f, 0, asp, 1) : new Rect(0, (1 - 1 / asp) * 0.5f, 1, 1 / asp); }
                var mp = Rect(frame, "Map", new Vector2(Ar ? 0 : 1, 0), new Vector2(Ar ? 6 : -6, 6), tex != null ? new Vector2(150, 150) : new Vector2(290, 290)); var mi = mp.gameObject.AddComponent<RawImage>(); mi.texture = Map(t); mi.raycastTarget = false;
                Txt(face, Loc.T(d.name), 50, Ink, new Vector2(0.5f, 1), new Vector2(0, -326), new Vector2(w - 30, 66)); Txt(face, Loc.F("kt_len", Mathf.RoundToInt(t.Length).ToString()), 30, InkSoft, new Vector2(0.5f, 1), new Vector2(0, -390), new Vector2(w - 40, 42), TextAlignmentOptions.Center, false);
                for (int k = 0; k < 3; k++) { var p = Rect(face, "Paw", new Vector2(0.5f, 1), new Vector2((k - 1) * 60, -464), new Vector2(48, 48), Mid); Img(p, Icon("paw"), k < d.stars ? Orange : CreamEdge); }
                if (rec.done) { var bd = Rect(face, "Place", new Vector2(Ar ? 1 : 0, 1), new Vector2(Ar ? 10 : -10, 12), new Vector2(104, 104)); Img(bd, Circle, PlaceColor(rec.place)); Txt(bd, rec.place.ToString(), 64, Ink, Mid, new Vector2(0, 2), new Vector2(100, 90)); } Txt(face, rec.done ? Loc.Fix(Loc.Raw("kt_best") + "  " + Loc.Clock(rec.bestTime)) : Loc.T("notplayed"), 32, rec.done ? TealEdge : InkSoft, new Vector2(0.5f, 0), new Vector2(0, 44), new Vector2(w - 40, 48), TextAlignmentOptions.Center, false); if (first == null || d.number == SaveData.I.lastTrack) first = b;
            }
            var row = Panel(screen, "Rivals", new Vector2(0.5f, 0), new Vector2(0, 50), new Vector2(800, 100), Cream); ChoiceRow(row.transform, Loc.T("kdiff"), -12, 760, new[] { Loc.T("kdiff0"), Loc.T("kdiff1"), Loc.T("kdiff2") }, SaveData.I.kartLevel, v => { SaveData.I.kartLevel = v; SaveData.I.Save(); }); Btn(screen, Loc.T("back"), new Vector2(Side, 0), new Vector2(190 * Dir, 98), new Vector2(260, 88), Teal, TealEdge, Color.white, GoBack, 40, "ui_back"); return first;
        }

        // ---- after the race -----------------------------------------------------------------------------------------------------
        Selectable KartResult()
        {
            var R = kartResult; var c = new Vector2(0.5f, 1); var card = Panel(screen, "Card", new Vector2(1 - Side, 0.5f), new Vector2(-90 * Dir, 0), new Vector2(720, 930), Cream).transform; Txt(card, R.place == 1 ? Loc.T("kwin") : Loc.F("kplace", Loc.Raw("pos" + R.place)), 62, OrangeEdge, c, new Vector2(0, -22), new Vector2(680, 88)); Txt(card, Loc.T(KartTrackDef.Get(R.track).name), 34, InkSoft, c, new Vector2(0, -106), new Vector2(640, 46), TextAlignmentOptions.Center, false);
            for (int i = 0; i < R.table.Count; i++)
            {
                var e = R.table[i]; bool mine = e.kart.human; var row = Rect(card, "Row", c, new Vector2(0, -166 - i * 92), new Vector2(656, 82)); Img(row, Round, mine ? H("FFE1A8") : Sand, false, 1.4f); var bd = Rect(row, "Badge", new Vector2(Side, 0.5f), new Vector2(46 * Dir, 0), new Vector2(64, 64), Mid); Img(bd, Circle, PlaceColor(i + 1)); Txt(bd, (i + 1).ToString(), 42, Ink, Mid, new Vector2(0, 1), new Vector2(60, 60));
                var dot = Rect(row, "Colour", new Vector2(Side, 0.5f), new Vector2(104 * Dir, 0), new Vector2(26, 26), Mid); Img(dot, Circle, e.kart.who.ui); Txt(row, Loc.T(e.kart.who.name), 42, Ink, new Vector2(Side, 0.5f), new Vector2(132 * Dir, 0), new Vector2(290, 66), Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left); Txt(row, Loc.Clock(e.time), 40, mine ? OrangeEdge : InkSoft, new Vector2(1 - Side, 0.5f), new Vector2(-22 * Dir, 0), new Vector2(210, 66), Ar ? TextAlignmentOptions.Left : TextAlignmentOptions.Right); StartCoroutine(Pop(row, 0.12f * i, i == 0 ? "ui_move" : null, 1));
            }
            Txt(card, Loc.Fix(Loc.Raw("kbestlap") + "  " + Loc.Clock(R.lap)), 34, InkSoft, c, new Vector2(0, -540), new Vector2(640, 46), TextAlignmentOptions.Center, false); if (R.record) Txt(card, Loc.T("newbest"), 40, TealEdge, c, new Vector2(0, -584), new Vector2(640, 52));
            var a = new Vector2(0.5f, 0); var f = Btn(card, Loc.T("kagain"), a, new Vector2(0, 224), new Vector2(600, 104), Orange, OrangeEdge, Color.white, () => game.PlayKart(R.track), 50); float sx = Ar ? -1 : 1; Btn(card, Loc.T("ktracks"), a, new Vector2(-154 * sx, 124), new Vector2(292, 82), Sand, CreamEdge, Ink, () => { game.ToMenu(); Show(Screens.KartTracks); }, 34); Btn(card, Loc.T("kdriver"), a, new Vector2(154 * sx, 124), new Vector2(292, 82), Sand, CreamEdge, Ink, () => { game.ToMenu(); Show(Screens.KartDrivers); }, 34); Btn(card, Loc.T("menu"), a, new Vector2(0, 40), new Vector2(292, 72), Sand, CreamEdge, Ink, () => game.ToMenu(), 32); return f;
        }

        // ---- during the race ------------------------------------------------------------------------------------------------------
        TextMeshProUGUI kLap, kTime, kPlace, kFish; Image kItem, kItemBack; RectTransform kMap, kPlaceBox, kItemBox; readonly List<RectTransform> kDots = new List<RectTransform>(); MapFit kFit; int shownPlace, shownLap; KartItem shownItem; float rollPic; int rollAt; static readonly string[] itemIcon = { null, "tuna", "yarn", "bubble" }; static readonly Color[] itemColor = { Color.white, new Color(0.21f, 0.71f, 0.76f), new Color(0.56f, 0.42f, 0.88f), new Color(0.40f, 0.76f, 0.96f) }; Vector2 mapSize = new Vector2(290, 290);
        public string PlaceShown => kPlace != null ? kPlace.text : ""; public Rect MapRect => kMap != null ? kMap.rect : default;

        public void BuildKartHud(KartRace r)
        {
            Clear(hud); fishIcons.Clear(); pips.Clear(); clock = null; kDots.Clear(); shownPlace = shownLap = -1; shownItem = (KartItem)(-1); var dark = new Color(0.26f, 0.16f, 0.23f, 0.62f); float side = Side, d = Dir;
            var card = Rect(hud, "Lap card", new Vector2(side, 1), new Vector2(36 * d, -30), new Vector2(300, 134)); Img(card, Round, dark, false, 1.2f); kLap = Txt(card, "", 46, Gold, Mid, new Vector2(0, 28), new Vector2(280, 60)); kTime = Txt(card, "0:00.00", 44, Color.white, Mid, new Vector2(0, -30), new Vector2(280, 60));
            var fc = Rect(hud, "Fish card", new Vector2(side, 1), new Vector2(36 * d, -176), new Vector2(170, 70)); Img(fc, Round, dark, false, 1.2f); var fi = Rect(fc, "Fish", new Vector2(side, 0.5f), new Vector2(46 * d, 0), new Vector2(56, 56), Mid); Img(fi, Icon("fish"), Gold); fi.localScale = new Vector3(d, 1, 1); kFish = Txt(fc, "0", 44, Color.white, Mid, new Vector2(28 * d, 1), new Vector2(90, 60));
            kItemBox = Rect(hud, "Item", new Vector2(0.5f, 1), new Vector2(0, -28), new Vector2(148, 148), new Vector2(0.5f, 1)); Img(kItemBox, Round, Cream, false, 0.9f); var inn = Fill(kItemBox, "Inner"); inn.offsetMin = Vector2.one * 9; inn.offsetMax = Vector2.one * -9; kItemBack = Img(inn, Round, dark, false, 1); var pic = Rect(kItemBox, "Picture", Mid, Vector2.zero, new Vector2(100, 100), Mid); kItem = Img(pic, Icon("tuna"), Color.white);
            kMap = Rect(hud, "Map", new Vector2(1 - side, 1), new Vector2(-34 * d, -30), mapSize); var ri = kMap.gameObject.AddComponent<RawImage>(); ri.texture = Map(r.world.track); ri.raycastTarget = false; ri.color = new Color(1, 1, 1, 0.92f); kFit = Fit(r.world.track);
            { var ln = Rect(kMap, "Line", Mid, kFit.At(r.world.track.C[0], mapSize.x), new Vector2(24, 6), Mid); Img(ln, null, Pink); } for (int pass = 0; pass < 2; pass++) foreach (var k in r.world.karts) if (k.human == (pass == 1)) { float s = k.human ? 34 : 25; var dot = Rect(kMap, "Dot " + k.id, Mid, Vector2.zero, new Vector2(s, s), Mid); Img(dot, Circle, k.human ? Color.white : Ink); var q = Fill(dot, "In"); q.offsetMin = Vector2.one * 4; q.offsetMax = Vector2.one * -4; Img(q, Circle, k.who.ui); kDots.Add(dot); }
            kPlaceBox = Rect(hud, "Place", new Vector2(1 - side, 0), new Vector2(-48 * d, 26), new Vector2(460, 170)); kPlace = Txt(kPlaceBox, "", 136, Gold, new Vector2(1 - side, 0.5f), Vector2.zero, new Vector2(460, 170), Ar ? TextAlignmentOptions.Left : TextAlignmentOptions.Right).Outline(Ink, 0.24f); shownFish = -1;
        }
        int shownFish; public void KartFish(int n) { if (kFish != null) StartCoroutine(Pop(kFish.rectTransform, 0, null, 1)); }
        public void KartCount(string s) { Toast(s, s.Length == 1 ? Color.white : Gold, 0.9f, 170, 210); }

        float clockWait;
        public void KartHud(KartRace r, float dt)
        {
            if (kLap == null || r == null) return; var w = r.world; var k = r.me; clockWait -= dt; if (clockWait <= 0 || k.Finished) { clockWait = 0.05f; kTime.text = Loc.Clock(k.Finished ? k.finishTime : w.clock); } if (shownLap != k.lap) { shownLap = k.lap; kLap.text = Loc.Fix(Loc.Raw("klap") + $" {k.lap}/{w.laps}"); } if (shownFish != k.fish) { shownFish = k.fish; kFish.text = k.fish.ToString(); }
            if (shownPlace != k.place) { shownPlace = k.place; kPlace.text = Loc.T("pos" + k.place); kPlace.color = PlaceColor(k.place); StartCoroutine(Pop(kPlaceBox, 0, null, 1)); } int i = 0; for (int pass = 0; pass < 2; pass++) foreach (var q in w.karts) if (q.human == (pass == 1)) kDots[i++].anchoredPosition = kFit.At(q.pos, mapSize.x);
            KartItem it = k.item; if (k.rolling != KartItem.None) { rollPic -= dt; if (rollPic <= 0) { rollPic = 0.075f; rollAt = rollAt % 3 + 1; AudioHub.I.Play("kart_roll", 0.35f, 0.9f + rollAt * 0.1f, 0); } it = (KartItem)rollAt; } if (it != shownItem) { bool pop = k.rolling == KartItem.None && it != KartItem.None; shownItem = it; kItem.enabled = it != KartItem.None; if (kItem.enabled) { kItem.sprite = Icon(itemIcon[(int)it]); kItem.color = itemColor[(int)it]; } kItemBack.color = it != KartItem.None ? new Color(1, 0.98f, 0.93f, 1) : new Color(0.26f, 0.16f, 0.23f, 0.62f); if (pop) StartCoroutine(Pop(kItemBox, 0, null, 1)); }
        }
    }
}
