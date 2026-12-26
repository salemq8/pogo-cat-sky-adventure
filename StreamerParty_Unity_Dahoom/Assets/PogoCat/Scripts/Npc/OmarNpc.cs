using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Omar / عمر (NPC_OMAR), Salem's friend: a checkpoint NPC who shares the checkpoints with Dhari and waits with Salem and Dhari at the finish.
    /// Greets the cat with a thumbs-up, celebrates the activation with both thumbs and encourages it after a fall.
    /// Purely visual: no collider, never touches the pogo. He follows the physics body, so every playable character works.
    /// </summary>
    public class OmarNpc : MonoBehaviour
    {
        public const string Id = "NPC_OMAR", NameKey = "npc_omar";
        public enum Act { Idle, IdlePocket, ThumbsUp, Encourage, Double, Cheer }

        [Header("Filled by the editor tool")] public AnimationClip[] clips; public Material bodyMaterial, eyesMaterial;

        public Act act { get; private set; } public int Index => spot.index; public bool AtGoal => spot.goal; public bool Activated { get; private set; } public float HeadYaw => yaw; public float Near => near; public Transform Head => b["head"]; public bool Tracking { get; private set; } public int Greetings { get; private set; } public int Celebrations { get; private set; } public int Encouragements { get; private set; } public bool Light => light; public bool TagShown => label != null && label.alpha > 0.5f;

        Level level; OmarSpot spot; Animation anim; readonly Dictionary<string, Transform> b = new Dictionary<string, Transform>(); readonly List<SkinnedMeshRenderer> faces = new List<SkinnedMeshRenderer>(); readonly List<int[]> shapeIds = new List<int[]>(); Renderer body, headMesh, eyeMesh, farMesh; Material eyes; Vector3 home; TextMeshPro label; bool labelAr;
        static readonly string[] Shapes = { "Blink", "Happy", "Smile", "Open", "BrowUp" }; readonly float[] face = new float[5], want = new float[5], shown = { -1, -1, -1, -1, -1 };
        float since, blink, nextBlink, yaw, pitch, yawV, pitchV, bodyYaw, turnT, near = 99, nextIdle, greetReady, cheerAt = -1, encourageAt = -1, nextGlance, nextDart, clock; bool turning, seen = true, light, greeted; Vector3 away, awayV; Vector2 dart, dartTo, glance; Vector4 st = new Vector4(1, 1, 0, 0);
        static readonly int MainST = Shader.PropertyToID("_MainTex_ST"); const float SeeFar = 70, LightFrom = 48;

        public static OmarNpc Create(Level level, OmarSpot s)
        {
            var go = Instantiate(GameAssets.I.omarPrefab, s.position, Quaternion.Euler(0, s.yaw, 0), level.transform); go.name = Id + " " + s.index; var n = go.GetComponent<OmarNpc>(); n.level = level; n.spot = s; n.home = s.position; n.bodyYaw = s.yaw; n.Init(); return n;
        }

        void Init()
        {
            foreach (var t in GetComponentsInChildren<Transform>(true)) b[t.name] = t; eyes = new Material(eyesMaterial);
            foreach (var r in GetComponentsInChildren<Renderer>(true))
            {
                bool eye = r.name == "Omar_Eyes"; r.sharedMaterial = eye ? eyes : bodyMaterial; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; if (eye) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; eyeMesh = r; } else if (r.name == "Omar_Head") headMesh = r; else if (r.name == "Omar_Far") farMesh = r; else body = r;
                if (r is SkinnedMeshRenderer s && s.sharedMesh.blendShapeCount > 0) { var ids = new int[Shapes.Length]; for (int k = 0; k < ids.Length; k++) { ids[k] = -1; for (int j = 0; j < s.sharedMesh.blendShapeCount; j++) if (s.sharedMesh.GetBlendShapeName(j).EndsWith(Shapes[k])) ids[k] = j; } faces.Add(s); shapeIds.Add(ids); }
            }
            anim = GetComponentInChildren<Animation>(); if (anim == null) anim = b["Omar"].gameObject.AddComponent<Animation>();
            foreach (var c in clips) { string n = c.name.Contains("|") ? c.name.Substring(c.name.LastIndexOf('|') + 1) : c.name; if (anim.GetClip(n) == null) anim.AddClip(c, n); anim[n].wrapMode = n == "Cheer" ? WrapMode.ClampForever : WrapMode.Loop; }
            // each Omar breathes, blinks and shifts his weight at his own time
            var rnd = new System.Random(level.def.number * 57 + spot.index); float R(float x, float y) => x + (float)rnd.NextDouble() * (y - x);
            anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; act = rnd.Next(2) == 0 ? Act.Idle : Act.IdlePocket; anim.Play(act.ToString()); anim[act.ToString()].time = R(0, 3.5f); nextIdle = R(4, 9); nextBlink = R(0.4f, 3); Mood(act); SetLight(false);
            level.CheckpointReached += OnCheckpoint; level.GoalReached += OnGoal; level.Respawned += OnRespawn; Activated = level.CheckpointIndex >= spot.index;
        }
        void OnDestroy() { if (level != null) { level.CheckpointReached -= OnCheckpoint; level.GoalReached -= OnGoal; level.Respawned -= OnRespawn; } if (eyes != null) Destroy(eyes); }
        void OnEnable() { if (anim != null) anim.Play(act.ToString()); }

        // ------------------------------------------------------------------------------------------------ checkpoint events
        void OnCheckpoint(Platform p) { if (p != spot.platform || Activated) return; Activated = true; Celebrations++; encourageAt = -1; Do(Act.Cheer, 0.12f); cheerAt = 0.38f; greetReady = clock + 14; }
        /// <summary>The cat made it: he celebrates with Salem and Dhari for as long as the result is on screen.</summary>
        void OnGoal(Platform p) { if (!spot.goal) return; Activated = true; Celebrations++; Do(Act.Cheer, 0.12f); cheerAt = 0.38f; }
        void OnRespawn() { if (level.CheckpointIndex != spot.index) return; if (act == Act.Encourage && since < 2.4f) return; encourageAt = clock + 0.30f; }     // starts as the picture fades back in

        void Do(Act a, float fade = 0.30f) { if (act == a) return; act = a; since = 0; anim[a.ToString()].time = 0; anim.CrossFade(a.ToString(), fade); Mood(a); }
        void Mood(Act a)
        {
            void F(float happy, float smile, float open, float brow) { want[1] = happy; want[2] = smile; want[3] = open; want[4] = brow; }
            switch (a) { case Act.ThumbsUp: F(0, 1, 0.12f, 0.45f); break; case Act.Encourage: F(0, 1, 0.30f, 0.75f); break; case Act.Cheer: F(1, 0.6f, 0.85f, 0.8f); break; case Act.Double: F(1, 0.9f, 0.45f, 0.4f); break; default: F(0, 0.25f, 0, 0); break; }
        }
        void Rest() { Do(Random.value < 0.55f ? Act.IdlePocket : Act.Idle, 0.5f); nextIdle = clock + Random.Range(6f, 11f); }

        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || level == null || level.pogo == null) return; clock += dt; since += dt; Vector3 d = level.pogo.transform.position - home; near = Mathf.Abs(d.y) > 9 ? 99 : new Vector2(d.x, d.z).magnitude;
            Behave();
            if (cheerAt >= 0 && (cheerAt -= dt) < 0) { Vector3 p = (b["hand.L"].position + b["hand.R"].position) * 0.5f; Fx.Burst(Fx.Kind.Gold, p + Vector3.up * 0.15f, 30); GameEvents.RaiseSound("omar_cheer", home + Vector3.up); }
            // far in the fog: nothing to draw or animate. Middle distance: light mesh.
            var c = Camera.main; float dist = c == null ? 0 : (c.transform.position - home).magnitude; Vector3 lens = c == null ? Vector3.one * 9 : c.transform.position - transform.position; bool vis = dist < SeeFar && (lens - Vector3.up * Mathf.Clamp(lens.y, 0, 1.8f)).magnitude > 1.3f /* never in the lens, not from above either */; if (vis != seen) { seen = vis; anim.enabled = vis; if (!vis && label != null) { label.alpha = 0; label.enabled = false; } if (vis) anim.Play(act.ToString()); SetLight(light); } if (light ? dist < LightFrom - 1 : dist > LightFrom + 1) SetLight(!light);
        }
        void SetLight(bool on) { light = on; body.enabled = headMesh.enabled = seen && !on; farMesh.enabled = seen && on; eyeMesh.enabled = seen; }

        /// <summary>Is he on the player's screen? A greeting nobody can see is not spent.</summary>
        bool InView() { var c = Camera.main; if (c == null) return true; Vector3 v = c.WorldToViewportPoint(home + Vector3.up * 1.3f); return v.z > 0 && v.x > 0.04f && v.x < 0.96f && v.y > 0.04f && v.y < 0.96f; }

        void Behave()
        {
            if (encourageAt >= 0 && clock >= encourageAt) { encourageAt = -1; Encouragements++; Do(Act.Encourage, 0.18f); greetReady = clock + 9; return; }
            switch (act)
            {
                case Act.Cheer: if (since > 0.98f) Do(Act.Double, 0.10f); return;
                case Act.Double: if (spot.goal && level.Finished) { if (since > 3.6f) Do(Act.Cheer, 0.2f); return; } if (since > 3.1f || near > 19 && since > 1.2f) Rest(); return;
                case Act.Encourage: if (since > 3.9f || near > 17) Rest(); return;
                case Act.ThumbsUp: if (since > 3.8f || near > 17) Rest(); return;
            }
            // greeting: once when the cat comes in, again only after a good pause
            bool coming = !Activated && (near < 13 || near < 18 && level.Progress >= spot.index - 1 && !level.Falling); if (near > 24 && clock > greetReady) greeted = false;
            if (!level.Falling && !level.Finished && clock > greetReady && (Activated || Greetings < 3) && InView() && (coming && !greeted || near < (Activated ? 5.5f : 9f) && since > 3)) { greeted = true; greetReady = clock + (Activated ? 18 : 14); Greetings++; Do(Act.ThumbsUp, 0.28f); return; }
            if (clock > nextIdle) { nextIdle = clock + Random.Range(6f, 11f); Do(act == Act.Idle ? Act.IdlePocket : Act.Idle, 0.6f); }
        }

        void LateUpdate()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.05f); if (dt <= 0 || !seen || level == null || level.pogo == null) return; Tracking = near < 18 || act >= Act.ThumbsUp; var cam = Camera.main;
            // nobody around: he looks about by himself
            nextGlance -= dt; if (nextGlance < 0) { nextGlance = Random.Range(1.6f, 4.2f); glance = Random.value < 0.35f ? Vector2.zero : new Vector2(Random.Range(-38f, 38f), Random.Range(-9f, 7f)); }
            Vector3 look = Tracking ? level.pogo.transform.position + Vector3.up * 0.95f : transform.position + Vector3.up * 1.4f + Quaternion.Euler(glance.y, spot.yaw + glance.x, 0) * Vector3.forward * 6; if (act == Act.Double && cam != null) look = Vector3.Lerp(look, cam.transform.position, 0.45f);

            // ---- body: small steps once the head can no longer follow; makes room if the cat hops onto his island ----
            Vector3 flat = look - transform.position; flat.y = 0; float to = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg, diff = Mathf.DeltaAngle(bodyYaw, to); if (Mathf.Abs(diff) > (act >= Act.ThumbsUp ? 22 : 46)) turning = true; if (Mathf.Abs(diff) < 7) turning = false;
            if (turning) { bodyYaw += Mathf.Clamp(diff, -1, 1) * Mathf.Min(Mathf.Abs(diff) * 4, 160) * dt; turnT += dt; } else turnT = Mathf.MoveTowards(turnT % 0.3f, 0, dt);
            Vector3 gap = transform.position - level.pogo.transform.position; float gy = Mathf.Abs(gap.y); gap.y = 0; Vector3 step = Vector3.zero; if (gap.magnitude < 0.95f && gy < 1.8f) step = Vector3.ClampMagnitude(away + (gap.sqrMagnitude > 0.001f ? gap.normalized : transform.right) * (0.95f - gap.magnitude), spot.radius - 0.42f); away = Vector3.SmoothDamp(away, step, ref awayV, step == Vector3.zero ? 0.5f : 0.12f, 6, dt); away.y = 0;
            transform.SetPositionAndRotation(home + away + Vector3.up * (Mathf.Abs(Mathf.Sin(turnT * Mathf.PI / 0.3f)) * 0.035f), Quaternion.Euler(0, bodyYaw, 0));

            // ---- head follows within natural limits, eyes get there first ----
            var head = b["head"]; Vector3 l = transform.InverseTransformDirection(look - head.position - Vector3.up * 0.22f); float ty = Mathf.Clamp(Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg, -60, 60), tp = Mathf.Clamp(-Mathf.Atan2(l.y, new Vector2(l.x, l.z).magnitude) * Mathf.Rad2Deg, -34, 24); float ease = Tracking ? 0.17f : 0.42f;
            yaw = Mathf.SmoothDamp(yaw, ty, ref yawV, ease, 380, dt); pitch = Mathf.SmoothDamp(pitch, tp, ref pitchV, ease, 280, dt); Vector3 up = transform.up, right = transform.right;
            Turn(b["chest"], up, yaw * 0.12f); Turn(b["neck"], up, yaw * 0.30f); Turn(b["neck"], right, pitch * 0.35f); Turn(head, up, yaw * 0.58f); Turn(head, right, pitch * 0.65f);
            Tag(cam, dt); if (light && act < Act.ThumbsUp) return;
            nextDart -= dt; if (nextDart < 0) { nextDart = Random.Range(0.7f, 2.4f); dartTo = near < 9 ? Vector2.zero : new Vector2(Random.Range(-0.35f, 0.35f), Random.Range(-0.2f, 0.2f)); } dart = Vector2.MoveTowards(dart, dartTo, dt * 5);
            float gx = Mathf.Clamp((ty - yaw) / 26 + ty / 160 + dart.x, -1, 1), g2 = Mathf.Clamp((pitch - tp) / 24 - tp / 130 + dart.y, -1, 1); st.z = Mathf.Lerp(st.z, SalemNpc.GazeSign * gx * 0.034f, dt * 22); st.w = Mathf.Lerp(st.w, -g2 * 0.034f, dt * 22); eyes.SetVector(MainST, st);

            // ---- face ----
            nextBlink -= dt; if (nextBlink < 0) { nextBlink = Random.value < 0.18f ? 0.28f : Random.Range(1.8f, 4.8f); blink = 0.17f; } blink = Mathf.Max(0, blink - dt);
            for (int i = 1; i < 5; i++) { float w = i == 2 && act < Act.ThumbsUp && near < 9 ? 0.85f : want[i]; face[i] = Mathf.MoveTowards(face[i], w, dt * (i == 1 ? 7 : 4.5f)); }
            face[0] = (blink > 0 ? Mathf.Clamp01(1.35f * (1 - Mathf.Abs(blink - 0.085f) / 0.085f)) : 0) * (1 - face[1]);
            for (int i = 0; i < 5; i++) { if (shown[i] == 0 && face[i] == 0) continue; shown[i] = face[i]; for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) faces[k].SetBlendShapeWeight(shapeIds[k][i], face[i] * 100); }
        }

        /// <summary>His name, in the language of the game, over his head while the cat is close.</summary>
        void Tag(Camera cam, float dt)
        {
            bool on = near < 8.5f && !level.Finished && !level.Falling; if (label == null && !on) return;
            if (label == null) { var go = new GameObject("Name"); go.transform.SetParent(transform, false); label = go.AddComponent<TextMeshPro>(); label.font = GameAssets.I.displayFont; label.fontSize = 2.6f; label.alignment = TextAlignmentOptions.Center; label.rectTransform.sizeDelta = new Vector2(3, 0.6f); label.color = Color.white; label.alpha = 0; var m = label.fontMaterial; m.EnableKeyword("OUTLINE_ON"); m.SetColor("_OutlineColor", new Color(0.24f, 0.15f, 0.12f)); m.SetFloat("_OutlineWidth", 0.24f); m.SetFloat("_FaceDilate", 0.18f); label.UpdateMeshPadding(); label.renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; labelAr = !Loc.Ar; }
            if (labelAr != Loc.Ar) { labelAr = Loc.Ar; label.text = Loc.T(NameKey); }
            label.alpha = Mathf.MoveTowards(label.alpha, on ? 1 : 0, dt * 3); label.enabled = label.alpha > 0.01f; if (label.enabled && cam != null) label.transform.SetPositionAndRotation(transform.position + Vector3.up * 2.12f, cam.transform.rotation);
        }

        /// <summary>Weight (0..1) the renderers really hold, for the tests.</summary>
        public float Shown(string shape) { int i = System.Array.IndexOf(Shapes, shape); float w = 1; bool any = false; for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) { any = true; w = Mathf.Min(w, faces[k].GetBlendShapeWeight(shapeIds[k][i]) / 100); } return any ? w : 0; }
        /// <summary>How upright the thumb of one hand is (1 = straight up), for the tests.</summary>
        public float ThumbUp(string side) { Vector3 d = b["thumb2" + side].position - b["thumb1" + side].position; return d.normalized.y; }
        static void Turn(Transform t, Vector3 axis, float deg) { t.rotation = Quaternion.AngleAxis(deg, axis) * t.rotation; }
    }
}
