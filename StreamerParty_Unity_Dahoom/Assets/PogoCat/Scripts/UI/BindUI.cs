using System;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;
using static PogoCat.UIKit;

namespace PogoCat
{
    /// <summary>The page where every key and button can be changed, for keyboard, mouse and controller.</summary>
    public partial class GameUI
    {
        class BindSlot { public Binds.Act a; public int i; public RectTransform box, art; public Image glow; public Button b; }
        readonly List<BindSlot> slots = new List<BindSlot>(); int bindTab, bindRev = -1; Screens bindBack = Screens.Settings; TextMeshProUGUI padTitle; RectTransform bindDefaults;
        enum Ask { No, Settle, Listen, Release } Ask ask; BindSlot asked; float askLeft; RectTransform askRoot; Image askBar;
        /// <summary>The page is waiting for a button: nothing else may react to it.</summary>
        public bool Listening => ask != Ask.No; public int BindTab => bindTab; public void SetBindTab(int i) { bindTab = i; Show(Screens.Binds); }
        const float AskTime = 7;

        Selectable BindPage()
        {
            Veil(0.78f); Header(Loc.T("b_title"), "pad", Orange, " "); padTitle = subText; slots.Clear(); Selectable first = null; (string t, string i)[] tabs = { ("kc_pogo", "pogo"), ("kc_kart", "car"), ("b_general", "gear") };
            for (int i = 0; i < 3; i++) { int q = i; bool on = bindTab == i; var tb = Btn(screen, Loc.T(tabs[i].t), new Vector2(0.5f, 1), new Vector2((i - 1) * 470 * Dir, -194), new Vector2(440, 78), on ? Orange : NightTop, on ? OrangeEdge : Deep, on ? Color.white : Lilac, () => SetBindTab(q), 34, "ui_click", tabs[i].i); if (on) first = tb; }
            var card = Panel(screen, "Card", Mid, new Vector2(0, -66), new Vector2(1600, 684)).transform.parent; float d = Dir; var g = bindTab == 0 ? Binds.Group.Pogo : bindTab == 1 ? Binds.Group.Kart : Binds.Group.Both;
            Txt(card, Loc.T("b_key"), 30, Gold, Top, new Vector2(-30 * d, -16), new Vector2(440, 44), TextAlignmentOptions.Center, true, Top); Txt(card, Loc.T("c_pad"), 30, Gold, Top, new Vector2(490 * d, -16), new Vector2(440, 44), TextAlignmentOptions.Center, true, Top); int n = 0; const float r = 86;
            foreach (var a in Binds.All)
            {
                if (a.group != g) continue; float y = -66 - n * r; if (n % 2 == 0) Img(Rect(card, "Stripe", Top, new Vector2(0, y), new Vector2(1550, r - 4)), Round, Deep.A(0.5f), false, 1.4f); n++;
                Txt(card, Loc.T(a.name), 33, Cream, Top, new Vector2(-752 * d, y - r * 0.5f + 2), new Vector2(480, 60), Near, false, new Vector2(Ar ? 1 : 0, 0.5f)); for (int i = 0; i < (a.stick ? 2 : 4); i++) Slot(card, a, i, new Vector2((i < 2 ? -140 + i * 220 : 380 + (i - 2) * 220) * d, y - r * 0.5f + 2));
                if (a.stick) Keys(card, new[] { "g:ls", a == Binds.Fwd ? "g:up" : a == Binds.Back ? "g:down" : a == Binds.Left || a == Binds.KLeft ? "g:left" : "g:right" }, Top, new Vector2(490 * d, y - r * 0.5f + 2), 52);
            }
            if (bindTab == 2)
            {
                var s = SaveData.I; float y = -66 - n * r - 14; Section(card, Loc.T("c_pad"), 48, y, "pad", Orange); y -= 56; const float w = 1500; SliderRow(card, Loc.T("b_rumble"), y, w, 0, 1, s.rumble, v => { s.rumble = v; game.TestRumble(); }); SliderRow(card, Loc.T("b_dead"), y - 72, w, 0.05f, 0.4f, s.deadzone, v => s.deadzone = v); ChoiceRow(card, Loc.T("b_signs"), y - 144, w, new[] { Loc.T("b_auto"), "Xbox", "PlayStation" }, s.padSigns, v => { s.padSigns = v; Binds.Revision++; }, 0.42f); Txt(card, Loc.T("b_menukeys"), 25, Lilac, Low, new Vector2(0, 26), new Vector2(1480, 40), TextAlignmentOptions.Center, false);
            }
            Footer(true, HMove, (new[] { "Enter" }, new[] { "g:south" }, "h_change"), (new[] { "Esc" }, new[] { "g:east" }, "back")); var db = Btn(screen, Loc.T("b_default"), Low, new Vector2(0, 44), new Vector2(470, 64), Dim, Night, Cream, () => { Binds.Defaults(g); if (bindTab == 2) { SaveData.I.rumble = 1; SaveData.I.deadzone = 0.16f; SaveData.I.padSigns = 0; SaveData.I.Save(); } Show(Screens.Binds); Notice(Loc.T("b_defaulted"), "check", Teal); }, 30, "ui_click", "loop"); bindDefaults = (RectTransform)db.transform;
            bindRev = -1; TickBinds(); return slots.Count > 0 ? slots[0].b : first;
        }

        void Slot(Transform card, Binds.Act a, int i, Vector2 pos)
        {
            var r = Rect(card, "Slot " + a.id + i, Top, pos, new Vector2(204, 70), Mid); var glow = Img(Fill(r, "Glow", -6, -6, -6, -6), Round, Teal.A(0), false, 1.2f); var bg = Img(Fill(r, "Back"), Round, Deep, true, 1.2f); var s = new BindSlot { a = a, i = i, box = r, glow = glow };
            var b = r.gameObject.AddComponent<Button>(); b.transition = Selectable.Transition.None; b.targetGraphic = bg; b.onClick.AddListener(() => AskFor(s)); var f = r.gameObject.AddComponent<Feel>(); f.tint = bg; f.off = Deep; f.on = Violet; f.grow = 0.06f; s.b = b; s.art = Fill(r, "Art"); slots.Add(s);
        }

        void TickBinds()
        {
            if (Current != Screens.Binds) return;
            if (bindRev != Binds.Revision && ask == Ask.No) { bindRev = Binds.Revision; var p = Pads.Now; padTitle.text = p == null ? Loc.T("pad_none") : Loc.Fix(Loc.Raw("pad_on").Replace("{0}", Pads.Name(p))); padTitle.color = p == null ? Lilac : Teal; foreach (var s in slots) { Clear(s.art); string k = s.a.key[s.i]; if (k == "") Txt(s.art, "+", 40, Dim, Mid, Vector2.zero, new Vector2(80, 60)); else { float h = 50, w = KeyWidth(k, h); if (w > 184) h *= 184 / w; Keys(s.art, new[] { k }, Mid, Vector2.zero, h); } } }
            foreach (var s in slots) if (s.glow != null) s.glow.color = Teal.A(Mathf.MoveTowards(s.glow.color.a, ask == Ask.No && Binds.Lit(s.a, s.i) ? 1 : 0, Dt * 8)); TickAsk();
        }

        // ------------------------------------------------------------------------------------------------ waiting for the new button
        static InputSystemUIInputModule Module => EventSystem.current != null ? EventSystem.current.GetComponent<InputSystemUIInputModule>() : null;
        void AskFor(BindSlot s)
        {
            if (ask != Ask.No) return; bool pad = s.i >= 2; if (pad && Pads.Now == null) { Notice(Loc.T("pad_first"), "pad", Pink); AudioHub.I.Play("ui_back", 0.8f); return; }
            AudioHub.I.Play("ui_click", 0.9f); asked = s; ask = Ask.Settle; askLeft = AskTime; if (Module != null) Module.enabled = false; askRoot = Fill(screen, "Ask"); Img(Fill(askRoot, "Veil"), null, Deep.A(Dark(0.72f)), true); var c = Panel(askRoot, "Box", Mid, new Vector2(0, 10), new Vector2(980, 470), null, Gold).transform.parent; ((RectTransform)c).In(0, -50);
            Badge(c, pad ? "pad" : "keyboard", Orange, Top, new Vector2(0, -80), 112); Txt(c, Loc.T(pad ? "b_ask_pad" : "b_ask_key"), 50, Color.white, Top, new Vector2(0, -156), new Vector2(900, 70)); Txt(c, Loc.T(s.a.name), 42, Gold, Top, new Vector2(0, -230), new Vector2(900, 60)); var bar = Rect(c, "Bar", Top, new Vector2(0, -316), new Vector2(700, 14)); Img(bar, Round, Deep, false, 5); var fill = Rect(bar, "Fill", new Vector2(Side, 0.5f), Vector2.zero, new Vector2(700, 14)); askBar = Img(fill, Round, Teal, false, 5);
            float x = 0; void Hint(string key, string text, float at) { Keys(c, new[] { key }, Low, new Vector2(at - 118 * Dir, 66), 46); Txt(c, Loc.T(text), 28, Lilac, Low, new Vector2(at + 62 * Dir, 66), new Vector2(240, 50), Near, false, Mid); } bool can = s.a.key[s.i] != "" && s.a.key[s.i ^ 1] != ""; if (can) x = 220; Hint("Esc", "b_cancel", -x * Dir); if (can) Hint("Delete", "b_remove", x * Dir);
        }

        void TickAsk()
        {
            if (ask == Ask.No) return; bool pad = asked.i >= 2; var k = Keyboard.current;
            if (ask == Ask.Settle) { if (Binds.Quiet) ask = Ask.Listen; return; }
            if (ask == Ask.Release) { if (Binds.Quiet) { ask = Ask.No; if (Module != null) Module.enabled = true; bindRev = -1; StartCoroutine(Focus(asked.b)); } return; }
            askLeft -= Dt; if (askBar != null) askBar.rectTransform.sizeDelta = new Vector2(700 * Mathf.Clamp01(askLeft / AskTime), 14); if (askLeft <= 0 || (k != null && k.escapeKey.wasPressedThisFrame) || (pad && Pads.Now == null) || (!pad && Pads.Now != null && Pads.Now.buttonEast.wasPressedThisFrame)) { AudioHub.I.Play("ui_back", 0.8f); AskDone(); return; }
            if (k != null && k.deleteKey.wasPressedThisFrame) { if (Binds.Clear(asked.a, asked.i)) AudioHub.I.Play("ui_click", 0.9f); else Notice(Loc.T("b_last"), "warn", Pink); AskDone(); return; }
            string w = Binds.Caught(pad); if (w == null) return; if (Binds.Set(asked.a, asked.i, w, out var other)) { AudioHub.I.Play("perfect", 0.5f); if (other != null) Notice(Loc.Fix(Loc.Raw("b_traded").Replace("{0}", Loc.Raw(other.name))), "loop", Gold); } else { AudioHub.I.Play("ui_back", 0.8f); Notice(Loc.Fix(Loc.Raw("b_taken").Replace("{0}", Loc.Raw(other.name))), "warn", Pink); } AskDone();
        }
        void AskDone() { ask = Ask.Release; if (askRoot != null) Destroy(askRoot.gameObject); askRoot = null; }
        /// <summary>The page went away while it was waiting.</summary>
        void AskDrop() { if (ask == Ask.No) return; ask = Ask.No; askRoot = null; if (Module != null) Module.enabled = true; }

        // ------------------------------------------------------------------------------------------------ short messages over every screen
        RectTransform notice; float noticeFor;
        public string NoticeText { get; private set; } = "";
        public void Notice(string text, string icon, Color c)
        {
            if (notice != null) Destroy(notice.gameObject); NoticeText = text; notice = Rect(root, "Notice", Top, new Vector2(0, 120), new Vector2(600, 84), Top); notice.SetSiblingIndex(fade.transform.GetSiblingIndex()); Img(Fill(notice, "Shadow", -20, -30, -20, -10), Soft, new Color(0.05f, 0.01f, 0.12f, 0.6f), false, 1); Img(notice, Round, c, false, 1.1f); Img(Fill(notice, "Face", 4, 4, 4, 4), Round, Night, false, 1.2f); Badge(notice, icon, c, new Vector2(Side, 0.5f), new Vector2(46 * Dir, 0), 60);
            var t = Txt(notice, text, 34, Color.white, new Vector2(Side, 0.5f), new Vector2(90 * Dir, 0), new Vector2(1100, 60), Near, false); float w = Mathf.Min(1100, t.preferredWidth); t.rectTransform.sizeDelta = new Vector2(w + 4, 60); notice.sizeDelta = new Vector2(w + 130, 84); noticeFor = 3.6f;
        }
        void TickNotice() { if (notice == null) return; noticeFor -= Dt; float e = Mathf.Clamp01(Mathf.Min((3.6f - noticeFor) * 4, noticeFor * 4)); e = 1 - (1 - e) * (1 - e); notice.anchoredPosition = new Vector2(0, Mathf.Lerp(120, -22, e)); if (noticeFor <= 0) { Destroy(notice.gameObject); notice = null; } }
    }
}
