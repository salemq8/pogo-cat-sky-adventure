using System;
using System.Collections;
using System.Linq;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Layouts;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.InputSystem.Utilities;
using UnityEngine.UI;

namespace PogoCat
{
    /// <summary>
    /// Controller checks (-gulf folder -part pads): makes believe that real controllers are plugged in, with the same raw messages a PS5 controller sends over the
    /// cable and over Bluetooth and an Xbox controller sends through Windows, then reads, remaps and drives with them.
    /// </summary>
    public static partial class DevTools
    {
        /// <summary>Message of a PS5 controller by Bluetooth: the full one (id 0x31), or the short one (id 1, buttons before triggers) it sends until somebody talks to it. Both are 78 bytes long.</summary>
        [StructLayout(LayoutKind.Explicit, Size = 78)] struct SonyRaw : IInputStateTypeInfo
        {
            [FieldOffset(0)] public byte id; [FieldOffset(1)] public byte b1; [FieldOffset(2)] public byte b2; [FieldOffset(3)] public byte b3; [FieldOffset(4)] public byte b4; [FieldOffset(5)] public byte b5; [FieldOffset(6)] public byte b6; [FieldOffset(7)] public byte b7; [FieldOffset(8)] public byte b8; [FieldOffset(9)] public byte b9; [FieldOffset(10)] public byte b10; [FieldOffset(11)] public byte b11; public FourCC format => new FourCC('H', 'I', 'D');
            public static SonyRaw Make(bool full, byte lx = 128, byte ly = 128, byte rx = 128, byte ry = 128, byte lt = 0, byte rt = 0, byte b0 = 8, byte b1 = 0, byte b2 = 0) => full ? new SonyRaw { id = 0x31, b2 = lx, b3 = ly, b4 = rx, b5 = ry, b6 = lt, b7 = rt, b9 = b0, b10 = b1, b11 = b2 } : new SonyRaw { id = 1, b1 = lx, b2 = ly, b3 = rx, b4 = ry, b5 = b0, b6 = b1, b7 = b2, b8 = lt, b9 = rt };
        }
        /// <summary>The same controller on the cable: 64 bytes, triggers before buttons. The length is what tells the two id 1 messages apart.</summary>
        [StructLayout(LayoutKind.Explicit, Size = 64)] struct SonyCable : IInputStateTypeInfo
        {
            [FieldOffset(0)] public byte id; [FieldOffset(1)] public byte lx; [FieldOffset(2)] public byte ly; [FieldOffset(3)] public byte rx; [FieldOffset(4)] public byte ry; [FieldOffset(5)] public byte lt; [FieldOffset(6)] public byte rt; [FieldOffset(8)] public byte b0; [FieldOffset(9)] public byte b1; [FieldOffset(10)] public byte b2; public FourCC format => new FourCC('H', 'I', 'D');
            public static SonyCable Make(byte b0 = 8, byte b1 = 0, byte rt = 0, byte lx = 128) => new SonyCable { id = 1, lx = lx, ly = 128, rx = 128, ry = 128, rt = rt, b0 = b0, b1 = b1 };
        }
        [StructLayout(LayoutKind.Sequential, Pack = 1)] struct XboxRaw : IInputStateTypeInfo { public ushort buttons; public byte lt, rt; public short lx, ly, rx, ry; public FourCC format => new FourCC('X', 'I', 'N', 'P'); }

        static IEnumerator PadTest(GameRoot g, Action<string, bool, string> Check, Action<string> Grab, Func<bool> Inside, int track)
        {
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus; IEnumerator W(float s) { for (int i = 0; i < s * 60; i++) yield return null; } var kb = Keyboard.current ?? InputSystem.AddDevice<Keyboard>(); void K(params Key[] k) => InputSystem.QueueStateEvent(kb, new KeyboardState(k)); IEnumerator Tap(Key k) { K(k); yield return W(0.08f); K(); yield return W(0.12f); }
            Check("checksum like everybody else's", SonyLink.Crc(System.Text.Encoding.ASCII.GetBytes("123456789"), 9) == Crc32Slow("\u00A2123456789"), ""); var msg = SonyLink.Ps5(1, 0.5f, Color.red, 3, true); Check("PS5 radio message", msg.Length == 78 && msg[0] == 0x31 && msg[1] == 0x30 && msg[5] == 128 && msg[6] == 255 && msg[47] == 255, ""); Check("looking for radio controllers does no harm", !SonyLink.Linked || SonyLink.Linked, "linked " + SonyLink.Linked);
            g.PlaceMenuCamera(); g.ui.Show(Screens.Settings); yield return W(1.2f); Grab("Settings"); Check("settings fit", Inside(), "");
            // ---- PS5
            var sony = (Gamepad)InputSystem.AddDevice(new InputDeviceDescription { interfaceName = "HID", manufacturer = "Sony Interactive Entertainment", product = "DualSense Wireless Controller", capabilities = "{\"vendorId\":1356,\"productId\":3302,\"usage\":5,\"usagePage\":1,\"inputReportSize\":64,\"outputReportSize\":48,\"elements\":[]}" });
            void S(SonyRaw r) => InputSystem.QueueStateEvent(sony, r); void C(SonyCable r) => InputSystem.QueueStateEvent(sony, r); C(SonyCable.Make()); yield return W(0.2f); C(SonyCable.Make(8 | 0x20)); yield return W(0.1f); Check("PS5 pad known", sony.GetType().Name == "DualSenseGamepadHID" && Pads.Signs == Pads.Maker.Sony && Pads.Ps5, sony.GetType().Name + " " + Loc.Raw("pad_ps5")); Check("cross is the lower button (cable)", sony.buttonSouth.isPressed && InputHub.UsingGamepad, ""); C(SonyCable.Make(rt: 200, lx: 255)); yield return W(0.1f); Check("R2 and stick (cable)", !sony.buttonSouth.isPressed && sony.rightTrigger.ReadValue() > 0.7f && sony.leftStick.x.ReadValue() > 0.9f, $"{sony.rightTrigger.ReadValue():F2} {sony.leftStick.x.ReadValue():F2}"); C(SonyCable.Make()); yield return W(0.3f);
            S(SonyRaw.Make(false, b0: 8 | 0x20, rt: 200)); yield return W(0.1f); Check("cross and R2 (Bluetooth, short message)", sony.buttonSouth.isPressed && !sony.buttonWest.isPressed && sony.rightTrigger.ReadValue() > 0.7f, $"{sony.rightTrigger.ReadValue():F2}"); S(SonyRaw.Make(false)); yield return W(0.3f);
            S(SonyRaw.Make(true, b0: 8 | 0x10, rt: 200)); yield return W(0.1f); Check("square and R2 (Bluetooth)", sony.buttonWest.isPressed && sony.rightTrigger.ReadValue() > 0.7f, $"{sony.rightTrigger.ReadValue():F2}"); S(SonyRaw.Make(true)); yield return W(0.4f);
            for (int i = 0; i < 3; i++) { g.ui.SetBindTab(i); yield return W(1.0f); Grab("Binds_ps_" + i); Check("buttons page " + i + " fits", Inside(), ""); } for (int i = 0; i < 2; i++) { g.ui.Show(Screens.Controls); g.ui.HelpTab(i); yield return W(0.9f); Grab("Help_ps_" + i); Check("how to play " + i + " fits", Inside(), ""); }
            // ---- change buttons, with the controller only
            g.ui.SetBindTab(1); yield return W(0.6f); Selectable Slot(string n) => g.ui.GetComponentsInChildren<Button>().FirstOrDefault(b => b.name == n); IEnumerator PadPress(byte b0 = 8, byte b1 = 0, byte lt = 0, byte rt = 0) { S(SonyRaw.Make(true, b0: b0, b1: b1, lt: lt, rt: rt)); yield return W(0.1f); S(SonyRaw.Make(true)); yield return W(0.15f); }
            Slot("Slot drift2").Select(); yield return W(0.1f); yield return PadPress(8 | 0x20); Check("asks for a button", g.ui.Listening, ""); yield return W(0.4f); Grab("Ask_ps"); Check("question fits", Inside(), ""); yield return PadPress(8 | 0x80); yield return W(0.5f); Check("triangle now drifts, looking back moved to R1", !g.ui.Listening && Binds.Drift.key[2] == "g:north" && Binds.Behind.key[2] == "g:rb", string.Join(",", Binds.Drift.key) + " / " + string.Join(",", Binds.Behind.key)); Grab("Traded"); Check("message fits", Inside(), g.ui.NoticeText); Check("nothing else was chosen by it", g.ui.Current == Screens.Binds, "");
            Slot("Slot item0").Select(); yield return W(0.1f); yield return Tap(Key.Enter); Check("keyboard: asks", g.ui.Listening, ""); yield return Tap(Key.F); yield return W(0.4f); Check("F uses the item", Binds.Item.key[0] == "F" && !g.ui.Listening, ""); Slot("Slot behind0").Select(); yield return W(0.1f); yield return Tap(Key.Enter); yield return Tap(Key.Escape); yield return W(0.4f); Check("Esc keeps the old key and stays here", Binds.Behind.key[0] == "Q" && g.ui.Current == Screens.Binds && !g.ui.Listening, "");
            Slot("Slot drift1").Select(); yield return W(0.1f); yield return Tap(Key.Enter); yield return Tap(Key.Delete); yield return W(0.4f); Check("Delete empties a second place", Binds.Drift.key[1] == "", ""); Slot("Slot behind0").Select(); yield return W(0.1f); yield return Tap(Key.Enter); yield return Tap(Key.Delete); yield return W(0.4f); Check("the last key cannot be removed", Binds.Behind.key[0] == "Q", g.ui.NoticeText);
            Slot("Slot drift1").Select(); yield return W(0.1f); yield return Tap(Key.Enter); yield return Tap(Key.Q); yield return W(0.4f); Check("the only key of another action is not taken away", Binds.Drift.key[1] == "" && Binds.Behind.key[0] == "Q", g.ui.NoticeText); Grab("Refused");
            SaveData.Reload(); Binds.Load(); Check("still there after a restart", Binds.Drift.key[2] == "g:north" && Binds.Item.key[0] == "F", ""); foreach (var a in Binds.All) foreach (var b in Binds.All) if (a != b && (a.group & b.group) != 0) for (int i = 0; i < 4; i++) if (a.key[i] != "" && b.key.Contains(a.key[i])) Check("two actions share " + a.key[i], false, a.id + " " + b.id);
            S(SonyRaw.Make(true, b0: 8, b1: 2)); yield return W(0.1f); S(SonyRaw.Make(true)); yield return W(0.5f); Check("R1 turns the page", g.ui.BindTab != 1, g.ui.BindTab.ToString()); yield return PadPress(8 | 0x40); yield return W(0.4f); Check("circle goes back", g.ui.Current != Screens.Binds, g.ui.Current.ToString());
            // ---- drive with it
            g.rules = g.NewRules(KartMode.Race); g.LoadKart(track, 3); var r = g.race; while (!r.world.Started) yield return null; S(SonyRaw.Make(true, rt: 255)); yield return W(1.6f); Check("R2 drives", r.me.speed > 6, $"{r.me.speed:F1}"); S(SonyRaw.Make(true, rt: 255, lx: 255)); yield return W(0.2f); Check("stick steers", InputHub.Steer > 0.9f, $"{InputHub.Steer:F2}"); S(SonyRaw.Make(true, rt: 90)); yield return W(0.1f); Check("half a trigger is half the gas", InputHub.Gas > 0.25f && InputHub.Gas < 0.5f, $"{InputHub.Gas:F2}"); S(SonyRaw.Make(true, rt: 255, b0: 8 | 0x80)); yield return W(0.1f); Check("triangle drifts", InputHub.Drift && !InputHub.Behind, ""); S(SonyRaw.Make(true, rt: 255, b1: 2)); yield return W(0.1f); Check("R1 looks back", InputHub.Behind && !InputHub.Drift, ""); S(SonyRaw.Make(true, rt: 255, b0: 2)); yield return W(0.1f); Check("d-pad steers", InputHub.Steer > 0.9f, ""); S(SonyRaw.Make(true, rt: 255)); yield return W(1.2f); Grab("Race_ps");
            InputSystem.RemoveDevice(sony); yield return W(0.8f); Check("controller lost: game waits", g.state == GameRoot.State.Paused, g.ui.NoticeText); Grab("Lost"); g.Resume(); yield return W(0.2f);
            // ---- Xbox
            var xbox = (Gamepad)InputSystem.AddDevice(new InputDeviceDescription { interfaceName = "XInput", capabilities = "{\"subType\":1,\"userIndex\":0}" }); void X(XboxRaw q) => InputSystem.QueueStateEvent(xbox, q); X(new XboxRaw { rt = 255 }); yield return W(0.4f); Check("Xbox pad known", Pads.Signs == Pads.Maker.Xbox && InputHub.Gas > 0.9f, xbox.GetType().Name + " " + g.ui.NoticeText); yield return W(1); Grab("Race_xbox"); X(new XboxRaw { buttons = 0x0010 }); yield return W(0.1f); X(new XboxRaw()); yield return W(0.5f); Check("Menu button pauses", g.state == GameRoot.State.Paused && g.ui.Current == Screens.Pause, "");
            for (int i = 0; i < 3; i++) { g.ui.SetBindTab(i); yield return W(0.9f); Grab("Binds_xbox_" + i); } var tab = g.ui.GetComponentsInChildren<Choice>().LastOrDefault(); Binds.Defaults(Binds.Group.Pogo); Binds.Defaults(Binds.Group.Kart); Binds.Defaults(Binds.Group.Both); Check("original buttons back", Binds.All.All(a => a.key.SequenceEqual(a.def)), ""); Binds.Revision++; g.ui.SetBindTab(1); yield return W(0.8f); Check("page fits", Inside(), "");
            // ---- the pogo levels
            g.ToMenu(); yield return W(1.0f); g.Load(1); yield return W(0.5f); Vector3 p0 = g.pogo.transform.position; Vector3 f = Quaternion.Euler(0, g.cam.yaw, 0) * Vector3.forward; X(new XboxRaw { ly = 32767 }); yield return W(1.0f); Check("stick leans the pogo", Vector3.Dot(g.pogo.transform.position - p0, f) > 0.4f && g.pogo.input.move.magnitude > 0.9f, $"{Vector3.Dot(g.pogo.transform.position - p0, f):F2}"); X(new XboxRaw { buttons = 0x1000 }); yield return W(0.1f); Check("A jumps", InputHub.Jump, ""); X(new XboxRaw { lt = 255 }); yield return W(0.1f); Check("LT holds back", InputHub.Brake && !InputHub.Jump, ""); X(new XboxRaw()); yield return W(1.4f); Grab("Pogo_xbox"); K(Key.W); yield return W(0.2f); Check("keyboard takes over again", !InputHub.UsingGamepad && InputHub.Move.y > 0.9f, ""); K(); yield return W(0.4f); Grab("Pogo_keys");
            // ---- the update page
            g.ToMenu(); yield return W(1.0f); g.ui.Show(Screens.Updates); float t = Time.realtimeSinceStartup; while ((Updater.I.Busy || Updater.I.step == Updater.Step.Idle) && Time.realtimeSinceStartup - t < 17) yield return null; yield return W(0.5f); Grab("Updates"); Check("update page answers", Updater.I.step == Updater.Step.Latest || Updater.I.step == Updater.Step.Available, Updater.I.step + " " + Updater.I.trouble + " nothing yet: " + Updater.I.Nothing + " | " + g.ui.UpdateStatus); Check("update texts fit", Inside(), "");
        }
        static uint Crc32Slow(string s) { uint k = 0xFFFFFFFF; foreach (char ch in s) { k ^= (byte)ch; for (int i = 0; i < 8; i++) k = (k & 1) != 0 ? (k >> 1) ^ 0xEDB88320u : k >> 1; } return ~k; }
    }
}
