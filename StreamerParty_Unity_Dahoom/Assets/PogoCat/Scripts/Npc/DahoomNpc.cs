using System.Collections.Generic;
using TMPro;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Dahoom / دحوم (NPC_DAHOOM), the friendly one with the flower wreath. He waits with his hands behind his back. When the active cat comes up he leans over, smiles,
    /// brings a single yellow flower out from behind his back with the right hand and offers it with a wink; when the cat moves on, the flower goes back and he is calm again.
    /// Once per approach, purely visual: no collider, no item, no pause. He follows the physics body, so every playable character works.
    /// The prefab also works outside a level: drop it anywhere and give it a target.
    /// </summary>
    public class DahoomNpc : MonoBehaviour
    {
        public const string Id = "NPC_DAHOOM", NameKey = "npc_dahoom";
        public enum Act { Idle, Rock, Lean, Laugh, Offer, Hold, Back }

        [Header("Filled by the editor tool")] public AnimationClip[] clips; public Material bodyMaterial, headMaterial, eyesMaterial, colorMaterial;
        [Header("Only outside a level: whom he greets")] public Transform target;
        [Tooltip("He offers the flower when the cat is this near (metres, seen from above)")] public float offerAt = 7.5f; [Tooltip("He puts it away when the cat is further than this")] public float leaveAt = 9.5f; [Tooltip("Only beyond this a new approach begins")] public float rearmAt = 13f;

        public Act act { get; private set; } public DahoomSpot Spot => spot; public int Index => spot != null ? spot.index : -1; public float HeadYaw => yaw; public float Near => near; public bool Armed { get; private set; } = true; public int Offers { get; private set; } public int Winks { get; private set; } public bool Light => light; public bool TagShown => label != null && label.alpha > 0.5f; public bool Tracking { get; private set; } public float Since => since;

        Level level; DahoomSpot spot; Animation anim; readonly Dictionary<string, Transform> b = new Dictionary<string, Transform>(); readonly List<SkinnedMeshRenderer> faces = new List<SkinnedMeshRenderer>(); readonly List<int[]> shapeIds = new List<int[]>(); Renderer body, headMesh, eyeMesh, wreath, flower, open, farMesh; Material eyes; Vector3 home, faceAxis; TextMeshPro label; bool labelAr, ready;
        enum F { BlinkL, BlinkR, WinkL, Laugh, Smile, Calm, Open, BrowUp } const int Count = 8; static readonly string[] Shapes = { "BlinkL", "BlinkR", "WinkL", "Laugh", "Smile", "Calm", "Open", "BrowUp" }; readonly float[] face = new float[Count], want = new float[Count], shown = { -1, -1, -1, -1, -1, -1, -1, -1 };
        float since, blink, nextBlink, yaw, pitch, yawV, pitchV, bodyYaw, turnT, near = 99, nextIdle, nextGlance, nextDart, clock, follow = 1, farFor, oh, holdFor = 1.4f; bool turning, seen = true, light, winked, happy; Vector3 away, awayV; Vector2 dart, dartTo, glance; Vector4 st = new Vector4(1, 1, 0, 0);
        static readonly int MainST = Shader.PropertyToID("_MainTex_ST"); const float SeeFar = 70, LightFrom = 48, WinkAt = 1.22f, WinkFor = 0.62f, Beside = 27; // the cat stands this far (degrees) to his right while he offers, as in the drawing

        public static DahoomNpc Create(Level level, DahoomSpot s)
        {
            var go = Instantiate(GameAssets.I.dahoomPrefab, s.position, Quaternion.Euler(0, s.yaw, 0), level.transform); go.name = Id + " " + s.index; var n = go.GetComponent<DahoomNpc>(); n.level = level; n.spot = s; n.Init(); return n;
        }
        void Start() { if (!ready) Init(); }

        void Init()
        {
            ready = true; home = transform.position; bodyYaw = transform.eulerAngles.y; foreach (var t in GetComponentsInChildren<Transform>(true)) b[t.name] = t; eyes = new Material(eyesMaterial);
            foreach (var r in GetComponentsInChildren<Renderer>(true))
            {
                r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
                switch (r.name) { case "Dahoom_Body": body = r; r.sharedMaterial = bodyMaterial; break; case "Dahoom_Head": headMesh = r; r.sharedMaterial = headMaterial; break; case "Dahoom_Eyes": eyeMesh = r; r.sharedMaterial = eyes; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; break; case "Dahoom_Wreath": wreath = r; r.sharedMaterial = colorMaterial; break; case "Dahoom_Flower": flower = r; r.sharedMaterial = colorMaterial; break; case "Dahoom_Open": open = r; r.sharedMaterial = colorMaterial; r.enabled = false; break; case "Dahoom_Far": farMesh = r; r.sharedMaterials = new[] { bodyMaterial, headMaterial, colorMaterial }; break; }
                if (r is SkinnedMeshRenderer s && s.sharedMesh.blendShapeCount > 0) { var ids = new int[Count]; for (int k = 0; k < Count; k++) { ids[k] = -1; for (int j = 0; j < s.sharedMesh.blendShapeCount; j++) if (s.sharedMesh.GetBlendShapeName(j).EndsWith("." + Shapes[k]) || s.sharedMesh.GetBlendShapeName(j) == Shapes[k]) ids[k] = j; } faces.Add(s); shapeIds.Add(ids); }
            }
            // which way his face looks, in the space of the head bone: the clips turn the head themselves while he offers
            var hs = (SkinnedMeshRenderer)headMesh; int hi = System.Array.IndexOf(hs.bones, b["head"]); faceAxis = hs.sharedMesh.bindposes[hi].MultiplyVector(hs.transform.InverseTransformDirection(transform.forward)).normalized;
            anim = GetComponentInChildren<Animation>(); if (anim == null) anim = b["Dahoom"].gameObject.AddComponent<Animation>();
            foreach (var c in clips) { string n = c.name.Contains("|") ? c.name.Substring(c.name.LastIndexOf('|') + 1) : c.name; if (anim.GetClip(n) == null) anim.AddClip(c, n); anim[n].wrapMode = n == "Offer" || n == "Back" || n == "Laugh" ? WrapMode.ClampForever : WrapMode.Loop; }
            dice = new System.Random(level != null ? level.def.number * 53 + spot.index : 7);
            anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; act = Act.Idle; anim.Play("Idle"); anim["Idle"].time = R(0, 3.5f); anim.Sample(); nextIdle = R(5, 10); nextBlink = R(0.4f, 3); SetLight(false);
            if (level != null) { level.Fell += OnFell; level.Respawned += OnRespawn; }
        }
        void OnDestroy() { if (level != null) { level.Fell -= OnFell; level.Respawned -= OnRespawn; } if (eyes != null) Destroy(eyes); }
        void OnEnable() { if (anim != null) anim.Play(act.ToString()); }

        Transform Cat => target != null ? target : level != null && level.pogo != null ? level.pogo.transform : null;
        void OnFell() { if (near < 16) oh = 1.5f; }                                   // a worried look, nothing more
        void OnRespawn() { if (act == Act.Hold) farFor = 9; }

        void Do(Act a, float fade = 0.30f) { if (act == a) return; act = a; since = 0; anim[a.ToString()].time = 0; anim.CrossFade(a.ToString(), fade); ShowFlower(); }
        void ShowFlower() { if (flower != null) flower.enabled = seen && act >= Act.Offer; }
        System.Random dice; float R(float x, float y) => x + (float)dice.NextDouble() * (y - x);                    // his own dice: nothing else in the game notices him
        void Rest(float fade = 0.40f) { Do(Act.Idle, fade); nextIdle = clock + R(6f, 11f); }

        void Update()
        {
            float dt = Time.deltaTime; var cat = Cat; if (dt <= 0 || cat == null) return; clock += dt; since += dt; Vector3 d = cat.position - home; near = Mathf.Abs(d.y) > 7 ? 99 : new Vector2(d.x, d.z).magnitude; oh = Mathf.Max(0, oh - dt);
            Behave(dt);
            // far in the fog: nothing to draw or animate. Middle distance: light mesh. Never in the lens.
            var c = Camera.main; float dist = c == null ? 0 : (c.transform.position - home).magnitude; Vector3 lens = c == null ? Vector3.one * 9 : c.transform.position - transform.position; bool vis = dist < SeeFar && (lens - Vector3.up * Mathf.Clamp(lens.y, 0, 1.85f)).magnitude > 1.3f; if (vis != seen) { seen = vis; anim.enabled = vis; if (!vis && label != null) { label.alpha = 0; label.enabled = false; } if (vis) { anim.Play(act.ToString()); anim.Sample(); } SetLight(light); } if (light ? dist < LightFrom - 1 : dist > LightFrom + 1) SetLight(!light);
        }
        void SetLight(bool on) { light = on; body.enabled = headMesh.enabled = wreath.enabled = seen && !on; farMesh.enabled = seen && on; eyeMesh.enabled = seen; ShowFlower(); }

        /// <summary>Is he on the player's screen? A flower nobody can see is not offered.</summary>
        bool InView() { var c = Camera.main; if (c == null) return true; Vector3 v = c.WorldToViewportPoint(home + Vector3.up * 1.2f); return v.z > 0 && v.x > 0.05f && v.x < 0.95f && v.y > 0.05f && v.y < 0.95f; }

        void Behave(float dt)
        {
            bool busy = level != null && (level.Finished || level.Falling), gone = near > leaveAt || level != null && level.Falling; farFor = gone ? farFor + dt : act == Act.Hold && farFor < 9 ? 0 : farFor >= 9 ? farFor : 0;
            if (!Armed && near > rearmAt && act < Act.Offer) Armed = true;             // the cat went away: the next visit is a new approach
            switch (act)
            {
                case Act.Offer: if (!winked && since > WinkAt) { winked = true; Winks++; } if (since > 1.57f) Do(Act.Hold, 0.12f); return;
                case Act.Hold: if (since > holdFor && farFor > 0.25f) { farFor = 0; happy = level == null || !level.Falling; Do(Act.Back, 0.16f); } return;
                case Act.Back: if (since > 1.10f) { if (happy && near < 24 && !busy) Do(Act.Laugh, 0.22f); else Rest(0.25f); happy = false; } return;
                case Act.Laugh: if (since > 1.55f) Rest(0.25f); return;
            }
            if (Armed && near < offerAt && !busy && InView()) { Armed = false; winked = false; farFor = 0; Offers++; Do(Act.Offer, 0.20f); return; }
            if (near < offerAt && !busy) { if (act != Act.Lean) Do(Act.Lean, 0.45f); return; }                    // he already had his flower this time: a friendly look, hands behind the back
            if (act == Act.Lean) { Rest(0.45f); return; }
            if (clock > nextIdle) { nextIdle = clock + (act == Act.Idle ? 5.6f : R(7f, 12f)); Do(act == Act.Idle ? Act.Rock : Act.Idle, 0.5f); }
        }

        void LateUpdate()
        {
            float dt = Mathf.Min(Time.deltaTime, 0.05f); var cat = Cat; if (dt <= 0 || !seen || cat == null) return; bool offering = act >= Act.Offer; Tracking = near < 19 || offering; var cam = Camera.main;
            // nobody around: he looks about by himself
            nextGlance -= dt; if (nextGlance < 0) { nextGlance = R(1.8f, 4.4f); glance = R(0, 1) < 0.35f ? Vector2.zero : new Vector2(R(-34f, 34f), R(-10f, 5f)); }
            float yaw0 = spot != null ? spot.yaw : bodyYaw; Vector3 look = Tracking ? cat.position + Vector3.up * 0.90f : transform.position + Vector3.up * 1.35f + Quaternion.Euler(glance.y, yaw0 + glance.x, 0) * Vector3.forward * 6;

            // ---- body: small steps once the head can no longer follow; while he offers, the cat is kept a little to his right, where the hand with the flower is ----
            Vector3 flat = look - transform.position; flat.y = 0; float to = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg, diff = Mathf.DeltaAngle(bodyYaw, act == Act.Offer || act == Act.Hold ? to - Beside : to), start = act == Act.Offer || act == Act.Hold ? 14 : act == Act.Lean ? 24 : 44; if (Mathf.Abs(diff) > start) turning = true; if (Mathf.Abs(diff) < 4) turning = false;
            if (turning && act != Act.Laugh && act != Act.Back) { bodyYaw += Mathf.Clamp(diff, -1, 1) * Mathf.Min(Mathf.Abs(diff) * 5 + 8, 190) * dt; turnT += dt; } else turnT = Mathf.MoveTowards(turnT % 0.3f, 0, dt);
            Vector3 gap = transform.position - cat.position; float gy = Mathf.Abs(gap.y); gap.y = 0; Vector3 step = Vector3.zero; float room = spot != null ? spot.radius - 0.42f : 0.6f; if (gap.magnitude < 0.95f && gy < 1.8f) step = Vector3.ClampMagnitude(away + (gap.sqrMagnitude > 0.001f ? gap.normalized : transform.right) * (0.95f - gap.magnitude), room); away = Vector3.SmoothDamp(away, step, ref awayV, step == Vector3.zero ? 0.5f : 0.12f, 6, dt); away.y = 0;
            transform.SetPositionAndRotation(home + away + Vector3.up * (Mathf.Abs(Mathf.Sin(turnT * Mathf.PI / 0.3f)) * 0.03f), Quaternion.Euler(0, bodyYaw, 0));

            // ---- head: towards the cat within natural limits, on top of what the clip does; the eyes get there first ----
            follow = Mathf.MoveTowards(follow, act == Act.Laugh ? 0.35f : 1, dt * 3); var head = b["head"]; Vector3 l = transform.InverseTransformDirection(look - head.position - Vector3.up * 0.22f), f = transform.InverseTransformDirection(head.rotation * faceAxis); float ty = Mathf.Clamp(Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg, -56, 56), tp = Mathf.Clamp(-Mathf.Atan2(l.y, new Vector2(l.x, l.z).magnitude) * Mathf.Rad2Deg, -32, 15), clip = Mathf.Atan2(f.x, f.z) * Mathf.Rad2Deg, ease = Tracking ? 0.16f : 0.42f;
            yaw = Mathf.SmoothDamp(yaw, ty, ref yawV, ease, 380, dt); pitch = Mathf.SmoothDamp(pitch, tp, ref pitchV, ease, 280, dt); float dy = (yaw - clip) * follow, dp = pitch * follow; Vector3 up = transform.up, right = transform.right;
            Turn(b["chest"], up, dy * 0.10f); Turn(b["neck"], up, dy * 0.30f); Turn(b["neck"], right, dp * 0.35f); Turn(head, up, dy * 0.60f); Turn(head, right, dp * 0.65f);
            Tag(cam, dt); if (light && !offering) return;
            nextDart -= dt; if (nextDart < 0) { nextDart = R(0.8f, 2.6f); dartTo = near < 9 ? Vector2.zero : new Vector2(R(-0.35f, 0.35f), R(-0.2f, 0.2f)); } dart = Vector2.MoveTowards(dart, dartTo, dt * 5);
            float gx = Mathf.Clamp((ty - yaw) / 26 + ty / 170 + dart.x, -1, 1), g2 = Mathf.Clamp((pitch - tp) / 24 - tp / 130 + dart.y, -1, 1); st.z = Mathf.Lerp(st.z, GazeSign * gx * 0.028f, dt * 22); st.w = Mathf.Lerp(st.w, -g2 * 0.034f, dt * 22); eyes.SetVector(MainST, st);
            Face(dt);
        }
        public static float GazeSign = 1;

        void Face(float dt)
        {
            for (int i = 0; i < Count; i++) want[i] = 0; bool wink = act == Act.Offer && since > WinkAt - 0.06f || act == Act.Hold && since < WinkFor - (1.57f - WinkAt);
            if (act == Act.Laugh && since > 0.12f && since < 1.22f) { want[(int)F.Laugh] = 1; want[(int)F.Open] = 0.09f + 0.09f * Mathf.Sin(since * 24); /* teeth together as in the drawing, only a chuckle */ }
            else if (wink) { want[(int)F.WinkL] = 1; want[(int)F.BrowUp] = 0.15f; }
            else if (oh > 0 && act < Act.Laugh) { want[(int)F.Calm] = 0.55f; want[(int)F.BrowUp] = 1; want[(int)F.Open] = 0.35f; }
            else if (act >= Act.Offer) { want[(int)F.Smile] = 0.8f; want[(int)F.BrowUp] = 0.40f; }
            else if (near < 14) { want[(int)F.Smile] = act == Act.Lean ? 0.7f : 0.45f; want[(int)F.BrowUp] = 0.12f; }
            else want[(int)F.Calm] = 0.65f;                                          // alone: a small quiet smile, it opens up when the cat comes
            nextBlink -= dt; if (nextBlink < 0) { nextBlink = R(0, 1) < 0.18f ? 0.28f : R(1.8f, 4.8f); if (act != Act.Offer) blink = 0.17f; } if (wink || face[(int)F.WinkL] > 0.02f) { blink = 0; nextBlink = Mathf.Max(nextBlink, 0.8f); }          // the other eye stays open while he winks
            blink = Mathf.Max(0, blink - dt);
            for (int i = 2; i < Count; i++) face[i] = i == (int)F.Open && act == Act.Laugh ? Mathf.Lerp(face[i], want[i], dt * 18) : Mathf.MoveTowards(face[i], want[i], dt * (i == (int)F.WinkL ? want[i] > 0 ? 9 : 6 : i == (int)F.Laugh ? 7 : 3.6f));
            float lid = blink > 0 ? Mathf.Clamp01(1.35f * (1 - Mathf.Abs(blink - 0.085f) / 0.085f)) : 0; face[(int)F.BlinkL] = lid * (1 - face[(int)F.Laugh]) * (1 - face[(int)F.WinkL]); face[(int)F.BlinkR] = lid * (1 - face[(int)F.Laugh]) * (1 - face[(int)F.WinkL]);
            for (int i = 0; i < Count; i++) { if (shown[i] == 0 && face[i] == 0) continue; shown[i] = face[i]; /* every frame: the clips write zeros into them */ for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) faces[k].SetBlendShapeWeight(shapeIds[k][i], face[i] * 100); }
        }

        /// <summary>His name, in the language of the game, over the wreath while the cat is close.</summary>
        void Tag(Camera cam, float dt)
        {
            bool on = near < 8.5f && (level == null || !level.Finished && !level.Falling); if (label == null && !on) return;
            if (label == null) { var go = new GameObject("Name"); go.transform.SetParent(transform, false); label = go.AddComponent<TextMeshPro>(); label.font = GameAssets.I.displayFont; label.fontSize = 2.6f; label.alignment = TextAlignmentOptions.Center; label.rectTransform.sizeDelta = new Vector2(3, 0.6f); label.color = Color.white; label.alpha = 0; var m = label.fontMaterial; m.EnableKeyword("OUTLINE_ON"); m.SetColor("_OutlineColor", new Color(0.24f, 0.15f, 0.12f)); m.SetFloat("_OutlineWidth", 0.24f); m.SetFloat("_FaceDilate", 0.18f); label.UpdateMeshPadding(); label.renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; labelAr = !Loc.Ar; }
            if (labelAr != Loc.Ar) { labelAr = Loc.Ar; label.text = Loc.T(NameKey); }
            label.alpha = Mathf.MoveTowards(label.alpha, on ? 1 : 0, dt * 3); label.enabled = label.alpha > 0.01f; if (label.enabled && cam != null) label.transform.SetPositionAndRotation(transform.position + Vector3.up * 2.14f, cam.transform.rotation);
        }

        /// <summary>Weight (0..1) the renderers really hold, for the tests.</summary>
        public float Shown(string shape) { int i = System.Array.IndexOf(Shapes, shape); float w = 1; bool any = false; for (int k = 0; k < faces.Count; k++) if (shapeIds[k][i] >= 0) { any = true; w = Mathf.Min(w, faces[k].GetBlendShapeWeight(shapeIds[k][i]) / 100); } return any ? w : 0; }
        /// <summary>A bone in his own space (metres), for the tests.</summary>
        public Vector3 Bone(string n) => transform.InverseTransformPoint(b[n].position);
        public Transform Part(string n) => b[n];
        public bool FlowerShown => flower != null && flower.enabled && b["flower"].lossyScale.x > 0.5f * b["hand.R"].lossyScale.x;
        /// <summary>Direction his face looks in the world, for the tests.</summary>
        public Vector3 Gaze => b["head"].rotation * faceAxis;
        static void Turn(Transform t, Vector3 axis, float deg) { t.rotation = Quaternion.AngleAxis(deg, axis) * t.rotation; }
    }
}
