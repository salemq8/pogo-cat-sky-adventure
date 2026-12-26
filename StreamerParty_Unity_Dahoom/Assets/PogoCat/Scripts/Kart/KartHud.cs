using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static PogoCat.UIKit;

namespace PogoCat
{
    /// <summary>Everything on the picture while racing: lap and time, racers, item wheel, map, place, speed, turbo bar, warnings, who hit whom, sand in the eyes.</summary>
    public partial class GameUI
    {
        TextMeshProUGUI kLap, kTime, kPlace, kFish, kSpeed, kCount, kName, kLeft, kWarnFar, kGap; RawImage kItem, kItem2, kWarnPic, kSand, kSand2; Image kRing, kSlotBack, kCharge, kWarnBack, kLeftBack, kDanger; RectTransform kMap, kPlaceBox, kItemBox, kChargeBox, kWarnBox, kKeyBox, kFeed, kCountBox, kLeftBox; readonly List<RectTransform> kDots = new List<RectTransform>(); MapFit kFit; Vector2 mapSize = new Vector2(286, 286);
        class Racer { public Kart k; public RectTransform r; public Image back; public TextMeshProUGUI n, v; public float y; public int shown = -1; } readonly List<Racer> racers = new List<Racer>(); int shownPlace, shownLap, shownFish, shownCount, shownSpeed; KartItem shownItem; float rollAt, chargeIn, warnIn, dustShown, nameFor, clockWait, falconFor; int keyRev; KartRules kRules; int shownLeft;
        static readonly Color[] turbo = { H("BFB4E8"), H("5CC8FF"), H("FFB02E"), H("FF5FD2") };
        public string PlaceShown => kPlace != null ? kPlace.text : ""; public Rect MapRect => kMap != null ? kMap.rect : default;
        void ForgetRace() { kLap = null; racers.Clear(); kDots.Clear(); }

        public void BuildKartHud(KartRace r)
        {
            Clear(hud); fishIcons.Clear(); pips.Clear(); clock = null; ForgetRace(); shownPlace = shownLap = shownFish = shownSpeed = shownLeft = -1; shownCount = 0; shownItem = (KartItem)(-1); chargeIn = warnIn = dustShown = nameFor = falconFor = 0; float side = Side, d = Dir; kRules = r.world.rules; var A = GameAssets.I; bool trial = kRules.mode == KartMode.Trial, laps = kRules.mode == KartMode.Race || trial;
            // sand in the eyes lies under everything else
            kSand2 = Pic(Fill(hud, "Sand 2"), SandTile, H("C98F4A").A(0)); kSand = Pic(Fill(hud, "Sand"), SandTile, H("F2D29A").A(0)); kDanger = Img(Fill(hud, "Danger", -60, -60, -60, -60), Frame, Red.A(0), false, 0.16f);
            var card = Plate(hud, "Lap card", new Vector2(side, 1), new Vector2(30 * d, -24), new Vector2(330, 124)); var li = Rect(card, "Icon", new Vector2(side, 0.5f), new Vector2(44 * d, 26), new Vector2(42, 42), Mid); Img(li, Icon(laps ? "loop" : KartRules.IconOf(kRules.mode, false)), Gold); kLap = Txt(card, "", 40, Gold, Mid, new Vector2(24 * d, 28), new Vector2(230, 54)); var ti = Rect(card, "Icon", new Vector2(side, 0.5f), new Vector2(44 * d, -28), new Vector2(38, 38), Mid); Img(ti, Icon("clock"), Cream); kTime = Txt(card, "0:00.00", 42, Color.white, Mid, new Vector2(24 * d, -28), new Vector2(230, 56)); if (!laps) kLap.text = Loc.T(kRules.Name);
            var fc = Plate(hud, "Fish card", new Vector2(side, 1), new Vector2(370 * d, -24), new Vector2(156, 68)); Pic(Rect(fc, "Fish", new Vector2(side, 0.5f), new Vector2(42 * d, 0), new Vector2(60, 60), Mid), A.ItemIcon("fish")); kFish = Txt(fc, "0", 42, Color.white, Mid, new Vector2(30 * d, 1), new Vector2(84, 60)); kGap = null;
            if (trial) { var gc = Plate(hud, "Gap", new Vector2(side, 1), new Vector2(30 * d, -158), new Vector2(330, 62)); Txt(gc, Loc.T(r.ghost != null ? "kb_trial" : "ghost_none"), 25, Lilac, new Vector2(side, 0.5f), new Vector2(20 * d, 0), new Vector2(r.ghost != null ? 170 : 290, 44), Near, false); if (r.ghost != null) kGap = Txt(gc, "", 36, Teal, new Vector2(1 - side, 0.5f), new Vector2(-20 * d, 0), new Vector2(130, 50), Far); }
            else foreach (var k in r.world.karts)
            {
                var row = Rect(hud, "Racer " + k.who.id, new Vector2(side, 1), new Vector2(30 * d, -160 - (k.place - 1) * 46), new Vector2(238, 41)); var bk = Img(row, Round, k.human ? Violet.A(0.92f) : HudBack, false, 1.7f); var n = Txt(row, "", 25, Ink, new Vector2(side, 0.5f), new Vector2(23 * d, 0), new Vector2(34, 34), TextAlignmentOptions.Center, true, Mid); var nb = Rect(row, "Number", new Vector2(side, 0.5f), new Vector2(23 * d, 0), new Vector2(33, 33), Mid); Img(nb, Circle, Cream); n.transform.SetAsLastSibling(); var dot = Rect(row, "Colour", new Vector2(side, 0.5f), new Vector2(57 * d, 0), new Vector2(20, 20), Mid); Img(dot, Circle, Color.white); Img(Fill(dot, "In", 2, 2, 2, 2), Circle, k.who.ui); Txt(row, Loc.T(k.who.name), 26, Color.white, new Vector2(side, 0.5f), new Vector2(76 * d, 0), new Vector2(108, 38), Near);
                racers.Add(new Racer { k = k, r = row, back = bk, n = n, v = kRules.mode == KartMode.Fish ? Txt(row, "0", 25, Gold, new Vector2(1 - side, 0.5f), new Vector2(-12 * d, 0), new Vector2(50, 38), Far) : null, y = -160 - (k.place - 1) * 46 });
            }
            // item wheel
            kItemBox = Rect(hud, "Item", Top, new Vector2(0, -92), new Vector2(150, 150), Mid); Img(Fill(kItemBox, "Shadow", -20, -30, -20, -10), Glow, new Color(0.05f, 0.01f, 0.12f, 0.6f)); var disc = Fill(kItemBox, "Disc"); kSlotBack = Img(disc, Circle, HudBack); disc.gameObject.AddComponent<Mask>(); kItem = Pic(Rect(disc, "Now", Mid, Vector2.zero, new Vector2(118, 118)), A.ItemIcon("box")); kItem2 = Pic(Rect(disc, "Next", Mid, new Vector2(0, 150), new Vector2(118, 118)), A.ItemIcon("box")); kItem2.enabled = false; kRing = Img(Fill(kItemBox, "Ring", -5, -5, -5, -5), RingThin, Cream.A(0.85f));
            kCountBox = Rect(kItemBox, "Count", new Vector2(1, 0), new Vector2(-14, 18), new Vector2(56, 56), Mid); Img(kCountBox, Circle, Orange); kCount = Txt(kCountBox, "", 34, Color.white, Mid, new Vector2(0, 1), new Vector2(52, 50)); kCountBox.gameObject.SetActive(false); kKeyBox = Rect(kItemBox, "Key", Low, new Vector2(0, -16), new Vector2(60, 40), Mid); kName = Txt(hud, "", 34, Color.white, Top, new Vector2(0, -204), new Vector2(520, 50), TextAlignmentOptions.Center, true, Mid).Outline(Ink, 0.2f); if (trial == false && kRules.items == 0) kItemBox.gameObject.SetActive(false);
            // time that runs out
            kLeft = null; if (kRules.mode == KartMode.Knockout || kRules.mode == KartMode.Fish) { kLeftBox = Plate(hud, "Left", Top, new Vector2(196 * d, -34), new Vector2(222, 104)); kLeftBack = kLeftBox.GetComponent<Image>(); Txt(kLeftBox, Loc.T(kRules.mode == KartMode.Fish ? "kleft_time" : "kleft_out"), 23, Cream, Top, new Vector2(0, -8), new Vector2(206, 32), TextAlignmentOptions.Center, false); kLeft = Txt(kLeftBox, "", 56, Color.white, Low, new Vector2(0, 2), new Vector2(200, 66)); }
            // map
            kMap = Rect(hud, "Map", new Vector2(1 - side, 1), new Vector2(-28 * d, -22), mapSize); Pic(Fill(kMap, "Road"), Map(r.world.track), new Color(1, 1, 1, 0.94f)); kFit = Fit(r.world.track); { var ln = Rect(kMap, "Line", Mid, kFit.At(r.world.track.C[0], mapSize.x), new Vector2(24, 6), Mid); Img(ln, null, Pink); }
            for (int pass = 0; pass < 2; pass++) foreach (var k in r.world.karts) if (k.human == (pass == 1)) { float s = k.human ? 36 : 25; var dot = Rect(kMap, "Dot " + k.id, Mid, Vector2.zero, new Vector2(s, s), Mid); Img(dot, Circle, k.human ? Color.white : Deep); Img(Fill(dot, "In", 4, 4, 4, 4), Circle, k.who.ui); kDots.Add(dot); }
            // place and speed
            kPlaceBox = Rect(hud, "Place", new Vector2(1 - side, 0), new Vector2(-46 * d, 74), new Vector2(460, 150)); kPlace = Txt(kPlaceBox, "", 130, Gold, new Vector2(1 - side, 0.5f), Vector2.zero, new Vector2(460, 160), Far).Outline(Ink, 0.24f); if (trial) kPlaceBox.gameObject.SetActive(false); var sp = Plate(hud, "Speed", new Vector2(1 - side, 0), new Vector2(-40 * d, 24), new Vector2(206, 58)); Img(Rect(sp, "Icon", new Vector2(side, 0.5f), new Vector2(32 * d, 0), new Vector2(38, 38), Mid), Icon("speed"), Teal); kSpeed = Txt(sp, "0", 38, Color.white, Mid, new Vector2(6 * d, 1), new Vector2(84, 52)); Txt(sp, Loc.T("kmh"), 20, Lilac, new Vector2(1 - side, 0.5f), new Vector2(-14 * d, -2), new Vector2(54, 30), Far, false);
            // turbo bar
            kChargeBox = Rect(hud, "Turbo", Low, new Vector2(0, 46), new Vector2(380, 24), Mid); Img(kChargeBox, Round, HudBack, false, 2.7f); kCharge = Img(Rect(kChargeBox, "Fill", new Vector2(side, 0.5f), new Vector2(4 * d, 0), new Vector2(16, 16)), Round, turbo[0], false, 4); for (int i = 0; i < 2; i++) Img(Rect(kChargeBox, "Mark", new Vector2(side, 0.5f), new Vector2(372 * Kart.Levels[i] / Kart.Levels[2] * d, 0), new Vector2(4, 24), Mid), null, Deep); kChargeBox.localScale = new Vector3(1, 0, 1);
            // danger from behind or from above
            kWarnBox = Rect(hud, "Warning", Low, new Vector2(0, 150), new Vector2(128, 128), Mid); kWarnBack = Img(kWarnBox, Circle, Red.A(0.9f)); Img(Fill(kWarnBox, "Ring", -8, -8, -8, -8), RingThin, Color.white); kWarnPic = Pic(Rect(kWarnBox, "Picture", Mid, new Vector2(0, 6), new Vector2(96, 96)), null); kWarnFar = Txt(kWarnBox, "", 28, Color.white, Low, new Vector2(0, -4), new Vector2(120, 36)).Outline(Deep, 0.3f); kWarnBox.localScale = Vector3.zero;
            kFeed = Rect(hud, "Feed", new Vector2(1 - side, 0.5f), new Vector2(-36 * d, -70), new Vector2(420, 10)); KeyHint(); hud.gameObject.SetActive(true);
        }
        void KeyHint() { keyRev = Binds.Revision; Clear(kKeyBox); Keys(kKeyBox, Expand(new[] { "@item" }, InputHub.UsingGamepad), Mid, Vector2.zero, 42); }

        public void KartFish(int n) { if (kFish != null) StartCoroutine(Pop(kFish.rectTransform, 0, null, 1)); }
        public void KartCount(string s) { bool n = s.Length == 1; Toast(s, !n ? Teal : s == "3" ? Red : s == "2" ? Orange : Gold, 0.9f, 170, n ? 250 : 210); }
        public void KartTick(int n) { if (kLeft != null) { StartCoroutine(Pop(kLeft.rectTransform, 0, null, 1)); } }
        public void KartWarn(KartItem i) { falconFor = 1.6f; }
        /// <summary>A line in the list at the side: what hit you and who sent it, or whom you got.</summary>
        public void KartHitBy(KartItem i, Kart by) => Feed(i, by == null ? Loc.T("kf_ouch") : by.human ? Loc.T("kf_self") : Loc.F("kf_by", Loc.Raw(by.who.name)), Red);
        public void KartGot(KartItem i, Kart who) => Feed(i, Loc.F("kf_got", Loc.Raw(who.who.name)), Teal);
        public void KartOut(Kart k) { if (!k.human) Feed(KartItem.None, Loc.F("kf_out", Loc.Raw(k.who.name)), Orange); }
        void Feed(KartItem i, string text, Color c)
        {
            if (kLap == null) return; for (int n = 0; n < kFeed.childCount; n++) ((RectTransform)kFeed.GetChild(n)).anchoredPosition += new Vector2(0, 74); while (kFeed.childCount > 2) { var old = kFeed.GetChild(0); old.SetParent(null, false); Destroy(old.gameObject); } var r = Rect(kFeed, "Line", new Vector2(1 - Side, 0), Vector2.zero, new Vector2(360, 66)); Img(r, Round, HudBack, false, 1.3f); Img(Fill(r, "Rim"), Frame, c, false, 1.3f); if (i != KartItem.None) Pic(Rect(r, "Picture", new Vector2(Side, 0.5f), new Vector2(38 * Dir, 0), new Vector2(60, 60), Mid), GameAssets.I.ItemIcon(ItemFile(i))); else Img(Rect(r, "Picture", new Vector2(Side, 0.5f), new Vector2(38 * Dir, 0), new Vector2(46, 46), Mid), Icon("out"), c); Txt(r, text, 32, Color.white, new Vector2(Side, 0.5f), new Vector2(76 * Dir, 0), new Vector2(268, 56), Near); StartCoroutine(FeedLife(r));
        }
        IEnumerator FeedLife(RectTransform r) { var g = r.gameObject.AddComponent<CanvasGroup>(); for (float t = 0; t < 3.2f; t += Time.deltaTime) { if (r == null) yield break; float k = Mathf.Clamp01(t * 6); g.alpha = Mathf.Min(k, (3.2f - t) * 3); r.anchoredPosition = new Vector2(-Dir * -(1 - k) * 90, r.anchoredPosition.y); yield return null; } if (r != null) Destroy(r.gameObject); }

        void Slot(KartRace r, float dt)
        {
            var k = r.me; bool roll = k.rolling != KartItem.None; if (keyRev != Binds.Revision) KeyHint(); if (roll)
            {
                int before = (int)rollAt; rollAt += dt * Mathf.Lerp(7, 15, Mathf.Clamp01(k.roll)); int a = (int)rollAt; float f = rollAt - a; if (a != before) AudioHub.I.Play("kart_roll", 0.35f, 0.9f + a % 5 * 0.06f, 0); kItem.enabled = kItem2.enabled = true; kItem.texture = GameAssets.I.ItemIcon(itemFiles[a * 3 % 10 + 1]); kItem2.texture = GameAssets.I.ItemIcon(itemFiles[(a + 1) * 3 % 10 + 1]); kItem.rectTransform.anchoredPosition = new Vector2(0, -f * 140); kItem2.rectTransform.anchoredPosition = new Vector2(0, (1 - f) * 140); kItem.color = kItem2.color = Color.white; kRing.color = Color.Lerp(Gold, Cream, Mathf.PingPong(Time.time * 6, 1)); shownItem = (KartItem)(-2); kKeyBox.gameObject.SetActive(false); return;
            }
            if (shownItem != k.item)
            {
                bool got = shownItem == (KartItem)(-2) && k.item != KartItem.None; shownItem = k.item; kItem2.enabled = false; kItem.rectTransform.anchoredPosition = Vector2.zero; bool has = k.item != KartItem.None; kItem.texture = GameAssets.I.ItemIcon(has ? ItemFile(k.item) : "box"); kItem.color = has ? Color.white : new Color(0.45f, 0.38f, 0.62f, 0.30f); kItem.rectTransform.sizeDelta = Vector2.one * (has ? 126 : 92); kRing.color = has ? ItemColor(k.item) : Cream.A(0.45f); kSlotBack.color = has ? Color.Lerp(ItemColor(k.item), Deep, 0.62f).A(0.92f) : HudBack; kKeyBox.gameObject.SetActive(has); if (got) { StartCoroutine(Pop(kItemBox, 0, null, 1)); kName.text = Loc.T("ki" + (int)k.item); nameFor = 1.7f; }
            }
            int c = k.item == KartItem.Dates ? k.count : 0; if (c != shownCount) { shownCount = c; kCountBox.gameObject.SetActive(c > 1); kCount.text = "×" + c; if (c > 0) StartCoroutine(Pop(kItem.rectTransform, 0, null, 1)); } nameFor -= dt; kName.alpha = Mathf.Clamp01(nameFor * 3); if (k.item != KartItem.None) kItem.rectTransform.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(Time.time * 3) * 5);
        }

        public void KartHud(KartRace r, float dt)
        {
            if (kLap == null || r == null) return; var w = r.world; var k = r.me; clockWait -= dt; if (clockWait <= 0 || k.Finished) { clockWait = 0.05f; kTime.text = Loc.Clock(k.Finished ? k.finishTime : w.clock); if (kGap != null && w.Started && !k.Finished) { float g = r.GhostGap; kGap.text = (g < 0 ? "-" : "+") + Mathf.Abs(g).ToString("0.00"); kGap.color = g <= 0 ? Teal : Pink; } }
            if ((w.rules.mode == KartMode.Race || w.rules.mode == KartMode.Trial) && shownLap != k.lap) { if (shownLap > 0) StartCoroutine(Pop(kLap.rectTransform, 0, null, 1)); shownLap = k.lap; kLap.text = Loc.Fix(Loc.Raw("klap") + $" {Mathf.Min(k.lap, w.laps)}/{w.laps}"); } if (shownFish != k.fish) { shownFish = k.fish; kFish.text = k.fish.ToString(); }
            if (shownPlace != k.place) { bool up = k.place < shownPlace; shownPlace = k.place; kPlace.text = Loc.T("pos" + k.place); kPlace.color = PlaceColor(k.place); if (kPlaceBox.gameObject.activeSelf) StartCoroutine(Pop(kPlaceBox, 0, null, 1)); if (up && w.clock > 1 && !k.Finished) AudioHub.I.Play("ui_move", 0.5f, 1.3f, 0); } int i = 0; for (int pass = 0; pass < 2; pass++) foreach (var q in w.karts) if (q.human == (pass == 1)) { kDots[i].anchoredPosition = kFit.At(q.pos, mapSize.x); if (q.gone && kDots[i].gameObject.activeSelf) kDots[i].gameObject.SetActive(false); i++; }
            foreach (var q in racers) { q.y = Mathf.Lerp(q.y, -160 - (q.k.place - 1) * 46, 1 - Mathf.Exp(-dt * 9)); q.r.anchoredPosition = new Vector2(30 * Dir, q.y); if (q.shown != q.k.place) { q.shown = q.k.place; q.n.text = q.k.place.ToString(); } if (q.v != null) q.v.text = q.k.fish.ToString(); if (q.k.gone && q.back.color.a > 0.3f) { q.back.color = Red.A(0.25f); q.r.gameObject.AddComponent<CanvasGroup>().alpha = 0.55f; } }
            int sp = Mathf.RoundToInt(Mathf.Abs(k.speed) * 9.2f); if (Mathf.Abs(sp - shownSpeed) > 0) { shownSpeed = sp; kSpeed.text = sp.ToString(); kSpeed.color = k.boost > 0 ? Gold : Color.white; } Slot(r, dt);
            // turbo bar: fills while drifting, burns down during a boost
            bool drift = k.driftSide != 0, burn = k.boost > 0 && !drift; chargeIn = Mathf.MoveTowards(chargeIn, drift || burn ? 1 : 0, dt * 7); kChargeBox.localScale = new Vector3(1, chargeIn, 1); if (drift || burn) { float f = drift ? Mathf.Clamp01(k.charge / Kart.Levels[2]) : Mathf.Clamp01(k.boost / 1.6f); kCharge.rectTransform.sizeDelta = new Vector2(Mathf.Max(16, 372 * f), 16); kCharge.color = burn ? Color.Lerp(Orange, Gold, Mathf.PingPong(Time.time * 8, 1)) : Color.Lerp(turbo[k.driftLevel], Color.white, k.driftLevel > 0 ? 0.25f * Mathf.PingPong(Time.time * 6, 1) : 0); }
            // what is coming
            falconFor -= dt; float far = 99; var th = k.Finished ? KartItem.None : w.Threat(k, out far); if (falconFor > 0 && !k.Finished && th == KartItem.None) { th = KartItem.Falcon; far = 0; } warnIn = Mathf.MoveTowards(warnIn, th != KartItem.None ? 1 : 0, dt * 7); if (th != KartItem.None) { var pic = GameAssets.I.ItemIcon(ItemFile(th)); if (kWarnPic.texture != pic) { kWarnPic.texture = pic; kWarnPic.enabled = true; } kWarnFar.text = far > 1 ? Loc.F("kt_m", Mathf.RoundToInt(far).ToString()) : "!"; } float near = Mathf.Clamp01(1 - far / 30), beat = 0.5f + 0.5f * Mathf.Sin(Time.time * Mathf.Lerp(8, 24, near)); kWarnBox.localScale = Vector3.one * warnIn * (0.92f + 0.14f * beat * (0.4f + near)); kWarnBack.color = Color.Lerp(Red, Orange, beat).A(0.92f);
            // last seconds
            if (kLeft != null) { float left = Mathf.Max(0, w.Countdown); int s = Mathf.CeilToInt(left); bool last = w.rules.mode == KartMode.Knockout && k.place == w.Alive && !k.Finished, hot = left < 10; if (shownLeft != s) { shownLeft = s; kLeft.text = w.over ? "0" : s.ToString(); } kLeft.color = hot ? Color.Lerp(Red, Gold, Mathf.PingPong(Time.time * 3, 1)) : Color.white; kLeftBack.color = last ? Color.Lerp(HudBack, Red.A(0.85f), 0.5f + 0.5f * Mathf.Sin(Time.time * 7)) : HudBack; kDanger.color = Red.A(last && hot ? 0.35f + 0.25f * Mathf.Sin(Time.time * 8) : 0); }
            // sand in the eyes
            dustShown = Mathf.MoveTowards(dustShown, k.dusty > 0 && !k.Finished ? Mathf.Clamp01(k.dusty / 1.2f) : 0, dt * 3.2f); bool sand = dustShown > 0.004f; if (kSand.enabled != sand) kSand.enabled = kSand2.enabled = sand; if (sand) { float t = Time.time; kSand.color = H("F6DCAA").A(0.86f * dustShown); kSand2.color = H("D9A562").A(0.80f * dustShown); kSand.uvRect = new Rect(t * 0.55f, t * 0.07f, 1.5f, 0.85f); kSand2.uvRect = new Rect(t * 0.95f, -t * 0.05f, 0.9f, 0.5f); }
        }
    }
}
