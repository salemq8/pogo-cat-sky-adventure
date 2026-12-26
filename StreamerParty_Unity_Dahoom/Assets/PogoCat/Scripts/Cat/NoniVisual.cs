using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Noni, the black panther, on her red and gold pogo stick. Riding, face and paws work like Basbousa's; her own are the clips, the confident wink
    /// that opens her preview, the drawing case on her back, the lace scarf and a longer tail.
    /// </summary>
    public class NoniVisual : BasbousaVisual
    {
        NoniGear wear; readonly Vector2[] swing = new Vector2[2], swingV = new Vector2[2]; Transform[][] ends;
        public override string Id => "noni"; protected override string Gesture => "Strap"; protected override string[] Show => show; static readonly string[] show = { "Wink", "Strap", "Wave" };
        protected override int Free => 1; protected override float KneeOut => 0.45f; protected override void SadEyes(ref float lids, ref float wide) => lids = 0.35f; protected override int TailBones => 9; protected override float TailDrag(int i) => 4.5f + i * 1.25f; protected override Vector2 WinkAt => new Vector2(0.50f, 1.42f); protected override Vector2 GazeReach => new Vector2(0.024f, 0.030f);

        protected override Kit Look() { var A = GameAssets.I; var mat = NoniGear.Look(A, out var eye); return new Kit { name = "Noni", model = A.noniModel, pogo = A.noniPogoModel, clips = A.noniClips, mat = mat, eye = "Noni_Eye", eyes = eye, metal = A.Toon("noni pogo", 0.6f, 0.75f, 0.05f) }; }
        protected override void Trinkets()
        {
            Only("Model"); wear = new NoniGear(cat);
            ends = new Transform[2][]; for (int i = 0; i < 2; i++) { ends[i] = new Transform[3]; for (int k = 0; k < 3; k++) ends[i][k] = b[NoniGear.Ends[i][k]]; }
        }
        /// <summary>The loose ends of the scarf: springs that lag behind her, on top of the clip.</summary>
        protected override void Sway(float dt, Vector3 acc, Vector3 vel, Transform head)
        {
            Vector3 a = transform.InverseTransformDirection(acc), v = transform.InverseTransformDirection(vel);
            for (int i = 0; i < 2; i++)
            {
                float stiff = i == 0 ? 120 : 95; Vector2 pull = new Vector2(-a.z * 2.2f - v.z * 2.6f, a.y * 0.9f - Mathf.Min(v.y, 0) * 3.4f - Mathf.Max(v.y, 0) * 1.2f + a.x * 1.6f); swingV[i] += (pull * 7 - swing[i] * stiff - swingV[i] * 8) * dt; swing[i] += swingV[i] * dt; swing[i] = new Vector2(Mathf.Clamp(swing[i].x, -34, 34), Mathf.Clamp(swing[i].y, -14, 46));
                for (int k = 0; k < 3; k++) { float w = 0.45f + 0.30f * k; Rotate(ends[i][k], transform.right, -swing[i].x * w); Rotate(ends[i][k], transform.forward, -swing[i].y * w * (i == 0 ? 1 : 0.85f)); }
            }
        }
        protected override void AfterLimbs() => wear.Follow();
        protected override void GestureFace(float g, bool riding, ref float smile, ref float happy, ref float half) { smile = g > 0.55f ? 1 : 0.6f; happy = 0; half = g > 0.62f && g < 0.95f ? 0.30f : 0; }

        /// <summary>For the tests: how deep scarf or tail sit in arm, chest or case, and how far the case is from its two fixings.</summary>
        public float Tangle() => wear.Depth(); public float CaseOff() => wear.CaseOff();
    }
}
