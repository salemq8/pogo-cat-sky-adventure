using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>A box of moving air. Pushes with linear drag towards the local wind velocity.</summary>
    public class WindZoneVolume : MonoBehaviour
    {
        public static readonly List<WindZoneVolume> Active = new List<WindZoneVolume>();

        public Vector3 size = Vector3.one;
        public Vector3 wind;               // m/s, world space
        public float coupling = 0.55f;     // 1/s
        public float gustPeriod = 0f;      // s, 0 = constant
        public float gustPhase = 0f;
        public float gustDuty = 0.55f;

        void OnEnable() { if (!Active.Contains(this)) Active.Add(this); }
        void OnDisable() => Active.Remove(this);

        public float Strength(float time)
        {
            if (gustPeriod <= 0f) return 1f;
            float p = Mathf.Repeat(time / gustPeriod + gustPhase, 1f);
            float ramp = 0.5f / gustPeriod;
            return Mathf.Clamp01(Mathf.Min(p / ramp, (gustDuty - p) / ramp));
        }

        public float CurrentStrength => Strength(LevelClock.Time);

        public bool Contains(Vector3 p)
        {
            Vector3 l = transform.InverseTransformPoint(p);
            return Mathf.Abs(l.x) < size.x * 0.5f && Mathf.Abs(l.y) < size.y * 0.5f && Mathf.Abs(l.z) < size.z * 0.5f;
        }

        /// <summary>Only the component along the wind is blown; the rest of the motion stays ballistic.</summary>
        public Vector3 AccelerationOn(Vector3 v)
        {
            float s = CurrentStrength;
            if (s <= 0f) return Vector3.zero;
            Vector3 dir = wind.normalized;
            float along = Vector3.Dot(wind * s - v, dir);
            return dir * (Mathf.Max(0f, along) * coupling);
        }
    }
}
