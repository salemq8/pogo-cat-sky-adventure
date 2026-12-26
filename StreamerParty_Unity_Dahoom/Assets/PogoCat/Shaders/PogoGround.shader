// What lies under a city track: sea with bright shallows and foam round everything that stands in it, desert with wind ripples, or the land of a city by the sea. Same light, shadows and haze as the rest.
Shader "PogoCat/Ground"
{
    Properties
    {
        _Deep ("Deep water / shadow side", Color) = (0.05,0.35,0.55,1) _Shallow ("Shallows / light side", Color) = (0.25,0.85,0.85,1) _Foam ("Foam / crest", Color) = (1,1,1,1) _Glint ("Glint", Color) = (1,1,1,1)
        [NoScaleOffset] _Shore ("Distance to land", 2D) = "white" {} _Area ("Area of that map (x, z, 1/size, sea level)", Vector) = (0,0,0.003,0) _Sand ("0 sea, 1 desert, 2 land (deep = paving, shallow = beach, foam = grass, glint = foam)", Range(0,2)) = 0 _Bank ("Wet sand under the shallows", Color) = (0.8,0.7,0.55,1) _Lights ("City lights in the water", Range(0,1)) = 0
        [NoScaleOffset] _Mirror ("What stands in the water, upside down", 2D) = "black" {} _MirrorOn ("That picture is in use", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry+10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Deep, _Shallow, _Foam, _Glint, _Bank; float4 _Area; half _Sand, _Lights, _MirrorOn;
            CBUFFER_END
            TEXTURE2D(_Shore); SAMPLER(sampler_Shore); TEXTURE2D(_Mirror); SAMPLER(sampler_Mirror); half4 _PogoFogColor, _PogoShadowTint, _PogoSkyLight, _PogoGroundLight; float4 _PogoFogParams;
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; };
            V vert(float4 p : POSITION, float3 n : NORMAL) { V o; o.n = TransformObjectToWorldNormal(n); o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); return o; }
            float hash(float2 p) { p = frac(p * float2(123.34, 345.45)); p += dot(p, p + 34.345); return frac(p.x * p.y); }
            float noise(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(hash(i), hash(i + float2(1,0)), f.x), lerp(hash(i + float2(0,1)), hash(i + 1), f.x), f.y); }
            // stripes of width w round every whole number, averaged over the pixel so that they never flicker
            float ruled(float x, float w) { float a = max(fwidth(x), 1e-4); x += 0.5; float p = x + a * 0.5, q = x - a * 0.5, k = 0.5 - w * 0.5; return saturate((floor(p) * w + clamp(frac(p) - k, 0, w) - floor(q) * w - clamp(frac(q) - k, 0, w)) / a); }
            // waves that never get smaller on the screen than the eye can follow: far away the bigger ones take over (cells = cells per pixel)
            float swell(float2 p, float cells) { float o = max(log2(cells), 0), k = exp2(-floor(o)); return lerp(noise(p * k), noise(p * k * 0.5), frac(o)) - 0.5; }
            float waves(float2 p, float t) { return noise(p * 0.55 + float2(t * 0.5, t * 0.2)) * 0.55 + noise(p * 1.25 - float2(t * 0.35, -t * 0.6)) * 0.30 + noise(p * 2.9 + float2(-t, t * 0.7)) * 0.15; }
            half4 frag(V i) : SV_Target
            {
                float3 v = GetWorldSpaceNormalizeViewDir(i.ws); float d = distance(_WorldSpaceCameraPos, i.ws), t = _Time.y; float2 p = i.ws.xz, uv = (p - _Area.xy) * _Area.z + 0.5; float shore = SAMPLE_TEXTURE2D_LOD(_Shore, sampler_Shore, uv, 0).r * 48 - 8; float2 rim = abs(uv - 0.5); shore = lerp(shore, 40, smoothstep(0.46, 0.5, max(rim.x, rim.y)));
                Light L = GetMainLight(TransformWorldToShadowCoord(i.ws)); half sh = L.shadowAttenuation; half3 sky = _PogoSkyLight.rgb, col; float fade = saturate(1 - d / 160), foot = length(fwidth(p)) * _ScreenParams.y / 900;
                if (_Sand < 0.5)
                {
                    float e = 0.35 + d * 0.012, h = waves(p, t), hx = waves(p + float2(e, 0), t), hz = waves(p + float2(0, e), t); float3 n = normalize(float3((h - hx) / e, 1.6, (h - hz) / e)); n = normalize(lerp(float3(0,1,0), n, 0.35 + 0.65 * fade));
                    half depth = saturate(shore / 20 + (h - 0.5) * 0.25); col = lerp(_Shallow.rgb, _Deep.rgb, smoothstep(0.05, 0.9, depth)); half ndl = saturate(dot(n, L.direction)); col *= sky * 0.55 + _PogoGroundLight.rgb * 0.5 + L.color * (0.35 + 0.65 * ndl) * lerp(0.72, 1, sh);
                    half fres = 0.03 + 0.85 * pow(1 - saturate(dot(n, v)), 4); half3 mirror = lerp(_PogoFogColor.rgb, sky * 1.25, saturate(reflect(-v, n).y * 2.2)); col = lerp(col, mirror, fres * 0.75);
                    [branch] if (_MirrorOn > 0.5)
                    {
                        // the picture is turned left to right (see SeaMirror); long waves pull it sideways, short ones only close by; five looks one above the other in the blurred picture make streaks
                        float2 s = GetNormalizedScreenSpaceUV(i.cs.xy); s.x = 1 - s.x; float2 fw = normalize(v.xz + 1e-4), rp = float2(dot(p, float2(-fw.y, fw.x)), dot(p, fw)); float near2 = saturate(1.2 - d / 70);
                        float r1 = swell(float2(rp.x * 0.20 + t * 0.14, rp.y * 0.80 - t * 0.55), foot * 0.80 * 22), r2 = swell(float2(rp.x * 0.55 - t * 0.3, rp.y * 2.3 + t * 0.9) + 17, foot * 2.3 * 11); float2 pull = float2(r1 * 0.013 + r2 * 0.007, r1 * 0.012 + r2 * 0.010);
                        float lod = 0.5 + 0.9 * near2; half4 m = 0; for (int k = 0; k < 5; k++) { float q = (k - 2) * 0.5; m += SAMPLE_TEXTURE2D_LOD(_Mirror, sampler_Mirror, s + pull * (1 + 0.20 * q) + float2(0, q * 0.012), lod) * (1.5 - abs(q)); } m /= 5.5;
                        half much = m.a * lerp(0.52, 0.95, pow(1 - saturate(v.y), 2)) * (0.92 + 0.30 * r1 + 0.42 * r2); col = lerp(col, m.rgb / max(m.a, 0.002) * half3(0.92, 0.88, 1.0), saturate(much));
                    }
                    float caustic = pow(1 - abs(noise(p * 0.9 + t * 0.35) - noise(p * 1.1 - t * 0.3 + 7)), 14); col += _Shallow.rgb * caustic * 0.28 * (1 - depth) * fade * sh;
                    float wob = (noise(p * 0.7 + t * 0.25) - 0.5) * 1.5, band = shore + wob; float w1 = frac(band * 0.30 - t * 0.16), line1 = smoothstep(0.80, 0.90, w1) * smoothstep(1.0, 0.95, w1) * saturate(1 - band / 7); half3 white = sky * 0.5 + L.color * 0.75 * lerp(0.75, 1, sh); white = lerp(white, dot(white, half3(0.2126, 0.7152, 0.0722)) * 1.08, 0.72); col = lerp(col, _Bank.rgb * white * 0.72, smoothstep(0.1, -1.4, band) * 0.85);
                    float lace = noise(p * 2.2 + t * 0.4) * 0.6 + noise(p * 5.3 - t * 0.3) * 0.4; half foam = saturate(smoothstep(1.05, 0.55, band) * smoothstep(-1.0, -0.1, band) + line1 * 0.75) * smoothstep(0.40, 0.52, lace + saturate(0.9 - band) * 0.30); col = lerp(col, _Foam.rgb * white, foam * 0.90);
                    half3 hv = normalize(L.direction + v); float close = saturate(1.2 - d / 45); float3 ng = normalize(n + float3(noise(p * 4.3 + t * 1.3) - 0.5, 0, noise(p * 5.1 - t * 1.1 + 9) - 0.5) * 0.55 * close); half g = pow(saturate(dot(ng, hv)), 220); col += _Glint.rgb * L.color * smoothstep(lerp(0.25, 0.62, close), 1.0, g) * sh * lerp(0.75, 0.62, close); float star = step(0.985, noise(p * 3.1 + t * 0.9)) * fade; col += _Glint.rgb * star * 0.35 * sh;
                    float2 q = float2(dot(p, normalize(v.xz + 1e-4)) * 0.05, dot(p, normalize(float2(-v.z, v.x) + 1e-4)) * 0.55); half streak = pow(noise(q + float2(t * 0.05, 0)), 5) * noise(p * 1.6 + t) * 2; half3 lamp = lerp(half3(1, 0.62, 0.25), half3(0.75, 0.4, 1), noise(q.yy * 0.35)); col += lamp * streak * _Lights * saturate(shore * 0.2) * lerp(0.35, 1, saturate(1.5 - shore / 26));
                }
                else if (_Sand > 1.5)
                {
                    // the waves run up on wet sand, behind it dry sand with ripples, then paving with beds of grass
                    float h = i.ws.y - _Area.w, near2 = saturate(1.25 - d / 50), near3 = saturate(1.3 - d / 18), soft = noise(p * 0.42) * 0.6 + noise(p * 1.3) * 0.4, run = 0.035 * sin(t * 0.8 + noise(p * 0.10) * 7); float3 n = normalize(i.n);
                    float rip = sin(p.x * 1.1 + p.y * 5.2 + noise(p * 0.35) * 8 + noise(p * 1.1) * 2); half3 beach = _Shallow.rgb * (0.88 + 0.22 * noise(p * 0.33 + 5)) * (1 + rip * 0.05 * near2 * smoothstep(0.12, 0.28, h)) * (1 + (hash(floor(p * 24)) - 0.5) * 0.14 * near3); float wet = smoothstep(0.17, 0.07, h - run + (soft - 0.5) * 0.05); beach *= lerp(1, 0.62, wet);
                    float2 q = p / 1.6, tile = floor(q + 0.5); half3 pave = _Deep.rgb * (0.94 + 0.12 * lerp(0.5, hash(tile), near2)) * (0.95 + 0.10 * noise(p * 0.7)) * (1 - 0.18 * max(ruled(q.x, 0.045), ruled(q.y, 0.045)));
                    float g = noise(p * 0.052 + 9.3) * 0.72 + noise(p * 0.16 + 3.1) * 0.28 + (noise(p * 2.6) - 0.5) * 0.028 * near2, gw = max(fwidth(g), 0.004); half lawnk = smoothstep(0.540 - gw, 0.540 + gw, g), kerb = smoothstep(0.522 - gw, 0.522 + gw, g) * (1 - lawnk); half3 lawn = _Foam.rgb * (0.80 + 0.30 * noise(p * 1.5)) * (1 + (noise(p * float2(11, 8)) - 0.5) * 0.36 * near3);
                    float2 bed = floor(p * 1.5), at = frac(p * 1.5) - 0.5 + (float2(hash(bed), hash(bed + 7.7)) - 0.5) * 0.5; half bloom = step(0.90, hash(bed + 3.3)) * smoothstep(0.15, 0.10, length(at)) * near2; lawn = lerp(lawn, lerp(half3(1, 0.86, 0.32), half3(1, 0.55, 0.66), step(0.5, hash(bed + 1.9))), bloom);
                    half3 town = lerp(lerp(pave, saturate(_Shallow.rgb * 1.12), kerb), lawn, lawnk), alb = lerp(beach, town, smoothstep(0.50, 0.58, h + (soft - 0.5) * 0.18));
                    half ao = 1, lit = smoothstep(-0.45, 0.525, dot(n, L.direction)) * sh;
                    #if defined(_SCREEN_SPACE_OCCLUSION)
                        AmbientOcclusionFactor aof = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.cs)); ao = aof.indirectAmbientOcclusion; lit *= lerp(1, aof.directAmbientOcclusion, 0.5);
                    #endif
                    half3 light = lerp(_PogoGroundLight.rgb, sky, n.y * 0.5 + 0.5) * ao + L.color * lit + _PogoShadowTint.rgb * (1 - lit) * 0.35; col = alb * light; float swash = smoothstep(0.024, 0.004, abs(h - 0.075 - run)) * smoothstep(0.36, 0.55, noise(p * 2.4 + t * 0.2)); col = lerp(col, _Glint.rgb * lerp(light, dot(light, half3(0.2126, 0.7152, 0.0722)), 0.55), swash * 0.75);
                }
                else
                {
                    float big = noise(p * 0.018) * 0.65 + noise(p * 0.05 + 11) * 0.35, warp = noise(p * 0.07) * 9 + noise(p * 0.21) * 2.2; float r = sin(p.x * 0.9 + p.y * 2.1 + warp * 2.2), ripple = r * fade * smoothstep(0.5, 6, shore); float3 n = normalize(float3(-(noise(p * 0.018 + float2(0.02, 0)) - noise(p * 0.018)) * 14 - ripple * 0.10, 1, -(noise(p * 0.018 + float2(0, 0.02)) - noise(p * 0.018)) * 14 - ripple * 0.22) + float3(i.n.x, 0, i.n.z) / max(0.3, i.n.y) * 1.6);
                    half ndl = saturate(dot(n, L.direction) * 1.1); col = lerp(_Deep.rgb, _Shallow.rgb, saturate(big * 1.25 - 0.1)); col = lerp(col, _Foam.rgb, saturate(ripple * 0.30 + 0.05)); col = lerp(col, _Deep.rgb * 0.9, smoothstep(2.2, 0, shore + (noise(p * 0.8) - 0.5) * 2) * 0.35); col *= sky * 0.55 + _PogoGroundLight.rgb * 0.6 + L.color * ndl * sh + _PogoShadowTint.rgb * (1 - sh) * 0.3; col += _Glint.rgb * step(0.992, hash(floor(p * 14))) * fade * 0.35 * sh * pow(saturate(dot(n, normalize(L.direction + v))), 8);
                    float drift = noise(p * float2(0.12, 0.035) + float2(t * 0.9, t * 0.1)) * noise(p * 0.5 + float2(t * 2.4, 0)); col = lerp(col, _Foam.rgb * (sky + L.color * 0.6), smoothstep(0.42, 0.75, drift) * 0.30);
                }
                half fog = saturate((d - _PogoFogParams.x) * _PogoFogParams.y); fog = 1 - exp2(-fog * fog * 3.0); col = lerp(col, _PogoFogColor.rgb, fog); return half4(col, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" } ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float4 vert(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half4 frag() : SV_Target { return half4(0, 1, 0, 0); }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            float4 vert(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half frag() : SV_Target { return 0; }
            ENDHLSL
        }
    }
}
