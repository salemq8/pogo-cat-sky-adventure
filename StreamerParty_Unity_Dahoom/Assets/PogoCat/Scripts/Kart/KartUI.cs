using System.Collections;
using System.Collections.Generic;
using System.Linq;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static PogoCat.UIKit;

namespace PogoCat
{
    /// <summary>Screens of the kart races: ways to play, driver, track, results, cup standings.</summary>
    public partial class GameUI
    {
        public struct KartResultInfo { public int track, place; public float time, lap; public bool record; public List<(Kart kart, float time, bool real)> table; public KartRules rules; public float before; public int fish; public KartDriver who; }
        public KartResultInfo kartResult; class DriverCard { public RectTransform area, plate; public Image face, rim; } readonly List<DriverCard> drivers = new List<DriverCard>(); bool driverPad; /// <summary>The cup that was picked, or null for a single race of SaveData.kartMode.</summary>
        string pickCup;
        static Color PlaceColor(int p) => p == 1 ? Gold : p == 2 ? H("D5DEF0") : p == 3 ? H("EE9F62") : H("8E7BC0");
        static readonly string[] itemFiles = { null, "tuna", "yarn", "bubble", "dates", "karak", "falcon", "magnet", "horn", "dust", "pogo" }; static readonly Color[] itemColors = { Color.white, H("35B5C2"), H("9A6BE0"), H("58C8FF"), H("C8752E"), H("E8A35A"), H("D9B07A"), H("FF4D5E"), H("FFC23D"), H("E7C27C"), H("5FD66B") };
        public static string ItemFile(KartItem i) => itemFiles[(int)i]; public static Color ItemColor(KartItem i) => itemColors[(int)i];
        static Texture2D TrackPic(int n) { var l = GameAssets.I.kartPreviews; return l != null && n - 1 < l.Length ? l[n - 1] : null; }

        // ---- what to play -------------------------------------------------------------------------------------------------------
        Selectable KartModes()
        {
            Veil(0.74f); Header(Loc.T("karts"), "car", Pink, Loc.T("km_sub")); Selectable first = null; var S = SaveData.I; void Head(string k, string icon, float y) { Img(Rect(screen, "Icon", Mid, new Vector2(-826 * Dir, y), new Vector2(40, 40), Mid), Icon(icon), Gold); Txt(screen, Loc.T(k), 38, Gold, Mid, new Vector2(-790 * Dir, y), new Vector2(700, 52), Near, true, new Vector2(Side, 0.5f)); }
            Head("km_cups", "cup", 366); float w = 552, gap = 20; for (int i = 0; i < KartCupDef.All.Length; i++)
            {
                var c = KartCupDef.All[i]; int best = S.cups[i]; var edge = Color.Lerp(c.colour, Deep, 0.55f).A(1); var b = Btn(screen, null, Mid, new Vector2((i - 1) * (w + gap) * Dir, 198), new Vector2(w, 272), Color.Lerp(c.colour, Night, 0.42f), edge, Color.white, () => { pickCup = c.id; Show(Screens.KartDrivers); }); b.In(0, 90, 0.05f * i); var face = b.transform.Find("Face"); if (first == null) first = b;
                var ph = Photo(face, TrackPic(c.tracks[c.tracks.Length > 4 ? 1 : 0]), Mid, Vector2.zero, new Vector2(w - 10, 253), 1.15f); for (int q = 0; q < 2; q++) Img(Fill(ph.transform.parent, "Tint"), null, Color.Lerp(c.colour, Deep, 0.5f)).Grad(Color.white.A(Ar ? 1 : 0.05f), Color.white.A(Ar ? 0.05f : 1), true);
                Txt(face, Loc.T(c.name), 52, Color.white, new Vector2(Side, 1), new Vector2(30 * Dir, -22), new Vector2(360, 66), Near).Outline(Deep, 0.16f); Txt(face, Loc.F("km_races", c.tracks.Length.ToString()), 28, Cream, new Vector2(Side, 1), new Vector2(32 * Dir, -90), new Vector2(340, 40), Near, false); Img(Rect(face, "Cup", new Vector2(1 - Side, 0.5f), new Vector2(-92 * Dir, 14), new Vector2(150, 150), Mid), Icon("cup"), best > 0 ? PlaceColor(best) : Deep.A(0.62f)).Grad(new Color(1.15f, 1.15f, 1.1f, 1), new Color(0.78f, 0.7f, 0.72f, 1));
                for (int k = 0; k < c.tracks.Length; k++) { float mw = c.tracks.Length > 4 ? 46 : 62; var m = Rect(face, "Map", new Vector2(Side, 0), new Vector2((32 + k * (mw + 5)) * Dir, 24), new Vector2(mw, mw)); Pic(m, Map(MapTrack(c.tracks[k]))); } if (best > 0) Txt(face, Loc.T("pos" + best), 30, PlaceColor(best), new Vector2(1 - Side, 0), new Vector2(-92 * Dir, 12), new Vector2(170, 44), TextAlignmentOptions.Center, true, Low).Outline(Deep, 0.2f);
            }
            Head("km_single", "flag", 22); (KartMode m, Color c, Color e)[] ms = { (KartMode.Race, Orange, OrangeEdge), (KartMode.Trial, Teal, TealEdge), (KartMode.Knockout, Red, RedEdge), (KartMode.Fish, H("E9A21D"), H("9A5F0A")) }; w = 409; for (int i = 0; i < 4; i++)
            {
                var q = ms[i]; string key = KartRules.NameOf(q.m); var b = Btn(screen, null, Mid, new Vector2((i - 1.5f) * (w + 20) * Dir, -118), new Vector2(w, 220), q.c, q.e, Color.white, () => { pickCup = null; S.kartMode = (int)q.m; S.Save(); Show(Screens.KartDrivers); }); b.In(0, -90, 0.12f + 0.05f * i); var face = b.transform.Find("Face"); if ((int)q.m == S.kartMode && pickCup == null && cameBack) first = b;
                var clip = Fill(face, "Clip", 6, 6, 6, 6); clip.gameObject.AddComponent<RectMask2D>(); var big = Rect(clip, "Mark", new Vector2(1 - Side, 0.5f), new Vector2(-62 * Dir, 6), new Vector2(200, 200), Mid); Img(big, Icon(KartRules.IconOf(q.m, false)), Color.white.A(0.11f)); big.localRotation = Quaternion.Euler(0, 0, -12); Badge(face, KartRules.IconOf(q.m, false), Deep.A(0.85f), new Vector2(Side, 1), new Vector2(62 * Dir, -58), 82); Txt(face, Loc.T(key), 42, Color.white, new Vector2(Side, 1), new Vector2(116 * Dir, -28), new Vector2(w - 136, 62), Near).Outline(q.e * 0.7f, 0.12f);
                var d = Txt(face, Loc.T(key + "_d"), 26, Color.white, new Vector2(Side, 0), new Vector2(24 * Dir, 18), new Vector2(w - 48, 80), Near, false); d.alignment = Ar ? TextAlignmentOptions.TopRight : TextAlignmentOptions.TopLeft;
            }
            var bar = Panel(screen, "Options", Mid, new Vector2(0, -336), new Vector2(1696, 100)).transform.parent; ((RectTransform)bar).In(0, -70, 0.2f); string[] lv = { Loc.T("kdiff0"), Loc.T("kdiff1"), Loc.T("kdiff2") }, it = { Loc.T("kit0"), Loc.T("kit1"), Loc.T("kit2") }, lp = { "1", "2", "3", "4", "5" };
            RectTransform Slot(int i) => Rect(bar, "Slot", Mid, new Vector2((i - 1) * 556 * Dir, 0), new Vector2(530, 66), Mid); ChoiceRow(Slot(0), Loc.T("kdiff"), 0, 530, lv, S.kartLevel, v => { S.kartLevel = v; S.Save(); }, 0.56f); ChoiceRow(Slot(1), Loc.T("kitems"), 0, 530, it, S.kartItems, v => { S.kartItems = v; S.Save(); }, 0.56f); ChoiceRow(Slot(2), Loc.T("klaps"), 0, 530, lp, S.kartLaps - 1, v => { S.kartLaps = v + 1; S.Save(); }, 0.50f);
            Footer(true, HMove, HOk, HBack); cameBack = true; return first;
        }
        bool cameBack; string PickName => Loc.Raw(pickCup != null ? KartCupDef.All[KartCupDef.Index(pickCup)].name : KartRules.NameOf((KartMode)SaveData.I.kartMode)); KartMode PickMode => pickCup != null ? KartMode.Race : (KartMode)SaveData.I.kartMode;

        // ---- who drives ---------------------------------------------------------------------------------------------------------
        Selectable KartDrivers()
        {
            var st = game.OpenKartStage(); drivers.Clear(); Selectable first = null; int now = KartDriver.Index(GameRoot.KartDriverId); Header(Loc.T("kd_title"), "person", Teal, Loc.Fix(PickName)); Footer(true, HMove, HOk, HBack); var order = new List<Selectable>(); const float pw = 292, pip0 = 126, pip = (pw - 17 - pip0 + 6) / 5;   // seven cards side by side: the row on the stage leaves 241 for each, a card is shown at 80 %, the one in focus at 88 %
            for (int i = 0; i < KartDriver.All.Length; i++)
            {
                int k = i; var d = KartDriver.All[i]; var r = Rect(screen, "Driver " + d.id, Vector2.zero, Vector2.zero, new Vector2(278, 420), Mid); Img(r, null, new Color(1, 1, 1, 0), true); var card = r.gameObject.AddComponent<CharacterCard>(); card.transition = Selectable.Transition.None; card.focus = () => { st.Focus(k); RefreshDrivers(); }; card.choose = () => { st.Focus(k); PickDriver(); }; Color ui = d.id == "omar" ? H("8F97A8") : d.ui;
                var face = Panel(screen, "Plate " + d.id, Vector2.zero, Vector2.zero, new Vector2(pw, 226), null, ui, Top); face.raycastTarget = false; var plate = (RectTransform)face.transform.parent; Txt(plate, Loc.T(d.name), 46, Color.white, Top, new Vector2(0, -8), new Vector2(pw - 26, 60)); var ab = Txt(plate, Loc.T(d.about), Ar ? 25 : 22, Lilac, Top, new Vector2(0, -64), new Vector2(pw - 18, 36), TextAlignmentOptions.Center, false); ab.fontSizeMin = 18;
                string[] ks = { "ks_speed", "ks_accel", "ks_turn" }; for (int b = 0; b < 3; b++) { float y = -124 - b * 32; Txt(plate, Loc.T(ks[b]), 23, Cream, new Vector2(Side, 1), new Vector2(18 * Dir, y + 17), new Vector2(pip0 - 24, 34), Near, false); for (int q = 0; q < 5; q++) { var dot = Rect(plate, "Pip", new Vector2(Side, 1), new Vector2((pip0 + q * pip) * Dir, y), new Vector2(pip - 6, 14), new Vector2(Side, 0.5f)); Img(dot, Round, q < d.bars[b] ? ui : Deep, false, 5); } }
                drivers.Add(new DriverCard { area = r, plate = plate, face = face, rim = plate.Find("Rim").GetComponent<Image>() }); order.Add(card); if (i == now) first = card;
            }
            var go = Btn(screen, Loc.T(pickCup != null ? "kd_start" : "kd_go"), Low, new Vector2(0, 62), new Vector2(420, 98), Orange, OrangeEdge, Color.white, PickDriver, 44, "ui_click", pickCup != null ? "play" : "flag"); var bk = footer.parent.GetComponentInChildren<Button>();
            for (int i = 0; i < order.Count; i++) { var n = new Navigation { mode = Navigation.Mode.Explicit, selectOnDown = go }; Selectable a = i > 0 ? order[i - 1] : null, b = i < order.Count - 1 ? order[i + 1] : null; n.selectOnLeft = Ar ? b : a; n.selectOnRight = Ar ? a : b; order[i].navigation = n; } go.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnUp = first, selectOnLeft = bk, selectOnRight = bk }; bk.navigation = new Navigation { mode = Navigation.Mode.Explicit, selectOnUp = first, selectOnLeft = go, selectOnRight = go };
            st.Focus(now); RefreshDrivers(); PlaceDrivers(); return first;
        }
        void PickDriver() { SaveData.I.kartDriver = KartDriver.All[game.KartStage.Focused].id; SaveData.I.Save(); var d = KartDriver.Get(SaveData.I.kartDriver); AudioHub.I.Play(d.happy, 0.6f, d.voice); if (pickCup != null) game.StartCup(pickCup); else Show(Screens.KartTracks); }
        void RefreshDrivers() { for (int i = 0; i < drivers.Count; i++) { bool on = i == game.KartStage.Focused; drivers[i].face.color = (on ? NightTop : Deep).A(on ? 0.97f : 0.88f); drivers[i].rim.color = on ? Gold : KartDriver.All[i].ui * 0.8f; drivers[i].plate.localScale = Vector3.one * (on ? 0.88f : 0.80f); if (on) drivers[i].plate.SetAsLastSibling(); } }
        /// <summary>The cards go along with their cars. The areas that feel the mouse keep to the places of the row: a car that makes room never slips away under the pointer.</summary>
        void PlaceDrivers()
        {
            if (drivers.Count == 0 || game.KartStage == null) return; var c = game.cam.cam; var st = game.KartStage; Vector2 size = root.rect.size; Vector2 On(Vector3 p) { Vector3 v = c.WorldToViewportPoint(p + Vector3.up * 0.75f); return new Vector2(v.x * size.x, v.y * size.y); }
            int m = drivers.Count / 2; float step = m > 0 ? Mathf.Abs(On(st.Place(m)).x - On(st.Place(m - 1)).x) : 278; for (int i = 0; i < drivers.Count; i++) { var d = drivers[i]; d.area.anchoredPosition = On(st.Place(i)); d.area.sizeDelta = new Vector2(Mathf.Min(278, step), 420); d.plate.anchoredPosition = new Vector2(On(st.Spot(i)).x, 398); }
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
            var px = new Color32[n * n]; Color inn = Cream, rim = Deep; for (int i = 0; i < px.Length; i++) { Color c = Color.Lerp(inn, rim, Mathf.Clamp01(d[i] - 4.6f)); c.a = Mathf.Clamp01(9.0f - d[i]); px[i] = c; } m = new Texture2D(n, n, TextureFormat.RGBA32, true) { name = "Map", wrapMode = TextureWrapMode.Clamp }; m.SetPixels32(px); m.Apply(true, true); maps[t.def.number] = m; return m;
        }
        KartTrack MapTrack(int n) { if (!mapTracks.TryGetValue(n, out var t)) mapTracks[n] = t = new KartTrack(KartTrackDef.Get(n)); return t; }

        RawImage seePic, seeMap; TextMeshProUGUI seeName, seeText, seeLen, seeBest, seeBestName; readonly Image[] seeStars = new Image[3]; int seeTrack; Vector2 seeSize;
        Selectable KartTracks()
        {
            game.OpenKartStage(); Veil(0.74f); Header(Loc.T("kt_title"), "flag", Orange, Loc.Fix(PickName)); Footer(true, HMove, HOk, HBack); Selectable first = null; var mode = PickMode; const float rw = 640; float y = 392; int slot = 0; foreach (bool gulf in new[] { true, false })
            {
                Txt(screen, Loc.T(gulf ? "kt_gulf" : "kt_sky"), 32, Gold, new Vector2(Side, 0.5f), new Vector2(76 * Dir, y - 22), new Vector2(560, 44), Near); y -= 50; for (int i = 0; i < KartTrackDef.All.Length; i++)
                {
                    var d = KartTrackDef.All[i]; if ((d.city != null) != gulf) continue; int num = d.number; var rec = SaveData.I.karts[i]; var b = Btn(screen, null, new Vector2(Side, 0.5f), new Vector2((64 + rw * 0.5f) * Dir, y - 46), new Vector2(rw, 92), NightTop, Deep, Color.white, () => { game.rules = game.NewRules(PickMode); game.PlayKart(num); }); b.In(-160 * Dir, 0, 0.035f * slot++); y -= 99; var face = b.transform.Find("Face"); b.GetComponent<Feel>().chosen = () => See(num); b.GetComponent<Feel>().grow = 0.025f;
                    Photo(face, TrackPic(num), new Vector2(Side, 0.5f), new Vector2(7 * Dir, 0), new Vector2(152, 70), 1.7f); Txt(face, Loc.T(d.name), 40, Color.white, new Vector2(Side, 0.5f), new Vector2(178 * Dir, 0), new Vector2(270, 60), Near); bool has = mode == KartMode.Trial ? rec.trial > 0 : mode == KartMode.Fish ? rec.fish > 0 : mode == KartMode.Knockout ? rec.outPlace < 9 : rec.done;
                    if (!has) { for (int k = 0; k < 3; k++) Img(Rect(face, "Star", new Vector2(1 - Side, 0.5f), new Vector2(-(34 + (2 - k) * 36) * Dir, 0), new Vector2(32, 32), Mid), Icon("star"), k < d.stars ? Orange : Deep); }
                    else if (mode == KartMode.Trial) Txt(face, Loc.Clock(rec.trial), 32, Teal, new Vector2(1 - Side, 0.5f), new Vector2(-22 * Dir, 0), new Vector2(170, 50), Far); else if (mode == KartMode.Fish) { Pic(Rect(face, "Fish", new Vector2(1 - Side, 0.5f), new Vector2(-44 * Dir, 0), new Vector2(56, 56), Mid), GameAssets.I.ItemIcon("fish")); Txt(face, rec.fish.ToString(), 36, Gold, new Vector2(1 - Side, 0.5f), new Vector2(-80 * Dir, 0), new Vector2(90, 50), Far); }
                    else { int pl = mode == KartMode.Knockout ? rec.outPlace : rec.place; var bd = Rect(face, "Place", new Vector2(1 - Side, 0.5f), new Vector2(-50 * Dir, 0), new Vector2(62, 62), Mid); Img(bd, Circle, PlaceColor(pl)); Txt(bd, pl.ToString(), 40, Ink, Mid, new Vector2(0, 1), new Vector2(60, 60)); }
                    if (first == null || num == SaveData.I.lastTrack) first = b;
                }
                y -= 14;
            }
            float pw = 1096; seeSize = new Vector2(pw - 24, 556); var card = Panel(screen, "Look", new Vector2(1 - Side, 0.5f), new Vector2(-56 * Dir, -6), new Vector2(pw, 812)).transform.parent; ((RectTransform)card).In(160 * Dir, 0); seePic = Photo(card, null, Top, new Vector2(0, -12), seeSize, 1.15f); Img(Fill(seePic.transform.parent, "Low"), null, Deep).Grad(Color.white.A(0), Color.white.A(0.55f)); Sadu(card, Top, new Vector2(0, -568), new Vector2(pw - 24, 26));
            var mb = Rect(card, "Map back", new Vector2(1 - Side, 1), new Vector2(-32 * Dir, -32), new Vector2(236, 236)); Img(mb, Round, Deep.A(0.62f), false, 1.1f); seeMap = Pic(Rect(mb, "Map", Mid, Vector2.zero, new Vector2(214, 214)), LatticeTile); seeName = Txt(card, "", 78, Color.white, new Vector2(Side, 1), new Vector2(40 * Dir, -462), new Vector2(720, 100), Near).Outline(Ink, 0.2f);
            seeText = Txt(card, "", 32, Cream, new Vector2(Side, 1), new Vector2(38 * Dir, -610), new Vector2(pw - 76, 46), Near, false); RectTransform Chip(float x, float w) { var c = Rect(card, "Chip", new Vector2(Side, 1), new Vector2(x * Dir, -676), new Vector2(w, 104)); Img(c, Round, Deep.A(0.7f), false, 1.2f); return c; } void Cap(Transform c, string k) => Txt(c, Loc.T(k), 25, Lilac, Top, new Vector2(0, -10), new Vector2(300, 36), TextAlignmentOptions.Center, false);
            var c1 = Chip(32, 300); Cap(c1, "kt_length"); seeLen = Txt(c1, "", 38, Color.white, Low, new Vector2(0, 8), new Vector2(290, 54)); var c2 = Chip(346, 280); Cap(c2, "kt_hard"); for (int k = 0; k < 3; k++) seeStars[k] = Img(Rect(c2, "Star", Low, new Vector2((k - 1) * 56 * Dir, 36), new Vector2(46, 46), Mid), Icon("star"), Orange); var c3 = Chip(640, 424); seeBestName = Txt(c3, "", 25, Lilac, Top, new Vector2(0, -10), new Vector2(400, 36), TextAlignmentOptions.Center, false); seeBest = Txt(c3, "", 38, Gold, Low, new Vector2(0, 8), new Vector2(400, 54)); seeTrack = 0; See(SaveData.I.lastTrack); return first;
        }
        /// <summary>Shows the track the highlight is on.</summary>
        void See(int n)
        {
            if (seePic == null || n == seeTrack) return; seeTrack = n; var d = KartTrackDef.Get(n); var t = MapTrack(n); var rec = SaveData.I.karts[n - 1]; var mode = PickMode; seePic.texture = TrackPic(n); Crop(seePic, seeSize); if (seePic.texture == null) seePic.transform.parent.GetComponent<Image>().color = Theme.Get(d.world).mid.gamma; seeMap.texture = Map(t); seeName.text = Loc.T(d.name); seeText.text = Loc.T(d.name + "_d"); seeLen.text = Loc.F("kt_m", Mathf.RoundToInt(t.Length).ToString()); for (int k = 0; k < 3; k++) seeStars[k].color = k < d.stars ? Orange : NightTop;
            seeBestName.text = Loc.T(mode == KartMode.Trial ? "kb_trial" : mode == KartMode.Fish ? "kb_fish" : mode == KartMode.Knockout ? "kb_out" : "kt_best"); seeBest.text = mode == KartMode.Trial ? (rec.trial > 0 ? Loc.Clock(rec.trial) : Loc.T("notplayed")) : mode == KartMode.Fish ? (rec.fish > 0 ? rec.fish.ToString() : Loc.T("notplayed")) : mode == KartMode.Knockout ? (rec.outPlace < 9 ? Loc.T("pos" + rec.outPlace) : Loc.T("notplayed")) : rec.done ? Loc.Clock(rec.bestTime) : Loc.T("notplayed");
        }

        // ---- after the race -----------------------------------------------------------------------------------------------------
        RectTransform DriverRow(Transform card, int place, KartDriver who, bool mine, float y, float h, float w)
        {
            var row = Rect(card, "Row", Top, new Vector2(0, y), new Vector2(w, h)); Img(row, Round, mine ? Violet : Deep.A(0.62f), false, 1.4f); var bd = Rect(row, "Badge", new Vector2(Side, 0.5f), new Vector2(44 * Dir, 0), Vector2.one * Mathf.Min(54, h - 10), Mid); Img(bd, Circle, PlaceColor(place)); Txt(bd, place.ToString(), 34, Ink, Mid, new Vector2(0, 1), new Vector2(60, 60)); var dot = Rect(row, "Colour", new Vector2(Side, 0.5f), new Vector2(98 * Dir, 0), new Vector2(26, 26), Mid); Img(dot, Circle, Color.white); Img(Fill(dot, "In", 3, 3, 3, 3), Circle, who.ui); Txt(row, Loc.T(who.name), 38, Color.white, new Vector2(Side, 0.5f), new Vector2(124 * Dir, 0), new Vector2(w * 0.40f, h - 4), Near); return row;
        }
        Selectable KartResult()
        {
            var R = kartResult; var U = R.rules ?? new KartRules(); var card = Panel(screen, "Card", new Vector2(1 - Side, 0.5f), new Vector2(-80 * Dir, 0), new Vector2(740, 940)).transform.parent; ((RectTransform)card).In(200 * Dir, 0); Sadu(card, Top, new Vector2(0, -130), new Vector2(690, 26)); bool trial = U.mode == KartMode.Trial;
            string head = trial ? Loc.T(R.record ? "ktrial_new" : "ktrial_done") : U.mode == KartMode.Knockout ? Loc.T(R.place == 1 ? "klast" : "kout_you") : R.place == 1 ? Loc.T("kwin") : Loc.F("kplace", Loc.Raw("pos" + R.place)); Txt(card, head, 58, R.place == 1 && !(trial && !R.record) ? Gold : Color.white, Top, new Vector2(0, -12), new Vector2(690, 80)); Txt(card, Loc.Fix(Loc.Raw(KartTrackDef.Get(R.track).name) + "  ·  " + Loc.Raw(U.Name)), 31, Lilac, Top, new Vector2(0, -86), new Vector2(660, 42), TextAlignmentOptions.Center, false);
            if (trial)
            {
                var big = Txt(card, Loc.Clock(R.time), 128, R.record ? Gold : Color.white, Top, new Vector2(0, -186), new Vector2(680, 160)); StartCoroutine(Pop(big.rectTransform, 0.25f, "ui_move", 1)); Line(card, "kbestlap", Loc.Clock(R.lap), -366, Color.white, 640); if (R.before > 0) { Line(card, "kb_trial", Loc.Clock(R.before), -432, Cream, 640); float d = R.time - R.before; Line(card, "kb_diff", (d <= 0 ? "-" : "+") + Mathf.Abs(d).ToString("0.00"), -498, d <= 0 ? Teal : Pink, 640); } if (R.record) Txt(card, Loc.T("ghost_saved"), 30, Teal, Top, new Vector2(0, -566), new Vector2(640, 44), TextAlignmentOptions.Center, false);
            }
            else
            {
                float step = Mathf.Min(66, 396f / Mathf.Max(1, R.table.Count)); for (int i = 0; i < R.table.Count; i++)   // the best lap stands at -574: the rows share what is left above it
                {
                    var e = R.table[i]; var row = DriverRow(card, i + 1, e.kart.who, e.kart.human, -174 - i * step, step - 7, 690); if (U.mode == KartMode.Fish) { Pic(Rect(row, "Fish", new Vector2(1 - Side, 0.5f), new Vector2(-40 * Dir, 0), new Vector2(50, 50), Mid), GameAssets.I.ItemIcon("fish")); Txt(row, e.kart.fish.ToString(), 38, Gold, new Vector2(1 - Side, 0.5f), new Vector2(-74 * Dir, 0), new Vector2(150, 56), Far); } else if (U.mode == KartMode.Knockout) Txt(row, e.kart.gone ? Loc.Clock(e.kart.goneAt) : Loc.T("kstill"), 32, e.kart.gone ? Lilac : Teal, new Vector2(1 - Side, 0.5f), new Vector2(-22 * Dir, 0), new Vector2(220, 56), Far);
                    else { Txt(row, Loc.Clock(e.time), 36, e.kart.human ? Gold : Cream, new Vector2(1 - Side, 0.5f), new Vector2((U.cup != null ? -118 : -22) * Dir, 0), new Vector2(190, 56), Far); if (U.cup != null) Txt(row, "+" + (i < KartCup.Points.Length ? KartCup.Points[i] : 0), 36, Teal, new Vector2(1 - Side, 0.5f), new Vector2(-20 * Dir, 0), new Vector2(84, 56), Far); } StartCoroutine(Pop(row, 0.10f * i, i == 0 ? "ui_move" : null, 1));
                }
                if (U.mode == KartMode.Race) Line(card, "kbestlap", Loc.Clock(R.lap), -574, Color.white, 690); if (R.record) Txt(card, Loc.T("newbest"), 38, Teal, Top, new Vector2(0, -632), new Vector2(640, 50));
            }
            float sx = Dir; if (U.cup != null) return Btn(card, Loc.T("cup_table"), Low, new Vector2(0, 150), new Vector2(640, 108), Orange, OrangeEdge, Color.white, () => Show(Screens.KartCup), 48, "ui_click", "cup");
            var f = Btn(card, Loc.T("kagain"), Low, new Vector2(0, 206), new Vector2(660, 96), Orange, OrangeEdge, Color.white, () => game.PlayKart(R.track), 46, "ui_click", "loop"); Btn(card, Loc.T("ktracks"), Low, new Vector2(-169 * sx, 112), new Vector2(322, 76), Violet, VioletEdge, Color.white, () => { game.ToMenu(); Show(Screens.KartTracks); }, 31, "ui_click", "flag"); Btn(card, Loc.T("kdriver"), Low, new Vector2(169 * sx, 112), new Vector2(322, 76), Violet, VioletEdge, Color.white, () => { game.ToMenu(); Show(Screens.KartDrivers); }, 31, "ui_click", "person");
            Btn(card, Loc.T("kmodes"), Low, new Vector2(-169 * sx, 44), new Vector2(322, 60), Dim, Night, Cream, () => { game.ToMenu(); Show(Screens.KartModes); }, 28, "ui_click", "cup"); Btn(card, Loc.T("menu"), Low, new Vector2(169 * sx, 44), new Vector2(322, 60), Dim, Night, Cream, () => game.ToMenu(), 28, "ui_back", "home"); return f;
        }

        /// <summary>Points of the cup so far; after the last race also who gets the trophy.</summary>
        Selectable CupTable()
        {
            var c = game.rules.cup; if (!c.Over) Veil(0.22f, false); var card = Panel(screen, "Card", new Vector2(1 - Side, 0.5f), new Vector2(-80 * Dir, 0), new Vector2(820, 940), null, c.def.colour).transform.parent; ((RectTransform)card).In(200 * Dir, 0); Sadu(card, Top, new Vector2(0, -130), new Vector2(770, 26)); int mine = c.Place(kartResult.who.id); Img(Rect(card, "Cup", new Vector2(Side, 1), new Vector2(74 * Dir, -66), new Vector2(92, 92), Mid), Icon("cup"), c.Over ? PlaceColor(mine) : c.def.colour);
            Txt(card, c.Over ? (mine == 1 ? Loc.T("cup_won") : Loc.F("cup_place", Loc.Raw("pos" + mine))) : Loc.T(c.def.name), 54, c.Over && mine <= 3 ? Gold : Color.white, new Vector2(Side, 1), new Vector2(132 * Dir, -14), new Vector2(660, 74), Near); Txt(card, c.Over ? Loc.T(c.def.name) : Loc.Fix(Loc.Raw("cup_after").Replace("{0}", (c.at + 1).ToString()).Replace("{1}", c.def.tracks.Length.ToString())), 30, Lilac, new Vector2(Side, 1), new Vector2(134 * Dir, -86), new Vector2(620, 42), Near, false);
            // the rows share the room above the box with the next track
            var tab = c.Table(); int most = Mathf.Max(1, tab.Max(x => c.points[x])); float step = Mathf.Min(76, 456f / tab.Count); for (int i = 0; i < tab.Count; i++)
            {
                var who = KartDriver.Get(tab[i]); bool me = who.id == kartResult.who.id; var row = DriverRow(card, i + 1, who, me, -176 - i * step, step - 8, 770); var bar = Rect(row, "Bar", new Vector2(Side, 0.5f), new Vector2(370 * Dir, 0), new Vector2(200, 14), new Vector2(Side, 0.5f)); Img(bar, Round, Night, false, 5); var fill = Rect(bar, "Fill", new Vector2(Side, 0.5f), Vector2.zero, new Vector2(14, 14)); Img(fill, Round, me ? Gold : who.id == "omar" ? H("8F97A8") : who.ui, false, 5); var pts = Txt(row, "0", 42, me ? Gold : Color.white, new Vector2(1 - Side, 0.5f), new Vector2(-24 * Dir, 0), new Vector2(90, 60), Far); int g = c.gained[who.id], p = c.points[who.id]; if (g > 0) Txt(row, "+" + g, 28, Teal, new Vector2(1 - Side, 0.5f), new Vector2(-118 * Dir, 0), new Vector2(70, 50), Far); StartCoroutine(Count(pts, fill, p - g, p, 200f / most, 0.35f + i * 0.06f)); row.In(120 * Dir, 0, 0.05f * i);
            }
            if (!c.Over)
            {
                int next = c.def.tracks[c.at + 1]; var nx = Rect(card, "Next", Low, new Vector2(0, 158), new Vector2(770, 128)); Img(nx, Round, Deep.A(0.62f), false, 1.2f); Photo(nx, TrackPic(next), new Vector2(Side, 0.5f), new Vector2(10 * Dir, 0), new Vector2(240, 108), 1.4f); Txt(nx, Loc.T("cup_next"), 27, Lilac, new Vector2(Side, 0.5f), new Vector2(272 * Dir, 26), new Vector2(330, 40), Near, false); Txt(nx, Loc.T(KartTrackDef.Get(next).name), 44, Color.white, new Vector2(Side, 0.5f), new Vector2(272 * Dir, -18), new Vector2(330, 60), Near); Pic(Rect(nx, "Map", new Vector2(1 - Side, 0.5f), new Vector2(-14 * Dir, 0), new Vector2(116, 116)), Map(MapTrack(next)));
                var f = Btn(card, Loc.T("cup_go"), Low, new Vector2(122 * -Dir, 80), new Vector2(516, 104), Orange, OrangeEdge, Color.white, () => game.NextCupRace(), 46, "ui_click", "play"); Btn(card, Loc.T("cup_quit"), Low, new Vector2(270 * Dir, 80), new Vector2(230, 80), Dim, Night, Cream, () => game.ToMenu(), 28, "ui_back", "home"); return f;
            }
            var again = Btn(card, Loc.T("cup_again"), Low, new Vector2(-196 * Dir, 96), new Vector2(370, 92), Violet, VioletEdge, Color.white, () => game.StartCup(c.def.id), 34, "ui_click", "loop"); var ok = Btn(card, Loc.T("kmodes"), Low, new Vector2(196 * Dir, 96), new Vector2(370, 92), Orange, OrangeEdge, Color.white, () => { game.ToMenu(); Show(Screens.KartModes); }, 34, "ui_click", "cup"); if (mine <= 3) game.race?.Trophy(mine); return ok;
        }
        IEnumerator Count(TextMeshProUGUI t, RectTransform bar, int from, int to, float scale, float wait) { for (float k = -wait; k < 1; k += Dt * 1.4f) { if (t == null) yield break; float e = Mathf.SmoothStep(0, 1, k), v = Mathf.Lerp(from, to, e); t.text = Mathf.RoundToInt(v).ToString(); bar.sizeDelta = new Vector2(Mathf.Max(14, v * scale), 14); yield return null; } if (t != null) { t.text = to.ToString(); bar.sizeDelta = new Vector2(Mathf.Max(14, to * scale), 14); } }
    }
}
