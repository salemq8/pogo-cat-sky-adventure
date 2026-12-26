using System;
using UnityEngine;

namespace PogoCat
{
    public struct PogoInput
    {
        public Vector2 move;   // world-space x/z direction, length 0..1
        public bool jump;      // held
        public bool brake;     // held
        public Vector2 face;   // victory only: look this way instead of along the travel direction (zero = off)
    }

    public struct TouchInfo
    {
        public Vector3 point, normal;
        public float impactSpeed;
        public Surface surface;
        public Collider collider;
    }

    public struct LiftInfo
    {
        public float liftSpeed, maxCompression;
        public bool jumped, perfect;
        public Surface surface;
        public Vector3 point;
    }

    /// <summary>
    /// The pogo stick: one rigid body (cat + stick) riding on a massless telescopic spring leg.
    ///
    /// * The leg pushes only along its own axis: Hooke spring + viscous damping + progressive coil bind + bump stop.
    /// * Sideways the foot is held by Coulomb friction, solved every step as a velocity constraint against the full
    ///   mass / inertia of the body, so the stick pivots around its foot exactly like an inverted pendulum.
    /// * The rider can only do three things: push or relax the knees while the spring extends (work limited in joules),
    ///   shift the centre of mass a few centimetres, and rotate the stick in the air (torque limited).
    ///   Everything else - rebound height, travel, drift, tumbling - comes out of the simulation.
    ///
    /// Runs on the fixed 200 Hz clock (Sim), so the result does not depend on the rendering frame rate.
    /// </summary>
    [RequireComponent(typeof(Rigidbody))]
    public class PogoPhysics : MonoBehaviour, ISimStep
    {
        public PogoTuning tuning = new PogoTuning();
        public LayerMask groundMask = ~0;

        [NonSerialized] public PogoInput input;
        [NonSerialized] public bool controlsEnabled = true;

        public Rigidbody Body { get; private set; }
        public bool InStance { get; private set; }
        /// <summary>How far the foot is pushed into the tube (m).</summary>
        public float LegRetraction { get; private set; }
        public float SpringCompression { get; private set; }
        public bool Slipping { get; private set; }
        public Vector3 FootPoint { get; private set; }
        public Vector3 GroundNormal { get; private set; } = Vector3.up;
        public Surface CurrentSurface { get; private set; }
        public Surface LastSurface { get; private set; }
        public Vector3 TargetUp { get; private set; } = Vector3.up;
        public float Tilt => Vector3.Angle(transform.up, Vector3.up);
        public bool Tumbling { get; private set; }
        public Vector3 StickUp => Body.rotation * Vector3.up;
        /// <summary>Velocity of the ground the cat is heading for; steering is relative to it.</summary>
        public Vector3 RefVelocity => refVelocity;
        public Vector3 CenterOfMass => Body.worldCenterOfMass;

        /// <summary>Ballistic landing prediction, refreshed every step.</summary>
        public bool HasLanding { get; private set; }
        public Vector3 LandingPoint { get; private set; }
        public Vector3 LandingNormal { get; private set; } = Vector3.up;
        public float TimeToLand { get; private set; }

        public event Action<TouchInfo> Touchdown;
        public event Action<LiftInfo> Liftoff;
        public event Action<float, Vector3> BodyHit;

        CapsuleCollider shaft, torso;
        float preload, lastAxialRate, workUsed, maxCompression, stanceTime, jumpPressedAt = -10f, touchTime, lieTime;
        bool lockout, jumpWasHeld, perfect, extended;
        Vector3 refVelocity, comOffset;
        float landingFriction = 1f, landingLaunch, refVelocityY;
        Vector3 leanGuess;
        float boldness = 1f;
        public Vector3 WantedVelocity { get; private set; }
        float refHold;
        float heading;

        float StanceDuration => Mathf.PI / Mathf.Sqrt(tuning.springK / tuning.mass) * 1.12f;

        float now;                                         // own fixed-step clock, seconds
        public bool Blown { get; private set; }

        void Awake() => Setup();
        void OnEnable() => Sim.Add(this);
        void OnDisable() => Sim.Remove(this);
        public int SimOrder => 100;

        public void Setup()
        {
            Body = GetComponent<Rigidbody>();
            var t = tuning;
            Body.mass = t.mass;
            Body.automaticCenterOfMass = false;
            Body.automaticInertiaTensor = false;
            Body.centerOfMass = new Vector3(0, t.comHeight, 0);
            Body.inertiaTensor = t.inertia;
            Body.inertiaTensorRotation = Quaternion.identity;
            Body.useGravity = true;
            Body.linearDamping = 0f;
            Body.angularDamping = 0.6f;
            Body.maxAngularVelocity = 40f;
            Body.maxDepenetrationVelocity = 3f;
            Body.interpolation = RigidbodyInterpolation.Interpolate;
            Body.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
            Body.sleepThreshold = 0f;

            var soft = new PhysicsMaterial("CatFur") { bounciness = 0.25f, dynamicFriction = 0.35f, staticFriction = 0.35f, bounceCombine = PhysicsMaterialCombine.Maximum };
            var slick = new PhysicsMaterial("Tube") { bounciness = 0.1f, dynamicFriction = 0.02f, staticFriction = 0.02f, frictionCombine = PhysicsMaterialCombine.Minimum };
            if (torso == null) torso = gameObject.AddComponent<CapsuleCollider>();
            torso.center = new Vector3(0, 1.08f, 0); torso.radius = 0.24f; torso.height = 0.88f; torso.sharedMaterial = soft;
            if (shaft == null) shaft = gameObject.AddComponent<CapsuleCollider>();
            shaft.radius = 0.05f; shaft.sharedMaterial = slick;
            FitShaft(0f);
        }

        /// <summary>The solid part of the shaft ends a little above the foot, and rises as the leg retracts.</summary>
        void FitShaft(float retraction)
        {
            float bottom = Mathf.Min(retraction + 0.15f, 0.56f), top = 0.72f;
            shaft.center = new Vector3(0, (bottom + top) * 0.5f, 0);
            shaft.height = top - bottom;
        }

        public void Teleport(Vector3 footPosition, float yawDegrees)
        {
            Body.position = footPosition;
            Body.rotation = Quaternion.Euler(0, yawDegrees, 0);
            transform.SetPositionAndRotation(footPosition, Body.rotation);
            Body.linearVelocity = Vector3.zero;
            Body.angularVelocity = Vector3.zero;
            heading = yawDegrees;
            InStance = false; lockout = false; LegRetraction = 0; SpringCompression = 0; preload = 0;
            CurrentSurface = null; LastSurface = null; refVelocity = Vector3.zero; lieTime = 0; Tumbling = false; jumpPressedAt = -10f; landingFriction = 1f;
            comOffset = Vector3.zero; TargetUp = Vector3.up; leanGuess = Vector3.zero; landingLaunch = 0f; refVelocityY = 0f;
            FitShaft(0f);
        }

        public void SimStep(float dt)
        {
            now += dt;
            var t = tuning;
            PogoInput cmd = controlsEnabled ? input : default;
            if (cmd.move.sqrMagnitude > 1f) cmd.move.Normalize();
            if (cmd.jump && !jumpWasHeld) jumpPressedAt = now;
            jumpWasHeld = cmd.jump;

            Quaternion rot = Body.rotation;
            Vector3 up = rot * Vector3.up;
            Vector3 com = Body.worldCenterOfMass;
            Vector3 vel = Body.linearVelocity, ang = Body.angularVelocity;

            PredictLanding(com, vel, up);
            ApplyAerodynamics(vel, cmd);

            // ---- foot probe along the stick -------------------------------------------------------------------
            Vector3 hip = Body.position + up * t.hipHeight;
            float restDistance = t.hipHeight - t.footRadius;
            bool hit = Physics.SphereCast(hip, t.footRadius, -up, out RaycastHit h, restDistance + 0.02f, groundMask, QueryTriggerInteraction.Ignore);
            float penetration = hit ? restDistance - h.distance : 0f;
            if (hit && Vector3.Dot(h.normal, up) < t.minContactCos) hit = false;
            if (!hit) penetration = 0f;
            footDepth = penetration; footCollider = hit ? h.collider : null;

            Vector3 foot = Body.position + up * Mathf.Max(0f, penetration);
            Surface surf = null;
            Vector3 groundVel = Vector3.zero;
            if (hit)
            {
                surf = h.collider.GetComponentInParent<Surface>();
                if (surf != null) groundVel = surf.PointVelocity(foot);
                else if (h.rigidbody != null && !h.rigidbody.isKinematic) groundVel = h.rigidbody.GetPointVelocity(foot);
            }
            Vector3 rel = vel + Vector3.Cross(ang, foot - com) - groundVel;
            float axialRate = -Vector3.Dot(rel, up);           // > 0 while the spring is being compressed

            if (lockout && (penetration <= 0f || axialRate > 0.05f)) lockout = false;

            if (!InStance && hit && penetration > 0f && !lockout && axialRate > 0f)
                BeginStance(h, surf, foot, penetration, axialRate, dt);

            if (InStance)
            {
                float x = penetration - preload;
                if (!hit || (x <= 0f && axialRate < 0f)) EndStance(vel, surf);
                else StanceForces(h, surf, up, com, vel, ang, foot, groundVel, Mathf.Max(0f, x), axialRate, cmd, dt);
            }

            LegRetraction = InStance ? penetration : Mathf.MoveTowards(LegRetraction, Mathf.Max(0f, penetration), 9f * dt);
            if (!InStance) { SpringCompression = 0f; Slipping = false; }
            FitShaft(LegRetraction);

            Balance(up, com, vel, ang, cmd, dt);
            CheckTumble(up, dt);
        }

        // ------------------------------------------------------------------------------------------------ stance

        void BeginStance(RaycastHit h, Surface surf, Vector3 foot, float penetration, float axialRate, float dt)
        {
            InStance = true;
            // If the leg is caught on an edge it starts already retracted: treat that part as slack, never as free energy.
            preload = Mathf.Max(0f, penetration - Mathf.Max(0.012f, axialRate * dt * 1.5f));
            workUsed = 0f; maxCompression = 0f; stanceTime = 0f; extended = false;
            touchTime = now; scrambleSpeed = 4.7f;
            perfect = false;
            CurrentSurface = surf;
            LastSurface = surf;
            FootPoint = foot; GroundNormal = h.normal;
            if (surf != null) surf.NotifyLanded(foot, axialRate);
            Touchdown?.Invoke(new TouchInfo { point = h.point, normal = h.normal, impactSpeed = axialRate, surface = surf, collider = h.collider });
        }

        void EndStance(Vector3 vel, Surface surf)
        {
            InStance = false;
            lockout = true;
            Liftoff?.Invoke(new LiftInfo
            {
                liftSpeed = vel.y, maxCompression = maxCompression, perfect = perfect,
                jumped = input.jump, surface = CurrentSurface, point = FootPoint
            });
            CurrentSurface = null;
        }

        float SpringForce(float x)
        {
            float f = tuning.springK * x;
            float p = x - tuning.progressiveStart; if (p > 0) f += tuning.progressiveK * p * p;
            float b = x - tuning.maxTravel; if (b > 0) f += tuning.bumpStopK * b;
            return f;
        }

        float SpringEnergy(float x)
        {
            float e = 0.5f * tuning.springK * x * x;
            float p = x - tuning.progressiveStart; if (p > 0) e += tuning.progressiveK * p * p * p / 3f;
            float b = x - tuning.maxTravel; if (b > 0) e += 0.5f * tuning.bumpStopK * b * b;
            return e;
        }

        /// <summary>
        /// Force the knees add (or remove) so the lift-off energy approaches the wanted hop height. Limited by the work
        /// one bounce can deliver, so height has to be built up over several bounces.
        /// </summary>
        float RiderPush(float x, float vAxis, float axial, Vector3 up, Vector3 relVel, float maxX, float used,
                        bool jump, bool brake, bool perfectBounce, float launch)
        {
            var t = tuning;
            float g = -Physics.gravity.y;
            float target = brake ? t.softHeight : perfectBounce ? t.perfectHeight : jump ? t.jumpHeight : t.idleHeight;
            if (launch > 0f && !brake) target = launch * (perfectBounce ? 1.08f : 1f);

            Vector3 vh = new Vector3(relVel.x, 0, relVel.z);
            float speed = vh.magnitude;
            float sinNow = speed > 0.05f ? Vector3.Dot(up, vh / speed) : 0f;
            float remaining = Mathf.Clamp01(x / Mathf.Max(0.05f, maxX));
            float liftAngle = Mathf.Asin(Mathf.Clamp(sinNow, -0.9f, 0.9f)) + speed / t.comHeight * StanceDuration * 0.5f * remaining;
            float vz = Mathf.Sqrt(2f * g * target);
            float vNeed = vz * Mathf.Cos(liftAngle) + speed * Mathf.Sin(liftAngle);

            float omega = Mathf.Sqrt(t.springK / t.mass);
            float loss = t.springDamping * omega * x * x * 0.785f + t.springDamping * vAxis * x * 0.6f;
            float have = 0.5f * t.mass * vAxis * vAxis + SpringEnergy(x) - loss - t.mass * g * x * up.y;
            float need = 0.5f * t.mass * vNeed * vNeed - have;

            float budget = launch > 0f ? 400f : perfectBounce ? t.perfectWork : t.muscleWork;
            float absorb = brake ? t.brakeAbsorbWork : t.absorbWork;
            need = Mathf.Clamp(need, -absorb - used, budget - used);
            return Mathf.Clamp(need / Mathf.Max(x, 0.035f), -axial, launch > 0f ? 6000f : 1500f);
        }

        /// <summary>
        /// The cat's anticipation: integrates the coming stance (spring-loaded inverted pendulum with rotational inertia,
        /// same spring and same knees as the real one) and returns the velocity it will leave the ground with.
        /// </summary>
        Vector3 PredictBounce(Vector3 lean, Vector3 v, bool jump, bool brake, float launch)
        {
            var t = tuning;
            float m = t.mass, inertia = t.inertia.x, dt = 0.008f;
            Vector3 u = new Vector3(lean.x, Mathf.Sqrt(Mathf.Max(0.05f, 1f - lean.x * lean.x - lean.z * lean.z)), lean.z);
            float r = t.comHeight, rv = Vector3.Dot(v, u);
            if (rv > -0.2f) rv = -0.2f;
            Vector3 uv = (v - u * Vector3.Dot(v, u)) * (m * r / (m * r * r + inertia));
            float maxX = 0f, used = 0f;
            Vector3 grav = Physics.gravity;
            for (int i = 0; i < 48; i++)
            {
                float x = t.comHeight - r;
                if (i > 0 && x <= 0f && rv > 0f) break;
                x = Mathf.Max(0f, x);
                maxX = Mathf.Max(maxX, x);
                float axial = Mathf.Max(0f, SpringForce(x) - (t.springDamping + (x > t.maxTravel ? t.bumpStopDamping : 0f)) * rv);
                if (rv >= 0f)
                {
                    float push = RiderPush(x, rv, axial, u, u * rv + uv * r, maxX, used, jump, brake, false, launch);
                    used += push * rv * dt; axial += push;
                }
                float w2 = uv.sqrMagnitude;
                Vector3 gPerp = grav - u * Vector3.Dot(grav, u);
                Vector3 ua = (gPerp * (m * r) - uv * (2f * m * r * rv)) / (m * r * r + inertia);
                rv += (axial / m + Vector3.Dot(grav, u) + r * w2) * dt;
                uv += ua * dt;
                r += rv * dt;
                u = (u + uv * dt).normalized;
                uv -= u * Vector3.Dot(uv, u);
            }
            return u * rv + uv * r;
        }

        Vector3 SolveLean(Vector3 v, Vector3 wanted, bool jump, bool brake, float launch, float grip)
        {
            // One Newton iteration per physics step, warm-started from the previous step.
            Vector3 l = Vector3.ClampMagnitude(leanGuess, grip);
            const float e = 0.02f;
            Vector3 f0 = PredictBounce(l, v, jump, brake, launch);
            Vector3 fx = (PredictBounce(l + new Vector3(e, 0, 0), v, jump, brake, launch) - f0) / e;
            Vector3 fz = (PredictBounce(l + new Vector3(0, 0, e), v, jump, brake, launch) - f0) / e;
            // Refuse any lean that would trip the cat: the bounce must keep enough lift to recover its balance in the air.
            float minLift = 0.62f * Mathf.Sqrt(-2f * Physics.gravity.y * (brake ? tuning.softHeight : Mathf.Max(0.3f, tuning.idleHeight)));
            boldness = Mathf.Clamp(boldness + (f0.y < minLift ? -0.06f : 0.02f), 0f, 1f);
            wanted = Vector3.Lerp(new Vector3(v.x, 0, v.z), wanted, boldness);
            float ex = wanted.x - f0.x, ez = wanted.z - f0.z;
            float det = fx.x * fz.z - fz.x * fx.z;
            if (Mathf.Abs(det) > 0.5f)
            {
                Vector3 d = new Vector3((ex * fz.z - ez * fz.x) / det, 0, (ez * fx.x - ex * fx.z) / det);
                l += Vector3.ClampMagnitude(d, 0.12f);
            }
            leanGuess = Vector3.ClampMagnitude(l, grip);
            return leanGuess;
        }

        void StanceForces(RaycastHit h, Surface surf, Vector3 up, Vector3 com, Vector3 vel, Vector3 ang, Vector3 foot,
                          Vector3 groundVel, float x, float axialRate, PogoInput cmd, float dt)
        {
            var t = tuning;
            float g = -Physics.gravity.y;
            stanceTime += dt;
            maxCompression = Mathf.Max(maxCompression, x);
            SpringCompression = x;
            FootPoint = foot; GroundNormal = h.normal;

            if (!perfect && Mathf.Abs(jumpPressedAt - touchTime) <= t.perfectWindow && cmd.jump) perfect = true;

            // ---- spring --------------------------------------------------------------------------------------
            float damping = t.springDamping + (x > t.maxTravel ? t.bumpStopDamping : 0f);
            float axial = SpringForce(x) + damping * axialRate;

            // ---- rider's knees: only while the spring is extending, limited work per bounce -------------------
            if (axialRate <= 0f)
            {
                extended = true;
                float launch = surf != null ? surf.launchHeight : 0f;
                float push = RiderPush(x, -axialRate, axial, up, vel - groundVel, maxCompression, workUsed, cmd.jump, cmd.brake, perfect, launch);
                workUsed += push * -axialRate * dt;
                axial += push;
            }
            axial = Mathf.Max(0f, axial);

            // ---- foot: friction solved as a velocity constraint perpendicular to the stick ---------------------
            Vector3 r = foot - com;
            Vector3 v1 = vel + (Physics.gravity + up * (axial / t.mass)) * dt;
            Vector3 w1 = ang + InvInertia(Vector3.Cross(r, up * axial)) * dt;
            Vector3 slip = v1 + Vector3.Cross(w1, r) - groundVel;
            Vector3 t1 = Vector3.Normalize(Vector3.Cross(up, Mathf.Abs(up.x) < 0.7f ? Vector3.right : Vector3.forward));
            Vector3 t2 = Vector3.Cross(up, t1);
            Vector3 a1 = t1 / t.mass + Vector3.Cross(InvInertia(Vector3.Cross(r, t1)), r);
            Vector3 a2 = t2 / t.mass + Vector3.Cross(InvInertia(Vector3.Cross(r, t2)), r);
            float invGround = h.rigidbody != null && !h.rigidbody.isKinematic ? 1f / h.rigidbody.mass : 0f;
            float k11 = Vector3.Dot(a1, t1) + invGround, k12 = Vector3.Dot(a1, t2), k22 = Vector3.Dot(a2, t2) + invGround;
            float b1 = -Vector3.Dot(slip, t1), b2 = -Vector3.Dot(slip, t2);
            float det = k11 * k22 - k12 * k12;
            Vector3 lateral = det > 1e-9f ? t1 * ((k22 * b1 - k12 * b2) / det) + t2 * ((k11 * b2 - k12 * b1) / det) : Vector3.zero;

            float axialImpulse = axial * dt;
            Vector3 total = up * axialImpulse + lateral;
            float mu = surf != null ? surf.friction : t.defaultFriction;
            Vector3 n = h.normal;
            float normal = Vector3.Dot(total, n);
            Vector3 tangent = total - n * normal;
            float tan = tangent.magnitude;
            Slipping = false;
            if (normal <= 0f || tan > mu * normal)
            {
                // Outside the friction cone: the foot slides, the force stays on the edge of the cone.
                Slipping = true;
                Vector3 dir = n + (tan > 1e-6f ? tangent / tan * mu : Vector3.zero);
                float along = Vector3.Dot(dir, up);
                total = along > 0.12f ? dir * (axialImpulse / along) : up * axialImpulse;
            }
            Vector3 force = total / dt;
            Body.AddForceAtPosition(force, foot, ForceMode.Force);
            if (h.rigidbody != null && !h.rigidbody.isKinematic) h.rigidbody.AddForceAtPosition(-force, foot, ForceMode.Force);
        }

        Vector3 InvInertia(Vector3 worldTorque)
        {
            Quaternion q = Body.rotation;
            Vector3 l = Quaternion.Inverse(q) * worldTorque;
            Vector3 i = tuning.inertia;
            return q * new Vector3(l.x / i.x, l.y / i.y, l.z / i.z);
        }

        Vector3 MulInertia(Vector3 worldAcc)
        {
            Quaternion q = Body.rotation;
            Vector3 l = Quaternion.Inverse(q) * worldAcc;
            return q * Vector3.Scale(l, tuning.inertia);
        }

        // ------------------------------------------------------------------------------------------------ rider

        void Balance(Vector3 up, Vector3 com, Vector3 vel, Vector3 ang, PogoInput cmd, float dt)
        {
            var t = tuning;
            Vector3 vh = new Vector3(vel.x - refVelocity.x, 0, vel.z - refVelocity.z);
            Vector3 wish = new Vector3(cmd.move.x, 0, cmd.move.y) * t.maxSpeed;

            Vector3 dv = Vector3.ClampMagnitude(wish - vh, t.maxSpeedChange);
            WantedVelocity = vh + dv;
            if (!InStance)
            {
                // Where must the foot land so that the next bounce turns the current velocity into the wanted one?
                float fall = HasLanding ? TimeToLand : 0.4f;
                float vy = Mathf.Min(-1.2f, vel.y - refVelocityY + Physics.gravity.y * fall);
                float grip = Mathf.Min(Mathf.Sin(t.maxLean * Mathf.Deg2Rad), landingFriction * 0.85f);
                Vector3 lean = SolveLean(new Vector3(vh.x, vy, vh.z), WantedVelocity, cmd.jump, cmd.brake, landingLaunch, grip);
                TargetUp = new Vector3(lean.x, Mathf.Sqrt(1f - Mathf.Min(0.95f, lean.sqrMagnitude)), lean.z);
            }

            // The cat really moves its weight: centre of mass shifts towards the wanted acceleration.
            Vector3 local = Quaternion.Inverse(Body.rotation) * (dv / t.maxSpeedChange * t.riderShift);
            local.y = 0;
            comOffset = Vector3.MoveTowards(comOffset, local, 0.35f * dt);
            Body.centerOfMass = new Vector3(comOffset.x, t.comHeight, comOffset.z);

            // Face the direction of travel.
            if (cmd.move.sqrMagnitude > 0.04f || cmd.face != Vector2.zero)
            {
                Vector2 dir = cmd.face != Vector2.zero ? cmd.face : cmd.move; float want = Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg;
                heading = Mathf.MoveTowardsAngle(heading, want, 420f * dt);
            }
            Vector3 fwd = Vector3.ProjectOnPlane(Body.rotation * Vector3.forward, up).normalized;
            Vector3 wantFwd = Vector3.ProjectOnPlane(Quaternion.Euler(0, heading, 0) * Vector3.forward, up).normalized;
            float yawErr = Vector3.SignedAngle(fwd, wantFwd, up) * Mathf.Deg2Rad;
            float yawRate = Vector3.Dot(ang, up);
            float yawTorque = Mathf.Clamp(t.inertia.y * (90f * yawErr - 17f * yawRate), -t.maxYawTorque, t.maxYawTorque);
            Body.AddTorque(up * yawTorque);

            if ((InStance && !Slipping) || Tumbling) return;

            Vector3 axis = Vector3.Cross(up, TargetUp);
            float s = axis.magnitude;
            float angle = Mathf.Atan2(s, Vector3.Dot(up, TargetUp));
            axis = s > 1e-5f ? axis / s : Vector3.zero;
            Vector3 tiltRate = ang - up * yawRate;
            float wn = t.balanceFrequency;
            Vector3 torque = MulInertia(axis * (wn * wn * angle) - tiltRate * (2f * wn));
            Body.AddTorque(Vector3.ClampMagnitude(torque, t.maxBalanceTorque));
        }

        void ApplyAerodynamics(Vector3 vel, PogoInput cmd)
        {
            var t = tuning;
            Body.AddForce(-vel * (vel.magnitude * t.airDrag * t.mass));

            Vector3 blow = WindAt(Body.worldCenterOfMass, vel);
            Blown = blow.sqrMagnitude > 0.01f;
            if (Blown) Body.AddForce(blow * t.mass);
            if (InStance) return;
            Vector3 vh = new Vector3(vel.x - refVelocity.x, 0, vel.z - refVelocity.z);
            Vector3 wish = new Vector3(cmd.move.x, 0, cmd.move.y) * t.maxSpeed;
            float cap = cmd.move.sqrMagnitude > 0.01f || cmd.brake ? t.airSteer : t.airSettle;
            Body.AddForce(Vector3.ClampMagnitude((wish - vh) * 5f, cap) * t.mass);
        }

        void PredictLanding(Vector3 com, Vector3 vel, Vector3 up)
        {
            // March along the parabola of the foot until it meets something.
            Vector3 p = com - Vector3.up * (tuning.comHeight - 0.10f);
            Vector3 v = vel;
            HasLanding = false;
            float time = 0f;
            const float seg = 0.09f;
            for (int i = 0; i < 26; i++)
            {
                Vector3 next = p + v * seg + Physics.gravity * (0.5f * seg * seg);
                Vector3 d = next - p;
                if ((v.y < 0.5f) && Physics.Raycast(p, d.normalized, out RaycastHit h, d.magnitude, groundMask, QueryTriggerInteraction.Ignore) && h.normal.y > 0.5f)
                {
                    HasLanding = true;
                    LandingPoint = h.point; LandingNormal = h.normal;
                    TimeToLand = Mathf.Max(0f, time + seg * h.distance / Mathf.Max(1e-4f, d.magnitude) - 0.10f / Mathf.Max(2f, -v.y));
                    var s = h.collider.GetComponentInParent<Surface>();
                    Vector3 pv = s != null ? s.PointVelocity(h.point) : Vector3.zero;
                    refVelocityY = pv.y; pv.y = 0;
                    landingLaunch = s != null ? s.launchHeight : 0f;
                    landingFriction = s != null ? s.friction : tuning.defaultFriction;
                    refVelocity = Vector3.MoveTowards(refVelocity, pv, 30f * Sim.Dt);
                    refHold = 0.35f;
                    return;
                }
                p = next; v += (Physics.gravity + WindAt(p + Vector3.up * tuning.comHeight, v)) * seg; time += seg;
            }
            TimeToLand = 1f;
            refHold -= Sim.Dt;
            if (refHold <= 0f) refVelocity = Vector3.MoveTowards(refVelocity, Vector3.zero, 4f * Sim.Dt);
        }

        static Vector3 WindAt(Vector3 p, Vector3 v)
        {
            Vector3 a = Vector3.zero; var w = WindZoneVolume.Active;
            for (int i = 0; i < w.Count; i++) if (w[i].Contains(p)) a += w[i].AccelerationOn(v);
            return a;
        }

        void CheckTumble(Vector3 up, float dt)
        {
            // Ways to get stuck: lying on the side, hanging with the belly on a rim while the foot dangles in the air,
            // or crouching on a leg that was pushed in sideways, so its spring holds no energy (static sag is only 3 cm).
            float tilt = Vector3.Angle(up, Vector3.up);
            // Everything is measured against the platform, which may itself be sliding or turning.
            bool stuck = false; Collider support = null;
            if (footDepth > 0.13f && RelativeSpeed(footCollider) < 0.6f) { stuck = true; support = footCollider; }
            else if (!InStance)
            {
                int n = Physics.OverlapCapsuleNonAlloc(Body.position + up * 0.84f, Body.position + up * 1.30f, 0.28f, overlap, groundMask, QueryTriggerInteraction.Ignore);
                for (int i = 0; i < n && !stuck; i++) if (tilt > 50f || RelativeSpeed(overlap[i]) < 0.6f) { stuck = true; support = overlap[i]; }
            }
            lieTime = stuck ? lieTime + dt : Mathf.Max(0f, lieTime - dt * 2f);
            if (lieTime < 0.40f || !controlsEnabled || Tumbling) return;

            // Scramble: the paws push off, high enough for the foot to clear the rim, towards the platform or the held direction.
            lieTime = 0f; if (InStance) { InStance = false; CurrentSurface = null; } lockout = true;
            Vector3 dir = support.bounds.center - Body.worldCenterOfMass; dir.y = 0;
            dir = Vector3.ClampMagnitude(dir, 1f) + new Vector3(input.move.x, 0, input.move.y) * 0.8f;
            Body.linearVelocity = Vector3.ClampMagnitude(dir, 1.2f) * 1.25f + Vector3.up * scrambleSpeed;
            scrambleSpeed = Mathf.Min(6.2f, scrambleSpeed + 0.5f);     // stronger each time it fails; reset by a real bounce
            Recovered?.Invoke();
        }

        float RelativeSpeed(Collider c)
        {
            if (c == null) return 99f;
            var s = c.GetComponentInParent<Surface>(); Vector3 v = s != null ? s.PointVelocity(Body.worldCenterOfMass) : c.attachedRigidbody != null ? c.attachedRigidbody.linearVelocity : Vector3.zero;
            return (Body.linearVelocity - v).magnitude;
        }

        static readonly Collider[] overlap = new Collider[4];
        float scrambleSpeed = 4.7f, footDepth; Collider footCollider;

        public event Action Recovered;

        /// <summary>Limp body for the failure animation.</summary>
        public void SetTumbling(bool on) => Tumbling = on;

        /// <summary>Launch height (m) the next bounce will reach for a given touchdown speed; used by the auto-pilot tests.</summary>
        public float PredictHeight(float touchSpeed, bool jump, bool brake = false)
        {
            float g = -Physics.gravity.y;
            float omega = Mathf.Sqrt(tuning.springK / tuning.mass);
            float e = 0.5f * tuning.mass * touchSpeed * touchSpeed;
            float xm = touchSpeed / omega;
            e -= tuning.springDamping * omega * xm * xm * 1.57f;
            float target = tuning.mass * g * (brake ? tuning.softHeight : jump ? tuning.jumpHeight : tuning.idleHeight);
            float w = Mathf.Clamp(target - e, brake ? -tuning.brakeAbsorbWork : -tuning.absorbWork, tuning.muscleWork);
            return (e + w) / (tuning.mass * g);
        }

        void OnCollisionEnter(Collision c)
        {
            float impulse = c.impulse.magnitude / tuning.mass;
            if (c.contactCount > 0) BodyHit?.Invoke(impulse, c.GetContact(0).point);
        }

    }
}
