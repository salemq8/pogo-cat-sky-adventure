using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace PogoCat
{
    /// <summary>Sun, sky, fog colours, cloud sea and post-processing for the current world.</summary>
    public class SkyEnvironment : MonoBehaviour
    {
        public Light sun; Material skyMat, seaMat; Transform sea; ParticleSystem weather; Volume volume; Transform cam;
        Bloom bloom; ColorAdjustments grade; Vignette vig;

        public static SkyEnvironment Create(Transform camera)
        {
            var go = new GameObject("Sky environment"); var s = go.AddComponent<SkyEnvironment>(); s.cam = camera; s.Init(); return s;
        }

        void Init()
        {
            var A = GameAssets.I; sun = new GameObject("Sun").AddComponent<Light>(); sun.transform.SetParent(transform, false); sun.type = LightType.Directional; sun.shadows = LightShadows.Soft; sun.shadowStrength = 0.92f; sun.shadowBias = 0.03f; sun.shadowNormalBias = 0.35f;
            skyMat = new Material(A.sky); RenderSettings.skybox = skyMat; RenderSettings.fog = false; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black;
            seaMat = new Material(A.cloudSea); var m = new Mesh { name = "Cloud sea" }; const float s = 620; m.vertices = new[] { new Vector3(-s, 0, -s), new Vector3(-s, 0, s), new Vector3(s, 0, s), new Vector3(s, 0, -s) }; m.triangles = new[] { 0, 1, 2, 0, 2, 3 }; m.bounds = new Bounds(Vector3.zero, Vector3.one * s * 2);
            sea = LevelArt.Mesh(transform, m, seaMat, Vector3.zero, Quaternion.identity, Vector3.one, "Cloud sea", false).transform;
            volume = gameObject.AddComponent<Volume>(); volume.isGlobal = true; var pr = ScriptableObject.CreateInstance<VolumeProfile>(); volume.sharedProfile = pr;
            bloom = pr.Add<Bloom>(true); bloom.threshold.Override(1.05f); bloom.intensity.Override(0.45f); bloom.scatter.Override(0.62f); bloom.highQualityFiltering.Override(true);
            var t = pr.Add<Tonemapping>(true); t.mode.Override(TonemappingMode.None); grade = pr.Add<ColorAdjustments>(true); grade.saturation.Override(3); grade.contrast.Override(3); grade.postExposure.Override(-0.04f);
            vig = pr.Add<Vignette>(true); vig.intensity.Override(0.16f); vig.smoothness.Override(0.6f); vig.color.Override(new Color(0.1f, 0.08f, 0.25f));
        }

        /// <summary>Look-development switches used by the screenshot tool.</summary>
        public void Tune(string tm, float ev, float contrast) { volume.sharedProfile.TryGet(out Tonemapping t); t.mode.Override(tm == "none" ? TonemappingMode.None : tm == "aces" ? TonemappingMode.ACES : TonemappingMode.Neutral); grade.postExposure.Override(ev); grade.contrast.Override(contrast); }
        public void SetPost(bool on) => volume.enabled = on;

        public void Apply(World w, float lowest)
        {
            var t = Theme.Get(w); Vector3 toSun = Quaternion.Euler(-t.sunPitch, t.sunYaw, 0) * Vector3.forward;
            sun.transform.rotation = Quaternion.LookRotation(-toSun); sun.color = t.light.gamma; sun.intensity = t.lightPower;
            skyMat.SetColor("_Top", t.top.gamma); skyMat.SetColor("_Mid", t.mid.gamma); skyMat.SetColor("_Horizon", t.horizon.gamma); skyMat.SetColor("_Bottom", t.bottom.gamma); skyMat.SetColor("_SunColor", t.sun.gamma);
            skyMat.SetFloat("_SunSize", t.sunSize); skyMat.SetFloat("_Glow", t.glow); skyMat.SetFloat("_Stars", t.stars); skyMat.SetFloat("_Wisps", t.wisps); skyMat.SetFloat("_Aurora", t.aurora);
            seaMat.SetColor("_Light", t.cloudLight.gamma); seaMat.SetColor("_Dark", t.cloudDark.gamma); sea.position = new Vector3(0, lowest - 24, 0);
            Shader.SetGlobalVector("_PogoSunDir", toSun); Shader.SetGlobalColor("_PogoFogColor", t.horizon); Shader.SetGlobalColor("_PogoZenith", Color.Lerp(t.top, t.mid, 0.35f)); Shader.SetGlobalColor("_PogoLowColor", Color.Lerp(t.cloudDark, t.cloudLight, 0.5f));
            Shader.SetGlobalColor("_PogoSkyLight", t.skyLight * 0.62f); Shader.SetGlobalColor("_PogoGroundLight", t.groundLight * 0.42f); Shader.SetGlobalColor("_PogoShadowTint", t.shadowTint * 0.55f); Shader.SetGlobalColor("_PogoRimColor", t.rim);
            Shader.SetGlobalVector("_PogoFogParams", new Vector4(26, 1f / 105f, lowest - 7, 1f / 18f));
            bloom.intensity.Override(w == World.Night ? 0.8f : w == World.Frost ? 0.3f : 0.45f); bloom.threshold.Override(w == World.Night ? 0.9f : w == World.Frost ? 1.2f : 1.05f);
            sea.gameObject.SetActive(w < World.Kuwait); if (w >= World.Kuwait) { bloom.intensity.Override(w == World.Jeddah ? 0.75f : w == World.Doha ? 0.65f : 0.38f); bloom.threshold.Override(w == World.Jeddah || w == World.Doha ? 0.95f : 1.12f); } if (weather != null) Destroy(weather.gameObject); weather = Fx.Ambient(w, cam);
        }

        void LateUpdate() { if (cam != null) sea.position = new Vector3(cam.position.x, sea.position.y, cam.position.z); }
    }
}
