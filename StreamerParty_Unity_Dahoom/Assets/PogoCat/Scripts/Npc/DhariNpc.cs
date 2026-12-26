using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Dhari / ضاري (NPC_DHARI), friend of Salem and Omar: the confident spectator. He shares the checkpoints with Omar, watches the hardest jumps and celebrates with both at the finish.
    /// Arms crossed until the cat makes the jump (both fists up, then a short applause) or misses it (shock, then a hand on the forehead).
    /// Purely visual: no collider, never touches the pogo. He follows the physics body, so every playable character works.
    /// </summary>
    public class DhariNpc : MonoBehaviour
    {
        public const string Id = "NPC_DHARI", NameKey = "npc_dhari";
        public enum Act { Idle, Tap, Nod, Cheer, Clap, Oops, Palm }

        [Header("Filled by the editor tool")] public AnimationClip[] clips; public Material bodyMaterial, eyesMaterial;

        public Act act { get; private set; } public DhariSpot Spot => spot; public int Index => spot.index; public bool AtGoal => spot.kind == DhariSpot.Kind.Goal; public float HeadYaw => yaw; public float Near => near; public Transform Head => b["head"]; public bool Tracking { get; private set; } public bool Light => light; public bool TagShown => label != null && label.alpha > 0.5f;
        public int Nods { get; private set; } public int Cheers { get; private set; } public int Shocks { get; private set; }

        Level level; DhariSpot spot; Animation anim; readonly Dictionary<string, Transform> b = new Dictionary<string, Transform>(); readonly List<SkinnedMeshRenderer> faces = new List<SkinnedMeshRenderer>(); readonly List<int[]> shapeIds = new List<int[]>(); Renderer body, headMesh, eyeMesh, farMesh; Material eyes; Vector3 home; TextMeshPro label; bool labelAr;
        static readonly string[] Shapes = { "Blink", "Happy", "Smile", "Open", "BrowUp", "Wide" }; readonly float[] face = new float[6], want = new float[6], shown = { -1, -1, -1, -1, -1, -1 };
        float since, blink, nextBlink, yaw, pitch, yawV, pitchV, bodyYaw, turnT, near = 99, nextIdle, nodReady, cheerReady, burstAt = -1, calmAt = -1, nodAt = -1, nextGlance, nextDart, clock, follow = 1, lowest; int clapBeat, party; bool turning, seen = true, light, nodded; Vector3 away, awayV; Vector2 dart, dartTo, glance; Vector4 st = new Vector4(1, 1, 0, 0);
        static readonly int MainST = Shader.PropertyToID("_MainTex_ST"); const float SeeFar = 70, LightFrom = 48;

        public static DhariNpc Create(Level level, DhariSpot s)
        {
            var go = Instantiate(GameAssets.I.dhariPrefab, s.position, Quaternion.Euler(0, s.yaw, 0), level.transform); go.name = Id + " " + s.index; var n = go.GetComponent<DhariNpc>(); n.level = level; n.spot = s; n.home = s.position; n.bodyYaw = s.yaw; n.Init(); return n;
        }

        void Init()
        {
            foreach (var t in GetComponentsInChildren<Transform>(true)) b[t.name] = t; eyes = new Material(eyesMaterial);
            foreach (var r in GetComponentsInChildren<Renderer>(true))
            {
                bool eye = r.name == "Dhari_Eyes"; r.sharedMaterial = eye ? eyes : bodyMaterial; r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; if (eye) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; eyeMesh = r; } else if (r.name == "Dhari_Head") headMesh = r; else if (r.name == "Dhari_Far") farMesh = r; else body = r;
                if (r is SkinnedMeshRenderer s && s.sharedMesh.blendShapeCount > 0) { var ids = new int[Shapes.Length]; for (int k = 0; k < ids.Length; k++) { ids[k] = -1; for (int j = 0; j < s.sharedMesh.blendShapeCount; j++) if (s.sharedMesh.GetBlendShapeName(j).EndsWith(Shapes[k])) ids[k] = j; } faces.Add(s); shapeIds.Add(ids); }
            }
            anim = GetComponentInChildren<Animation>(); if (anim == null) anim = b["Dhari"].gameObject.AddComponent<Animation>();
            foreach (var c in clips) { string n = c.name.Contains("|") ? c.name.Substring(c.name.LastIndexOf('|') + 1) : c.name; if (anim.GetClip(n) == null) anim.AddClip(c, n); anim[n].wrapMode = n == "Nod" || n == "Cheer" || n == "Oops" ? WrapMode.ClampForever : WrapMode.Loop; }
            // each Dhari breathes and blinks at his own time
            var rnd = new System.Random(level.def.number * 71 + spot.index); float R(float x, float y) => x + (float)rnd.NextDouble() * (y - x);
            anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; act = Act.Idle; anim.Play("Idle"); anim["Idle"].time = R(0, 3.5f); nextIdle = R(5, 10); nextBlink = R(0.4f, 3); Mood(act); SetLight(false);
            lowest = Mathf.Min(level.path[spot.index - 1].transform.position.y, spot.platform.transform.position.y) - 0.45f - (spot.platform.motion != null ? Mathf.Abs(spot.platform.motion.slide.y) : 0);
            level.GoalReached += OnGoal; level.Advanced += OnAdvanced; level.Fell += OnFell; level.Respawned += OnRespawn;
        }
        void OnDestroy() { if (level != null) { level.GoalReached -= OnGoal; level.Advanced -= OnAdvanced; level.Fell -= OnFell; level.Respawned -= OnRespawn; } if (eyes != null) Destroy(eyes); }
        void OnEnable() { if (anim != null) anim.Play(act.ToString()); }

        // ------------------------------------------------------------------------------------------------ what happens on the road
        /// <summary>The cat landed further along the road than before: past his jump means it made it.</summary>
        void OnAdvanced(int from, int to)
        {
            if (AtGoal || from >= spot.index || to < spot.index || to > spot.index + 1 || clock < cheerReady || act == Act.Cheer || act == Act.Clap) return;
            cheerReady = clock + 8; nodReady = clock + 14; Cheers++; calmAt = -1; Do(Act.Cheer, 0.10f); burstAt = 0.36f;
        }
        /// <summary>The cat made it: he celebrates with Salem and Omar for as long as the result is on screen.</summary>
        void OnGoal(Platform p) { if (!AtGoal) return; Cheers++; calmAt = -1; Do(Act.Cheer, 0.10f); burstAt = 0.36f; }
        void OnFell() { if (near < 20) Shock(); }
        void OnRespawn() { if (act == Act.Oops || act == Act.Palm) calmAt = clock + 1.3f; nodded = false; if (spot.kind == DhariSpot.Kind.Checkpoint && level.CheckpointIndex == spot.index) nodAt = clock + 1.9f; }     // still shaking his head as the picture fades back in, then calm again
        void Shock() { if (act == Act.Oops || act == Act.Palm) return; Shocks++; burstAt = calmAt = -1; Do(Act.Oops, 0.08f); GameEvents.RaiseSound("dhari_oops", home + Vector3.up); }

        void Do(Act a, float fade = 0.30f) { if (act == a) return; act = a; since = 0; clapBeat = 0; anim[a.ToString()].time = 0; anim.CrossFade(a.ToString(), fade); Mood(a); }
        void Mood(Act a)
        {
            void F(float lid, float happy, float smile, float open, float brow, float wide) { want[0] = lid; want[1] = happy; want[2] = smile; want[3] = open; want[4] = brow; want[5] = wide; }
            switch (a) { case Act.Nod: F(0, 0, 0.9f, 0, 0.45f, 0); break; case Act.Cheer: F(0, 1, 0.5f, 0.9f, 0.7f, 0); break; case Act.Clap: F(0, 1, 1, 0.35f, 0.35f, 0); break; case Act.Oops: F(0, 0, 0, 0, 0.3f, 1); break; case Act.Palm: F(0.55f, 0, 0.25f, 0, 0, 0); break; default: F(0, 0, 0.45f, 0, 0, 0); break; }
        }
        void Rest(float fade = 0.45f) { Do(Act.Idle, fade); nextIdle = clock + Random.Range(6f, 11f); }

        void Update()
        {
            float dt = Time.deltaTime; if (dt <= 0 || level == null || level.pogo == null) return; clock += dt; since += dt; Vector3 cat = level.pogo.transform.position, d = cat - home; near = Mathf.Abs(d.y) > 12 ? 99 : new Vector2(d.x, d.z).magnitude;
            Behave(cat);
            if (burstAt >= 0 && (burstAt -= dt) < 0) { Vector3 p = (b["hand.L"].position + b["hand.R"].position) * 0.5f; Fx.Burst(Fx.Kind.Gold, p + Vector3.up * 0.75f, 16); GameEvents.RaiseSound("dhari_cheer", home + Vector3.up); }
            if (act == Act.Clap) { int beat = (int)(anim["Clap"].time / anim["Clap"].length + 0.5f); if (beat != clapBeat) { clapBeat = beat; if (party < 2) GameEvents.RaiseSound("clap", home + Vector3.up); } }
            // far in the fog: nothing to draw or animate. Middle distance: light mesh.
            var c = Camera.main; float dist = c == null ? 0 : (c.transform.position - home).magnitude; Vector3 lens = c == null ? Vector3.one * 9 : c.transform.position - transform.position; bool vis = dist < SeeFar && (lens - Vector3.up * Mathf.Clamp(lens.y, 0, 1.8f)).magnitude > 1.3f /* never in the lens, not from above either */; if (vis != seen) { seen = vis; anim.enabled = vis; if (!vis && label != null) { label.alpha = 0; label.enabled = false; } if (vis) anim.Play(act.ToString()); SetLight(light); } if (light ? dist < LightFrom - 1 : dist > LightFrom + 1) SetLight(!light);
        }
        void SetLight(bool on) { light = on; body.enabled = headMesh.enabled = seen && !on; farMesh.enabled = seen && on; eyeMesh.enabled = seen; }

        /// <summary>Is he on the player's screen? A nod nobody can see is not spent.</summary>
        bool InView() { var c = Camera.main; if (c == null) return true; Vector3 v = c.WorldToViewportPoint(home + Vector3.up * 1.3f); return v.z > 0 && v.x > 0.04f && v.x < 0.96f && v.y > 0.04f && v.y < 0.96f; }

        void Behave(Vector3 cat)
        {
            if (calmAt >= 0 && clock >= calmAt) { calmAt = -1; Rest(0.4f); return; }
            // he sees the miss before the game does: below both platforms, still dropping, nothing underneath
            bool mine = level.Progress >= spot.index - 1 && level.Progress <= spot.index; if (mine && !level.Finished && near < 14 && !level.pogo.InStance && level.pogo.Body.linearVelocity.y < -2 && cat.y < (level.pogo.HasLanding ? lowest - 1.4f : lowest)) Shock();
            if (nodAt >= 0 && clock >= nodAt) { nodAt = -1; if (act <= Act.Tap) { Nods++; nodReady = clock + 6; Do(Act.Nod, 0.22f); return; } }      // try again, you can do it
            switch (act)
            {
                case Act.Cheer: if (since > 1.36f) Do(Act.Clap, 0.14f); return;
                case Act.Clap: if (AtGoal && level.Finished) { if (since > 3.4f) { party++; Do(Act.Cheer, 0.16f); } return; } if (since > 2.0f || near > 20) Rest(); return;
                case Act.Oops: if (since > 1.10f) Do(Act.Palm, 0.12f); return;
                case Act.Palm: if (!level.Falling && calmAt < 0 && since > 2.5f) Rest(); return;       // the cat was saved by a gust or a spring
                case Act.Nod: if (since > 1.15f) Rest(0.35f); return;
            }
            // the cat comes up to the jump: one small nod, again only after a good pause
            if (near > 24) nodded = false; bool coming = level.Progress < spot.index && (near < 9 || near < (AtGoal ? 17 : 14) && level.Progress >= spot.index - 2);
            if (coming && !level.Falling && !level.Finished && clock > nodReady && (!nodded || since > 9 && near < 7) && InView()) { nodded = true; nodReady = clock + 6; Nods++; Do(Act.Nod, 0.22f); return; }
            if (clock > nextIdle) { nextIdle = clock + (act == Act.Idle ? 4f : Random.Range(7f, 12f)); Do(act == Act.Idle ? Act.Tap : Act.Idle, 0.5f); }
        }

        void LateUpdate()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.05f); if (dt <= 0 || !seen || level == null || level.pogo == null) return; Tracking = near < 19 || act >= Act.Nod; var cam = Camera.main;
            // nobody around: he looks about by himself
            nextGlance -= dt; if (nextGlance < 0) { nextGlance = Random.Range(1.6f, 4.2f); glance = Random.value < 0.35f ? Vector2.zero : new Vector2(Random.Range(-36f, 36f), Random.Range(-9f, 6f)); }
            Vector3 look = Tracking ? level.pogo.transform.position + Vector3.up * 0.95f : transform.position + Vector3.up * 1.4f + Quaternion.Euler(glance.y, spot.yaw + glance.x, 0) * Vector3.forward * 6; if (act == Act.Clap && cam != null) look = Vector3.Lerp(look, cam.transform.position, 0.35f);

            // ---- body: small steps once the head can no longer follow; makes room if the cat hops onto his island ----
            Vector3 flat = look - transform.position; flat.y = 0; float to = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg, diff = Mathf.DeltaAngle(bodyYaw, to); if (Mathf.Abs(diff) > (act >= Act.Nod ? 20 : 44)) turning = true; if (Mathf.Abs(diff) < 7) turning = false;
            if (turning && act != Act.Palm) { bodyYaw += Mathf.Clamp(diff, -1, 1) * Mathf.Min(Mathf.Abs(diff) * 4, 160) * dt; turnT += dt; } else turnT = Mathf.MoveTowards(turnT % 0.3f, 0, dt);
            Vector3 gap = transform.position - level.pogo.transform.position; float gy = Mathf.Abs(gap.y); gap.y = 0; Vector3 step = Vector3.zero; if (gap.magnitude < 0.95f && gy < 1.8f) step = Vector3.ClampMagnitude(away + (gap.sqrMagnitude > 0.001f ? gap.normalized : transform.right) * (0.95f - gap.magnitude), spot.radius - 0.42f); away = Vector3.SmoothDamp(away, step, ref awayV, step == Vector3.zero ? 0.5f : 0.12f, 6, dt); away.y = 0;
            transform.SetPositionAndRotation(home + away + Vector3.up * (Mathf.Abs(Mathf.Sin(turnT * Mathf.PI / 0.3f)) * 0.03f), Quaternion.Euler(0, bodyYaw, 0));

            // ---- head follows within natural limits, eyes get there first; with a hand on his forehead the head stays put ----
            follow = Mathf.MoveTowards(follow, act == Act.Palm || act == Act.Oops && since > 0.40f ? 0 : 1, dt * 3.2f); var head = b["head"]; Vector3 l = transform.InverseTransformDirection(look - head.position - Vector3.up * 0.22f); float ty = Mathf.Clamp(Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg, -58, 58), tp = Mathf.Clamp(-Mathf.Atan2(l.y, new Vector2(l.x, l.z).magnitude) * Mathf.Rad2Deg, -34, 15); float ease = act == Act.Oops ? 0.10f : Tracking ? 0.17f : 0.42f;
            yaw = Mathf.SmoothDamp(yaw, ty * follow, ref yawV, ease, 380, dt); pitch = Mathf.SmoothDamp(pitch, tp * follow, ref pitchV, ease, 280, dt); Vector3 up = transform.up, right = transform.right;
            Turn(b["chest"], up, yaw * 0.12f); Turn(b["neck"], up, yaw * 0.30f); Turn(b["neck"], right, pitch * 0.35f); Turn(head, up, yaw * 0.58f); Turn(head, right, pitch * 0.65f);
            Tag(cam, dt); if (light && act < Act.Nod) return;
            nextDart -= dt; if (nextDart < 0) { nextDart = Random.Range(0.7f, 2.4f); dartTo = near < 9 ? Vector2.zero : new Vector2(Random.Range(-0.35f, 0.35f), Random.Range(-0.2f, 0.2f)); } dart = Vector2.MoveTowards(dart, dartTo, dt * 5);
            float gx = Mathf.Clamp((ty - yaw) / 26 + ty / 160 + dart.x, -1, 1), g2 = Mathf.Clamp((pitch - tp) / 24 - tp / 130 + dart.y, -1, 1); st.z = Mathf.Lerp(st.z, SalemNpc.GazeSign * gx * 0.034f, dt * 22); st.w = Mathf.Lerp(st.w, -g2 * 0.034f, dt * 22); eyes.SetVector(MainST, st);

            // ---- face ----
            nextBlink -= dt; if (nextBlink < 0) { nextBlink = Random.value < 0.18f ? 0.28f : Random.Range(1.8f, 4.8f); if (act != Act.Oops) blink = 0.17f; } blink = Mathf.Max(0, blink - dt); float lid = 0;
            for (int i = 0; i < 6; i++) { float w = i == 2 && act < Act.Nod && near < 9 ? 0.85f : want[i]; if (i == 0) { lid = Mathf.MoveTowards(lidNow, w, dt * 4); lidNow = lid; continue; } face[i] = Mathf.MoveTowards(face[i], w, dt * (i == 5 ? w > 0 ? 9 : 4 : i == 1 ? 7 : 4.5f)); }
            face[0] = Mathf.Max(lid, blink > 0 ? Mathf.Clamp01(1.35f * (1 - Mathf.Abs(blink - 0.085f) / 0.085f)) : 0) * (1 - face[1]) * (1 - face[5]);
            for (int i = 0; i < 6; i++) { if (shown[i] == 0 && face[i] == 0) continue; shown[i] = face[i]; /* every frame: the clips write zeros into them */ for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) faces[k].SetBlendShapeWeight(shapeIds[k][i], face[i] * 100); }
        }
        float lidNow;

        /// <summary>His name, in the language of the game, over his head while the cat is close.</summary>
        void Tag(Camera cam, float dt)
        {
            bool on = near < 8.5f && !level.Finished && !level.Falling; if (label == null && !on) return;
            if (label == null) { var go = new GameObject("Name"); go.transform.SetParent(transform, false); label = go.AddComponent<TextMeshPro>(); label.font = GameAssets.I.displayFont; label.fontSize = 2.6f; label.alignment = TextAlignmentOptions.Center; label.rectTransform.sizeDelta = new Vector2(3, 0.6f); label.color = Color.white; label.alpha = 0; var m = label.fontMaterial; m.EnableKeyword("OUTLINE_ON"); m.SetColor("_OutlineColor", new Color(0.24f, 0.15f, 0.12f)); m.SetFloat("_OutlineWidth", 0.24f); m.SetFloat("_FaceDilate", 0.18f); label.UpdateMeshPadding(); label.renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; labelAr = !Loc.Ar; }
            if (labelAr != Loc.Ar) { labelAr = Loc.Ar; label.text = Loc.T(NameKey); }
            label.alpha = Mathf.MoveTowards(label.alpha, on ? 1 : 0, dt * 3); label.enabled = label.alpha > 0.01f; if (label.enabled && cam != null) label.transform.SetPositionAndRotation(transform.position + Vector3.up * 2.16f, cam.transform.rotation);
        }

        /// <summary>Weight (0..1) the renderers really hold, for the tests.</summary>
        public float Shown(string shape) { int i = System.Array.IndexOf(Shapes, shape); float w = 1; bool any = false; for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) { any = true; w = Mathf.Min(w, faces[k].GetBlendShapeWeight(shapeIds[k][i]) / 100); } return any ? w : 0; }
        /// <summary>A bone in his own space (metres), for the tests.</summary>
        public Vector3 Bone(string n) => transform.InverseTransformPoint(b[n].position);
        static void Turn(Transform t, Vector3 axis, float deg) { t.rotation = Quaternion.AngleAxis(deg, axis) * t.rotation; }
    }
}
