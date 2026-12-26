using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Third-person camera that ignores the bouncing: it follows the ground the cat hops on, not the cat's height,
    /// looks slightly down so the landing spot is always visible, and swings round to the direction of travel.
    /// </summary>
    public class ChaseCamera : MonoBehaviour
    {
        public enum Mode { Follow, Watch, Orbit, Menu, Free }
        public Mode mode = Mode.Follow; public PogoPhysics target; public Level level; public Camera cam;
        public float sensitivity = 1, distance = 6.0f; public bool invertY, autoTurn = true; public float shakeAmount = 1;
        public float yaw, pitch = 25; float ground, groundVel, dist = 6.0f, idle = 9, fov = 55, orbit, shake; public float side; float sideNow; Vector3 focus, focusVel, watch; public Transform menuFocus;

        public static ChaseCamera Create()
        {
            var go = new GameObject("Main Camera") { tag = "MainCamera" }; var c = go.AddComponent<ChaseCamera>(); c.cam = go.AddComponent<Camera>(); c.cam.nearClipPlane = 0.12f; c.cam.farClipPlane = 900; c.cam.fieldOfView = 55; go.AddComponent<AudioListener>();
            var d = go.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>(); d.renderPostProcessing = true; d.antialiasing = UnityEngine.Rendering.Universal.AntialiasingMode.None; return c;
        }

        public void Snap(float y)
        {
            yaw = y; pitch = 25; ground = target.transform.position.y - 0.7f; groundVel = 0; focusVel = Vector3.zero; focus = Focus(); dist = distance; idle = 9; sideNow = 0; mode = Mode.Follow; Place(1);
        }

        public void Shake(float a) => shake = Mathf.Min(1, shake + a);
        public void WatchFall() { mode = Mode.Watch; watch = transform.position; }
        Transform friend;
        /// <summary>Victory view. With a friend standing by, the camera swings to where the cat and the friend share the free half of the screen.</summary>
        public void StartOrbit(Transform with = null) { mode = Mode.Orbit; orbit = 0; friend = with; }

        Vector3 Focus() => new Vector3(target.transform.position.x, ground + 1.15f + Mathf.Clamp(target.transform.position.y - ground, 0, 6) * 0.28f, target.transform.position.z);

        /// <summary>look: mouse pixels already scaled to degrees, or stick * deg/s * dt.</summary>
        public void Look(Vector2 look)
        {
            if (look.sqrMagnitude < 1e-7f || mode != Mode.Follow) return; idle = 0; yaw += look.x * sensitivity; pitch = Mathf.Clamp(pitch + (invertY ? look.y : -look.y) * sensitivity, 4, 68);
        }

        void LateUpdate()
        {
            float dt = Time.deltaTime; if (dt <= 0) return; shake = Mathf.MoveTowards(shake, 0, dt * 2.2f);
            if (mode == Mode.Menu || mode == Mode.Free || target == null) return;
            if (mode == Mode.Watch)
            {
                Vector3 p = target.transform.position + Vector3.up * 0.9f; transform.position = Vector3.Lerp(transform.position, watch + Vector3.down * 0.6f, dt * 2); transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(p - transform.position), dt * 9); return;
            }
            // ground level: last surface, or the predicted one when dropping / climbing
            float g = ground; if (target.InStance) g = target.FootPoint.y; else if (target.HasLanding && target.Body.linearVelocity.y < 1.5f) g = target.LandingPoint.y; float foot = target.transform.position.y; if (foot < g - 0.3f) g = foot; if (foot > g + 3.4f) g = foot - 3.4f;
            ground = Mathf.SmoothDamp(ground, g, ref groundVel, foot < ground - 1 ? 0.14f : 0.34f);
            focus = Vector3.SmoothDamp(focus, Focus(), ref focusVel, 0.075f);
            Vector3 v = target.Body.linearVelocity; Vector2 h = new Vector2(v.x, v.z); idle += dt;
            if (mode == Mode.Orbit) { orbit += dt; float e = Mathf.SmoothStep(0, 1, orbit / (friend != null ? 1.1f : 1.6f)); float face = target.transform.eulerAngles.y + 180 + Mathf.Sin(orbit * 0.4f) * 20; if (friend != null) { Vector3 f = friend.position - level.path[level.path.Count - 1].transform.position; face = Mathf.Atan2(f.x, f.z) * Mathf.Rad2Deg + Mathf.Sign(side) * 26 + Mathf.Sin(orbit * 0.4f) * 2; } yaw = Mathf.LerpAngle(yaw, face, dt * 3.2f * e); bool over = friend != null && Mathf.Abs(Mathf.DeltaAngle(yaw, face)) > 26; /* crane over the trees on the way round */ pitch = Mathf.Lerp(pitch, over ? 46 : 7, dt * (over ? 4.5f : 2.6f)); dist = Mathf.Lerp(dist, friend != null ? 6.5f : 4.3f, dt * 2); sideNow = Mathf.Lerp(sideNow, side, dt * 1.6f); }
            else
            {
                if (autoTurn && idle > 0.9f && level != null)
                {
                    // drift towards the way ahead: blend of the road and the actual motion
                    int i = Mathf.Min(level.Progress + 1, level.path.Count - 1); Vector3 to = level.path[i].transform.position - target.transform.position; if (i == level.path.Count - 1 && to.magnitude < 3) to = Quaternion.Euler(0, yaw, 0) * Vector3.forward; if (level.path[i].motion != null) to = level.path[i].motion.basePosition - target.transform.position;
                    float want = Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg; float diff = Mathf.DeltaAngle(yaw, want); float rate = Mathf.Clamp01((idle - 0.9f) / 1.2f) * Mathf.Clamp01((Mathf.Abs(diff) - 4) / 40); yaw += Mathf.Clamp(diff, -70, 70) * rate * 1.25f * dt; pitch = Mathf.Lerp(pitch, 25 + Mathf.Clamp(-(to.y) * 2.2f, -7, 9), dt * 0.7f);
                }
                dist = Mathf.Lerp(dist, distance + Mathf.Clamp(foot - ground, 0, 4) * 0.35f, dt * 3);
            }
            fov = Mathf.Lerp(fov, 55 + Mathf.Clamp(h.magnitude - 2.5f, 0, 4) * 1.6f, dt * 3); cam.fieldOfView = fov; Place(dt);
        }

        void Place(float dt)
        {
            Quaternion q = Quaternion.Euler(pitch, yaw, 0); Vector3 back = q * Vector3.back; float d = dist; int mask = 1 << LevelBuilder.PlatformLayer;
            if (Physics.SphereCast(focus, 0.22f, back, out RaycastHit hit, d, mask, QueryTriggerInteraction.Ignore) && hit.distance > 0.4f) d = Mathf.Max(1.8f, hit.distance);
            Vector3 p = focus + back * d; float t = Time.time * 31; float s = shake * shake * 0.16f * shakeAmount; p += q * Vector3.right * sideNow; p += q * new Vector3((Mathf.PerlinNoise(t, 0) - 0.5f) * 2 * s, (Mathf.PerlinNoise(0, t) - 0.5f) * 2 * s, 0); transform.SetPositionAndRotation(p, q);
        }
    }
}
