using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Salem: greets the cat at the start of every level and cheers at the finish. Purely visual, he has no collider.
    /// Blender clips move the body; code on top of them turns the head and eyes to the cat, blinks and mixes the expressions.
    /// </summary>
    public class SalemNpc : MonoBehaviour
    {
        public enum Role { Start, Goal }
        public enum Act { Idle, Wave, WaveBig, Clap, ThumbsUp, Celebrate }
        public Role role { get; private set; } public Act act { get; private set; } public bool Celebrating { get; private set; } public float HeadYaw => yaw; public Transform Head => b["head"];
        public static SalemNpc AtGoal;

        Level level; Transform model; Animation anim; readonly Dictionary<string, Transform> b = new Dictionary<string, Transform>(); readonly List<SkinnedMeshRenderer> faces = new List<SkinnedMeshRenderer>(); readonly List<int[]> shapeIds = new List<int[]>(); Renderer[] all; Material eyes; Vector3 home; float radius;
        static readonly string[] Shapes = { "Blink", "Happy", "Smile", "Open", "BrowUp" }; readonly float[] face = new float[5], want = new float[5], shown = { -1, -1, -1, -1, -1 };
        float age, since, blink, nextBlink = 1.5f, yaw, pitch, yawV, pitchV, bodyYaw, turnT, clapAt, near = 99; int falls; bool turning, seen = true; Vector3 away, awayV; Vector2 dart, dartTo; float nextDart; Vector4 st;
        static readonly int MainST = Shader.PropertyToID("_MainTex_ST");

        public static SalemNpc Create(Level level, SalemSpot s)
        {
            var go = new GameObject("Salem " + s.role); go.transform.SetParent(level.transform, false); go.transform.position = s.position; go.transform.rotation = Quaternion.Euler(0, s.yaw, 0);
            var n = go.AddComponent<SalemNpc>(); n.level = level; n.role = s.role; n.home = s.position; n.radius = s.radius; n.bodyYaw = s.yaw; n.Init(); return n;
        }

        void Init()
        {
            var A = GameAssets.I; model = Instantiate(A.salemModel, transform).transform; model.name = "Salem"; model.localPosition = Vector3.zero;
            foreach (var t in model.GetComponentsInChildren<Transform>(true)) b[t.name] = t;
            var body = A.Textured("salem", A.salemColor, 0.55f, 0.04f, 0.07f); eyes = new Material(A.Textured("salem eyes", A.salemEyes, 0.05f, 0.25f, 0.10f)); all = model.GetComponentsInChildren<Renderer>(true);
            foreach (var r in all)
            {
                r.sharedMaterial = r.name == "Salem_Eyes" ? eyes : body; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; if (r.name == "Salem_Eyes") r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                if (r is SkinnedMeshRenderer s && s.sharedMesh.blendShapeCount > 0) { var ids = new int[Shapes.Length]; for (int k = 0; k < ids.Length; k++) { ids[k] = -1; for (int j = 0; j < s.sharedMesh.blendShapeCount; j++) if (s.sharedMesh.GetBlendShapeName(j).EndsWith(Shapes[k])) ids[k] = j; } faces.Add(s); shapeIds.Add(ids); }
            }
            anim = model.GetComponent<Animation>(); if (anim == null) anim = model.gameObject.AddComponent<Animation>();
            foreach (var c in A.salemClips) { string n = c.name.Contains("|") ? c.name.Substring(c.name.LastIndexOf('|') + 1) : c.name; if (anim.GetClip(n) == null) anim.AddClip(c, n); anim[n].wrapMode = WrapMode.Loop; }
            anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; anim.Play("Idle"); anim["Idle"].time = role == Role.Goal ? 1.3f : 0; st = new Vector4(1, 1, 0, 0);
            if (role == Role.Goal) AtGoal = this; level.GoalReached += OnGoal;
        }
        void OnDestroy() { if (level != null) level.GoalReached -= OnGoal; if (eyes != null) Destroy(eyes); if (AtGoal == this) AtGoal = null; }

        void OnEnable() { if (anim != null) anim.Play(act.ToString()); }
        void OnGoal(Platform p) { if (role == Role.Goal) { Celebrating = true; Do(Act.Celebrate, 0.12f); } }

        void Do(Act a, float fade = 0.28f)
        {
            if (act == a && since > 0) return; act = a; since = 0; anim.CrossFade(a.ToString(), fade); clapAt = 0;
            void F(float happy, float smile, float open, float brow) { want[1] = happy; want[2] = smile; want[3] = open; want[4] = brow; }
            switch (a) { case Act.Wave: F(0, 1, 0.45f, 0.5f); break; case Act.WaveBig: F(0, 0.5f, 1, 0.9f); break; case Act.Clap: F(1, 0.4f, 0.75f, 0.2f); break; case Act.ThumbsUp: F(1, 0.5f, 0.85f, 0.2f); break; case Act.Celebrate: F(1, 0.4f, 1, 0.5f); break; default: F(0, 0.45f, 0, 0); break; }
        }

        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || level == null || level.pogo == null) return; age += dt; since += dt; Vector3 cat = level.pogo.transform.position; Vector3 d = cat - home; near = new Vector2(d.x, d.z).magnitude;
            if (role == Role.Start) StartScript(); else GoalScript();
            // nothing to do for a Salem far behind in the fog
            var c = Camera.main; bool vis = c == null || (c.transform.position - home).sqrMagnitude < 95 * 95; if (vis != seen) { seen = vis; foreach (var r in all) r.enabled = vis; anim.enabled = vis; if (vis) anim.Play(act.ToString()); }
            if (act == Act.Clap) { float len = anim["Clap"].length, t = Mathf.Repeat(anim["Clap"].time / len, 1) * 2; int beat = (int)(t + 0.5f) + (int)(anim["Clap"].time / len) * 2; if (beat != (int)clapAt) { clapAt = beat; GameEvents.RaiseSound("clap", home); } }
        }

        void StartScript()
        {
            if (level.Falls != falls && !level.Falling) { falls = level.Falls; if (level.CheckpointIndex == 0 && near < 14) { Do(Act.ThumbsUp); return; } }
            switch (act)
            {
                case Act.Idle: if (age < 6 ? age > 0.35f : near < 9 && since > 9 && level.Progress <= 1) Do(Act.Wave); break;
                case Act.Wave: if (since > (age < 12 ? 7 : 4) && near < 12 || level.Progress > 3) Do(Act.Idle, 0.45f); break;
                case Act.ThumbsUp: if (since > 3.6f) Do(Act.Idle, 0.45f); break;
            }
        }

        void GoalScript()
        {
            if (Celebrating)
            {
                if (act == Act.Celebrate && since > 2.95f) Do(Act.Clap, 0.2f); else if (act == Act.Clap && since > 2.4f) Do(Act.ThumbsUp, 0.25f); else if (act == Act.ThumbsUp && since > 4.0f) Do(Act.Clap, 0.25f); return;
            }
            bool close = near < 14 || level.Progress >= level.path.Count - 3;
            switch (act)
            {
                case Act.Idle: if (close && since > 0.2f) Do(Act.WaveBig); break;
                case Act.WaveBig: if (!close && near > 18) Do(Act.Idle, 0.4f); else if (since > 6.6f) Do(Act.Clap); break;       // keeps cheering while the cat lines up the last jumps
                case Act.Clap: if (since > 2.4f) Do(close ? Act.WaveBig : Act.Idle); break;
            }
        }

        void LateUpdate()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.05f); if (dt <= 0 || !seen || level == null || level.pogo == null) return; Vector3 cat = level.pogo.transform.position + Vector3.up * 0.95f; var cam = Camera.main; Vector3 look = cat;
            if (Celebrating && cam != null) look = act == Act.ThumbsUp ? cam.transform.position : Vector3.Lerp(cat, cam.transform.position, 0.45f);

            // ---- whole body: turns with small steps once the head can no longer follow, and leaves room if the cat hops onto his island ----
            Vector3 flat = look - transform.position; flat.y = 0; float to = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg, diff = Mathf.DeltaAngle(bodyYaw, to); if (Mathf.Abs(diff) > (Celebrating ? 14 : 48)) turning = true; if (Mathf.Abs(diff) < 6) turning = false;
            if (turning) { bodyYaw += Mathf.Clamp(diff, -1, 1) * Mathf.Min(Mathf.Abs(diff) * 4, 150) * dt; turnT += dt; } else turnT = Mathf.MoveTowards(turnT % 0.3f, 0, dt);
            Vector3 gap = transform.position - level.pogo.transform.position; float gy = Mathf.Abs(gap.y); gap.y = 0; Vector3 step = Vector3.zero; if (gap.magnitude < 0.95f && gy < 1.8f) step = Vector3.ClampMagnitude(away + (gap.sqrMagnitude > 0.001f ? gap.normalized : transform.right) * (0.95f - gap.magnitude), radius - 0.42f); away = Vector3.SmoothDamp(away, step, ref awayV, step == Vector3.zero ? 0.5f : 0.12f, 6, dt); away.y = 0;
            transform.SetPositionAndRotation(home + away + Vector3.up * (Mathf.Abs(Mathf.Sin(turnT * Mathf.PI / 0.3f)) * 0.035f), Quaternion.Euler(0, bodyYaw, 0));

            // ---- head follows the cat, eyes get there first ----
            var head = b["head"]; Vector3 l = transform.InverseTransformDirection(look - head.position - Vector3.up * 0.22f); float ty = Mathf.Clamp(Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg, -64, 64), tp = Mathf.Clamp(-Mathf.Atan2(l.y, new Vector2(l.x, l.z).magnitude) * Mathf.Rad2Deg, -36, 26);
            yaw = Mathf.SmoothDamp(yaw, ty, ref yawV, 0.17f, 400, dt); pitch = Mathf.SmoothDamp(pitch, tp, ref pitchV, 0.19f, 300, dt); Vector3 up = transform.up, right = transform.right;
            Turn(b["chest"], up, yaw * 0.12f); Turn(b["neck"], up, yaw * 0.30f); Turn(b["neck"], right, pitch * 0.35f); Turn(head, up, yaw * 0.58f); Turn(head, right, pitch * 0.65f);
            nextDart -= dt; if (nextDart < 0) { nextDart = Random.Range(0.7f, 2.4f); dartTo = near < 9 ? Vector2.zero : new Vector2(Random.Range(-0.35f, 0.35f), Random.Range(-0.2f, 0.2f)); } dart = Vector2.MoveTowards(dart, dartTo, dt * 5);
            // the model's left is -X seen from the front, so a look towards +yaw slides the iris towards -U
            float gx = Mathf.Clamp((ty - yaw) / 26 + ty / 160 + dart.x, -1, 1), gy2 = Mathf.Clamp((pitch - tp) / 24 - tp / 130 + dart.y, -1, 1); st.z = Mathf.Lerp(st.z, GazeSign * gx * 0.040f, dt * 22); st.w = Mathf.Lerp(st.w, -gy2 * 0.040f, dt * 22); eyes.SetVector(MainST, st);

            // ---- face ----
            nextBlink -= dt; if (nextBlink < 0) { nextBlink = Random.value < 0.18f ? 0.28f : Random.Range(1.8f, 4.6f); blink = 0.17f; } blink = Mathf.Max(0, blink - dt); float open = act == Act.Wave || act == Act.WaveBig ? want[3] * (0.72f + 0.28f * Mathf.Sin(since * 7.3f)) : act == Act.Idle && near < 5 ? 0.12f : want[3];
            for (int i = 1; i < 5; i++) { float w = i == 3 ? open : i == 2 && act == Act.Idle && near < 6 ? 1 : want[i]; face[i] = Mathf.MoveTowards(face[i], w, dt * (i == 1 ? 7 : 5)); }
            face[0] = (blink > 0 ? Mathf.Clamp01(1.35f * (1 - Mathf.Abs(blink - 0.085f) / 0.085f)) : 0) * (1 - face[1]);
            for (int i = 0; i < 5; i++) { if (shown[i] == 0 && face[i] == 0) continue; /* the clips reset the face every frame: keep writing whatever is not neutral */ shown[i] = face[i]; for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) faces[k].SetBlendShapeWeight(shapeIds[k][i], face[i] * 100); }
        }
        /// <summary>Weight (0..1) the renderers really hold (the lowest when several meshes share the shape), for the tests.</summary>
        public float Shown(string shape) { int i = System.Array.IndexOf(Shapes, shape); float w = 1; bool any = false; for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) { any = true; w = Mathf.Min(w, faces[k].GetBlendShapeWeight(shapeIds[k][i]) / 100); } return any ? w : 0; }
        public static float GazeSign = 1;
        static void Turn(Transform t, Vector3 axis, float deg) { t.rotation = Quaternion.AngleAxis(deg, axis) * t.rotation; }
    }
}
