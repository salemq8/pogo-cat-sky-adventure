using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>One of the four characters sitting in a kart. Uses their original models, clips and faces; seat, wheel and pedals are held by two-bone IK.</summary>
    public class KartDriverRig : MonoBehaviour
    {
        public enum Face { Calm, Happy, Hurt } Transform model, pelvis, chest, spine, head, neck; readonly Transform[] ua = new Transform[2], la = new Transform[2], ha = new Transform[2], ul = new Transform[2], ll = new Transform[2], ft = new Transform[2]; Animation anim; string rest, win; KartDriver who; bool cat, human; float faceFor, blink, nextBlink = 2, ik = 1, lean, nod, headYaw; Face face; bool cheering;
        readonly List<(SkinnedMeshRenderer r, int i, string n)> shapes = new List<(SkinnedMeshRenderer, int, string)>(); readonly Dictionary<string, float> shown = new Dictionary<string, float>(); Renderer eyesOpen, eyesHappy, eyesDizzy, smile, mouthOpen; Transform[] catEyes; Vector3[] eyeScale;
        public Transform Head => head; public Transform Hand(int s) => ha[s]; public Transform Pelvis => pelvis; public float GripError { get; private set; }

        public static KartDriverRig Create(Transform kart, KartDriver d) { var g = new GameObject("Driver " + d.id); g.transform.SetParent(kart, false); var r = g.AddComponent<KartDriverRig>(); r.who = d; r.Build(); return r; }

        void Build()
        {
            var A = GameAssets.I; cat = who.id == "cat"; human = who.id == "salem" || who.id == "omar"; GameObject src; AnimationClip[] clips; System.Func<string, Material> mat;
            switch (who.id)
            {
                case "basbousa": src = A.basModel; clips = A.basClips; { var body = A.Textured("basbousa", A.basColor, 0.6f, 0.03f, 0.17f); body.SetColor("_Color", new Color(1.10f, 1.09f, 1.08f)); var eyes = A.Textured("basbousa eyes", A.basEyes, 0.05f, 0.3f, 0.12f); var gear = A.Toon("basbousa gear", 0.45f, 0.8f, 0.05f); var fur = A.Toon("basbousa fur", 0.5f, 0.1f, 0.15f); mat = n => n.StartsWith("Bas_Eye") ? eyes : n == "Bas_Gear" ? gear : n == "Bas_Fur" ? fur : body; } break;
                case "salem": src = A.salemModel; clips = A.salemClips; { var body = A.Textured("salem", A.salemColor, 0.55f, 0.04f, 0.07f); var eyes = A.Textured("salem eyes", A.salemEyes, 0.05f, 0.25f, 0.10f); mat = n => n == "Salem_Eyes" ? eyes : body; } break;
                case "omar": { var npc = A.omarPrefab.GetComponent<OmarNpc>(); src = A.omarPrefab.transform.GetChild(0).gameObject; clips = npc.clips; mat = n => n == "Omar_Eyes" ? npc.eyesMaterial : npc.bodyMaterial; } break;
                default: src = A.catModel; clips = A.catClips; { var fur = A.Toon("fur", 0.75f, 0, 0.05f, null, 0.6f); var gear = A.Toon("gear", 0.6f, 0.45f); var eye = A.Toon("eye", 0.2f, 0.95f, 0.1f); mat = n => n == "Cat_EyesOpen" ? eye : n == "Cat_Gear" ? gear : fur; } break;
            }
            model = Instantiate(src, transform).transform; model.name = "Model"; model.localPosition = Vector3.zero; model.localRotation = Quaternion.identity; model.localScale = Vector3.one * (human ? 0.74f : 0.98f); foreach (var c in model.GetComponentsInChildren<Collider>()) Destroy(c);
            foreach (var r in model.GetComponentsInChildren<Renderer>(true))
            {
                if (r.name == "Omar_Far") { r.enabled = false; continue; } r.sharedMaterial = mat(r.name); r.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off; r.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off; if (r.name.Contains("Eye")) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                if (r is SkinnedMeshRenderer s) { s.updateWhenOffscreen = true; var m = s.sharedMesh; for (int i = 0; i < m.blendShapeCount; i++) { string n = m.GetBlendShapeName(i); int dot = n.LastIndexOf('.'); shapes.Add((s, i, dot >= 0 ? n.Substring(dot + 1) : n)); } }
                switch (r.name) { case "Cat_EyesOpen": eyesOpen = r; break; case "Cat_EyesHappy": eyesHappy = r; break; case "Cat_EyesDizzy": eyesDizzy = r; break; case "Cat_MouthSmile": smile = r; break; case "Cat_MouthOpen": mouthOpen = r; break; }
            }
            var all = model.GetComponentsInChildren<Transform>(true); Transform F(string n) => all.FirstOrDefault(x => x.name == n); pelvis = F("pelvis"); spine = F("spine"); chest = F("chest"); neck = F("neck"); head = F("head"); string[] sd = { ".L", ".R" };
            for (int i = 0; i < 2; i++) { ua[i] = F("upperarm" + sd[i]); la[i] = F("lowerarm" + sd[i]); ha[i] = F("hand" + sd[i]); ul[i] = F("upperleg" + sd[i]); ll[i] = F("lowerleg" + sd[i]); ft[i] = F("foot" + sd[i]); } if (cat) { catEyes = new[] { F("eye.L"), F("eye.R") }; eyeScale = catEyes.Select(e => e != null ? e.localScale : Vector3.one).ToArray(); }
            anim = model.GetComponent<Animation>(); if (anim == null) anim = model.gameObject.AddComponent<Animation>(); anim.playAutomatically = false; anim.cullingType = AnimationCullingType.AlwaysAnimate; string Short(string n) => n.Contains("|") ? n.Substring(n.LastIndexOf('|') + 1) : n; foreach (var c in clips) if (anim.GetClip(Short(c.name)) == null) anim.AddClip(c, Short(c.name));
            rest = human ? "Idle" : "Ride"; win = who.id == "salem" ? "Celebrate" : who.id == "omar" ? "Cheer" : "Victory"; foreach (AnimationState s in anim) s.wrapMode = WrapMode.Loop; anim.Play(rest); anim[rest].time = who.id.Length * 0.37f; SetFace(Face.Calm, 0);
        }

        public void SetFace(Face f, float t)
        {
            face = f; faceFor = t; if (cat) { eyesOpen.enabled = f == Face.Calm; eyesHappy.enabled = f == Face.Happy; eyesDizzy.enabled = f == Face.Hurt; bool open = f != Face.Calm; smile.enabled = !open; mouthOpen.enabled = open; }
        }
        /// <summary>Hands off the wheel and celebrate; keeps sitting.</summary>
        public void Cheer(bool on) { if (cheering == on) return; cheering = on; anim.CrossFade(on ? win : rest, 0.25f); SetFace(on ? Face.Happy : Face.Calm, on ? 999 : 0); }

        void Shape(string n, float want, float dt) { shown.TryGetValue(n, out float v); v = Mathf.MoveTowards(v, want, dt * (n.StartsWith("Blink") ? 18 : 7)); shown[n] = v; foreach (var s in shapes) if (s.n == n) s.r.SetBlendShapeWeight(s.i, v * 100); }

        /// <summary>Runs after the clip has posed the body. seat, wheel and pedals are in kart space.</summary>
        public void Pose(float dt, Transform kart, Transform wheel, float steer, float accel, float hurt)
        {
            if (model == null) return; ik = Mathf.MoveTowards(ik, cheering || hurt > 0 ? 0 : 1, dt * 5); lean = Mathf.Lerp(lean, steer, 1 - Mathf.Exp(-dt * 7)); nod = Mathf.Lerp(nod, Mathf.Clamp(accel, -1, 1), 1 - Mathf.Exp(-dt * 6)); headYaw = Mathf.Lerp(headYaw, steer * 26, 1 - Mathf.Exp(-dt * 8));
            Vector3 right = kart.right, up = kart.up, fwd = kart.forward; Vector3 seat = human ? new Vector3(0, 0.44f, -0.15f) : new Vector3(0, 0.50f, -0.10f);
            // hips on the seat, facing forward whatever the clip does with them
            Vector3 hf = Vector3.ProjectOnPlane(ul[1].position - ul[0].position, up); if (hf.sqrMagnitude > 1e-6f) { Vector3 f = Vector3.Cross(hf, up); pelvis.rotation = Quaternion.AngleAxis(Mathf.Clamp(Vector3.SignedAngle(f, fwd, up), -90, 90), up) * pelvis.rotation; } model.position += kart.TransformPoint(seat) - pelvis.position;
            void Turn(Transform b, Vector3 ax, float deg) { if (b != null) b.rotation = Quaternion.AngleAxis(deg, ax) * b.rotation; } float wob = hurt > 0 ? Mathf.Sin(Time.time * 26) * 9 : 0;
            Turn(spine != null ? spine : chest, right, (human ? 7 : 3) - nod * 5); Turn(chest, fwd, -lean * 9 + wob); if (neck != null) Turn(neck, right, -3); Turn(head, up, headYaw); Turn(head, fwd, lean * 5 - wob * 1.6f); Turn(head, right, human ? -4 : -2);
            float reach = human ? 0.040f : 0.018f; GripError = 0; for (int s = 0; s < 2; s++)
            {
                float side = s == 0 ? -1 : 1; Vector3 knee = up + right * side * 0.35f + fwd * 0.2f; Solve(ul[s], ll[s], ft[s], kart.TransformPoint(new Vector3(side * (human ? 0.13f : 0.11f), human ? 0.30f : 0.36f, human ? 0.19f : 0.13f)), knee, 1); if (ft[s] != null) ft[s].rotation = Quaternion.FromToRotation(ft[s].position - ll[s].position, ft[s].position - ll[s].position) * ft[s].rotation;
                if (ik > 0.001f) { Vector3 rim = wheel.TransformPoint(new Vector3(side * 0.128f, 0.03f, -0.012f)), back = (ua[s].position - rim).normalized; Vector3 target = rim + back * reach; Solve(ua[s], la[s], ha[s], target, -up * 0.9f + right * side * 0.7f - fwd * 0.1f, ik); GripError = Mathf.Max(GripError, Vector3.Distance(ha[s].position, target)); if (human) { Vector3 along = rim + fwd * 0.05f - ha[s].position, now = ha[s].TransformDirection(Vector3.up); ha[s].rotation = Quaternion.Slerp(ha[s].rotation, Quaternion.FromToRotation(now, along) * ha[s].rotation, ik * 0.55f); } }
            }
            // face
            if (faceFor > 0) { faceFor -= dt; if (faceFor <= 0) SetFace(Face.Calm, 0); } nextBlink -= dt; if (nextBlink < 0) { nextBlink = Random.Range(1.8f, 4.6f); blink = 0.14f; } blink = Mathf.Max(0, blink - dt); bool shut = blink > 0 && face == Face.Calm;
            if (cat) { for (int i = 0; i < 2; i++) if (catEyes[i] != null) { var e = eyeScale[i]; e.y *= shut ? 0.1f : 1; catEyes[i].localScale = e; } }
            else { Shape("Blink", shut || face == Face.Hurt ? 1 : 0, dt); Shape("BlinkL", shut || face == Face.Hurt ? 1 : 0, dt); Shape("BlinkR", shut || face == Face.Hurt ? 1 : 0, dt); Shape("Happy", face == Face.Happy ? 0.9f : 0, dt); Shape("Smile", face == Face.Hurt ? 0 : face == Face.Happy ? 1 : 0.45f, dt); Shape("Open", face == Face.Calm ? 0 : 0.75f, dt); Shape("BrowUp", face == Face.Hurt ? 0.8f : 0, dt); Shape("Wide", 0, dt); }
        }

        static void Solve(Transform a, Transform m, Transform e, Vector3 target, Vector3 pole, float w)
        {
            if (a == null || m == null || e == null) return; Vector3 pa = a.position, pm = m.position, pe = e.position; target = Vector3.Lerp(pe, target, w); float l1 = (pm - pa).magnitude, l2 = (pe - pm).magnitude; Vector3 d = target - pa; float dist = Mathf.Clamp(d.magnitude, Mathf.Abs(l1 - l2) + 0.002f, l1 + l2 - 0.002f); d.Normalize();
            Vector3 n = Vector3.ProjectOnPlane(pole, d).normalized; float cos = Mathf.Clamp((l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist), -1, 1); Vector3 knee = pa + d * (cos * l1) + n * (Mathf.Sqrt(Mathf.Max(0, 1 - cos * cos)) * l1);
            a.rotation = Quaternion.FromToRotation(pm - pa, knee - pa) * a.rotation; m.rotation = Quaternion.FromToRotation(e.position - m.position, pa + d * dist - m.position) * m.rotation;
        }
    }

    /// <summary>A kart with its driver, wheels, sparks, flames and bubble. Without a race kart behind it, it just stands there looking good (menus).</summary>
    public class KartVisual : MonoBehaviour
    {
        public KartDriver who; public Kart kart; public KartDriverRig rig; public Transform body, wheel; readonly Transform[] wheels = new Transform[4], steerers = new Transform[2]; float roll, tilt, pitch, lastSpeed, accel, spinYaw, bounce, idle; ParticleSystem sparkL, sparkR, flameL, flameR, dust, bubble, trail; Transform shadow; public float menuSteer; public bool cheer;
        public static Vector3 WheelAt(int i) => i < 2 ? new Vector3(i == 0 ? -0.52f : 0.52f, 0.235f, 0.60f) : new Vector3(i == 2 ? -0.55f : 0.55f, 0.275f, -0.56f);

        public static KartVisual Create(Transform parent, KartDriver d, Kart k)
        {
            var g = new GameObject("Kart " + d.id); g.transform.SetParent(parent, false); var v = g.AddComponent<KartVisual>(); v.who = d; v.kart = k; v.Build(); return v;
        }
        void Build()
        {
            var A = GameAssets.I; body = new GameObject("Body").transform; body.SetParent(transform, false); GameObject P(string n, Material m, Transform p, Vector3 at) => LevelArt.Mesh(p, A.Prop(n), m, at, Quaternion.identity, Vector3.one, n);
            var trim = A.Toon("kart trim", 0.4f, 0.35f, 0.03f); var paint = A.Toon("kart paint " + who.id, who.gloss ? 0.35f : 0.6f, 0.72f, who.gloss ? 0 : 0.05f, who.paint); if (who.gloss) paint.EnableKeyword("_CAR_PAINT"); P("Kart_Paint", paint, body, Vector3.zero); P("Kart_Accent", A.Toon("kart accent " + who.id, 0.5f, 0.55f, 0.04f, who.accent), body, Vector3.zero); P("Kart_Trim", trim, body, Vector3.zero); P("Kart_Deco_" + who.id, A.Toon("kart deco", 0.55f, 0.35f, 0.08f), body, Vector3.zero);
            var sw = new GameObject("Steering").transform; sw.SetParent(body, false); sw.localPosition = new Vector3(0, 0.665f, 0.155f); sw.localRotation = Quaternion.Euler(28, 0, 0); wheel = P("Kart_Steer", trim, sw, Vector3.zero).transform;
            for (int i = 0; i < 4; i++) { Transform holder = transform; if (i < 2) { holder = steerers[i] = new GameObject("Steer").transform; holder.SetParent(transform, false); holder.localPosition = WheelAt(i); } wheels[i] = P(i < 2 ? "Kart_WheelF" : "Kart_WheelR", trim, holder, i < 2 ? Vector3.zero : WheelAt(i)).transform; }
            rig = KartDriverRig.Create(body, who); if (kart == null) return;
            ParticleSystem Ps(string n, Material m, float l0, float l1, float v0, float v1, float s0, float s1, float grav, ParticleSystem.MinMaxGradient c, Vector3 at, Vector3 rot, float angle) { var ps = Fx.Make(n, transform, m, l0, l1, v0, v1, s0, s1, grav, c, 160); ps.transform.localPosition = at; ps.transform.localRotation = Quaternion.Euler(rot); var s = ps.shape; s.shapeType = ParticleSystemShapeType.Cone; s.angle = angle; s.radius = 0.06f; ps.Play(); return ps; }
            var star = A.Particle("star", 2); var puff = A.Particle("puff", 4); var hot = A.Particle("kart fire", 0, true); sparkL = Ps("Spark L", star, 0.18f, 0.42f, 2.2f, 5.0f, 0.10f, 0.24f, 0.7f, Color.white, new Vector3(-0.55f, 0.08f, -0.68f), new Vector3(-28, 200, 0), 26); sparkR = Ps("Spark R", star, 0.18f, 0.42f, 2.2f, 5.0f, 0.10f, 0.24f, 0.7f, Color.white, new Vector3(0.55f, 0.08f, -0.68f), new Vector3(-28, 160, 0), 26);
            flameL = Ps("Flame L", hot, 0.09f, 0.20f, 2.2f, 4.2f, 0.16f, 0.34f, 0, Fx.Mix("FFF2A8", "FF9A3D", "FF5A3D"), new Vector3(-0.18f, 0.66f, -1.05f), new Vector3(-12, 180, 0), 7); flameR = Ps("Flame R", hot, 0.09f, 0.20f, 2.2f, 4.2f, 0.16f, 0.34f, 0, Fx.Mix("FFF2A8", "FF9A3D", "FF5A3D"), new Vector3(0.18f, 0.66f, -1.05f), new Vector3(-12, 180, 0), 7);
            dust = Ps("Dust", puff, 0.30f, 0.55f, 0.6f, 1.5f, 0.12f, 0.26f, -0.10f, Fx.Mix("FFFFFF", "FFF3DE"), new Vector3(0, 0.24f, -0.80f), new Vector3(-40, 180, 0), 40); { var s = dust.shape; s.shapeType = ParticleSystemShapeType.Box; s.scale = new Vector3(1.1f, 0.1f, 0.1f); }
            foreach (var f in new[] { flameL, flameR }) { var m = f.main; m.simulationSpace = ParticleSystemSimulationSpace.Local; }
            bubble = Fx.Make("Bubble", transform, A.Particle("kart bubble", 1, false, new Color(0.62f, 0.93f, 1f, 0.80f), true), 1000, 1000, 0, 0, 2.55f, 2.55f, 0, Color.white, 3); { var m = bubble.main; m.simulationSpace = ParticleSystemSimulationSpace.Local; m.startRotation = 0; var s = bubble.shape; s.enabled = false; var z = bubble.sizeOverLifetime; z.enabled = false; bubble.transform.localPosition = new Vector3(0, 0.80f, 0); bubble.gameObject.SetActive(false); }
        }
        public Renderer[] Parts => GetComponentsInChildren<Renderer>();

        static readonly Color[] spark = { new Color(1, 1, 1), new Color(0.35f, 0.80f, 1f), new Color(1f, 0.62f, 0.18f), new Color(1f, 0.36f, 0.75f) };
        static void Rate(ParticleSystem p, float r) { var e = p.emission; e.rateOverTime = r; }

        /// <summary>a = how far we are between the last two physics steps.</summary>
        public void Tick(float dt, float a, KartTrack t)
        {
            if (kart == null) { Menu(dt); return; } var k = kart; Vector3 p = Vector3.Lerp(k.last, k.pos, a); float yaw = (k.lastYaw + KartTrack.Turn(k.lastYaw, k.Yaw) * a) * Mathf.Rad2Deg;
            spinYaw = k.spin > 0 ? (1.05f - k.spin) / 1.05f : 0; float sp = spinYaw > 0 ? 1080 * (1 - Mathf.Pow(1 - spinYaw, 2)) : 0; float tr = k.trick > 0 ? 360 * Mathf.SmoothStep(0, 1, 1 - k.trick / 0.62f) : 0;
            float slope = 0; if (k.grounded) slope = -Mathf.Atan2(t.Ground(k.s + 0.6f) - t.Ground(k.s - 0.6f), 1.2f) * Mathf.Rad2Deg; else slope = Mathf.Clamp(-k.vy * 2.2f, -16, 20); pitch = Mathf.Lerp(pitch, slope * Mathf.Cos((k.Yaw - t.Heading(k.s))), 1 - Mathf.Exp(-dt * 12)); transform.SetPositionAndRotation(p, Quaternion.Euler(pitch, yaw + sp + tr * Mathf.Sign(k.steer + 0.01f), 0));
            accel = Mathf.Lerp(accel, dt > 0 ? (k.speed - lastSpeed) / dt : 0, 1 - Mathf.Exp(-dt * 8)); lastSpeed = k.speed; float drift = k.driftSide; tilt = Mathf.Lerp(tilt, Mathf.Clamp(k.steer * 3.5f + drift * 5.5f, -10, 10) * Mathf.Clamp01(k.speed / 8), 1 - Mathf.Exp(-dt * 9)); bounce += dt * (6 + Mathf.Abs(k.speed) * 1.6f); bool rough = k.grounded && Mathf.Abs(k.lat) > t.At(t.W, k.s) && k.speed > 2;
            float jig = Mathf.Sin(bounce) * (rough ? 0.028f : 0.006f), sq = k.squash; body.localPosition = new Vector3(0, jig - sq * 0.10f, 0); body.localRotation = Quaternion.Euler(Mathf.Clamp(-accel * 0.28f, -5, 5), 0, tilt); body.localScale = new Vector3(1 + sq * 0.10f, 1 - sq * 0.16f, 1 + sq * 0.10f);
            roll += k.speed * dt / 0.255f * Mathf.Rad2Deg; float st = k.steer * 26 - drift * 14; Turn(st); wheel.localRotation = Quaternion.Euler(0, 0, -k.steer * 62);
            rig.Pose(dt, body, wheel, k.steer * 0.8f + drift * 0.35f, accel / 14, k.spin); Color c = spark[k.driftLevel]; void Sp(ParticleSystem s) { var m = s.main; m.startColor = c; Rate(s, k.driftSide != 0 && k.grounded ? (k.driftLevel > 0 ? 70 : 22) : 0); } Sp(sparkL); Sp(sparkR); float fl = k.boost > 0 ? 90 : 0; Rate(flameL, fl); Rate(flameR, fl); Rate(dust, rough ? 34 : k.driftSide != 0 && k.grounded ? 16 : 0);
            bool bub = k.shield > 0 || k.back > 0; if (bub != bubble.gameObject.activeSelf) { bubble.gameObject.SetActive(bub); if (bub) { bubble.Clear(); bubble.Emit(1); } } if (k.shield > 0 && k.shield < 1.5f) bubble.transform.localScale = Vector3.one * (Mathf.Repeat(k.shield * 5, 1) < 0.5f ? 0.92f : 1); bool vis = k.safe <= 0 || k.spin > 0 || k.back > 0 || k.shield > 0 || Mathf.Repeat(k.safe * 7, 1) > 0.38f; if (vis != shownNow) { shownNow = vis; if (solid == null) solid = GetComponentsInChildren<Renderer>(true).Where(r => !(r is ParticleSystemRenderer)).ToArray(); foreach (var r in solid) r.forceRenderingOff = !vis; }
        }
        bool shownNow = true; Renderer[] solid;
        void Turn(float st) { for (int i = 0; i < 2; i++) steerers[i].localRotation = Quaternion.Euler(0, st, 0); for (int i = 0; i < 4; i++) wheels[i].localRotation = Quaternion.Euler(roll, 0, 0); }
        void Menu(float dt)
        {
            idle += dt; bounce += dt * 26; body.localPosition = new Vector3(0, Mathf.Sin(bounce) * 0.0035f, 0); float s = menuSteer + Mathf.Sin(idle * 0.9f + who.id.Length) * 0.35f; Turn(s * 24); wheel.localRotation = Quaternion.Euler(0, 0, -s * 55); rig.Cheer(cheer); rig.Pose(dt, body, wheel, s * 0.6f, 0, 0);
        }
    }
}
