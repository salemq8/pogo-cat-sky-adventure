using UnityEngine;

namespace PogoCat
{
    /// <summary>Contact properties of anything the pogo can land on. Optional: plain colliders use the defaults.</summary>
    public class Surface : MonoBehaviour
    {
        public float friction = 1.15f;
        /// <summary>Extra launch height for trampoline caps (metres above the pad); 0 = ordinary ground.</summary>
        public float launchHeight = 0f;
        public SurfaceKind kind = SurfaceKind.Grass;
        public int pathIndex = -1;

        /// <summary>Analytic velocity of kinematic platforms (dynamic ones are read from their rigidbody).</summary>
        public IPlatformMotion motion;
        public Rigidbody body;

        public event System.Action<Vector3, float> Landed;

        public Vector3 PointVelocity(Vector3 p)
        {
            if (motion != null) return motion.PointVelocity(p);
            if (body != null && !body.isKinematic) return body.GetPointVelocity(p);
            return Vector3.zero;
        }

        public void NotifyLanded(Vector3 p, float impactSpeed) => Landed?.Invoke(p, impactSpeed);
    }

    public enum SurfaceKind { Grass, Wood, Stone, Ice, Metal, Bouncy, Cookie, Cloth }

    public interface IPlatformMotion
    {
        Vector3 PointVelocity(Vector3 worldPoint);
        /// <summary>Where a point that is currently at worldPoint will be after dt seconds.</summary>
        Vector3 PredictPoint(Vector3 worldPoint, float dt);
    }
}
