using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>One of the characters sitting in a kart. Uses their original models, clips and faces; seat, wheel and pedals are held by two-bone IK.</summary>
    public class KartDriverRig : MonoBehaviour
    {
        public enum Face { Calm, Happy, Hurt } Transform model, pelvis, chest, spine, head, neck; readonly Transform[] ua = new Transform[2], la = new Transform[2], ha = new Transform[2], ul = new Transform[2], ll = new Transform[2], ft = new Transform[2]; Animation anim; string rest, win; KartDriver who; bool cat, human, noni, bas, dahoom; NoniGear wear; float faceFor, blink, nextBlink = 2, ik = 1, lean, nod, headYaw, lids, moodFor; Face face; bool cheering;
        readonly List<(SkinnedMeshRenderer r, int i, string n)> shapes = new List<(SkinnedMeshRenderer, int, string)>(); readonly Dictionary<string, float> shown = new Dictionary<string, float>(); Renderer eyesOpen, eyesHappy, eyesDizzy, smile, mouthOpen, flower; Transform[] catEyes; Vector3[] eyeScale; HumanLimbs limbs; Hinges hinges; Transform[][] scarf; /// <summary>0 = standing still, 1 = full speed: the cat's scarf flies in it.</summary>
        public float wind;
        /// <summary>So many seconds after the start of a cheer Dahoom winks: at once, or later when the camera first has to come round to his face.</summary>
        public float winkAt; public HumanLimbs Limbs => limbs; public static bool IsHuman(KartDriver d) => d.body != null; public string Rest => rest; public string Win => win;
        public Transform Head => head; public Transform Hand(int s) => ha[s]; public Transform Pelvis => pelvis; public float GripError { get; private set; } /// <summary>Both hands are meant to be on the wheel now, so that GripError counts.</summary>
        public bool Holding => ik > 0.99f;

        public static KartDriverRig Create(Transform kart, KartDriver d) { var g = new GameObject("Driver " + d.id); g.transform.SetParent(kart, false); var r = g.AddComponent<KartDriverRig>(); r.who = d; r.Build(); return r; }

        void Build()
        {
            var A = GameAssets.I; cat = who.id == "cat"; noni = who.id == "noni"; bas = who.id == "basbousa"; dahoom = who.id == "dahoom"; human = IsHuman(who); GameObject src; AnimationClip[] clips; System.Func<string, Material> mat;
            switch (who.id)
            {
                case "basbousa": src = A.basModel; clips = A.basClips; mat = BasbousaVisual.Skin(A, out _); break;
                case "noni": src = A.noniModel; clips = A.noniClips; mat = NoniGear.Look(A, out _); break;
                case "salem": src = A.salemModel; clips = A.salemClips; { var body = A.Textured("salem", A.salemColor, 0.55f, 0.04f, 0.07f); var eyes = A.Textured("salem eyes", A.salemEyes, 0.05f, 0.25f, 0.10f); mat = n => n == "Salem_Eyes" ? eyes : body; } break;
                case "omar": { var npc = A.omarPrefab.GetComponent<OmarNpc>(); src = A.omarPrefab.transform.GetChild(0).gameObject; clips = npc.clips; mat = n => n == "Omar_Eyes" ? npc.eyesMaterial : npc.bodyMaterial; } break;
                case "dhari": { var npc = A.dhariPrefab.GetComponent<DhariNpc>(); src = A.dhariPrefab.transform.GetChild(0).gameObject; clips = npc.clips; mat = n => n == "Dhari_Eyes" ? npc.eyesMaterial : npc.bodyMaterial; } break;
                case "dahoom": { var npc = A.dahoomPrefab.GetComponent<DahoomNpc>(); src = A.dahoomPrefab.transform.GetChild(0).gameObject; clips = npc.clips; mat = n => n == "Dahoom_Body" ? npc.bodyMaterial : n == "Dahoom_Head" ? npc.headMaterial : n == "Dahoom_Eyes" ? npc.eyesMaterial : npc.colorMaterial; } break;
                default: src = A.catModel; clips = A.catClips; { var fur = A.Toon("fur", 0.75f, 0, 0.05f, null, 0.6f); var gear = A.Toon("gear", 0.6f, 0.45f); var eye = A.Toon("eye", 0.2f, 0.95f, 0.1f); mat = n => n == "Cat_EyesOpen" ? eye : n == "Cat_Gear" ? gear : fur; } break;
            }
            model = Instantiate(src, transform).transform; model.name = "Model"; model.localPosition = Vector3.zero; model.localRotation = Quaternion.identity; model.localScale = Vector3.one * (human ? who.body.size : 0.98f); foreach (var c in model.GetComponentsInChildren<Collider>()) Destroy(c);
            foreach (var r in model.GetComponentsInChildren<Renderer>(true))
            {
                if (r.name.EndsWith("_Far") || r.name.EndsWith("_Open")) { r.enabled = false; continue; } r.sharedMaterial = mat(r.name); r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; if (r.name.Contains("Eye")) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                if (r is SkinnedMeshRenderer s) { s.updateWhenOffscreen = true; var m = s.sharedMesh; for (int i = 0; i < m.blendShapeCount; i++) { string n = m.GetBlendShapeName(i); int dot = n.LastIndexOf('.'); shapes.Add((s, i, dot >= 0 ? n.Substring(dot + 1) : n)); } }
                switch (r.name) { case "Cat_EyesOpen": eyesOpen = r; break; case "Cat_EyesHappy": eyesHappy = r; break; case "Cat_EyesDizzy": eyesDizzy = r; break; case "Cat_MouthSmile": smile = r; break; case "Cat_MouthOpen": mouthOpen = r; break; case "Dahoom_Flower": flower = r; r.enabled = false; break; }
            }
            var all = model.GetComponentsInChildren<Transform>(true); Transform F(string n) => all.FirstOrDefault(x => x.name == n); pelvis = F("pelvis"); spine = F("spine"); chest = F("chest"); neck = F("neck"); head = F("head"); string[] sd = { ".L", ".R" };
            for (int i = 0; i < 2; i++) { ua[i] = F("upperarm" + sd[i]); la[i] = F("lowerarm" + sd[i]); ha[i] = F("hand" + sd[i]); ul[i] = F("upperleg" + sd[i]); ll[i] = F("lowerleg" + sd[i]); ft[i] = F("foot" + sd[i]); } if (cat || bas) hinges = new Hinges(model); if (cat) { catEyes = new[] { F("eye.L"), F("eye.R") }; eyeScale = catEyes.Select(e => e != null ? e.localScale : Vector3.one).ToArray(); } if (cat || noni) { scarf = new[] { "scarfA", "scarfB" }.Select(n => new[] { F(n + 1), F(n + 2), F(n + 3) }).Where(x => x.All(y => y != null)).ToArray(); }
            anim = model.GetComponent<Animation>(); if (anim == null) anim = model.gameObject.AddComponent<Animation>(); anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; string Short(string n) => n.Contains("|") ? n.Substring(n.LastIndexOf('|') + 1) : n; foreach (var c in clips) if (anim.GetClip(Short(c.name)) == null) anim.AddClip(c, Short(c.name));
            if (human) limbs = new HumanLimbs(model); if (noni) { var calm = anim["Model"]; calm.enabled = true; calm.weight = 1; anim.Sample(); wear = new NoniGear(model); calm.enabled = false; } string Has(params string[] names) { foreach (var n in names) if (anim.GetClip(n) != null) return n; return Short(clips[0].name); }   // a clip that is not there yet must not stop the race
            rest = Has(human || noni || bas ? "Drive" : "Ride", "Idle"); win = Has(noni || bas ? "DriveWin" : who.id == "salem" ? "Celebrate" : human ? "Cheer" : "Victory", "Laugh", rest); foreach (AnimationState s in anim) s.wrapMode = WrapMode.Loop; anim.Play(rest); anim[rest].time = who.id.Length * 0.37f; SetFace(Face.Calm, 0);
        }

        public void SetFace(Face f, float t)
        {
            face = f; faceFor = t; moodFor = 0; if (cat) { eyesOpen.enabled = f == Face.Calm; eyesHappy.enabled = f == Face.Happy; eyesDizzy.enabled = f == Face.Hurt; bool open = f != Face.Calm; smile.enabled = !open; mouthOpen.enabled = open; }
        }
        Renderer[] parts; bool shownNow = true; public bool Asleep { get; private set; }
        /// <summary>A driver nobody can see does not move: no clip, no skin to bend, no shadow. Waking up, the clip poses the body before anything is turned on top of it.</summary>
        public void Sleep(bool on)
        {
            if (Asleep == on || model == null) return; Asleep = on; anim.enabled = !on; Show(shownNow); foreach (var r in parts) if (r is SkinnedMeshRenderer s) s.updateWhenOffscreen = !on; if (on) return; if (!anim.isPlaying) anim.Play(cheering ? win : rest); anim.Sample();
        }
        /// <summary>While he sleeps only the clocks go on: a blow from long ago must not be on his face, nor his hands off the wheel, when he is seen again.</summary>
        public void Doze(float dt, float hurt) { ik = Mathf.MoveTowards(ik, cheering || hurt > 0 ? 0 : 1, dt * 5); moodFor += dt; if (faceFor > 0) { faceFor -= dt; if (faceFor <= 0) SetFace(Face.Calm, 0); } }
        /// <summary>Off for a moment while the car blinks after a rescue.</summary>
        public void Show(bool on) { shownNow = on; if (parts == null) parts = GetComponentsInChildren<Renderer>(true); foreach (var r in parts) r.forceRenderingOff = !on || Asleep; }
        /// <summary>Hands off the wheel and celebrate; keeps sitting.</summary>
        public void Cheer(bool on) { if (cheering == on) return; cheering = on; anim.CrossFade(on ? win : rest, 0.25f); SetFace(on ? Face.Happy : Face.Calm, on ? 999 : 0); }

        float Shape(string n, float want, float dt) { shown.TryGetValue(n, out float v); v = Mathf.MoveTowards(v, want, dt * (n.StartsWith("Blink") ? 18 : 7)); shown[n] = v; Put(n, v); return v; }
        void Put(string n, float v) { foreach (var s in shapes) if (s.n == n) s.r.SetBlendShapeWeight(s.i, v * 100); }

        /// <summary>Runs after the clip has posed the body. seat, wheel and pedals are in kart space.</summary>
        public void Pose(float dt, Transform kart, Transform wheel, float steer, float accel, float hurt)
        {
            if (model == null) return; if (!anim.isPlaying) { anim.Play(cheering ? win : rest); anim.Sample(); }   // an object that was switched off has lost its clip: without one the turns below would add up from frame to frame
            ik = Mathf.MoveTowards(ik, cheering || hurt > 0 ? 0 : 1, dt * 5); lean = Mathf.Lerp(lean, dahoom && cheering ? steer * 0.3f : steer, 1 - Mathf.Exp(-dt * 7)); nod = Mathf.Lerp(nod, Mathf.Clamp(accel, -1, 1), 1 - Mathf.Exp(-dt * 6)); headYaw = Mathf.Lerp(headYaw, steer * 26, 1 - Mathf.Exp(-dt * 8));
            Vector3 right = kart.right, up = kart.up, fwd = kart.forward; float wheelTurn = Mathf.DeltaAngle(0, wheel.localEulerAngles.z); Vector3 seat = human ? who.body.seat : new Vector3(0, 0.50f, -0.10f);
            // hips on the seat, facing forward whatever the clip does with them
            Vector3 hf = Vector3.ProjectOnPlane(ul[1].position - ul[0].position, up); if (hf.sqrMagnitude > 1e-6f) { Vector3 f = Vector3.Cross(hf, up); pelvis.rotation = Quaternion.AngleAxis(Mathf.Clamp(Vector3.SignedAngle(f, fwd, up), -90, 90), up) * pelvis.rotation; } model.position += kart.TransformPoint(seat) - pelvis.position;
            void Turn(Transform b, Vector3 ax, float deg) { if (b != null) b.rotation = Quaternion.AngleAxis(deg, ax) * b.rotation; } float wob = hurt > 0 ? Mathf.Sin(Time.time * 26) * 9 : 0;
            Turn(spine != null ? spine : chest, right, (human ? 0 : 3) - nod * 5); Turn(chest, fwd, -lean * (human ? 6 : 9) + wob); Turn(human ? spine : chest, right, human ? who.body.lean + Mathf.Abs(wheelTurn) * 0.14f : 3); Turn(human ? spine : chest, up, -wheelTurn * (human ? 0.24f : 0.20f) * ik);   // the shoulder of the upper hand comes forward with the wheel
            if (neck != null && !human) Turn(neck, right, -3); Turn(head, up, headYaw); Turn(head, fwd, lean * 5 - wob * 1.6f); Turn(head, right, human ? 0 : -2);
            if (human) { Human(kart, wheel, steer); Expression(dt); return; }
            const float reach = 0.018f; GripError = 0; for (int s = 0; s < 2; s++)
            {
                float side = s == 0 ? -1 : 1; Vector3 knee = up + right * side * 0.35f + fwd * 0.2f; Solve(ul[s], ll[s], ft[s], kart.TransformPoint(new Vector3(side * 0.11f, bas ? 0.405f : 0.36f, 0.13f)), knee, 1);
                if (ik > 0.001f) { Vector3 rim = wheel.TransformPoint(new Vector3(side * 0.128f, 0.03f, -0.012f)), back = (ua[s].position - rim).normalized; Vector3 target = rim + back * reach; { float far = (la[s].position - ua[s].position).magnitude + (ha[s].position - la[s].position).magnitude - 0.004f; Vector3 d = target - ua[s].position; ua[s].position += Vector3.ClampMagnitude(d.magnitude > far ? d * (1 - far / d.magnitude) : Vector3.zero, 0.035f) * ik; } Solve(ua[s], la[s], ha[s], target, -up * 0.9f + right * side * 0.7f - fwd * 0.1f, ik); GripError = Mathf.Max(GripError, Vector3.Distance(ha[s].position, target)); }
            }
            hinges?.Follow(); if (scarf != null) Scarf(right, up, fwd); wear?.Follow(); Expression(dt);
        }

        /// <summary>The ends of the scarf go over the top of the seat instead of through it: hanging down behind it when the car stands, flying when it moves.</summary>
        void Scarf(Vector3 right, Vector3 up, Vector3 fwd)
        {
            for (int c = 0; c < scarf.Length; c++)
            {
                var b = scarf[c]; float side = noni ? -1.5f : c == 0 ? -1 : 1, t = Time.time * (7 + wind * 9) + c * 1.9f, amp = 0.05f + wind * 0.20f; Vector3 axis = b[0].InverseTransformDirection(b[1].position - b[0].position).normalized;
                for (int i = 0; i < 3; i++) { Vector3 rest = (i == 0 ? -fwd + up * 0.62f : i == 1 ? -fwd - up * 0.10f : -fwd * 0.35f - up) + right * side * 0.30f, fly = -fwd + up * (i == 0 ? 0.55f : 0.16f) + right * side * 0.26f; Vector3 dir = Vector3.Lerp(rest, fly, wind) + up * Mathf.Sin(t - i * 1.1f) * amp * i + right * Mathf.Cos(t * 0.8f - i) * amp * 0.6f * i; b[i].rotation = Quaternion.FromToRotation(b[i].TransformDirection(axis), dir) * b[i].rotation; }
            }
        }

        /// <summary>The people: both hands stay closed round the rim and turn with it, elbows hang, feet are on the pedals. Their numbers are in KartDriver.body.</summary>
        void Human(Transform kart, Transform wheel, float steer)
        {
            var h = who.body; Vector3 right = kart.right, up = kart.up, fwd = kart.forward; GripError = 0; for (int s = 0; s < 2; s++)
            {
                float side = s == 0 ? -1 : 1; Vector3 Way(Vector3 v) => right * side * v.x + up * v.y + fwd * v.z; limbs.Leg(s, kart.TransformPoint(new Vector3(side * h.ankle.x, h.ankle.y, h.ankle.z)), Way(h.knee), Quaternion.AngleAxis(side * h.foot.x, up) * Quaternion.AngleAxis(h.foot.y, right) * kart.rotation);
                Vector3 rim = wheel.TransformPoint(new Vector3(side * KartHuman.SteerRim, 0, 0)), outer = Quaternion.AngleAxis(-Mathf.DeltaAngle(0, wheel.localEulerAngles.z) * h.follow, wheel.forward) * wheel.right * side, ahead = wheel.forward; float roll = h.roll * Mathf.Deg2Rad; Vector3 finger = ahead * Mathf.Cos(roll) - outer * Mathf.Sin(roll), back = outer * Mathf.Cos(roll) + ahead * Mathf.Sin(roll); Vector3 wrist = rim + (back * h.gripDown - finger * h.gripIn) * (h.size * kart.lossyScale.x);
                limbs.Arm(s, wrist, finger, back, Way(h.elbow), ik); if (ik > 0.99f) GripError = Mathf.Max(GripError, Vector3.Distance(limbs.Wrist(s), wrist));
            }
        }

        void Expression(float dt)
        {
            if (faceFor > 0) { faceFor -= dt; if (faceFor <= 0) SetFace(Face.Calm, 0); } nextBlink -= dt; if (nextBlink < 0) { nextBlink = Random.Range(1.8f, 4.6f); blink = 0.14f; } blink = Mathf.Max(0, blink - dt); bool shut = blink > 0 && face == Face.Calm;
            if (cat) { for (int i = 0; i < 2; i++) if (catEyes[i] != null) { var e = eyeScale[i]; e.y *= shut ? 0.1f : 1; catEyes[i].localScale = e; } }
            else if (dahoom) Dahoom(dt, shut); else { Shape("Blink", shut || face == Face.Hurt ? 1 : 0, dt); Shape("BlinkL", shut || face == Face.Hurt ? 1 : 0, dt); Shape("BlinkR", shut || face == Face.Hurt ? 1 : 0, dt); Shape("Happy", face == Face.Happy ? 0.9f : 0, dt); Shape("Smile", face == Face.Hurt ? 0 : face == Face.Happy ? 1 : 0.45f, dt); Shape("Open", face == Face.Calm ? 0 : 0.75f, dt); Shape("BrowUp", face == Face.Hurt ? 0.8f : 0, dt); Shape("Wide", 0, dt); }
        }

        /// <summary>
        /// Dahoom's face without any shape already smiles with his teeth, so every mood has a set of its own, and all eight shapes are written every frame (his clips write zeros into them).
        /// On the road he smiles as when he meets you in the levels. A cheer: one wink, otherwise he laughs. A blow: eyes shut, brows up, mouth open. Wink and laugh close the eyes themselves, so the lids give way to them. With more Calm in the blow (0.55) the lower lip comes through the teeth.
        /// </summary>
        void Dahoom(float dt, bool shut)
        {
            moodFor += dt; bool happy = face == Face.Happy, hurt = face == Face.Hurt, wink = happy && cheering && moodFor > winkAt && moodFor < winkAt + 0.75f, laugh = happy && !wink;
            float w = Shape("WinkL", wink ? 1 : 0, dt), l = Shape("Laugh", laugh ? 1 : 0, dt); lids = Mathf.MoveTowards(lids, shut || hurt ? 1 : 0, dt * 18); float lid = lids * (1 - l) * (1 - w); Put("BlinkL", lid); Put("BlinkR", lid);
            Shape("Smile", face == Face.Calm ? 0.45f : 0, dt); Shape("Calm", hurt ? 0.25f : 0, dt); Shape("BrowUp", hurt ? 0.9f : laugh ? 0 : wink ? 0.15f : 0.12f, dt); Shape("Open", hurt ? 0.9f : laugh ? 0.09f + 0.09f * Mathf.Sin(Time.time * 24) : 0, dt);
            if (flower != null) { bool holds = anim[win].enabled && anim[win].weight > 0.05f; if (flower.enabled != holds) flower.enabled = holds; }   // only in his raised hand, never at the wheel
        }

        static void Solve(Transform a, Transform m, Transform e, Vector3 target, Vector3 pole, float w)
        {
            if (a == null || m == null || e == null) return; Vector3 pa = a.position, pm = m.position, pe = e.position; target = Vector3.Lerp(pe, target, w); float l1 = (pm - pa).magnitude, l2 = (pe - pm).magnitude; Vector3 d = target - pa; float dist = Mathf.Clamp(d.magnitude, Mathf.Abs(l1 - l2) + 0.002f, l1 + l2 - 0.002f); d.Normalize();
            Vector3 n = Vector3.ProjectOnPlane(pole, d).normalized; float cos = Mathf.Clamp((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1); Vector3 knee = pa + d * (cos * l1) + n * (Mathf.Sqrt(Mathf.Max(0, 1 - cos * cos)) * l1);
            a.rotation = Quaternion.FromToRotation(pm - pa, knee - pa) * a.rotation; m.rotation = Quaternion.FromToRotation(e.position - m.position, pa + d * dist - m.position) * m.rotation;
        }
    }

    /// <summary>
    /// A car with its driver. The body stands on springs (it leans in corners, dives under braking, sinks on landing), every wheel follows the ground
    /// under it, tyres leave marks and smoke, brake lights light up. Without a race kart behind it, it just stands there looking good (menus).
    /// </summary>
    public class KartVisual : MonoBehaviour
    {
        public KartDriver who; public Kart kart; public KartDriverRig rig; public Transform body, cabin, wheel; readonly Transform[] wheels = new Transform[4], hubs = new Transform[4]; readonly float[] roll = new float[4], travel = new float[4]; float front, pitch, lastSpeed, accel, spinYaw, idle; ParticleSystem sparkL, sparkR, streakL, streakR, glowL, glowR, flameL, flameR, dust, smoke, wind; TrailRenderer markL, markR; public float menuSteer, menuBrake; public bool cheer; /// <summary>For the pictures of the tests: no engine shake, no play at the wheel, menuSteer 1 = full lock as on the road.</summary>
        public bool still; /// <summary>Meshes this car asked for and did not get. It drives without them.</summary>
        public readonly List<string> missing = new List<string>(); /// <summary>How far the steering wheel turns, in degrees.</summary>
        public float WheelTurn => who.body != null ? who.body.turn : 40; Material brakeMat; float dim = 0.22f, lit = 1.5f; KartCar car;
        // springs: lean (z), dive (x), height
        float flat, flatV, lean, leanV, dive, diveV, heave, heaveV, seenLanding, stop;
        public float Lean => lean; public float Dive => dive; public float Travel(int i) => travel[i];
        public Transform Hub(int i) => hubs[i]; public Transform Wheel(int i) => wheels[i]; public Vector3 WheelAt(int i) { var c = car ?? who.car; var p = i < 2 ? c.front : c.rear; return new Vector3(i % 2 == 0 ? -p.x : p.x, p.y, p.z); }

        public static KartVisual Create(Transform parent, KartDriver d, Kart k)
        {
            var g = new GameObject("Kart " + d.id); g.transform.SetParent(parent, false); var v = g.AddComponent<KartVisual>(); v.who = d; v.car = d.car; v.kart = k; v.Build(); return v;
        }
        void Build()
        {
            var A = GameAssets.I; string id = who.id; body = new GameObject("Body").transform; body.SetParent(transform, false); GameObject P(string n, Material m, Transform p, Vector3 at) { var mesh = A.Prop(n); if (mesh == null) { missing.Add(n); return null; } return LevelArt.Mesh(p, mesh, m, at, Quaternion.identity, Vector3.one, n); }
            Transform Part(string n, Material m, Transform p) { var g = P(n, m, p, Vector3.zero); if (g == null) { g = new GameObject(n); g.transform.SetParent(p, false); } return g.transform; }
            Material Paint(string key, float rim, float gloss, float glow, Color c) { var m = A.Toon(key, rim, gloss, glow, c); m.EnableKeyword("_CAR_PAINT"); return m; }
            if (id == "dahoom") Matte(A, P); var trim = matte ? A.dahoomCarTrim : A.Toon("kart trim", 0.4f, 0.35f, 0.03f);
            if (!matte)
            {
                P("Kart_Paint_" + id, Paint("kart paint " + id, who.gloss ? 0.35f : 0.5f, 0.75f, who.id == "dhari" ? 0.11f : who.gloss ? 0 : 0.04f, who.paint), body, Vector3.zero); P("Kart_Accent_" + id, Paint("kart accent " + id, 0.45f, 0.6f, 0.03f, who.accent), body, Vector3.zero); P("Kart_Trim_" + id, trim, body, Vector3.zero);
                P("Kart_Chrome_" + id, Paint("kart chrome", 0.5f, 0.95f, 0.02f, new Color(0.86f, 0.88f, 0.94f)), body, Vector3.zero); P("Kart_Glow_" + id, A.Toon("kart lamps", 0.3f, 0.6f, 0.35f), body, Vector3.zero); brakeMat = A.Toon("kart brake " + id + Use, 0.3f, 0.6f, 0.25f); P("Kart_Brake_" + id, brakeMat, body, Vector3.zero);
            }
            cabin = body; if (car.Cabin != Vector3.zero) { cabin = new GameObject("Cabin").transform; cabin.SetParent(body, false); cabin.localPosition = car.Cabin; }   // seat, steering wheel, pedals and driver, where this car has them
            var sit = who.body; var sw = new GameObject("Steering").transform; sw.SetParent(cabin, false); sw.localPosition = sit != null ? sit.wheel : new Vector3(0, 0.665f, id == "noni" ? 0.130f : 0.155f); sw.localRotation = Quaternion.Euler(sit != null ? sit.tilt : 28, 0, 0); bool own = A.Prop("Kart_Steer_" + id) != null; if (!own && who.car.longer > 0) missing.Add("Kart_Steer_" + id); wheel = Part(own ? "Kart_Steer_" + id : "Kart_Steer", trim, sw); if (sit != null) wheel.localScale = Vector3.one * (sit.rim / KartHuman.SteerRim);
            // the outer side of a wheel is -X here, so the right ones are turned round. Brake calipers hang on the hub: they steer with the wheel but do not roll, and the right ones are mirrored, so that both sit on the same side of the axle
            for (int i = 0; i < 4; i++) { var h = hubs[i] = new GameObject("Hub").transform; h.SetParent(transform, false); h.localPosition = WheelAt(i); string end = i < 2 ? "F_" : "R_"; wheels[i] = Part("Kart_Wheel" + end + id, trim, h); if (matte) { var c = P("Kart_Caliper" + end + id, trim, h, Vector3.zero); if (c != null && i % 2 == 1) c.transform.localScale = new Vector3(1, 1, -1); } }
            rig = KartDriverRig.Create(cabin, who); Turn(0); if (kart == null) return; Vector3 rl = WheelAt(2), rr = WheelAt(3);
            ParticleSystem Ps(string n, Material m, float l0, float l1, float v0, float v1, float s0, float s1, float grav, ParticleSystem.MinMaxGradient c, Vector3 at, Vector3 rot, float angle, int max = 160) { var ps = Fx.Make(n, transform, m, l0, l1, v0, v1, s0, s1, grav, c, max); ps.transform.localPosition = at; ps.transform.localRotation = Quaternion.Euler(rot); var s = ps.shape; s.shapeType = ParticleSystemShapeType.Cone; s.angle = angle; s.radius = 0.06f; ps.Play(); return ps; }
            var star = A.Particle("star", 2); var puff = A.Particle("puff", 4); var soft = A.Particle("kart smoke", 0); var hot = A.Particle("kart fire", 0, true); sparkL = Ps("Spark L", star, 0.18f, 0.42f, 2.2f, 5.0f, 0.10f, 0.24f, 0.7f, Color.white, new Vector3(rl.x, 0.08f, rl.z - 0.12f), new Vector3(-28, 200, 0), 26); sparkR = Ps("Spark R", star, 0.18f, 0.42f, 2.2f, 5.0f, 0.10f, 0.24f, 0.7f, Color.white, new Vector3(rr.x, 0.08f, rr.z - 0.12f), new Vector3(-28, 160, 0), 26);
            // the stars are the toy part of it; these are the hot, thin ones, and the light they throw on the wheel
            var thin = A.Particle("kart streak", 0, true, new Color(1.45f, 1.45f, 1.45f, 1)); var shine = A.Particle("kart shine", 0, true, new Color(0.9f, 0.9f, 0.9f, 1)); ParticleSystem Streak(string n, Vector3 at, float yaw) { var p = Ps(n, thin, 0.14f, 0.34f, 3.5f, 8.0f, 0.035f, 0.07f, 0.9f, Color.white, new Vector3(at.x, 0.07f, at.z - 0.10f), new Vector3(-24, yaw, 0), 24, 200); var r = p.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 3.2f; r.velocityScale = 0.05f; return p; }
            ParticleSystem Shine(string n, Vector3 at) { var p = Ps(n, shine, 0.07f, 0.12f, 0, 0, 0.42f, 0.66f, 0, Color.white, new Vector3(at.x, 0.12f, at.z - 0.06f), Vector3.zero, 0, 12); var m = p.main; m.simulationSpace = ParticleSystemSimulationSpace.Local; return p; }
            streakL = Streak("Streak L", rl, 200); streakR = Streak("Streak R", rr, 160); glowL = Shine("Shine L", rl); glowR = Shine("Shine R", rr);
            var fire = Fx.Mix("FFF2A8", "FF9A3D", "FF5A3D"); Vector3 px = car.pipe; flameL = Ps("Flame L", hot, 0.09f, 0.20f, 2.2f, 4.2f, 0.16f, 0.34f, 0, fire, new Vector3(-px.x, px.y, px.z), new Vector3(-car.pipeUp, 180, 0), 7); flameR = Ps("Flame R", hot, 0.09f, 0.20f, 2.2f, 4.2f, 0.16f, 0.34f, 0, fire, px, new Vector3(-car.pipeUp, 180, 0), 7);
            dust = Ps("Dust", puff, 0.30f, 0.60f, 0.8f, 2.2f, 0.12f, 0.28f, 0.35f, Fx.Mix("8FCB62", "B98A5A", "D9B98C"), new Vector3(0, 0.14f, -0.72f), new Vector3(-40, 180, 0), 40); { var s = dust.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(1.1f, 0.1f, 0.1f); }
            smoke = Ps("Tyre smoke", soft, 0.45f, 0.95f, 0.3f, 1.1f, 0.55f, 1.15f, -0.05f, new Color(1, 1, 1, 0.55f), new Vector3(0, 0.12f, rl.z - 0.18f), new Vector3(-60, 180, 0), 30, 220); { var s = smoke.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(rr.x * 2, 0.06f, 0.1f); var z = smoke.sizeOverLifetime; z.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.EaseInOut(0, 0.45f, 1, 1.35f)); var c = smoke.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, 0.12f), new GradientAlphaKey(0, 1) }); c.color = gr; var iv = smoke.inheritVelocity; iv.enabled = true; iv.mode = ParticleSystemInheritVelocityMode.Initial; iv.curve = 0.42f; }
            if (kart.human) { wind = Ps("Slipstream", A.Particle("kart wind", 3, false), 0.16f, 0.26f, 14, 20, 0.05f, 0.09f, 0, new Color(1, 1, 1, 0.55f), new Vector3(0, 0.75f, 1.9f), new Vector3(0, 180, 0), 0, 60); var s = wind.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(2.5f, 1.3f, 0.1f); var m = wind.main; m.simulationSpace = ParticleSystemSimulationSpace.Local; var r = wind.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.lengthScale = 14; r.velocityScale = 0; }
            TrailRenderer Mark(Vector3 at) { var t = new GameObject("Tyre mark").AddComponent<TrailRenderer>(); t.transform.SetParent(transform, false); t.transform.localPosition = new Vector3(at.x, 0.02f, at.z); t.alignment = LineAlignment.TransformZ; t.sharedMaterial = A.Particle("kart mark", 5, false, new Color(0.13f, 0.10f, 0.17f, 1)); t.time = 3.2f; t.minVertexDistance = 0.22f; t.widthMultiplier = car.rear.y * 0.62f; t.numCapVertices = 0; t.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; t.receiveShadows = false; t.emitting = false; t.autodestruct = false; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0.42f, 0), new GradientAlphaKey(0.30f, 0.6f), new GradientAlphaKey(0, 1) }); t.colorGradient = gr; return t; }
            markL = Mark(rl); markR = Mark(rr);
            foreach (var f in new[] { flameL, flameR }) { var m = f.main; m.simulationSpace = ParticleSystemSimulationSpace.Local; }
        }
        /// <summary>Race cars, cars in the menu and the ghost each have lamps of their own: braking on the road must not light up the others.</summary>
        string Use => kart == null ? " menu" : kart.id >= KartDriver.All.Length ? " ghost" : ""; bool matte;
        /// <summary>
        /// Dahoom's car is painted like his drawings: a picture on the bodywork, colours in the meshes for everything else, four matt materials made by the project set-up, and no clear coat.
        /// Its lamps glow with _Emission: resting 0.5 = the deep red of the drawing, braking 3.4 = bright enough for the bloom on every track. Without the materials (set-up not run yet) it is painted like the other cars.
        /// </summary>
        void Matte(GameAssets A, System.Func<string, Material, Transform, Vector3, GameObject> P)
        {
            if (A.dahoomCarPaint == null || A.dahoomCarTrim == null || A.dahoomCarLight == null || A.dahoomCarDark == null) return; matte = true; dim = 0.5f; lit = 3.4f; brakeMat = A.Copy("kart brake " + who.id + Use, A.dahoomCarLight); brakeMat.SetFloat("_Emission", dim);
            void Put(string part, Material m, UnityEngine.Rendering.ShadowCastingMode shadow) { var g = P("Kart_" + part + "_" + who.id, m, body, Vector3.zero); if (g != null) g.GetComponent<Renderer>().shadowCastingMode = shadow; }
            var on = UnityEngine.Rendering.ShadowCastingMode.On; var off = UnityEngine.Rendering.ShadowCastingMode.Off; var both = UnityEngine.Rendering.ShadowCastingMode.TwoSided; Put("Paint", A.dahoomCarPaint, both); Put("Dark", A.dahoomCarDark, both); Put("Trim", A.dahoomCarTrim, on); Put("Glow", A.dahoomCarLight, off); Put("Brake", brakeMat, off);   // the bodywork is an open shell: without both sides the sun would shine through it
        }
        public Renderer[] Parts => GetComponentsInChildren<Renderer>();

        static readonly Color[] spark = { new Color(1, 1, 1), new Color(0.35f, 0.80f, 1f), new Color(1f, 0.62f, 0.18f), new Color(1f, 0.36f, 0.75f) };
        /// <summary>A system that has nothing to do sleeps until it is needed.</summary>
        static void Rate(ParticleSystem p, float r) { if (r <= 0 && !p.isPlaying) return; var e = p.emission; e.rateOverTime = r; if (r > 0) { if (!p.isPlaying) p.Play(false); } else if (p.particleCount == 0) p.Stop(false, ParticleSystemStopBehavior.StopEmitting); }
        /// <summary>One knock on the springs, for bumps and walls.</summary>
        public void Knock(float side, float front, float up) { leanV += side; diveV += front; heaveV += up; }

        /// <summary>The turbo of a drift has reached its next level: both rear wheels throw a handful of sparks in the new colour.</summary>
        public void Spark(int level) { if (sparkL == null) return; foreach (var s in new[] { sparkL, sparkR }) { var m = s.main; m.startColor = spark[Mathf.Clamp(level, 0, 3)]; s.Emit(5 + 3 * level); } foreach (var s in new[] { streakL, streakR }) { var m = s.main; m.startColor = spark[Mathf.Clamp(level, 0, 3)]; s.Emit(14 + 10 * level); } }
        /// <summary>And here it is let loose: the nose comes up, fire from the pipes.</summary>
        public void Kick(int level) { if (flameL == null) return; diveV -= 16 + 9 * level; flameL.Emit(5 + 4 * level); flameR.Emit(5 + 4 * level); }

        /// <summary>A blow from outside: the body tips away from it. way is where the car was pushed, in the world.</summary>
        public void Struck(Vector3 way, float power) { Vector3 l = transform.InverseTransformDirection(way); float p = Mathf.Min(power, 11), soft = Mathf.Lerp(0.6f, 1.25f, Mathf.InverseLerp(260, 85, car.spring)); leanV += -l.x * p * 15 * soft; diveV += l.z * p * 11 * soft; heaveV += 0.05f * p; }

        void Springs(float dt, float wantLean, float wantDive)
        {
            int n = Mathf.Max(1, Mathf.CeilToInt(dt / 0.008f)); float h = dt / n, k = car.spring, c = car.damp; for (int i = 0; i < n; i++) { leanV += ((wantLean - lean) * k - leanV * c) * h; lean += leanV * h; diveV += ((wantDive - dive) * k - diveV * c) * h; dive += diveV * h; heaveV += (-heave * k * 1.6f - heaveV * c * 1.2f) * h; heave += heaveV * h; }
            lean = Mathf.Clamp(lean, -13, 13); dive = Mathf.Clamp(dive, -10, 10); heave = Mathf.Clamp(heave, -0.10f, 0.09f);
        }

        /// <summary>a = how far we are between the last two physics steps.</summary>
        public void Tick(float dt, float a, KartTrack t)
        {
            if (kart == null) { Menu(dt); return; } var k = kart; Vector3 p = Vector3.Lerp(k.last, k.pos, a); if (k.back > 0.25f) { float q = Mathf.Clamp01((k.back - 0.25f) / 0.75f); p.y += 2.6f * q * q; } float yaw = (k.lastYaw + KartTrack.Turn(k.lastYaw, k.Yaw) * a) * Mathf.Rad2Deg;
            spinYaw = k.spin > 0 ? (Kart.SpinTime - k.spin) / Kart.SpinTime : 0; float sp = spinYaw > 0 ? 720 * (1 - Mathf.Pow(1 - spinYaw, 2)) : 0; float tr = k.trick > 0 ? 360 * Mathf.SmoothStep(0, 1, 1 - k.trick / 0.62f) : 0;
            float head = t.Heading(k.s), along = Mathf.Cos(k.Yaw - head), slope = k.grounded ? -Mathf.Atan2(t.Ground(k.s + 0.6f) - t.Ground(k.s - 0.6f), 1.2f) * Mathf.Rad2Deg : Mathf.Clamp(-k.vy * 2.2f, -16, 20); pitch = Mathf.Lerp(pitch, slope * along, 1 - Mathf.Exp(-dt * (k.grounded ? 14 : 5))); transform.SetPositionAndRotation(p, Quaternion.Euler(pitch, yaw + sp + tr * Mathf.Sign(k.steer + 0.01f), 0));
            // ---- body on its springs ----
            accel = Mathf.Lerp(accel, dt > 0 ? Mathf.Clamp((k.speed - lastSpeed) / dt, -40, 40) : 0, 1 - Mathf.Exp(-dt * 14)); lastSpeed = k.speed; if (k.landed > 0) { heaveV -= Mathf.Min(k.landed, 9) * 0.16f; diveV += k.landed * 2.2f; k.landed = 0; } bool rough = k.grounded && Mathf.Abs(k.lat) > t.At(t.W, k.s) && Mathf.Abs(k.speed) > 2;
            Springs(dt, Mathf.Clamp(k.sideAcc * car.lean, -11, 11), Mathf.Clamp(-accel * car.dive, -6, 7)); float buzz = Mathf.Sin(Time.time * 61 + k.id) * 0.0022f, sq = k.squash; body.localPosition = new Vector3(0, buzz + heave, 0); body.localRotation = Quaternion.Euler(dive, 0, lean); float wantFlat = k.flat > 0 ? 1 : 0; flatV += ((wantFlat - flat) * 260 - flatV * 17) * Mathf.Min(dt, 0.03f); flat = Mathf.Clamp(flat + flatV * Mathf.Min(dt, 0.03f), -0.35f, 1.15f); body.localScale = new Vector3(1 + sq * 0.05f + flat * 0.16f, 1 - sq * 0.08f - flat * 0.46f, 1 + sq * 0.05f + flat * 0.10f);
            // ---- wheels: each on its own bit of ground ----
            bool braking = k.input.gas < -0.1f && k.speed > 3 && k.spin <= 0; stop = Mathf.MoveTowards(stop, braking ? 1 : 0, dt * 9); brakeMat.SetFloat("_Emission", Mathf.Lerp(dim, lit, stop)); Vector3 tf = new Vector3(Mathf.Sin(head), 0, Mathf.Cos(head)); float st = k.driftSide != 0 ? k.steer * 13 - k.slip * Mathf.Rad2Deg * 0.85f : k.steer * 25; float slips = 0;
            for (int i = 0; i < 4; i++)
            {
                Vector3 at = WheelAt(i); float want; if (!k.grounded) want = -0.07f; else { Vector3 o = transform.rotation * new Vector3(at.x, 0, at.z); want = t.Ground(k.s + Vector3.Dot(o, tf)) - (p.y + o.y); if (rough) want += (Mathf.PerlinNoise(k.s * 1.9f + at.z * 2, k.lat * 1.9f + at.x * 3 + 40) - 0.45f) * 0.13f; want = Mathf.Clamp(want, -0.08f, 0.10f); }
                travel[i] = Mathf.Lerp(travel[i], want, 1 - Mathf.Exp(-dt * 26)); hubs[i].localPosition = at + Vector3.up * travel[i]; float turn = k.speed; if (i > 1 && k.wheelspin > 0) turn += k.wheelspin * 13; if (i < 2 && stop > 0.5f && k.speed > 8) turn *= 0.35f; roll[i] = Mathf.Repeat(roll[i] + turn * dt / at.y * Mathf.Rad2Deg, 360); slips += travel[i];
            }
            if (rough) { heaveV += (slips * 0.25f - heave) * dt * 60; leanV += (travel[1] + travel[3] - travel[0] - travel[2]) * dt * 900; } front = Mathf.Lerp(front, Mathf.Clamp(st, -33, 33), 1 - Mathf.Exp(-dt * 18)); Turn(front); wheel.localRotation = Quaternion.Euler(0, 0, -Mathf.Clamp(k.steer - k.slip * 0.5f * (k.driftSide != 0 ? 1 : 0), -1, 1) * WheelTurn);
            rig.wind = Mathf.Clamp01(Mathf.Abs(k.speed) / 20); if (rig.Asleep) rig.Doze(dt, k.spin); else Drive(dt); Color c = spark[k.driftLevel]; float less = k.human ? 1 : 0.5f; void Sp(ParticleSystem s, bool outer) { var m = s.main; m.startColor = c; float big = 1 + 0.22f * k.driftLevel; m.startSize = new ParticleSystem.MinMaxCurve(0.10f * big, 0.24f * big); Rate(s, k.driftSide != 0 && k.grounded ? (k.driftLevel > 0 ? 16 + 8 * k.driftLevel : 0) * (outer ? 1.3f : 0.7f) : 0); } Sp(sparkL, k.driftSide > 0); Sp(sparkR, k.driftSide < 0); void Hot(ParticleSystem s, ParticleSystem g, bool outer) { bool on = k.driftSide != 0 && k.grounded; var m = s.main; m.startColor = c; Rate(s, on ? (k.driftLevel > 0 ? 70 + 45 * k.driftLevel : 34) * less * (outer ? 1.25f : 0.75f) : 0); m = g.main; m.startColor = c; Rate(g, on && k.driftLevel > 0 ? 34 * less : 0); } Hot(streakL, glowL, k.driftSide > 0); Hot(streakR, glowR, k.driftSide < 0);   // the outer wheel carries the car
            { var m = smoke.main; Color sc = k.driftSide != 0 ? Color.Lerp(Color.white, c, k.driftLevel > 0 ? 0.30f : 0) : Color.white; sc.a = 0.55f; m.startColor = sc; }
            float fl = k.boost > 0 ? 90 : 0; Rate(flameL, fl); Rate(flameR, fl); bool slipping = k.grounded && k.slide > 0.3f && k.back <= 0; Rate(dust, rough ? 20 + 26 * k.slide : 0); Rate(smoke, slipping && !rough ? (k.driftSide != 0 ? 70 + 60 * Mathf.Clamp01(Mathf.Abs(k.slip) / 0.75f) : 62) * k.slide * less : 0); if (markL.emitting != (slipping && !rough)) markL.emitting = markR.emitting = slipping && !rough; foreach (var m in new[] { markL, markR }) { m.transform.rotation = Quaternion.LookRotation(Vector3.up, transform.forward); } if (wind != null) Rate(wind, k.draft > 0.45f ? 46 * k.draft : k.boost > 0 ? 34 : 0);
            bool vis = k.gone ? CarriedOff(k) : k.safe <= 0 || k.spin > 0 || k.back > 0 || k.shield > 0 || k.blast > 0 || Mathf.Repeat(k.safe * 7, 1) > 0.38f; if (vis != shownNow) { shownNow = vis; if (solid == null) solid = GetComponentsInChildren<Renderer>(true).Where(r => !(r is ParticleSystemRenderer) && !(r is TrailRenderer) && !r.transform.IsChildOf(rig.transform)).ToArray(); foreach (var r in solid) r.forceRenderingOff = !vis; rig.Show(vis); }
        }
        void Drive(float dt) => rig.Pose(dt, cabin, wheel, kart.steer * 0.8f + kart.driftSide * 0.35f, accel / 14, kart.spin);
        public static bool Rest = true;   // the measuring tool can keep everybody awake
        /// <summary>Called when the camera stands where this picture is taken from: the driver of a car behind it or beside the picture sleeps, and is awake in the very picture that shows him again.</summary>
        public void Watch(Camera eye)
        {
            if (kart == null || kart.human || !Rest) return; var e = eye.transform; Vector3 d = transform.position - e.position; float z = Vector3.Dot(d, e.forward), room = rig.Asleep ? 6 : 8; bool seen = z > -room && Mathf.Abs(Vector3.Dot(d, e.right)) < Mathf.Max(0, z) * Mathf.Tan(eye.fieldOfView * 0.5f * Mathf.Deg2Rad) * eye.aspect + room;
            if (seen != rig.Asleep) return; rig.Sleep(!seen); if (seen) Drive(0);
        }
        /// <summary>Someone who is out stays visible until the balloon has carried the car away.</summary>
        static bool CarriedOff(Kart k) => k.world.clock - k.goneAt < 5.5f;
        bool shownNow = true; Renderer[] solid;
        void Turn(float st) { for (int i = 0; i < 4; i++) { bool left = i % 2 == 0; hubs[i].localRotation = Quaternion.Euler(0, (i < 2 ? st : 0) + (left ? 0 : 180), 0); wheels[i].localRotation = Quaternion.Euler(left ? roll[i] : -roll[i], 0, 0); } }
        void Menu(float dt)
        {
            idle += dt; float s = menuSteer + (still ? 0 : Mathf.Sin(idle * 0.9f + who.id.Length) * 0.35f), k = still ? 1 : 0; Springs(dt, still ? 0 : s * 1.2f, 0); body.localPosition = new Vector3(0, still ? 0 : Mathf.Sin(idle * 47) * 0.0022f + heave, 0); if (stop != menuBrake) { stop = menuBrake; brakeMat.SetFloat("_Emission", Mathf.Lerp(dim, lit, stop)); } body.localRotation = Quaternion.Euler(dive, 0, lean); Turn(s * 24); wheel.localRotation = Quaternion.Euler(0, 0, -s * WheelTurn * Mathf.Lerp(0.9f, 1, k)); if (cheer && !rigCheer) heaveV += 0.55f; rigCheer = cheer; rig.Cheer(cheer); rig.Pose(dt, cabin, wheel, s * Mathf.Lerp(0.6f, 0.8f, k), 0, 0);
        }
        bool rigCheer;
    }
}
