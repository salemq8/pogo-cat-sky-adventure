using System;
using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    public enum World { Meadow, Sunset, Blossom, Frost, Night, Kuwait, Doha, Riyadh, Jeddah }

    public class LevelDef
    {
        public int number;
        public World world;
        public string nameEn, nameAr;
        public float goldTime, silverTime;
        public Action<LevelBuilder> build;
    }

    /// <summary>
    /// Lays a level out like a road: every call places the next platform in front of the previous one.
    /// gap = empty space between the rims (m), dy = height difference of the top faces (m).
    /// </summary>
    public class LevelBuilder
    {
        public readonly Level level;
        public readonly Transform root;
        public const int PlatformLayer = 9;
        Vector3 cursor; float yaw; Platform last; bool offPath;

        public LevelBuilder(Level l) { level = l; root = l.transform; }

        Quaternion Heading => Quaternion.Euler(0, yaw, 0);
        Vector3 Dir => Heading * Vector3.forward;
        public Vector3 Side => Heading * Vector3.right;
        public Platform Last => last;

        static float HalfExtent(Platform p, Vector3 dir)
        {
            if (p.Round) return p.Radius;
            Vector3 l = Quaternion.Inverse(Quaternion.Euler(0, p.headingYaw, 0)) * dir;
            float hx = p.size.x * 0.5f, hz = p.size.z * 0.5f;
            float ax = Mathf.Abs(l.x), az = Mathf.Abs(l.z);
            return Mathf.Min(ax > 1e-4f ? hx / ax : 1e9f, az > 1e-4f ? hz / az : 1e9f);
        }

        public LevelBuilder Turn(float deg) { yaw += deg; return this; }

        Platform Place(PlatShape shape, float gap, float dy, float width, float length, float thick, SurfaceKind kind, float side = 0)
        {
            float half = shape == PlatShape.Box ? length * 0.5f : width * 0.5f;
            Vector3 c = last == null ? cursor : last.transform.position;
            if (last != null && last.motion != null) c = last.motion.basePosition;
            if (last != null) c += Dir * (HalfExtent(last, Dir) + gap + half) + Vector3.up * dy + Side * side;

            var go = new GameObject($"{level.path.Count:00} {shape} {kind}") { layer = PlatformLayer };
            go.transform.SetParent(root, false);
            go.transform.SetPositionAndRotation(c, Heading);
            var p = go.AddComponent<Platform>();
            p.shape = shape; p.size = new Vector3(width, thick, length); p.headingYaw = yaw;
            p.surface = go.AddComponent<Surface>(); p.surface.kind = kind;
            Collider col;
            if (shape == PlatShape.Box)
            {
                var b = go.AddComponent<BoxCollider>(); b.size = p.size; b.center = new Vector3(0, -thick * 0.5f, 0); col = b;
            }
            else
            {
                var m = go.AddComponent<MeshCollider>(); m.sharedMesh = MeshKit.CylinderCollider(width * 0.5f, thick); m.convex = true; col = m;
            }
            col.sharedMaterial = level.PlatformMaterial;
            p.surface.friction = kind == SurfaceKind.Ice ? 0.17f : 1.15f;
            if (!offPath) { p.index = level.path.Count; p.surface.pathIndex = p.index; level.path.Add(p); }
            level.platforms.Add(p);
            last = p; cursor = c;
            return p;
        }

        public Platform Start(float r = 3.4f) { var p = Place(PlatShape.Island, 0, 0, r * 2, r * 2, 1.0f, SurfaceKind.Grass); p.start = true; p.checkpoint = true; return p; }
        public Platform Island(float gap, float dy, float r) => Place(PlatShape.Island, gap, dy, r * 2, r * 2, 0.9f, SurfaceKind.Grass);
        public Platform Disc(float gap, float dy, float r, SurfaceKind k = SurfaceKind.Wood) => Place(PlatShape.Disc, gap, dy, r * 2, r * 2, 0.42f, k);
        public Platform Box(float gap, float dy, float width, float length, SurfaceKind k = SurfaceKind.Wood) => Place(PlatShape.Box, gap, dy, width, length, 0.42f, k);
        public Platform Goal(float gap, float dy, float r = 3f) { var p = Place(PlatShape.Island, gap, dy, r * 2, r * 2, 1.0f, SurfaceKind.Grass); p.goal = true; return p; }

        /// <summary>Spring mushroom: throws the cat to the given height above its cap.</summary>
        public Platform Mushroom(float gap, float dy, float r, float launch)
        {
            var p = Place(PlatShape.Mushroom, gap, dy, r * 2, r * 2, 0.36f, SurfaceKind.Bouncy);
            p.surface.launchHeight = launch; return p;
        }

        /// <summary>Place the next platform without advancing the road (bonus spot).</summary>
        public LevelBuilder Bonus(Action<LevelBuilder> f)
        {
            var l = last; var c = cursor; var y = yaw; offPath = true; f(this); offPath = false; last = l; cursor = c; yaw = y; return this;
        }

        public LevelBuilder Fish(float height = 1.6f) => FishAt(last.transform.position + Vector3.up * height);
        /// <summary>Fish hanging over the gap in front of the last platform.</summary>
        public LevelBuilder FishAhead(float distance, float height, float side = 0) => FishAt(last.transform.position + Dir * (HalfExtent(last, Dir) + distance) + Vector3.up * height + Side * side);
        LevelBuilder FishAt(Vector3 p)
        {
            var go = new GameObject("Fish"); go.transform.SetParent(root, false); go.transform.position = p;
            var f = go.AddComponent<FishPickup>(); f.id = level.fish.Count; f.home = p; level.fish.Add(f); return this;
        }

        /// <summary>Moving air covering the road from "back" metres behind the last platform centre to "ahead" metres in front.</summary>
        public LevelBuilder Wind(float back, float ahead, Vector3 localWind, float gust = 0, float phase = 0, float width = 9, float below = 3, float above = 6, float coupling = 0.55f)
        {
            var go = new GameObject("Wind"); go.transform.SetParent(root, false);
            Vector3 c = last.motion != null ? last.motion.basePosition : last.transform.position;
            go.transform.SetPositionAndRotation(c + Dir * ((ahead - back) * 0.5f) + Vector3.up * ((above - below) * 0.5f), Heading);
            var w = go.AddComponent<WindZoneVolume>();
            w.size = new Vector3(width, above + below, back + ahead); w.wind = Heading * localWind; w.coupling = coupling; w.gustPeriod = gust; w.gustPhase = phase;
            level.winds.Add(w); return this;
        }

        Rigidbody Kinematic(GameObject go)
        {
            var rb = go.AddComponent<Rigidbody>(); rb.isKinematic = true; rb.interpolation = RigidbodyInterpolation.Interpolate; return rb;
        }

        /// <summary>Ball of yarn on a rope, swinging across the road "ahead" metres after the last platform's rim.</summary>
        public LevelBuilder Pendulum(float ahead, float rope = 4.6f, float angle = 48, float radius = 0.62f, float phase = 0, float height = 0.75f)
        {
            Vector3 c = last.transform.position + Dir * (HalfExtent(last, Dir) + ahead) + Vector3.up * (height + rope);
            var go = new GameObject("Pendulum") { layer = PlatformLayer }; go.transform.SetParent(root, false); go.transform.SetPositionAndRotation(c, Heading);
            var s = go.AddComponent<SphereCollider>(); s.radius = radius; s.center = new Vector3(0, -rope, 0); s.sharedMaterial = level.PlatformMaterial;
            Kinematic(go);
            var m = go.AddComponent<PlatformMotion>();
            m.basePosition = c; m.baseRotation = Heading; m.swingAngle = angle; m.swingAxis = Dir; m.phase = phase;
            float a = angle * Mathf.Deg2Rad;
            m.period = 2 * Mathf.PI * Mathf.Sqrt(rope / 9.81f) * (1 + a * a / 16f);        // real pendulum period
            var o = go.AddComponent<Obstacle>(); o.kind = Obstacle.Kind.Pendulum; o.radius = radius; o.length = rope; level.obstacles.Add(o); return this;
        }

        /// <summary>Padded bar turning just above the last platform: hop over it.</summary>
        public LevelBuilder Sweeper(float speed, float length, float height = 0.32f)
        {
            Vector3 c = last.transform.position + Vector3.up * height;
            var go = new GameObject("Sweeper") { layer = PlatformLayer }; go.transform.SetParent(root, false); go.transform.SetPositionAndRotation(c, Heading);
            var s = go.AddComponent<CapsuleCollider>(); s.direction = 0; s.radius = 0.14f; s.height = length; s.sharedMaterial = level.PlatformMaterial;
            Kinematic(go);
            var m = go.AddComponent<PlatformMotion>(); m.basePosition = c; m.baseRotation = Heading; m.spinSpeed = speed;
            go.AddComponent<Surface>().motion = m;
            var o = go.AddComponent<Obstacle>(); o.kind = Obstacle.Kind.Sweeper; o.radius = 0.14f; o.length = length; level.obstacles.Add(o); return this;
        }

        /// <summary>Wall of light foam blocks standing on the last platform.</summary>
        public LevelBuilder FoamWall(float along, int wide, int high, float size = 0.62f)
        {
            Vector3 b = last.transform.position + Dir * along;
            for (int y = 0; y < high; y++)
                for (int x = 0; x < wide; x++)
                {
                    var go = new GameObject("Foam") { layer = PlatformLayer }; go.transform.SetParent(root, false);
                    go.transform.SetPositionAndRotation(b + Side * ((x - (wide - 1) * 0.5f) * (size + 0.01f)) + Vector3.up * (size * 0.5f + y * (size + 0.005f)), Heading);
                    var c = go.AddComponent<BoxCollider>(); c.size = Vector3.one * size; c.sharedMaterial = level.PlatformMaterial;
                    var rb = go.AddComponent<Rigidbody>(); rb.mass = 0.22f; rb.linearDamping = 0.15f; rb.angularDamping = 0.3f; rb.interpolation = RigidbodyInterpolation.Interpolate;
                    var o = go.AddComponent<Obstacle>(); o.kind = Obstacle.Kind.Foam; o.length = size; level.obstacles.Add(o);
                    var r = go.AddComponent<ResettableBody>(); r.Capture(); level.resettable.Add(r);
                }
            return this;
        }
    }

    /// <summary>Modifiers that turn a plain platform into a moving, spinning, tilting or crumbling one.</summary>
    public static class PlatformExtensions
    {
        static PlatformMotion Motion(Platform p)
        {
            if (p.motion != null) return p.motion;
            var rb = p.gameObject.AddComponent<Rigidbody>(); rb.isKinematic = true; rb.interpolation = RigidbodyInterpolation.Interpolate;
            var m = p.gameObject.AddComponent<PlatformMotion>();
            m.basePosition = p.transform.position; m.baseRotation = p.transform.rotation;
            p.motion = m; p.body = rb; p.surface.motion = m; p.surface.body = rb;
            return m;
        }

        public static Platform Slide(this Platform p, Vector3 local, float period, float phase = 0)
        {
            var m = Motion(p); m.slide = Quaternion.Euler(0, p.headingYaw, 0) * local; m.period = period; m.phase = phase; return p;
        }
        public static Platform Spin(this Platform p, float degPerSec) { Motion(p).spinSpeed = degPerSec; return p; }
        public static Platform Checkpoint(this Platform p) { p.checkpoint = true; return p; }

        static Rigidbody Dynamic(Platform p, float mass)
        {
            var rb = p.gameObject.AddComponent<Rigidbody>(); rb.mass = mass; rb.useGravity = false; rb.interpolation = RigidbodyInterpolation.Interpolate;
            rb.angularDamping = 0.6f; rb.sleepThreshold = 0; rb.solverIterations = 12;
            p.body = rb; p.surface.body = rb;
            var r = p.gameObject.AddComponent<ResettableBody>(); r.Capture();
            p.GetComponentInParent<Level>().resettable.Add(r);
            return rb;
        }

        /// <summary>Plate balanced on a spring gimbal: tips towards wherever the cat lands.</summary>
        public static Platform Tilt(this Platform p, float stiffness = 1500f, float damping = 240f)
        {
            Dynamic(p, 80f);
            var j = p.gameObject.AddComponent<ConfigurableJoint>();
            j.anchor = new Vector3(0, -0.2f, 0);
            j.xMotion = j.yMotion = j.zMotion = ConfigurableJointMotion.Locked;
            j.angularXMotion = j.angularZMotion = ConfigurableJointMotion.Free; j.angularYMotion = ConfigurableJointMotion.Locked;
            j.rotationDriveMode = RotationDriveMode.Slerp;
            j.slerpDrive = new JointDrive { positionSpring = stiffness, positionDamper = damping, maximumForce = 1e6f };
            return p;
        }

        /// <summary>Seesaw across the road: only turns about its sideways axis.</summary>
        public static Platform Seesaw(this Platform p, float stiffness = 1300f, float damping = 260f, float limit = 17f)
        {
            Dynamic(p, 70f);
            var j = p.gameObject.AddComponent<ConfigurableJoint>();
            j.anchor = new Vector3(0, -0.2f, 0); j.axis = Vector3.right; j.secondaryAxis = Vector3.up;
            j.xMotion = j.yMotion = j.zMotion = ConfigurableJointMotion.Locked;
            j.angularXMotion = ConfigurableJointMotion.Limited; j.angularYMotion = j.angularZMotion = ConfigurableJointMotion.Locked;
            j.lowAngularXLimit = new SoftJointLimit { limit = -limit }; j.highAngularXLimit = new SoftJointLimit { limit = limit };
            j.angularXDrive = new JointDrive { positionSpring = stiffness, positionDamper = damping, maximumForce = 1e6f };
            return p;
        }

        public static Platform Crumble(this Platform p, float delay = 1.5f)
        {
            var c = p.gameObject.AddComponent<Crumble>(); c.delay = delay; c.Init(p.GetComponent<Collider>(), p.surface); p.crumble = c; return p;
        }
    }
}
