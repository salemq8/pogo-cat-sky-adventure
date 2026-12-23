using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Basbousa on her pink pogo stick. Same job as CatVisual (nothing here touches the physics): Blender clips first, then motion that follows
    /// the real spring, two-bone IK for the paws, level head, and lag on tail, ears, heart pendant and sunglasses. Her face is made of blend shapes.
    /// </summary>
    public class BasbousaVisual : CatVisual
    {
        enum Stance { Ride, Stand, Mount }
        static readonly string[] Shapes = { "BlinkL", "BlinkR", "Happy", "Wide", "Smile", "Open" }; const int BL = 0, BR = 1, HA = 2, WI = 3, SM = 4, OP = 5;
        static readonly int MainST = Shader.PropertyToID("_MainTex_ST"); static readonly string[] Sides = { ".L", ".R" };
        static readonly Vector3 Beside = new Vector3(-0.52f, -0.557f, -0.10f);          // where she stands next to the stick; the Mount clip starts there

        readonly List<SkinnedMeshRenderer> faces = new List<SkinnedMeshRenderer>(); readonly List<int[]> shapeIds = new List<int[]>(); readonly float[] face = new float[6], want = new float[6], shown = new float[6];
        readonly Vector3[] handAt = new Vector3[2], footAt = new Vector3[2]; readonly Quaternion[] handRot = new Quaternion[2], footRot = new Quaternion[2], toeRot = new Quaternion[2];
        Material eyes; Stance stance; string act = "Ride"; float actT, actLen, wink, winkL, dizzy, joy, flair, flairW, airW, gesture, gestureW, nextGesture = 5, idleWait = 2.5f, joltV, jolt, anchorY, look, lookTo, nextLook; int gestures; Vector2 heart, heartV, gaze; Vector3 anchor, glassesRest; Quaternion anchorRot; bool anchored, standAfter;

        public override string Id => "basbousa";
        public override bool Hopping => stance == Stance.Ride || stance == Stance.Mount && actT > actLen * 0.66f;
        public override bool Busy => stance == Stance.Mount;
        public override float SideShift => stance == Stance.Stand || stance == Stance.Mount && actT < 0.3f ? 1 : 0;
        public string Act => act; public bool OnStick => stance == Stance.Ride;

        protected override void Init()
        {
            var A = GameAssets.I; cat = Instantiate(A.basModel, transform).transform; cat.name = "Basbousa"; cat.localPosition = Vector3.zero; foreach (var t in cat.GetComponentsInChildren<Transform>(true)) b[t.name] = t;
            var body = A.Textured("basbousa", A.basColor, 0.6f, 0.03f, 0.17f); body.SetColor("_Color", new Color(1.10f, 1.09f, 1.08f)); eyes = new Material(A.Textured("basbousa eyes", A.basEyes, 0.05f, 0.3f, 0.12f)); var gear = A.Toon("basbousa gear", 0.45f, 0.8f, 0.05f); var fur = A.Toon("basbousa fur", 0.5f, 0.1f, 0.15f); var metal = A.Toon("basbousa pogo", 0.6f, 0.75f, 0.04f);
            foreach (var r in cat.GetComponentsInChildren<Renderer>(true))
            {
                bool eye = r.name.StartsWith("Bas_Eye"); r.sharedMaterial = eye ? eyes : r.name == "Bas_Gear" ? gear : r.name == "Bas_Fur" ? fur : body; if (eye) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
                if (!(r is SkinnedMeshRenderer s)) continue; s.updateWhenOffscreen = true; if (s.sharedMesh.blendShapeCount == 0) continue;
                var ids = new int[Shapes.Length]; for (int k = 0; k < ids.Length; k++) { ids[k] = -1; for (int j = 0; j < s.sharedMesh.blendShapeCount; j++) if (s.sharedMesh.GetBlendShapeName(j).EndsWith(Shapes[k])) ids[k] = j; } faces.Add(s); shapeIds.Add(ids);
            }
            anim = cat.GetComponent<Animation>(); if (anim == null) anim = cat.gameObject.AddComponent<Animation>();
            foreach (var c in A.basClips) { string n = ClipName(c); if (anim.GetClip(n) == null) anim.AddClip(c, n); anim[n].wrapMode = n == "Glasses" || n == "Wink" || n == "Mount" || n == "Land" ? WrapMode.ClampForever : WrapMode.Loop; if (n == "Glasses" || n == "Wave") { anim.AddClip(c, n + "Up"); var u = anim[n + "Up"]; u.wrapMode = WrapMode.ClampForever; u.layer = 2; u.AddMixingTransform(b["chest"]); } }
            anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; foreach (var n in new[] { "Air", "Compress" }) { anim[n].layer = 1; anim[n].weight = 0; anim[n].enabled = true; }
            // grips and pegs: read from her own riding pose, so model and code can never disagree
            var ride = anim["Ride"]; ride.enabled = true; ride.weight = 1; ride.time = 0; anim.Sample(); var inv = Quaternion.Inverse(transform.rotation);
            for (int i = 0; i < 2; i++) { var h = b["hand" + Sides[i]]; var f = b["foot" + Sides[i]]; handAt[i] = transform.InverseTransformPoint(h.position); footAt[i] = transform.InverseTransformPoint(f.position); handRot[i] = inv * h.rotation; footRot[i] = inv * f.rotation; toeRot[i] = b["toes" + Sides[i]].localRotation; } glassesRest = b["glasses"].localPosition;
            anim.Play("Ride"); BuildPogo(A.basPogoModel, metal); Subscribe();
        }
        protected override void OnDestroy() { base.OnDestroy(); if (eyes != null) Destroy(eyes); }
        void OnEnable() { if (anim == null) return; foreach (var n in new[] { "Air", "Compress" }) { anim[n].weight = 0; anim[n].enabled = true; } anim.Play(act); }

        // ------------------------------------------------------------------------------------------------ what the game tells her
        void Go(string a, float fade = 0.18f) { act = a; actT = 0; actLen = anim[a].length; anim[a].time = 0; if (fade > 0) anim.CrossFade(a, fade); else anim.Play(a); }
        public override void Happy(float t) { joy = Mathf.Max(joy, t); dizzy = 0; }
        public override void Dizzy(float t) { dizzy = t; joy = 0; joltV += 9; }
        public override void SetMood(Mood m) { if (m == Mood.Ride && mood == Mood.Fall) ik = 1; mood = m; joy = dizzy = wink = flair = gesture = 0; anchored = false; stance = Stance.Ride; Go(m.ToString()); if (m == Mood.Fall) joltV += 12; }
        /// <summary>Start of a level: she runs up, hops on and grabs the handles while the stick is already bouncing.</summary>
        public override void Enter(float groundY) { anchorY = groundY; anchor = new Vector3(transform.position.x, groundY, transform.position.z); anchorRot = Quaternion.Euler(0, transform.eulerAngles.y, 0); anchored = true; stance = Stance.Mount; standAfter = false; ik = 0; Go("Mount", 0); }
        protected override void OnLift(LiftInfo l) { squashVel += Mathf.Clamp(l.liftSpeed, 0, 8) * 0.35f; joltV += l.liftSpeed * 0.8f; if (l.perfect) { joy = 0.5f; wink = 1.0f; flair = 1.0f; } else if (l.liftSpeed > 5.9f) flair = Mathf.Max(flair, 0.55f); }
        protected override void OnTouch(TouchInfo t) { base.OnTouch(t); joltV -= Mathf.Clamp(t.impactSpeed, 0, 9) * 1.3f; }

        // ------------------------------------------------------------------------------------------------ character selection
        public override void Present() { stance = Stance.Stand; ik = 0; Go("Idle", 0); idleWait = 1.6f; }
        public override void Greet() { if (stance == Stance.Stand && act == "Idle") { gestures = 0; idleWait = 0.15f; } }
        public override void Chosen() { if (stance != Stance.Stand) { joy = 1.2f; wink = 1.2f; return; } stance = Stance.Mount; standAfter = false; anchored = false; Go("Mount", 0.10f); }
        public override void StepDown() { if (stance == Stance.Stand) return; mood = Mood.Ride; Present(); }

        void Think(float dt)
        {
            actT += dt; wink = Mathf.Max(0, wink - dt); winkL = Mathf.Max(0, winkL - dt); dizzy = Mathf.Max(0, dizzy - dt); joy = Mathf.Max(0, joy - dt); flair = Mathf.Max(0, flair - dt);
            if (stance == Stance.Stand)
            {
                idleWait -= dt; if (act == "Idle" && idleWait < 0) { string[] seq = { "Wave", "Glasses", "Wink" }; Go(seq[gestures++ % 3], 0.22f); }
                else if (act != "Idle" && actT > (act == "Wave" ? actLen : actLen - 0.06f)) { Go("Idle", 0.25f); idleWait = Random.Range(2.6f, 4.2f); }
            }
            else if (stance == Stance.Mount) { if (actT >= actLen) { stance = Stance.Ride; anchored = false; Go("Ride", 0.15f); if (pogo == null) { joy = 0.9f; wink = 1.5f; } } }
            else if (mood == Mood.Ride)
            {
                // little gestures while riding: only when nothing is going on (menu, or waiting at the start)
                bool calm = pogo == null || pogo.input.move.sqrMagnitude < 0.02f && !pogo.input.jump && !pogo.input.brake; if (!calm) { nextGesture = 3.5f; if (gesture > 0) gesture = Mathf.Min(gesture, 0.12f); } else if (gesture <= 0) nextGesture -= dt;
                if (nextGesture < 0) { nextGesture = Random.Range(5f, 8f); if (gestures++ % 3 == 1) { wink = 1.1f; } else { gesture = anim["GlassesUp"].length; anim["GlassesUp"].time = 0; } }
            }
            gesture = Mathf.Max(0, gesture - dt); var gu = anim["GlassesUp"]; gestureW = Mathf.MoveTowards(gestureW, gesture > 0.12f && stance == Stance.Ride && mood == Mood.Ride ? 1 : 0, dt * 6); gu.enabled = gestureW > 0; gu.weight = gestureW;
        }

        void Mix(string n, float w) { var s = anim[n]; if (!s.enabled) s.enabled = true; s.weight = w; }

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.04f); if (dt <= 0) return; Think(dt);
            bool ride = stance == Stance.Ride && mood == Mood.Ride; bool up = pogo != null ? !pogo.InStance : menuBounce <= 0;
            airW = Mathf.MoveTowards(airW, ride && up ? 1 : 0, dt * (up ? 5 : 9)); flairW = Mathf.MoveTowards(flairW, ride && flair > 0 && up && gestureW <= 0 ? 1 : 0, dt * 7);
            float c = ride ? Mathf.Clamp01(comp * 3.4f) : 0; Mix("Compress", c); Mix("Air", Mathf.Min(1 - c, airW * Mathf.Lerp(0.45f, 1, flairW)));
        }

        protected override void LateUpdate()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.04f); if (dt <= 0) return; Vector3 up = transform.up, right = transform.right, fwd = transform.forward;
            bool riding = stance == Stance.Ride && (mood == Mood.Ride || mood == Mood.Sad); float u = stance == Stance.Mount ? Mathf.Clamp01(actT / actLen) : 0; ik = Mathf.MoveTowards(ik, riding || u > 0.60f ? 1 : 0, dt * 7);
            MoveLeg();

            // ---- where she is: on the pegs, beside the stick, or hopping from one to the other ----
            float target = pogo != null ? (pogo.InStance ? pogo.SpringCompression : -0.02f) : menuBounce; compVel += ((target - comp) * 520 - compVel * 24) * dt; comp += compVel * dt; comp = Mathf.Clamp(comp, -0.05f, 0.40f);
            squashVel += (-squash * 210 - squashVel * 15) * dt; squash += squashVel * dt; squash = Mathf.Clamp(squash, -0.22f, 0.18f); if (stance == Stance.Stand) squash = Mathf.MoveTowards(squash, 0, dt);
            cat.localScale = new Vector3(1 - squash * 0.4f, 1 + squash * 0.5f, 1 - squash * 0.4f); cat.localRotation = Quaternion.identity; cat.localPosition = Vector3.up * (0.576f * (1 - cat.localScale.y));
            if (stance == Stance.Stand) cat.localPosition = Beside; else if (stance == Stance.Mount && !anchored) cat.localPosition += Beside * (1 - Mathf.Clamp01(actT / 0.10f));
            if (anchored) { float s = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(0.24f, 0.62f, u)); cat.SetPositionAndRotation(Vector3.Lerp(anchor, cat.position, s), Quaternion.Slerp(anchorRot, transform.rotation, s)); }

            // ---- knees, lean, level head ----
            float cp = Mathf.Max(0, comp); b["pelvis"].position += (-up * (cp * 0.30f) - fwd * (cp * 0.13f) + up * (Mathf.Max(0, -comp) * 0.6f)) * ik; Rotate(b["chest"], right, comp * 24 * ik);
            if (pogo != null && riding) { Vector3 w = pogo.controlsEnabled ? new Vector3(pogo.input.move.x, 0, pogo.input.move.y) : Vector3.zero; lean = Vector3.Lerp(lean, w, dt * 9); Vector3 axis = Vector3.Cross(Vector3.up, lean); Rotate(b["pelvis"], axis, 9); Rotate(b["chest"], axis, 8); }
            var head = b["head"]; Quaternion.FromToRotation(up, Vector3.up).ToAngleAxis(out float la, out Vector3 lx); if (la > 180) la -= 360; if (mood != Mood.Fall && !anchored && Mathf.Abs(la) > 0.1f) Rotate(head, lx, Mathf.Clamp(la, -50, 50) * 0.62f); Rotate(head, right, -comp * 20 * ik);
            if (wink > 0 && stance == Stance.Ride) Rotate(head, fwd, -9 * Mathf.Clamp01(wink * 4) * Mathf.Clamp01((1.2f - wink) * 6));

            // ---- lag: tail, ears, pendant, sunglasses ----
            Vector3 vel = pogo != null ? pogo.Body.linearVelocity : stance == Stance.Stand ? Vector3.zero : Vector3.up * (-compVel * 0.8f); Vector3 acc = Vector3.ClampMagnitude((vel - lastVel) / dt, 60); lastVel = vel;
            swayVel += (-vel * 13f - acc * 0.9f - sway * 95 - swayVel * 9) * dt; sway += swayVel * dt; sway = Vector3.ClampMagnitude(sway, 1.6f); histTime += dt; while (histTime > 0.02f) { histTime -= 0.02f; hi = (hi + 1) % history.Length; history[hi] = sway; }
            for (int i = 1; i <= 7; i++) Drag(b["tail" + i], history[(hi - i * 2 + 64) % 32], 6f + i * 1.7f);
            earV += ((-Mathf.Clamp(vel.y, -9, 9) * 2.6f - earY) * 160 - earV * 12) * dt; earY += earV * dt; float ear = Mathf.Clamp(earY, -20, 24), tip = Mathf.Clamp(earV * 0.12f, -16, 16); Rotate(b["ear.L"], fwd, ear * 0.7f); Rotate(b["ear.R"], fwd, -ear * 0.7f); Rotate(b["eartip.L"], fwd, ear * 0.5f + tip); Rotate(b["eartip.R"], fwd, -ear * 0.5f - tip);
            Vector3 la2 = transform.InverseTransformDirection(acc); heartV += (new Vector2(-Mathf.Abs(la2.y) * 0.9f + la2.z * 3.2f, -la2.x * 3.2f) * 6 - heart * 150 - heartV * 7) * dt; heart += heartV * dt; heart.x = Mathf.Clamp(heart.x, -62, 3); heart.y = Mathf.Clamp(heart.y, -40, 40); Rotate(b["heart"], b["chest"].right, 0); Rotate(b["heart"], right, heart.x); Rotate(b["heart"], fwd, heart.y);
            joltV += (-jolt * 420 - joltV * 16) * dt; jolt += joltV * dt; jolt = Mathf.Clamp(jolt, -1, 1); b["glasses"].localPosition += b["glasses"].parent.InverseTransformVector(head.up * (Mathf.Max(jolt, -0.12f) * 0.006f)); Rotate(b["glasses"], right, -jolt * 2.2f);      // a nudge, never near her eyes

            // ---- paws: her legs and arms are short, so hips and shoulders give way before a paw lets go ----
            if (ik > 0.01f)
            {
                for (int i = 0; i < 2; i++) b["pelvis"].position += Missing(b["upperleg" + Sides[i]], b["lowerleg" + Sides[i]], b["foot" + Sides[i]], transform.TransformPoint(footAt[i])) * ik;
                for (int i = 0; i < 2; i++)
                {
                    string S = Sides[i]; float x = Mathf.Sign(handAt[i].x), w = ik * (i == 0 ? (1 - gestureW) * (1 - flairW) : 1); var h = b["hand" + S]; var f = b["foot" + S];
                    if (w > 0.01f) { b["upperarm" + S].position += Missing(b["upperarm" + S], b["lowerarm" + S], h, transform.TransformPoint(handAt[i])) * w; Solve(b["upperarm" + S], b["lowerarm" + S], h, transform.TransformPoint(handAt[i]), right * x * 0.95f - up * 0.55f - fwd * 0.3f, w); h.rotation = Quaternion.Slerp(h.rotation, transform.rotation * handRot[i], w); var t = b["toes" + S]; t.localRotation = Quaternion.Slerp(t.localRotation, toeRot[i], w); }
                    b["upperleg" + S].position += Missing(b["upperleg" + S], b["lowerleg" + S], f, transform.TransformPoint(footAt[i])) * ik; Solve(b["upperleg" + S], b["lowerleg" + S], f, transform.TransformPoint(footAt[i]), fwd + right * x * 0.45f, ik); f.rotation = Quaternion.Slerp(f.rotation, transform.rotation * footRot[i], ik * 0.95f);
                }
            }
            Face(dt, u);
        }
        /// <summary>What a two-bone limb lacks to reach its target.</summary>
        static Vector3 Missing(Transform a, Transform m, Transform e, Vector3 target) { float max = (m.position - a.position).magnitude + (e.position - m.position).magnitude - 0.004f; Vector3 d = target - a.position; float l = d.magnitude; return l > max ? d * ((l - max) / l) : Vector3.zero; }

        void Face(float dt, float u)
        {
            for (int i = 0; i < 6; i++) want[i] = 0; want[SM] = 0.35f; float fast = 7; float vy = pogo != null ? pogo.Body.linearVelocity.y : 0;
            if (stance == Stance.Stand) { want[SM] = 0.55f; if (act == "Wave") { want[SM] = 0.7f; want[OP] = 0.55f + 0.3f * Mathf.Sin(actT * 7.5f); want[HA] = actT > 0.9f && actT < 1.6f ? 0.8f : 0; } else if (act == "Wink") { bool on = actT > 0.42f && actT < 1.15f; want[BR] = on ? 1 : 0; want[SM] = 1; fast = 13; } else if (act == "Glasses") { float g = actT / actLen; want[SM] = g > 0.6f ? 1 : 0.5f; want[BL] = g > 0.24f && g < 0.62f ? 0.35f : 0; want[HA] = g > 0.70f && g < 0.92f ? 0.85f : 0; } }
            else if (stance == Stance.Mount) { want[OP] = u > 0.2f && u < 0.62f ? 0.7f : 0; want[WI] = want[OP] * 0.8f; want[SM] = 0.6f; }
            else switch (mood)
            {
                case Mood.Victory: want[HA] = 1; want[OP] = 0.75f + 0.25f * Mathf.Sin(actT * 8); break;
                case Mood.Fall: want[WI] = 1; want[OP] = 1; want[SM] = 0; break;
                case Mood.Sad: want[SM] = 0; want[BL] = want[BR] = 0.35f; break;
                case Mood.Wave: want[SM] = 0.7f; want[OP] = 0.7f; break;
                default:
                    if (gestureW > 0.5f) { float g = 1 - gesture / anim["GlassesUp"].length; want[SM] = 0.8f; want[HA] = g > 0.68f && g < 0.92f ? 0.85f : 0; want[BL] = g > 0.24f && g < 0.62f ? 0.35f : 0; }
                    if (flairW > 0.3f) { want[OP] = 0.75f; want[SM] = 0.7f; }
                    if (comp > 0.10f) { want[BL] = want[BR] = Mathf.Clamp01((comp - 0.10f) * 2.4f) * 0.45f; fast = 14; }
                    if (vy < -7.5f) { want[WI] = 0.8f; want[OP] = Mathf.Max(want[OP], 0.45f); } break;
            }
            if (joy > 0) { want[HA] = 1; want[OP] = Mathf.Max(want[OP], 0.75f); want[SM] = 0.6f; want[BL] = want[BR] = want[WI] = 0; }
            if (wink > 0 && joy <= 0) { want[HA] = 0; want[BR] = 1; want[BL] = 0; want[SM] = 1; fast = 13; }
            if (dizzy > 0) { want[HA] = 0; want[BL] = 0.55f; want[BR] = 0.40f; want[OP] = 0.45f; want[SM] = 0; }
            nextBlink -= dt; if (nextBlink < 0) { nextBlink = Random.value < 0.2f ? 0.28f : Random.Range(1.8f, 4.6f); blink = 0.16f; } blink = Mathf.Max(0, blink - dt); if (mood == Mood.Fall || want[BR] > 0.9f) blink = 0; float bl = blink > 0 ? Mathf.Clamp01(1.35f * (1 - Mathf.Abs(blink - 0.08f) / 0.08f)) : 0;
            for (int i = 0; i < 6; i++) face[i] = Mathf.MoveTowards(face[i], want[i], dt * (i <= HA ? Mathf.Max(fast, 8) : fast));
            for (int i = 0; i < 6; i++)
            {
                float v = face[i]; if (i == BL || i == BR) v = Mathf.Max(v, bl) * (1 - face[HA]); else if (i == WI) v *= (1 - face[HA]) * (1 - Mathf.Max(bl, Mathf.Max(face[BL], face[BR]))); else if (i == SM) v *= 1 - 0.6f * face[OP];
                if (shown[i] == 0 && v == 0) continue; shown[i] = v; for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) faces[k].SetBlendShapeWeight(shapeIds[k][i], v * 100);   // clips reset the face every frame: write whatever is not neutral
            }
            // eyes: look where she is going, glance around when calm, swirl when dizzy
            nextLook -= dt; if (nextLook < 0) { nextLook = Random.Range(0.8f, 2.6f); lookTo = Random.value < 0.5f ? 0 : Random.Range(-0.6f, 0.6f); } look = Mathf.MoveTowards(look, lookTo, dt * 5); Vector2 g2 = new Vector2(look, 0);
            if (pogo != null && riding2) { Vector3 m = transform.InverseTransformDirection(new Vector3(pogo.input.move.x, 0, pogo.input.move.y)); g2 = new Vector2(m.x * 0.8f + (m.sqrMagnitude < 0.02f ? look : 0), vy < -2 ? -0.7f : 0.1f); } if (dizzy > 0) g2 = new Vector2(Mathf.Cos(Time.time * 16), Mathf.Sin(Time.time * 16)) * 0.8f;
            gaze = Vector2.Lerp(gaze, g2, 1 - Mathf.Exp(-dt * 16)); eyes.SetVector(MainST, new Vector4(1, 1, SalemNpc.GazeSign * gaze.x * 0.034f, -gaze.y * 0.034f));
        }
        bool riding2 => stance == Stance.Ride && mood == Mood.Ride;

        /// <summary>Weight (0..1) the renderers really hold, for the tests.</summary>
        public float Shown(string shape) { int i = System.Array.IndexOf(Shapes, shape); float w = 1; bool any = false; for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) { any = true; w = Mathf.Min(w, faces[k].GetBlendShapeWeight(shapeIds[k][i]) / 100); } return any ? w : 0; }
        /// <summary>Largest distance between a paw and its grip or peg, for the tests.</summary>
        public float GripError() { float e = 0; for (int i = 0; i < 2; i++) { if (i == 1 || gestureW + flairW <= 0) e = Mathf.Max(e, (b["hand" + Sides[i]].position - transform.TransformPoint(handAt[i])).magnitude); e = Mathf.Max(e, (b["foot" + Sides[i]].position - transform.TransformPoint(footAt[i])).magnitude); } return e; }
        /// <summary>Progress (0..1) of the sunglasses gesture while riding, 0 when she is not doing it.</summary>
        public float GesturePose => gestureW > 0.9f && gesture > 0 ? 1 - gesture / anim["GlassesUp"].length : 0;
        /// <summary>How far the sunglasses are from their resting place on her head, for the tests.</summary>
        public float GlassesShift() => (b["glasses"].localPosition - glassesRest).magnitude;
    }
}
