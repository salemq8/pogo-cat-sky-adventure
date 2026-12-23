using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// The visible cat and pogo stick. Plays the Blender clips, then layers physics-driven motion on top:
    /// knees and spring follow the real compression, paws stay on pegs and handles (two-bone IK), the head stays level like
    /// a real cat's, tail / scarf / ears lag behind the acceleration.
    /// </summary>
    public class CatVisual : MonoBehaviour
    {
        public enum Mood { Ride, Victory, Fall, Sad, Wave }
        public PogoPhysics pogo;                       // null in menus
        public Mood mood { get; protected set; } = Mood.Ride;
        public float menuBounce;                       // fake compression for the menu cat

        protected Transform cat, tube, leg, spring; protected Animation anim; Vector3 springPos, springScale, legPos;
        protected readonly Dictionary<string, Transform> b = new Dictionary<string, Transform>();
        Renderer eyesOpen, eyesHappy, eyesDizzy, smile, mouthOpen;
        protected float comp, compVel, ik = 1, blink, nextBlink = 2, squash, squashVel, earY, earV; float faceTimer, mouthTimer;
        protected Vector3 sway, swayVel, lastVel, lean; protected readonly Vector3[] history = new Vector3[32]; protected int hi; protected float histTime;
        Vector3 eyeScaleL, eyeScaleR; bool moodHappy;

        const float PegY = 0.57f; static readonly Vector3 Handle = new Vector3(0.205f, 1.0f, 0.012f), Peg = new Vector3(0.125f, 0.60f, 0f);

        public static CatVisual Create(Transform parent, PogoPhysics p, Character who = null)
        {
            who = who ?? Character.Current; var go = new GameObject("Cat visual " + who.id); go.transform.SetParent(parent, false); var v = who.visual(go); v.pogo = p; v.voice = who.voice; v.Init(); return v;
        }

        // ---- what the menus need from a character; the original cat always sits on the stick ----
        public float voice = 1; public virtual string Id => "cat"; public virtual bool Hopping => true; public virtual bool Busy => false; public virtual float SideShift => 0;
        public virtual void Enter(float groundY) { }
        public virtual void Present() => SetMood(Mood.Ride);
        public virtual void Greet() { if (mood == Mood.Ride) { SetMood(Mood.Wave); moodFor = 1.9f; } }
        public virtual void Chosen() { SetMood(Mood.Victory); moodFor = 1.7f; }
        public virtual void StepDown() { }
        float moodFor; void Update() { if (moodFor > 0 && (moodFor -= Time.deltaTime) <= 0) SetMood(Mood.Ride); }
        protected static string ClipName(AnimationClip c) => c.name.Contains("|") ? c.name.Substring(c.name.LastIndexOf('|') + 1) : c.name;

        protected virtual void Init()
        {
            var A = GameAssets.I;
            var fur = A.Toon("fur", 0.75f, 0, 0.05f, null, 0.6f); var gear = A.Toon("gear", 0.6f, 0.45f); var eye = A.Toon("eye", 0.2f, 0.95f, 0.1f); var metal = A.Toon("metal", 0.7f, 0.7f);
            cat = Instantiate(A.catModel, transform).transform; cat.name = "Cat"; cat.localPosition = Vector3.zero;
            foreach (var t in cat.GetComponentsInChildren<Transform>(true)) b[t.name] = t;
            foreach (var r in cat.GetComponentsInChildren<Renderer>(true))
            {
                r.sharedMaterial = r.name == "Cat_Body" ? fur : r.name == "Cat_EyesOpen" ? eye : r.name == "Cat_Gear" ? gear : fur;
                if (r is SkinnedMeshRenderer s) { s.updateWhenOffscreen = true; }
                switch (r.name) { case "Cat_EyesOpen": eyesOpen = r; break; case "Cat_EyesHappy": eyesHappy = r; break; case "Cat_EyesDizzy": eyesDizzy = r; break; case "Cat_MouthSmile": smile = r; break; case "Cat_MouthOpen": mouthOpen = r; break; }
            }
            anim = cat.GetComponent<Animation>(); if (anim == null) anim = cat.gameObject.AddComponent<Animation>();
            foreach (var c in A.catClips) { string n = ClipName(c); if (anim.GetClip(n) == null) anim.AddClip(c, n); anim[n].wrapMode = WrapMode.Loop; }
            anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; anim.Play("Ride");
            BuildPogo(A.pogoModel, metal); eyeScaleL = b["eye.L"].localScale; eyeScaleR = b["eye.R"].localScale;
            SetFace(false, false, false); Subscribe();
        }

        protected void BuildPogo(GameObject model, Material metal)
        {
            var pg = Instantiate(model, transform).transform; pg.name = "Pogo"; pg.localPosition = Vector3.zero;
            foreach (var r in pg.GetComponentsInChildren<Renderer>(true)) { r.sharedMaterial = metal; if (r.name == "Pogo_Leg") leg = r.transform; else if (r.name == "Pogo_Spring") spring = r.transform; else tube = r.transform; }
            springPos = spring.localPosition; springScale = spring.localScale; legPos = leg.localPosition;
        }

        // the stick outlives its rider when the player picks another character, so every handler has to be removable
        protected void Subscribe() { if (pogo != null) { pogo.Touchdown += OnTouch; pogo.Liftoff += OnLift; pogo.BodyHit += OnBodyHit; pogo.Recovered += OnRecovered; } }
        protected virtual void OnDestroy() { if (pogo != null) { pogo.Touchdown -= OnTouch; pogo.Liftoff -= OnLift; pogo.BodyHit -= OnBodyHit; pogo.Recovered -= OnRecovered; } }
        void OnBodyHit(float i, Vector3 p) { if (i > 2.2f) Dizzy(0.9f); }
        void OnRecovered() { squashVel += 5; }
        protected virtual void OnTouch(TouchInfo t) { squashVel -= Mathf.Clamp(t.impactSpeed, 0, 9) * 0.55f; }
        protected virtual void OnLift(LiftInfo l) { squashVel += Mathf.Clamp(l.liftSpeed, 0, 8) * 0.35f; if (l.perfect) Happy(1.1f); else if (l.liftSpeed > 5.9f) mouthTimer = 0.45f; }

        public virtual void Happy(float t) { faceTimer = t; moodHappy = true; SetFace(true, false, true); }
        public virtual void Dizzy(float t) { faceTimer = t; moodHappy = false; SetFace(false, true, true); }

        void SetFace(bool happy, bool dizzy, bool open)
        {
            eyesOpen.enabled = !happy && !dizzy; eyesHappy.enabled = happy; eyesDizzy.enabled = dizzy; smile.enabled = !open; mouthOpen.enabled = open;
        }

        public virtual void SetMood(Mood m)
        {
            mood = m; moodFor = 0; anim.CrossFade(m.ToString(), 0.18f); faceTimer = 0;
            switch (m) { case Mood.Victory: SetFace(true, false, true); break; case Mood.Fall: SetFace(false, false, true); break; case Mood.Wave: SetFace(true, false, true); break; default: SetFace(false, false, false); break; }
        }

        /// <summary>Slides the leg and squeezes the coil by the real spring travel.</summary>
        protected void MoveLeg()
        {
            float ret = pogo != null ? pogo.LegRetraction : menuBounce; ret = Mathf.Clamp(ret, 0, 0.43f);
            leg.localPosition = legPos + leg.parent.InverseTransformVector(transform.up * ret);
            const float s0 = 0.106f, s1 = 0.530f; float k = Mathf.Max(0.04f, (s1 - s0 - ret) / (s1 - s0));
            spring.localScale = new Vector3(springScale.x * (1 + (1 - k) * 0.10f), springScale.y * k, springScale.z * (1 + (1 - k) * 0.10f)); spring.localPosition = springPos + spring.parent.InverseTransformVector(transform.up * (s1 * (1 - k)));
        }

        protected virtual void LateUpdate()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.04f); if (dt <= 0) return;
            bool riding = mood == Mood.Ride || mood == Mood.Sad;
            ik = Mathf.MoveTowards(ik, riding ? 1 : 0, dt * 7);
            MoveLeg();

            // ---- knees: follow the compression with a little overshoot ----
            float targetComp = pogo != null ? (pogo.InStance ? pogo.SpringCompression : -0.02f) : menuBounce;
            compVel += ((targetComp - comp) * 520 - compVel * 24) * dt; comp += compVel * dt; comp = Mathf.Clamp(comp, -0.05f, 0.40f);
            squashVel += (-squash * 210 - squashVel * 15) * dt; squash += squashVel * dt; squash = Mathf.Clamp(squash, -0.24f, 0.2f);
            cat.localScale = new Vector3(1 - squash * 0.45f, 1 + squash * 0.6f, 1 - squash * 0.45f); cat.localPosition = Vector3.up * (PegY * (1 - cat.localScale.y));

            Vector3 up = transform.up, right = transform.right, fwd = transform.forward;
            var pelvis = b["pelvis"]; pelvis.position += -up * (Mathf.Max(0, comp) * 0.40f * ik) - fwd * (Mathf.Max(0, comp) * 0.16f * ik) + up * (Mathf.Max(0, -comp) * 0.6f);
            Rotate(b["chest"], right, comp * 42 * ik);

            // ---- body lean and level head ----
            if (pogo != null && riding)
            {
                Vector3 want = pogo.controlsEnabled ? new Vector3(pogo.input.move.x, 0, pogo.input.move.y) : Vector3.zero; lean = Vector3.Lerp(lean, want, dt * 9);
                Vector3 axis = Vector3.Cross(Vector3.up, lean); Rotate(b["pelvis"], axis, 9); Rotate(b["chest"], axis, 8);
            }
            var head = b["head"]; Quaternion level = Quaternion.FromToRotation(up, Vector3.up); level.ToAngleAxis(out float la, out Vector3 lx);
            if (la > 180) la -= 360; if (mood != Mood.Fall && Mathf.Abs(la) > 0.1f) Rotate(head, lx, Mathf.Clamp(la, -50, 50) * 0.62f);
            Rotate(head, right, -comp * 34 * ik);

            // ---- lag chain: tail, scarf, ears ----
            Vector3 vel = pogo != null ? pogo.Body.linearVelocity : Vector3.up * (-compVel * 0.8f); Vector3 acc = (vel - lastVel) / dt; lastVel = vel; acc = Vector3.ClampMagnitude(acc, 60);
            swayVel += (-vel * 13f - acc * 0.9f - sway * 95 - swayVel * 9) * dt; sway += swayVel * dt; sway = Vector3.ClampMagnitude(sway, 1.6f);
            histTime += dt; while (histTime > 0.02f) { histTime -= 0.02f; hi = (hi + 1) % history.Length; history[hi] = sway; }
            for (int i = 1; i <= 6; i++) Drag(b["tail" + i], history[(hi - i * 2 + 64) % 32], 7.5f + i * 1.8f);
            for (int i = 1; i <= 3; i++) { Drag(b["scarfA" + i], history[(hi - i * 2 + 64) % 32], 26); Drag(b["scarfB" + i], history[(hi - i * 3 + 64) % 32], 24); }
            float wind = pogo != null && pogo.Blown ? 1 : 0.35f; float flap = Mathf.Sin(Time.time * (9 + wind * 9)); Rotate(b["scarfA2"], right, flap * 9 * wind); Rotate(b["scarfB2"], right, -flap * 8 * wind); Rotate(b["scarfA3"], fwd, flap * 10 * wind);
            earV += ((-Mathf.Clamp(vel.y, -9, 9) * 3.4f - earY) * 160 - earV * 12) * dt; earY += earV * dt; float ear = Mathf.Clamp(earY, -26, 30);
            Rotate(b["ear.L"], fwd, ear); Rotate(b["ear.R"], fwd, -ear);

            // ---- paws on the stick ----
            if (ik > 0.01f)
            {
                for (int s = 0; s < 2; s++)
                {
                    string S = s == 0 ? ".L" : ".R"; float x = Mathf.Sign(transform.InverseTransformPoint(b["upperarm" + S].position).x);
                    Vector3 hand = transform.TransformPoint(new Vector3(Handle.x * x, Handle.y, Handle.z)), foot = transform.TransformPoint(new Vector3(Peg.x * x, Peg.y, Peg.z));
                    Solve(b["upperarm" + S], b["lowerarm" + S], b["hand" + S], hand, right * x * 0.9f - up * 0.7f - fwd * 0.1f, ik);
                    Solve(b["upperleg" + S], b["lowerleg" + S], b["foot" + S], foot, fwd * 1f + right * x * 0.45f, ik);
                    b["foot" + S].rotation = Quaternion.Slerp(b["foot" + S].rotation, transform.rotation * footRest(S), ik * 0.9f);
                }
            }

            // ---- face ----
            if (faceTimer > 0) { faceTimer -= dt; if (faceTimer <= 0 && mood == Mood.Ride) SetFace(false, false, false); }
            else if (mood == Mood.Ride) { mouthTimer -= dt; bool o = mouthTimer > 0; if (mouthOpen.enabled != o) { mouthOpen.enabled = o; smile.enabled = !o; } }
            nextBlink -= dt; if (nextBlink < 0) { nextBlink = Random.Range(1.6f, 4.5f); blink = 0.15f; } blink = Mathf.Max(0, blink - dt); float e = blink > 0 ? Mathf.Abs(blink - 0.075f) / 0.075f : 1; e = Mathf.Lerp(0.08f, 1, e);
            b["eye.L"].localScale = new Vector3(eyeScaleL.x, eyeScaleL.y * e, eyeScaleL.z); b["eye.R"].localScale = new Vector3(eyeScaleR.x, eyeScaleR.y * e, eyeScaleR.z);
        }

        readonly Dictionary<string, Quaternion> restFeet = new Dictionary<string, Quaternion>();
        Quaternion footRest(string s)
        {
            if (restFeet.TryGetValue(s, out var q)) return q;
            // rest rotation relative to the cat root, taken from the bind pose
            var smr = cat.GetComponentInChildren<SkinnedMeshRenderer>(); q = Quaternion.identity; foreach (var r in cat.GetComponentsInChildren<SkinnedMeshRenderer>(true)) { if (r.name != "Cat_Body") continue; for (int i = 0; i < r.bones.Length; i++) if (r.bones[i].name == "foot" + s) { var m = (r.sharedMesh.bindposes[i]).inverse; q = Quaternion.Inverse(transform.rotation) * r.transform.rotation * Quaternion.LookRotation(m.GetColumn(2), m.GetColumn(1)); } }
            restFeet[s] = q; return q;
        }

        protected static void Rotate(Transform t, Vector3 worldAxis, float deg) { if (Mathf.Abs(deg) > 0.01f && worldAxis.sqrMagnitude > 1e-8f) t.rotation = Quaternion.AngleAxis(deg * Mathf.Min(1, worldAxis.magnitude), worldAxis.normalized) * t.rotation; }

        /// <summary>Bends a bone towards a drag direction.</summary>
        protected static void Drag(Transform t, Vector3 d, float deg)
        {
            Vector3 dir = t.childCount > 0 ? (t.GetChild(0).position - t.position).normalized : t.up; Vector3 axis = Vector3.Cross(dir, d); if (axis.sqrMagnitude < 1e-7f) return; t.rotation = Quaternion.AngleAxis(Mathf.Clamp(axis.magnitude, 0, 1.6f) * deg, axis.normalized) * t.rotation;
        }

        protected static void Solve(Transform a, Transform m, Transform e, Vector3 target, Vector3 pole, float w)
        {
            Vector3 pa = a.position, pm = m.position, pe = e.position; target = Vector3.Lerp(pe, target, w); float l1 = (pm - pa).magnitude, l2 = (pe - pm).magnitude;
            Vector3 d = target - pa; float dist = Mathf.Clamp(d.magnitude, Mathf.Abs(l1 - l2) + 0.002f, l1 + l2 - 0.002f); d.Normalize();
            Vector3 n = Vector3.ProjectOnPlane(pole, d).normalized; float cos = Mathf.Clamp((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1); Vector3 knee = pa + d * (cos * l1) + n * (Mathf.Sqrt(Mathf.Max(0, 1 - cos * cos)) * l1);
            a.rotation = Quaternion.FromToRotation(pm - pa, knee - pa) * a.rotation; m.rotation = Quaternion.FromToRotation(e.position - m.position, pa + d * dist - m.position) * m.rotation;
        }
    }
}
