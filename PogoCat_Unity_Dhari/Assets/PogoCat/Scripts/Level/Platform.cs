using UnityEngine;

namespace PogoCat
{
    public enum PlatShape { Island, Disc, Box, Mushroom }

    /// <summary>One thing the cat can stand on. The transform sits at the centre of the top face.</summary>
    public class Platform : MonoBehaviour
    {
        public PlatShape shape;
        public Vector3 size;                 // x = width / diameter, y = thickness, z = length / diameter
        public Surface surface;
        public PlatformMotion motion;
        public Rigidbody body;
        public Crumble crumble;
        public int index = -1;               // position in the level path, -1 = optional
        public bool checkpoint, goal, start;
        public float headingYaw;             // travel direction when the platform was placed

        public float Radius => size.x * 0.5f;
        public bool Round => shape != PlatShape.Box;

        public void PoseAt(float dt, out Vector3 pos, out Quaternion rot)
        {
            if (motion != null) motion.Pose(LevelClock.Time + dt, out pos, out rot);
            else { pos = transform.position; rot = body != null ? Quaternion.Euler(0, transform.eulerAngles.y, 0) : transform.rotation; }
        }

        /// <summary>Point of the top face closest to a world position, kept margin metres away from the rim.</summary>
        public Vector3 NearestTop(Vector3 world, float margin, float dt)
        {
            PoseAt(dt, out Vector3 pos, out Quaternion rot);
            Vector3 l = Quaternion.Inverse(rot) * (world - pos); l.y = 0;
            if (Round) l = Vector3.ClampMagnitude(l, Mathf.Max(0, Radius - margin));
            else
            {
                float hx = Mathf.Max(0, size.x * 0.5f - margin), hz = Mathf.Max(0, size.z * 0.5f - margin);
                l.x = Mathf.Clamp(l.x, -hx, hx); l.z = Mathf.Clamp(l.z, -hz, hz);
            }
            return pos + rot * l;
        }
    }

    /// <summary>Kinematic path: sinusoidal slide plus constant spin, a pure function of the level clock.</summary>
    public class PlatformMotion : MonoBehaviour, ISimStep, IPlatformMotion
    {
        public Vector3 basePosition;
        public Quaternion baseRotation = Quaternion.identity;
        public Vector3 slide;
        public float period = 6f, phase;
        public Vector3 spinAxis = Vector3.up;
        public float spinSpeed;              // deg/s
        public float swingAngle;             // deg, pendulum swing about swingAxis through basePosition
        public Vector3 swingAxis = Vector3.forward;
        Rigidbody rb;

        public int SimOrder => 0;
        void OnEnable() => Sim.Add(this);
        void OnDisable() => Sim.Remove(this);

        public void Pose(float t, out Vector3 pos, out Quaternion rot)
        {
            float s = Mathf.Sin((t / period + phase) * Mathf.PI * 2f);
            pos = basePosition + slide * s;
            rot = baseRotation;
            if (spinSpeed != 0f) rot = Quaternion.AngleAxis(spinSpeed * t, spinAxis) * rot;
            if (swingAngle != 0f) rot = Quaternion.AngleAxis(swingAngle * s, swingAxis) * rot;
        }

        public Vector3 PredictPoint(Vector3 p, float dt)
        {
            Pose(LevelClock.Time, out var a, out var ra);
            Pose(LevelClock.Time + dt, out var b, out var rb2);
            return b + rb2 * (Quaternion.Inverse(ra) * (p - a));
        }

        public Vector3 PointVelocity(Vector3 p) => (PredictPoint(p, Sim.Dt) - p) / Sim.Dt;

        public void SimStep(float dt)
        {
            if (rb == null) rb = GetComponent<Rigidbody>();
            Pose(LevelClock.Time, out var pos, out var rot);
            rb.MovePosition(pos); rb.MoveRotation(rot);
        }

        public void Snap()
        {
            Pose(LevelClock.Time, out var pos, out var rot);
            transform.SetPositionAndRotation(pos, rot);
            if (rb == null) rb = GetComponent<Rigidbody>();
            rb.position = pos; rb.rotation = rot;
        }
    }

    /// <summary>Biscuit that shakes, breaks away a moment after the first landing, and grows back.</summary>
    public class Crumble : MonoBehaviour, ISimStep
    {
        public float delay = 1.5f, regrow = 3.2f;
        public Transform visual;
        public float Timer { get; private set; } = -1f;
        public bool Gone { get; private set; }
        public event System.Action Broke;
        Collider col; Vector3 fallVel; Vector3 basePos; Quaternion baseRot; Vector3 baseScale = Vector3.one;

        public int SimOrder => 1;
        void OnEnable() => Sim.Add(this);
        void OnDisable() => Sim.Remove(this);

        public void Init(Collider c, Surface s) { col = c; s.Landed += (p, v) => { if (Timer < 0) Timer = 0; }; }
        public void SetVisual(Transform v) { visual = v; basePos = v.localPosition; baseRot = v.localRotation; baseScale = v.localScale; }

        public void ResetState()
        {
            Timer = -1; Gone = false; if (col) col.enabled = true;
            if (visual) { visual.localPosition = basePos; visual.localRotation = baseRot; visual.localScale = baseScale; }
        }

        public void SimStep(float dt)
        {
            if (Timer < 0) return;
            Timer += dt;
            if (!Gone && Timer >= delay) { Gone = true; col.enabled = false; fallVel = Vector3.zero; Broke?.Invoke(); }
            if (visual)
            {
                if (!Gone)
                {
                    float k = Timer / delay * 0.045f;
                    visual.localPosition = basePos + new Vector3(Mathf.Sin(Timer * 71f), Mathf.Sin(Timer * 53f) * 0.5f, Mathf.Cos(Timer * 63f)) * k;
                }
                else
                {
                    fallVel += Physics.gravity * dt;
                    visual.localPosition += fallVel * dt;
                    visual.localRotation *= Quaternion.Euler(40 * dt, 15 * dt, 30 * dt);
                    float grow = Mathf.InverseLerp(delay + regrow - 0.35f, delay + regrow, Timer);
                    if (Timer > delay + 1.6f) { visual.localPosition = basePos; visual.localRotation = baseRot; visual.localScale = baseScale * Mathf.SmoothStep(0, 1, grow); }
                }
            }
            if (Timer >= delay + regrow) ResetState();
        }
    }

    /// <summary>Restores a dynamic body to where it started when the cat respawns.</summary>
    public class ResettableBody : MonoBehaviour
    {
        Vector3 p; Quaternion r; Rigidbody rb;
        public void Capture() { rb = GetComponent<Rigidbody>(); p = transform.position; r = transform.rotation; }
        public void ResetState()
        {
            transform.SetPositionAndRotation(p, r); rb.position = p; rb.rotation = r;
            rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero;
        }
    }

    public class Obstacle : MonoBehaviour { public enum Kind { Pendulum, Sweeper, Foam } public Kind kind; public float radius, length; }

    public class FishPickup : MonoBehaviour { public int id; public bool taken; public Vector3 home; public Transform visual; }
}
