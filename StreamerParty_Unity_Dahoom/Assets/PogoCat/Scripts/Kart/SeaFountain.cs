using UnityEngine;

namespace PogoCat
{
    /// <summary>Dancing jets of water in a row or an arc: they rise together, run along like a wave, open like a fan. All drops belong to one particle system.</summary>
    public class SeaFountain : MonoBehaviour
    {
        ParticleSystem jets, mist; Vector3[] at; Vector3[] side; float[] owed; Transform[] pools; float high, clock; Material light; static GameAssets A => GameAssets.I;

        public static SeaFountain Create(Transform parent, Vector3[] at, Vector3 along, float high)
        {
            var g = new GameObject("Dancing fountain"); g.transform.SetParent(parent, false); var f = g.AddComponent<SeaFountain>(); f.at = at; f.high = high; f.owed = new float[at.Length]; f.side = new Vector3[at.Length]; for (int i = 0; i < at.Length; i++) f.side[i] = along.normalized;
            f.jets = Fx.Make("Jets", g.transform, A.Particle("dancing jet", 3), 1, 1, 0, 0, 0.3f, 0.3f, 1, Color.white, 1800); var r = f.jets.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Stretch; r.velocityScale = 0.085f; r.lengthScale = 1.6f; var z = f.jets.sizeOverLifetime; z.enabled = true; z.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, 0.55f), new Keyframe(0.5f, 1.0f), new Keyframe(1, 1.5f)));
            f.mist = Fx.Make("Mist", g.transform, A.Particle("dancing mist", 0), 1, 1, 0, 0, 1, 1, 0.12f, Color.white, 500); var c = f.jets.colorOverLifetime; c.enabled = true; var gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0.9f, 0), new GradientAlphaKey(0.75f, 0.7f), new GradientAlphaKey(0, 1) }); c.color = gr; c = f.mist.colorOverLifetime; c.enabled = true; gr = new Gradient(); gr.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(0, 0), new GradientAlphaKey(1, 0.25f), new GradientAlphaKey(0, 1) }); c.color = gr;
            f.pools = new Transform[at.Length]; f.light = A.Particle("dancing light", 0, true, new Color(1, 0.62f, 0.66f, 0.20f)); for (int i = 0; i < at.Length; i++) f.pools[i] = LevelArt.Mesh(g.transform, KartShield.FlatQuad(), f.light, at[i] + Vector3.up * 0.10f, Quaternion.identity, new Vector3(3.4f, 1, 3.4f), "Light", false).transform; f.jets.Play(); f.mist.Play(); for (int i = 0; i < 90; i++) f.Pour(1 / 45f); return f;
        }
        /// <summary>How high jet i stands (0..1) and how far it leans along the row.</summary>
        void Dance(int i, float t, out float up, out float lean)
        {
            int n = at.Length; float x = n > 1 ? i / (n - 1f) * 2 - 1 : 0, part = t / 7, k = part - Mathf.Floor(part), blend = Mathf.SmoothStep(0, 1, (k - 0.82f) / 0.18f); Move((int)Mathf.Floor(part) % 4, x, t, out up, out lean); Move(((int)Mathf.Floor(part) + 1) % 4, x, t, out float u2, out float l2); up = Mathf.Lerp(up, u2, blend); lean = Mathf.Lerp(lean, l2, blend);
        }
        static void Move(int m, float x, float t, out float up, out float lean)
        {
            switch (m)
            {
                case 0: up = 0.50f + 0.42f * Mathf.Sin(t * 2.2f - x * 3.4f); lean = 0; break;                                                    // a wave running along
                case 1: up = 0.95f - 0.55f * Mathf.Abs(x) + 0.06f * Mathf.Sin(t * 5); lean = x * 0.30f; break;                                   // a fan, highest in the middle, like the towers' opposite
                case 2: up = 0.45f + 0.50f * Mathf.Abs(x) + 0.05f * Mathf.Sin(t * 4 + x * 6); lean = -x * 0.16f; break;                             // a crescent: high at both ends
                default: up = 0.55f + 0.40f * Mathf.Sin(t * 3.0f) * Mathf.Cos(x * 9.4f); lean = 0.28f * Mathf.Sin(t * 1.7f + x * 2); break;          // neighbours take turns and sway
            }
        }
        void Pour(float dt)
        {
            clock += dt; for (int i = 0; i < at.Length; i++)
            {
                Dance(i, clock, out float up, out float lean); float h = Mathf.Max(0.8f, up * high), v = Mathf.Sqrt(2 * 9.81f * h), life = 2 * v / 9.81f; Color c = Color.Lerp(new Color(1, 0.86f, 0.80f), new Color(0.86f, 0.80f, 1), 0.5f + 0.5f * Mathf.Sin(clock * 0.6f + i * 0.5f)); owed[i] += dt * 46; pools[i].localScale = new Vector3(1.5f + up * 1.7f, 1, 1.5f + up * 1.7f);
                while (owed[i] >= 1) { owed[i] -= 1; var e = new ParticleSystem.EmitParams { position = at[i] + Random.insideUnitSphere * 0.10f, velocity = Vector3.up * v * Random.Range(0.93f, 1.02f) + side[i] * (lean * v) + Random.insideUnitSphere * 0.32f, startLifetime = life * Random.Range(0.92f, 1.0f), startSize = Random.Range(0.20f, 0.36f), startColor = new Color(c.r, c.g, c.b, Random.Range(0.55f, 0.85f)) }; jets.Emit(e, 1); if (Random.value < 0.16f) { var m = new ParticleSystem.EmitParams { position = at[i] + Vector3.up * h * Random.Range(0.1f, 0.9f) + side[i] * lean * h, velocity = new Vector3(Random.Range(-0.5f, 0.5f), -0.6f, Random.Range(-0.5f, 0.5f)), startLifetime = 1.8f, startSize = Random.Range(1.2f, 2.6f), startColor = new Color(c.r, c.g, c.b, 0.10f) }; mist.Emit(m, 1); } }
            }
        }
        void Update() { if (Time.deltaTime > 0) Pour(Mathf.Min(Time.deltaTime, 0.05f)); }
    }
}
