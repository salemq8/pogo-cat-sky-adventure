using UnityEngine;
using UnityEngine.InputSystem;

namespace PogoCat
{
    /// <summary>Keyboard + mouse and any controller, read directly every frame through the buttons the player chose (see Binds).</summary>
    public static class InputHub
    {
        public static bool UsingGamepad { get; private set; }
        public static Vector2 Move, Look; public static bool Jump, Brake, PausePressed, RestartPressed, BackPressed;
        /// <summary>Driving: gas or brake, steering, drift, use item, look behind.</summary>
        public static float Gas, Steer; public static bool Drift, Item, Behind;
        /// <summary>Shoulder buttons turn the pages of a menu: -1 or 1.</summary>
        public static int Page;

        static Vector2 Stick(Vector2 v, float full = 0.95f) { float dead = SaveData.I.deadzone, m = v.magnitude; return m <= dead ? Vector2.zero : v / m * Mathf.InverseLerp(dead, full, m); }

        public static void Poll(float dt, bool playing)
        {
            Binds.Ready(); Pads.Init(); var k = Keyboard.current; var m = Mouse.current; var g = Pads.Now; Vector2 mv = Vector2.zero, lk = Vector2.zero; bool kb = false, pad = false; Binds.MouseOn = playing;
            mv = Vector2.ClampMagnitude(new Vector2(Binds.Get(Binds.Right) - Binds.Get(Binds.Left), Binds.Get(Binds.Fwd) - Binds.Get(Binds.Back)), 1); Jump = Binds.Held(Binds.Jump); Brake = Binds.Held(Binds.Brake); BackPressed = k != null && k.escapeKey.wasPressedThisFrame; PausePressed = BackPressed || Binds.Pressed(Binds.Pause); RestartPressed = Binds.Pressed(Binds.Reset); Page = 0; Gas = Binds.Get(Binds.Gas) - Binds.Get(Binds.Slow); Steer = Binds.Get(Binds.KRight) - Binds.Get(Binds.KLeft); Drift = Binds.Held(Binds.Drift); Item = Binds.Held(Binds.Item) || Binds.Extra("m:left", Binds.Group.Kart) || Binds.Extra("Enter", Binds.Group.Kart); Behind = Binds.Held(Binds.Behind);
            if (k != null) kb = k.anyKey.isPressed; if (m != null) { Vector2 d = m.delta.ReadValue(); if (playing) lk += d * 0.075f; if (d.sqrMagnitude > 25 || m.leftButton.isPressed || m.rightButton.isPressed) kb = true; }
            if (g != null)
            {
                Vector2 l = g.leftStick.ReadValue(), r = Stick(g.rightStick.ReadValue()), dp = Binds.Dpad(Binds.Group.Pogo), dk = Binds.Dpad(Binds.Group.Kart); mv += dp.sqrMagnitude > 0.1f ? dp.normalized : Stick(l); if (r != Vector2.zero && playing) lk += new Vector2(r.x, r.y * 0.7f) * (150 * dt);
                float sx = Mathf.Abs(dk.x) > 0.3f ? dk.x : Mathf.Abs(l.x) > SaveData.I.deadzone * 0.75f ? Mathf.Sign(l.x) * Mathf.InverseLerp(SaveData.I.deadzone * 0.75f, 0.92f, Mathf.Abs(l.x)) : 0; Steer += sx; BackPressed |= g.buttonEast.wasPressedThisFrame; if (g.leftShoulder.wasPressedThisFrame) Page = -1; else if (g.rightShoulder.wasPressedThisFrame) Page = 1;
                pad = l.magnitude > 0.3f || r != Vector2.zero || g.dpad.ReadValue().sqrMagnitude > 0.1f || g.buttonSouth.isPressed || g.buttonEast.isPressed || g.buttonWest.isPressed || g.buttonNorth.isPressed || g.startButton.isPressed || g.selectButton.isPressed || g.leftShoulder.isPressed || g.rightShoulder.isPressed || g.leftTrigger.ReadValue() > 0.3f || g.rightTrigger.ReadValue() > 0.3f;
            }
            Move = Vector2.ClampMagnitude(mv, 1); Look = lk; Gas = Mathf.Clamp(Gas, -1, 1); Steer = Mathf.Clamp(Steer, -1, 1); bool was = UsingGamepad; if (pad) UsingGamepad = true; else if (kb) UsingGamepad = false; if (was != UsingGamepad) Binds.Revision++; Pads.Tick(dt);
        }

        public static void Rumble(float low, float high) { if (UsingGamepad) Pads.Rumble(low, high); else Pads.Rumble(0, 0); }
        public static void StopRumble() => Pads.Stop();
    }
}
