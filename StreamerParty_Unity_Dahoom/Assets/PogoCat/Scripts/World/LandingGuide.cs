using UnityEngine;

namespace PogoCat
{
    /// <summary>Ring where the current flight will end, and a soft dot straight below the cat for depth.</summary>
    public class LandingGuide : MonoBehaviour
    {
        public PogoPhysics pogo; Transform ring, dot; Material ringMat; float a, size = 1; Vector3 pos; Quaternion rot; public Color color = Color.white;
        public static LandingGuide Create(PogoPhysics p) { var g = new GameObject("Landing guide").AddComponent<LandingGuide>(); g.pogo = p; g.Init(); return g; }

        void Init()
        {
            var q = new Mesh { name = "Quad" }; q.vertices = new[] { new Vector3(-1, 0, -1), new Vector3(-1, 0, 1), new Vector3(1, 0, 1), new Vector3(1, 0, -1) }; q.uv = new[] { Vector2.zero, Vector2.up, Vector2.one, Vector2.right }; q.colors = new[] { Color.white, Color.white, Color.white, Color.white }; q.triangles = new[] { 0, 1, 2, 0, 2, 3 }; q.RecalculateBounds();
            ringMat = new Material(GameAssets.I.Particle("landing ring", 1)); ringMat.SetFloat("_Thickness", 0.17f); ring = LevelArt.Mesh(transform, q, ringMat, Vector3.zero, Quaternion.identity, Vector3.one, "Ring", false).transform; dot = LevelArt.Mesh(transform, q, GameAssets.I.Particle("drop shadow", 0, false, new Color(0.05f, 0.03f, 0.15f, 0.42f)), Vector3.zero, Quaternion.identity, Vector3.one * 0.42f, "Drop shadow", false).transform;
        }

        void LateUpdate()
        {
            bool on = pogo != null && pogo.gameObject.activeInHierarchy && !pogo.Tumbling; bool show = on && pogo.HasLanding && !pogo.InStance && SaveData.I.landingGuide; a = Mathf.MoveTowards(a, show ? 1 : 0, Time.deltaTime * (show ? 7 : 12));
            if (show) { pos = Vector3.Lerp(pos, pogo.LandingPoint, a < 0.2f ? 1 : 1 - Mathf.Exp(-Time.deltaTime * 26)); rot = Quaternion.FromToRotation(Vector3.up, pogo.LandingNormal); size = 0.34f + Mathf.Clamp(pogo.TimeToLand, 0, 1.2f) * 0.22f; }
            ring.SetPositionAndRotation(pos + rot * Vector3.up * 0.03f, rot); ring.localScale = Vector3.one * size; ringMat.SetColor("_Color", new Color(color.r, color.g, color.b, a * 0.95f)); ring.gameObject.SetActive(a > 0.01f);
            bool hit = false; if (on && Physics.Raycast(pogo.transform.position + Vector3.up * 0.3f, Vector3.down, out var h, 14, 1 << LevelBuilder.PlatformLayer, QueryTriggerInteraction.Ignore)) { hit = true; dot.SetPositionAndRotation(h.point + h.normal * 0.022f, Quaternion.FromToRotation(Vector3.up, h.normal)); dot.localScale = Vector3.one * Mathf.Lerp(0.42f, 0.26f, h.distance / 7); }
            dot.gameObject.SetActive(hit);
        }
    }
}
