using System;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Every physical constant of the pogo stick, in SI units (kg, m, s, N).</summary>
    [Serializable]
    public class PogoTuning
    {
        [Header("Mass distribution")]
        public float mass = 6f;                       // 4.5 kg cat + 1.5 kg stick
        public float comHeight = 0.95f;               // centre of mass above the foot tip (spring relaxed)
        public Vector3 inertia = new Vector3(0.48f, 0.16f, 0.48f); // kg m^2 about the centre of mass
        public float riderShift = 0.035f;             // how far the cat can shift the centre of mass sideways

        [Header("Spring leg")]
        public float springK = 1944f;                 // N/m  -> sqrt(k/m) = 18 rad/s
        public float springDamping = 11f;             // N s/m -> about 15-20 % energy lost per bounce
        public float progressiveStart = 0.30f;        // m, the coil starts binding here
        public float progressiveK = 26000f;           // N/m^2
        public float maxTravel = 0.42f;               // m, hard bump stop
        public float bumpStopK = 26000f;
        public float bumpStopDamping = 260f;
        public float footRadius = 0.07f;
        public float hipHeight = 0.62f;               // where the leg enters the tube

        [Header("Rider muscles (energy added or removed while the spring extends)")]
        public float idleHeight = 0.70f;              // m of foot clearance the cat maintains by itself
        public float jumpHeight = 2.10f;              // holding jump
        public float perfectHeight = 2.75f;           // jump pressed right on touchdown
        public float softHeight = 0.28f;              // holding brake
        public float muscleWork = 82f;                // J per bounce
        public float perfectWork = 135f;
        public float absorbWork = 30f;                // J the knees soak up per bounce when relaxed
        public float brakeAbsorbWork = 160f;
        public float perfectWindow = 0.11f;           // s either side of touchdown

        [Header("Balance and steering")]
        public float maxSpeed = 4.7f;                 // m/s the cat will lean for
        public float maxSpeedChange = 4.3f;           // m/s per bounce the cat will ask for
        public float maxLean = 33f;                   // deg
        public float balanceFrequency = 15f;          // rad/s of the balance reflex
        public float maxBalanceTorque = 46f;          // N m
        public float maxYawTorque = 5f;
        public float airSteer = 2.6f;                 // m/s^2 tail steering
        public float airSettle = 0.9f;                // m/s^2 when no direction is held
        public float airDrag = 0.018f;                // quadratic drag, 1/m

        [Header("Contact")]
        public float defaultFriction = 1.15f;
        public float minContactCos = 0.40f;
    }
}
