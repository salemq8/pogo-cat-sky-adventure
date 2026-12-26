using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Keeps a chain of bones (end of a scarf, tail) outside of round bars that stand for arms, chest or a case on the back.
    /// Works after animation and sway have posed the bones: joints are pushed out, lengths stay, bones turn to the new joints.
    /// </summary>
    public class SoftChain
    {
        readonly Transform[] b; readonly Vector3 tip; readonly Vector3[] p, q; readonly float[] len; readonly float m0, m1; readonly int first;
        public readonly List<(Transform a, Transform b, float r)> bars = new List<(Transform, Transform, float)>();

        /// <param name="tipLength">Length of the last bone in metres of the model.</param>
        public SoftChain(Transform[] bones, float tipLength, float marginRoot, float marginTip, int firstMoved = 1)
        {
            b = bones; int n = b.Length; Vector3 along = b[n - 1].localPosition.normalized; tip = along * tipLength; p = new Vector3[n + 1]; q = new Vector3[n + 1]; len = new float[n]; m0 = marginRoot; m1 = marginTip; first = firstMoved;
        }
        public SoftChain Around(Transform a, Transform e, float r) { if (a != null && e != null) bars.Add((a, e, r)); return this; }

        /// <summary>Largest correction in metres (0 = nothing was in the way).</summary>
        public float Follow(float scale, int rounds = 10)
        {
            int n = b.Length; for (int i = 0; i < n; i++) p[i] = b[i].position; p[n] = b[n - 1].TransformPoint(tip); bool touched = false; for (int i = 0; i <= n; i++) q[i] = p[i]; for (int i = 0; i < n; i++) len[i] = (p[i + 1] - p[i]).magnitude;
            for (int it = 0; it < rounds; it++)
            {
                bool hit = false; for (int i = first; i <= n; i++) for (int half = 0; half < 2; half++)
                {
                    float h = half == 0 ? 0.5f : 1; Vector3 c = Vector3.LerpUnclamped(q[i - 1], q[i], h); float margin = Mathf.Lerp(m0, m1, (i - 1 + h) / n);
                    for (int k = 0; k < bars.Count; k++)
                    {
                        Vector3 a = bars[k].a.position, ab = bars[k].b.position - a; float t = Mathf.Clamp01(Vector3.Dot(c - a, ab) / Mathf.Max(1e-8f, ab.sqrMagnitude)); Vector3 o = c - (a + ab * t); float d = o.magnitude, w = (bars[k].r + margin) * scale;
                        if (d < w && d > 1e-6f) { q[i] += o * ((w - d) / d * (half == 0 ? 1.2f : 1)); hit = touched = true; }
                    }
                }
                if (!hit) break; for (int i = 1; i <= n; i++) { Vector3 v = q[i] - q[i - 1]; q[i] = q[i - 1] + v * (len[i - 1] / Mathf.Max(1e-6f, v.magnitude)); }
            }
            if (!touched) return 0; float moved = 0;
            for (int i = 0; i < n; i++) { Vector3 old = (i < n - 1 ? b[i + 1].position : b[i].TransformPoint(tip)) - b[i].position; b[i].rotation = Quaternion.FromToRotation(old, q[i + 1] - q[i]) * b[i].rotation; moved = Mathf.Max(moved, (q[i + 1] - p[i + 1]).magnitude); }
            return moved;
        }
        /// <summary>Deepest point of the middle line inside a bar, in metres (0 = free), for the tests.</summary>
        public float Depth(float scale)
        {
            float worst = 0; int n = b.Length; for (int i = first; i <= n; i++) { Vector3 c = i < n ? b[i].position : b[n - 1].TransformPoint(tip); foreach (var k in bars) { Vector3 a = k.a.position, ab = k.b.position - a; float t = Mathf.Clamp01(Vector3.Dot(c - a, ab) / Mathf.Max(1e-8f, ab.sqrMagnitude)); worst = Mathf.Max(worst, k.r * scale - (c - (a + ab * t)).magnitude); } } return worst;
        }
    }

    /// <summary>
    /// What Noni wears, for her pogo stick and for her car: the stiff drawing case whose upper end hangs on the shoulder and whose lower end hangs on the hip,
    /// the two loose ends of the scarf over her left arm, and the tail that keeps clear of the case.
    /// </summary>
    public class NoniGear
    {
        readonly Transform root, chest, hand, box, boxA, boxB; readonly Quaternion boxRest; readonly Vector3 boxDir; readonly SoftChain[] ends; readonly SoftChain tail; readonly Hinges hinges;
        public static readonly string[][] Ends = { new[] { "scarfA1", "scarfA2", "scarfA3" }, new[] { "scarfB1", "scarfB2", "scarfB3" } };

        /// <summary>Call while the model stands in its calm pose ("Model" clip): the case is measured there.</summary>
        public NoniGear(Transform model)
        {
            var d = new Dictionary<string, Transform>(); foreach (var t in model.GetComponentsInChildren<Transform>(true)) d[t.name] = t; root = model; hinges = new Hinges(model); chest = d["chest"]; box = d["case"]; boxA = d["caseA"]; boxB = d["caseB"];
            boxDir = Quaternion.Inverse(chest.rotation) * (boxA.position - boxB.position).normalized; boxRest = Quaternion.Inverse(chest.rotation) * box.rotation;
            ends = new SoftChain[2]; for (int i = 0; i < 2; i++) ends[i] = new SoftChain(new[] { d[Ends[i][0]], d[Ends[i][1]], d[Ends[i][2]] }, 0.051f, 0.007f, 0.014f).Around(d["upperarm.L"], d["lowerarm.L"], 0.049f).Around(d["lowerarm.L"], d["hand.L"], 0.046f).Around(d["hand.L"], d["toes.L"], 0.047f).Around(d["spine"], d["scarf"], 0.070f);
            var tb = new Transform[9]; for (int i = 0; i < 9; i++) tb[i] = d["tail" + (i + 1)]; tail = new SoftChain(tb, 0.051f, 0.050f, 0.040f, 3).Around(boxA, boxB, 0.042f);
        }
        /// <summary>After everything else has moved arms, legs and body.</summary>
        public void Follow()
        {
            float k = root.lossyScale.y; hinges.Follow(); Vector3 axis = (boxA.position - boxB.position).normalized; box.SetPositionAndRotation((boxA.position + boxB.position) * 0.5f, Quaternion.FromToRotation(chest.rotation * boxDir, axis) * chest.rotation * boxRest);
            foreach (var e in ends) e.Follow(k); tail.Follow(k);
        }
        /// <summary>How deep scarf ends or tail still sit in something, in metres.</summary>
        public float Depth() { float k = root.lossyScale.y; return Mathf.Max(tail.Depth(k), Mathf.Max(ends[0].Depth(k), ends[1].Depth(k))); }
        /// <summary>Lower end of the case to the root of the tail, in metres.</summary>
        public float CaseOff() => (box.position - (boxA.position + boxB.position) * 0.5f).magnitude;

        public static System.Func<string, Material> Look(GameAssets A, out Material eyes)
        {
            var body = A.Textured("noni", A.noniColor, 0.65f, 0.05f, 0.27f); body.SetColor("_Color", new Color(0.84f, 0.78f, 0.82f)); var eye = A.Textured("noni eyes", A.noniEyes, 0.05f, 0.30f, 0.20f); var gear = A.Toon("noni gear", 0.55f, 0.72f, 0.06f); var cloth = A.Toon("noni scarf", 0.45f, 0.06f, 0.10f); var fur = A.Toon("noni fur", 0.5f, 0.1f, 0.25f); eyes = eye;
            return n => n.StartsWith("Noni_Eye") ? eye : n == "Noni_Gear" ? gear : n == "Noni_Scarf" ? cloth : n == "Noni_Fur" ? fur : body;
        }
    }
}
