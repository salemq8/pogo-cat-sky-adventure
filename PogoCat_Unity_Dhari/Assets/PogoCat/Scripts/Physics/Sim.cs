using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Anything that advances with the fixed physics clock.</summary>
    public interface ISimStep
    {
        int SimOrder { get; }
        void SimStep(float dt);
    }

    /// <summary>
    /// Single ordered fixed-step loop: platforms -> winds / obstacles -> pogo -> level logic.
    /// The game drives it from FixedUpdate; the headless level tester drives it directly with Physics.Simulate.
    /// </summary>
    public static class Sim
    {
        public const float Dt = 0.005f;            // 200 Hz
        static readonly List<ISimStep> items = new List<ISimStep>();
        static bool dirty;

        public static void Add(ISimStep s) { if (!items.Contains(s)) { items.Add(s); dirty = true; } }
        public static void Remove(ISimStep s) => items.Remove(s);
        public static void Clear() => items.Clear();

        public static void Step(float dt)
        {
            if (dirty) { items.Sort((a, b) => a.SimOrder.CompareTo(b.SimOrder)); dirty = false; }
            LevelClock.Time += dt;
            for (int i = 0; i < items.Count; i++)
            {
                var o = items[i] as Object;
                if (items[i] is Object && o == null) { items.RemoveAt(i--); continue; }
                items[i].SimStep(dt);
            }
        }
    }

    /// <summary>Fixed-step clock that all platforms and obstacles share. Restarting a level resets it.</summary>
    public static class LevelClock
    {
        public static float Time;
    }
}
