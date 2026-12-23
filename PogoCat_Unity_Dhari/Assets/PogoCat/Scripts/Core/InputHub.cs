using UnityEngine;
using UnityEngine.InputSystem;

namespace PogoCat
{
    /// <summary>Keyboard + mouse and any gamepad, read directly every frame.</summary>
    public static class InputHub
    {
        public static bool UsingGamepad { get; private set; }
        public static Vector2 Move, Look; public static bool Jump, Brake, PausePressed, RestartPressed, BackPressed;
        /// <summary>Driving: gas or brake, steering, drift, use item, look behind.</summary>
        public static float Gas, Steer; public static bool Drift, Item, Behind;

        public static void Poll(float dt, bool allowLook)
        {
            var k = Keyboard.current; var m = Mouse.current; var g = Gamepad.current; Vector2 mv = Vector2.zero, lk = Vector2.zero; Jump = Brake = PausePressed = RestartPressed = BackPressed = false; bool kb = false, pad = false;
            if (k != null)
            {
                if (k.wKey.isPressed || k.upArrowKey.isPressed) mv.y += 1; if (k.sKey.isPressed || k.downArrowKey.isPressed) mv.y -= 1; if (k.dKey.isPressed || k.rightArrowKey.isPressed) mv.x += 1; if (k.aKey.isPressed || k.leftArrowKey.isPressed) mv.x -= 1; mv = Vector2.ClampMagnitude(mv, 1);
                Jump |= k.spaceKey.isPressed; Brake |= k.leftShiftKey.isPressed || k.rightShiftKey.isPressed; PausePressed |= k.escapeKey.wasPressedThisFrame || k.pKey.wasPressedThisFrame; RestartPressed |= k.rKey.wasPressedThisFrame; BackPressed |= k.escapeKey.wasPressedThisFrame; kb = k.anyKey.isPressed;
            }
            if (m != null) { if (allowLook) { lk += m.delta.ReadValue() * 0.075f; Jump |= m.leftButton.isPressed; Brake |= m.rightButton.isPressed; } if (m.delta.ReadValue().sqrMagnitude > 25 || m.leftButton.isPressed) kb = true; }
            if (g != null)
            {
                Vector2 l = g.leftStick.ReadValue(), r = g.rightStick.ReadValue(), d = g.dpad.ReadValue(); if (d.sqrMagnitude > 0.1f) l = d; if (l.magnitude > 0.16f) { mv += l.normalized * Mathf.InverseLerp(0.16f, 0.95f, l.magnitude); pad = true; } if (r.magnitude > 0.16f) { if (allowLook) lk += new Vector2(r.x, r.y * 0.7f) * (150 * dt); pad = true; }
                Jump |= g.buttonSouth.isPressed || g.rightTrigger.isPressed; Brake |= g.buttonEast.isPressed || g.leftTrigger.isPressed; PausePressed |= g.startButton.wasPressedThisFrame; RestartPressed |= g.selectButton.wasPressedThisFrame; BackPressed |= g.buttonEast.wasPressedThisFrame; pad |= g.buttonSouth.isPressed || g.buttonEast.isPressed || g.startButton.isPressed;
            }
            Move = Vector2.ClampMagnitude(mv, 1); Look = lk; Drive(k, m, g, allowLook); if (pad) UsingGamepad = true; else if (kb) UsingGamepad = false;
        }

        static void Drive(Keyboard k, Mouse m, Gamepad g, bool racing)
        {
            Gas = Steer = 0; Drift = Item = Behind = false;
            if (k != null)
            {
                if (k.wKey.isPressed || k.upArrowKey.isPressed) Gas += 1; if (k.sKey.isPressed || k.downArrowKey.isPressed) Gas -= 1; if (k.dKey.isPressed || k.rightArrowKey.isPressed) Steer += 1; if (k.aKey.isPressed || k.leftArrowKey.isPressed) Steer -= 1;
                Drift |= k.spaceKey.isPressed || k.leftShiftKey.isPressed || k.rightShiftKey.isPressed; Item |= k.eKey.isPressed || k.leftCtrlKey.isPressed || k.rightCtrlKey.isPressed || k.enterKey.isPressed; Behind |= k.qKey.isPressed;
            }
            if (m != null && racing) Item |= m.leftButton.isPressed;
            if (g != null)
            {
                float x = g.leftStick.ReadValue().x, d = g.dpad.ReadValue().x; if (Mathf.Abs(d) > 0.3f) x = d; if (Mathf.Abs(x) > 0.12f) Steer += Mathf.Sign(x) * Mathf.InverseLerp(0.12f, 0.92f, Mathf.Abs(x)); Gas += Mathf.Max(g.rightTrigger.ReadValue(), g.buttonSouth.isPressed ? 1 : 0) - Mathf.Max(g.leftTrigger.ReadValue(), g.buttonEast.isPressed ? 1 : 0);
                Drift |= g.rightShoulder.isPressed || g.leftShoulder.isPressed; Item |= g.buttonWest.isPressed; Behind |= g.buttonNorth.isPressed;
            }
            Gas = Mathf.Clamp(Gas, -1, 1); Steer = Mathf.Clamp(Steer, -1, 1);
        }

        public static void Rumble(float low, float high) { if (Gamepad.current != null && UsingGamepad) Gamepad.current.SetMotorSpeeds(low, high); }
        public static void StopRumble() { if (Gamepad.current != null) Gamepad.current.ResetHaptics(); }
    }
}
