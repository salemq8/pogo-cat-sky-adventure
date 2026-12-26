using TMPro;
using UnityEngine;
using UnityEngine.UI;
using static PogoCat.UIKit;

namespace PogoCat
{
    /// <summary>The updates screen and its button in the corner of the main menu.</summary>
    public partial class GameUI
    {
        Button corner; TextMeshProUGUI cornerText; Image cornerFace, cornerEdge, cornerDot; TextMeshProUGUI upStatus, upDetail, upGoText; RectTransform upBar, upFill, upNotes; Button upGo, upPage; int upSeen = -1;
        public string UpdateStatus => upStatus != null ? upStatus.text : ""; public Button UpdateButton => upGo;

        void UpdateCorner()
        {
            corner = Btn(screen, " ", new Vector2(1 - Side, 1), new Vector2(-196 * Dir, -72), new Vector2(320, 78), Violet, VioletEdge, Color.white, () => Show(Screens.Updates), 33, "ui_click", "loop"); cornerText = corner.GetComponentInChildren<TextMeshProUGUI>(); cornerFace = corner.transform.Find("Face").GetComponent<Image>(); cornerEdge = corner.transform.Find("Edge").GetComponent<Image>();
            var d = Rect(corner.transform, "New", new Vector2(Ar ? 1 : 0, 1), new Vector2(Ar ? -8 : 8, -8), new Vector2(42, 42), Mid); cornerDot = Img(d, Circle, Red); Txt(d, "!", 30, Color.white, Mid, new Vector2(0, 1), new Vector2(36, 36)); Txt(screen, Updater.Version == "" ? Application.version : Updater.Version, 24, new Color(1, 1, 1, 0.85f), new Vector2(1 - Side, 0), new Vector2(-34 * Dir, 26), new Vector2(200, 34), Far, false).Outline(Ink, 0.2f); RefreshCorner(); corner.In(0, 90, 0.2f);
        }
        void RefreshCorner()
        {
            bool n = Updater.I != null && Updater.I.HasUpdate; cornerText.text = Loc.T(n ? "u_new" : "updates"); cornerFace.color = n ? Orange : Violet; cornerEdge.color = n ? OrangeEdge : VioletEdge; cornerDot.gameObject.SetActive(n);
        }

        Selectable Updates()
        {
            Veil(0.72f); Header(Loc.T("updates"), "loop", Violet, Loc.F("u_yours", Updater.Version)); var u = Updater.I; var card = Panel(screen, "Card", Mid, new Vector2(0, -6), new Vector2(1160, 740)).transform.parent; ((RectTransform)card).In(0, -80); Badge(card, "loop", Orange, Top, new Vector2(0, -74), 104);
            upStatus = Txt(card, "", 46, Gold, Top, new Vector2(0, -136), new Vector2(1060, 112)); upDetail = Txt(card, "", 28, Lilac, Top, new Vector2(0, -248), new Vector2(1000, 40), TextAlignmentOptions.Center, false); upNotes = Rect(card, "Notes", Top, new Vector2(0, -304), new Vector2(1000, 240));
            upBar = Rect(card, "Bar", Low, new Vector2(0, 170), new Vector2(900, 34)); Img(upBar, Round, Deep, false, 1.9f); upFill = Rect(upBar, "Fill", new Vector2(Side, 0.5f), Vector2.zero, new Vector2(34, 34)); Img(upFill, Round, Teal, false, 1.9f);
            upGo = Btn(card, " ", Low, new Vector2(0, 88), new Vector2(480, 110), Orange, OrangeEdge, Color.white, () => { if (u.step == Updater.Step.Failed && (u.trouble == Updater.Trouble.Folder || u.trouble == Updater.Trouble.Install)) Application.OpenURL(Updater.Page); else if (u.HasUpdate) u.Install(); else u.Check(); }, 48); upGoText = upGo.GetComponentInChildren<TextMeshProUGUI>();
            var back = Footer(true, HOk, HBack); upSeen = -1; if (u.step == Updater.Step.Idle || (u.step == Updater.Step.Failed && (u.trouble == Updater.Trouble.Offline || u.trouble == Updater.Trouble.Server)) || u.Nothing) u.Check(); TickUpdates(); return upGo.gameObject.activeSelf ? upGo : back;
        }

        void TickUpdates()
        {
            var u = Updater.I; if (u == null) return; if (Current == Screens.Title && corner != null) { if (upSeen != u.Revision) { upSeen = u.Revision; RefreshCorner(); } if (cornerDot.gameObject.activeSelf) cornerDot.rectTransform.localScale = Vector3.one * (1 + 0.14f * Mathf.Sin(Time.unscaledTime * 6)); return; }
            if (Current != Screens.Updates || upStatus == null) return; if (u.step == Updater.Step.Downloading) { upStatus.text = Loc.F("u_downloading", Mathf.FloorToInt(u.progress * 100).ToString()); upFill.sizeDelta = new Vector2(Mathf.Lerp(34, 900, u.progress), 34); if (u.info.size > 0) upDetail.text = Loc.F("u_size", $"{u.progress * u.info.size / 1048576f:F0} / {u.info.size / 1048576f:F0}"); }
            if (upSeen == u.Revision) return; upSeen = u.Revision; bool fail = u.step == Updater.Step.Failed, busy = u.Busy, getting = busy && u.step != Updater.Step.Checking; upBar.gameObject.SetActive(getting); upGo.gameObject.SetActive(!busy); if (u.step > Updater.Step.Downloading && getting) upFill.sizeDelta = new Vector2(900, 34); foreach (Transform c in upNotes) Destroy(c.gameObject);
            string k = u.step == Updater.Step.Checking || u.step == Updater.Step.Idle ? "u_checking" : u.step == Updater.Step.Latest ? (u.Nothing ? "u_none" : "u_latest") : u.step == Updater.Step.Available ? "u_available" : u.step == Updater.Step.Unpacking ? "u_unpacking" : u.step == Updater.Step.Ready || u.step == Updater.Step.Installing ? "u_ready" : u.trouble == Updater.Trouble.Offline ? "u_offline" : u.trouble == Updater.Trouble.Server ? "u_server" : u.trouble == Updater.Trouble.Download ? "u_faildown" : u.trouble == Updater.Trouble.Damaged ? "u_damaged" : u.trouble == Updater.Trouble.Folder ? "u_folder" : u.trouble == Updater.Trouble.Space ? "u_space" : "u_install";
            if (u.step != Updater.Step.Downloading) { upStatus.text = Loc.F(k, u.NeedMB.ToString()); upDetail.text = u.step == Updater.Step.Available ? Loc.Fix(Loc.Raw("u_theirs").Replace("{0}", u.info.version) + (u.info.size > 0 ? "  ·  " + Loc.Raw("u_size").Replace("{0}", $"{u.info.size / 1048576f:F0}") : "")) : u.Nothing && u.step == Updater.Step.Latest ? Loc.T("u_none2") : ""; } upStatus.color = fail ? Pink : u.step == Updater.Step.Latest ? Teal : Gold;
            upGoText.text = Loc.T(fail ? (u.trouble == Updater.Trouble.Folder || u.trouble == Updater.Trouble.Install ? "u_page" : "u_again") : u.HasUpdate ? "u_go" : "u_check"); if (!busy && Time.unscaledTime - ShownAt > 0.2f) upGo.Select();
            if (u.info != null && !fail && !getting && u.step != Updater.Step.Checking)
            {
                var notes = Ar ? u.info.notes_ar : u.info.notes_en; var al = Ar ? TextAlignmentOptions.Right : TextAlignmentOptions.Left; var a = new Vector2(Ar ? 1 : 0, 1); if (notes.Length > 0) Txt(upNotes, Loc.T("u_whatsnew"), 36, Color.white, a, new Vector2(-20 * -Dir, 0), new Vector2(900, 48), al);
                for (int i = 0; i < Mathf.Min(notes.Length, 4); i++) { var p = Rect(upNotes, "Paw", a, new Vector2(24 * Dir, -62 - i * 44), new Vector2(26, 26)); Img(p, Icon("paw"), Orange); Txt(upNotes, Loc.Fix(notes[i]), 28, Cream, a, new Vector2(64 * Dir, -52 - i * 44), new Vector2(890, 44), al, false); }
            }
            else if (getting) Txt(upNotes, Loc.T("u_safe"), 32, Lilac, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(900, 50), TextAlignmentOptions.Center, false);
        }

        /// <summary>First start after an update: say how it went.</summary>
        public void AfterUpdate() { if (Updater.JustUpdated == true) Toast(Loc.F("u_done", Updater.Version), Gold, 5, -440, 50); else if (Updater.JustUpdated == false) Toast(Loc.T("u_undone"), Pink, 6, -440, 46); }
    }
}
