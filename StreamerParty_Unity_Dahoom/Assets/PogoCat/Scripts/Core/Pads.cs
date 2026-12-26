using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.DualShock;
using UnityEngine.InputSystem.LowLevel;

namespace PogoCat
{
    /// <summary>The controller in the player's hands: Sony (PS4, PS5), Xbox, or anything else that looks like one. Knows which signs are printed on it, shakes it and lights it up.</summary>
    public static class Pads
    {
        public enum Maker { Xbox, Sony }
        /// <summary>Something for the player to read: a controller came or went.</summary>
        public static bool Came, Gone; public static string LastName { get; private set; } = ""; static bool ready; static Gamepad seen; static Maker seenMaker; static bool seenPs5;

        public static void Init()
        {
            if (ready) return; ready = true; InputSystem.onDeviceChange += (d, c) =>
            {
                if (!(d is Gamepad g)) return; if (c == InputDeviceChange.Added || c == InputDeviceChange.Reconnected) { LastName = Name(g); Came = true; SonyLink.Look(); lit = false; }
                else if (c == InputDeviceChange.Removed || c == InputDeviceChange.Disconnected) { LastName = Name(g); if (InputHub.UsingGamepad && (g == seen || Gamepad.all.Count == 0)) Gone = true; }
            };
            if (Gamepad.all.Count > 0) SonyLink.Look();
        }
        public static Gamepad Now => Gamepad.current ?? (Gamepad.all.Count > 0 ? Gamepad.all[0] : null);
        static bool IsSony(Gamepad g) => g is DualShockGamepad || (g != null && ((g.description.manufacturer ?? "").Contains("Sony") || (g.description.product ?? "").Contains("DualS")));
        static bool IsPs5(Gamepad g) => g != null && (g.GetType().Name.Contains("DualSense") || (g.description.product ?? "").Contains("DualSense"));
        /// <summary>Whose signs to show. The player may choose, since some programs make a Sony controller look like an Xbox one.</summary>
        public static Maker Signs => SaveData.I.padSigns == 1 ? Maker.Xbox : SaveData.I.padSigns == 2 ? Maker.Sony : IsSony(Now) ? Maker.Sony : Maker.Xbox;
        public static bool Ps5 => Now == null || !IsSony(Now) || IsPs5(Now);
        public static string Name(Gamepad g)
        {
            if (g == null) return ""; if (IsPs5(g)) return Loc.Raw("pad_ps5"); if (IsSony(g)) return Loc.Raw(g.GetType().Name.Contains("Shock3") ? "pad_ps3" : "pad_ps4"); string t = g.GetType().Name; if (t.Contains("XInput") || t.Contains("Xbox") || (g.description.interfaceName ?? "") == "XInput") return Loc.Raw("pad_xbox"); if (t.Contains("Switch")) return Loc.Raw("pad_switch"); return Loc.Raw("pad_any");
        }

        static float low, high, sentLow = -1, sentHigh = -1, wait; static bool lit; static Color light = new Color(1, 0.35f, 0.05f), sentLight;
        /// <summary>Colour of the light on a Sony controller.</summary>
        public static void Light(Color c) { light = new Color(c.r * c.r, c.g * c.g, c.b * c.b); }
        public static void Rumble(float l, float h) { float k = SaveData.I.rumble; low = Mathf.Clamp01(l * k); high = Mathf.Clamp01(h * k); }

        /// <summary>Once a frame. Sends at most 30 orders a second, radio controllers choke on more.</summary>
        public static void Tick(float dt)
        {
            var g = Now; if (g != seen || Signs != seenMaker || Ps5 != seenPs5) { if (g != seen) { sentLow = -1; lit = false; } seen = g; seenMaker = Signs; seenPs5 = Ps5; Binds.Revision++; }
            wait -= dt; if (g == null || wait > 0) return; bool stop = low <= 0.004f && high <= 0.004f, move = Mathf.Abs(low - sentLow) > 0.02f || Mathf.Abs(high - sentHigh) > 0.02f || (stop && (sentLow > 0 || sentHigh > 0)), paint = IsSony(g) && (!lit || light != sentLight); if (!move && !paint) return; wait = 0.033f; Send(g);
        }
        static void Send(Gamepad g)
        {
            sentLow = low; sentHigh = high; sentLight = light; lit = true; if (IsSony(g) && SonyLink.Send(low, high, light)) return; if (g is DualShock4GamepadHID d) d.SetMotorSpeedsAndLightBarColor(low, high, light); else if (g is DualSenseGamepadHID s) s.SetMotorSpeedsAndLightBarColor(low, high, light); else g.SetMotorSpeeds(low, high);
        }
        public static void Stop() { low = high = 0; var g = Now; if (g != null && (sentLow > 0 || sentHigh > 0)) Send(g); }
        public static void Quit() { Stop(); SonyLink.Close(); }
    }
}
