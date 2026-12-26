using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace PogoCat
{
    /// <summary>
    /// The city upside down in the water. A second camera below the sea draws the things that stand in or beside it into a small picture, and the sea lays that
    /// picture on its waves. The picture is turned left to right as well, so that the triangles keep their direction and nothing has to be drawn inside out.
    /// </summary>
    public class SeaMirror : MonoBehaviour
    {
        public const int Layer = 10; Camera eye; RenderTexture rt; Material sea; float level; static SeaMirror now;

        public static SeaMirror Create(Transform parent, Material sea, float level)
        {
            var g = new GameObject("Sea mirror"); g.transform.SetParent(parent, false); var m = g.AddComponent<SeaMirror>(); m.sea = sea; m.level = level; var c = m.eye = g.AddComponent<Camera>(); c.enabled = false; c.cullingMask = 1 << Layer; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = Color.clear; c.allowMSAA = false; c.allowHDR = true; c.useOcclusionCulling = false; c.depth = -50;
            var d = g.AddComponent<UniversalAdditionalCameraData>(); d.renderPostProcessing = false; d.renderShadows = false; d.antialiasing = AntialiasingMode.None; d.requiresColorOption = CameraOverrideOption.Off; d.requiresDepthOption = CameraOverrideOption.Off; d.SetRenderer(1); now = m; m.Size(); return m;
        }
        /// <summary>Everything below this object is seen in the water.</summary>
        public static void Show(Transform t) { t.gameObject.layer = Layer; for (int i = 0; i < t.childCount; i++) Show(t.GetChild(i)); }

        void OnEnable() { RenderPipelineManager.beginContextRendering += Begin; RenderPipelineManager.endCameraRendering += End; now = this; }
        void OnDisable() { RenderPipelineManager.beginContextRendering -= Begin; RenderPipelineManager.endCameraRendering -= End; if (now == this) now = null; }
        void OnDestroy() { if (rt != null) { rt.Release(); Destroy(rt); } }
        static bool Wanted => QualitySettings.GetQualityLevel() > 0;

        void Size()
        {
            var main = Camera.main; int w = main != null ? main.pixelWidth : 1600, h = main != null ? main.pixelHeight : 900; float k = QualitySettings.GetQualityLevel() > 1 ? 0.5f : 0.36f; w = Mathf.Clamp((int)(w * k), 64, 1600); h = Mathf.Clamp((int)(h * k), 64, 900); if (rt != null && rt.width == w && rt.height == h) return;
            if (rt != null) { eye.targetTexture = null; rt.Release(); Destroy(rt); } rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGBHalf) { name = "Sea mirror", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Trilinear, hideFlags = HideFlags.DontSave, antiAliasing = 1, useMipMap = true, autoGenerateMips = false }; rt.Create(); eye.targetTexture = rt; sea.SetTexture("_Mirror", rt);
        }
        void LateUpdate() { bool on = Wanted && Camera.main != null && Camera.main.isActiveAndEnabled; if (eye.enabled != on) eye.enabled = on; sea.SetFloat("_MirrorOn", on ? 1 : 0); if (on) Size(); }
        /// <summary>The cameras are about to be drawn: stand where the player's camera is seen in the water.</summary>
        void Begin(ScriptableRenderContext x, List<Camera> all) { if (eye != null && eye.enabled && all.Contains(eye)) Aim(Camera.main); }
        /// <summary>The smaller copies of the picture: the water reads the blurred ones.</summary>
        void End(ScriptableRenderContext x, Camera c) { if (c == eye && rt != null) rt.GenerateMips(); }
        void Aim(Camera main)
        {
            if (main == null) return; var turn = Matrix4x4.identity; turn.m11 = -1; turn.m13 = 2 * level; var p = main.transform.position; eye.transform.position = new Vector3(p.x, 2 * level - p.y, p.z); eye.nearClipPlane = main.nearClipPlane; eye.farClipPlane = main.farClipPlane; eye.worldToCameraMatrix = main.worldToCameraMatrix * turn; eye.projectionMatrix = Matrix4x4.Perspective(main.fieldOfView, main.aspect, main.nearClipPlane, main.farClipPlane);
            var v = eye.worldToCameraMatrix; Vector3 at = v.MultiplyPoint(new Vector3(0, level + 0.02f, 0)), n = v.MultiplyVector(Vector3.up).normalized; if (p.y > level + 0.1f) eye.projectionMatrix = eye.CalculateObliqueMatrix(new Vector4(n.x, n.y, n.z, -Vector3.Dot(at, n))); eye.projectionMatrix = Matrix4x4.Scale(new Vector3(-1, 1, 1)) * eye.projectionMatrix;
        }
        /// <summary>Draws the picture right now, for the tools that take screenshots.</summary>
        public static void Now() { if (now == null || now.eye == null || !Wanted) return; now.Size(); now.sea.SetFloat("_MirrorOn", 1); now.Aim(Camera.main); now.eye.Render(); }
    }
}
