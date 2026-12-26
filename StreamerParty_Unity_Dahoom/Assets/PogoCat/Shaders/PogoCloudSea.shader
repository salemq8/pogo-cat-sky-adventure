// Endless soft cloud layer far below the level.
Shader "PogoCat/CloudSea"
{
    Properties { _Light ("Light", Color) = (1,1,1,1) _Dark ("Dark", Color) = (0.7,0.8,0.95,1) _Scale ("Scale", Float) = 0.035 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-100" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Light, _Dark; float _Scale;
            CBUFFER_END
            half4 _PogoFogColor;
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; };
            V vert(float4 p : POSITION) { V o; o.ws = TransformObjectToWorld(p.xyz); o.cs = TransformWorldToHClip(o.ws); return o; }
            float h2(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
            float ns(float2 p) { float2 i = floor(p), f = frac(p); f = f*f*(3-2*f); return lerp(lerp(h2(i), h2(i+float2(1,0)), f.x), lerp(h2(i+float2(0,1)), h2(i+1), f.x), f.y); }
            float4 _PogoSunDir;
            // Soft cotton domes: nearest-dome height field with an analytic normal.
            void domes(float2 p, float seed, inout float sumW, inout float3 sumN, float lift, float scale)
            {
                float2 c = floor(p);
                for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++)
                {
                    float2 g = c + float2(x, y); float a = h2(g + seed), b = h2(g * 1.7 + seed + 9.2); float2 o = g + 0.5 + (float2(a, b) - 0.5) * 0.7 - p; float r = 0.62 + 0.38 * h2(g + seed + 4.4);
                    float k = max(r * r - dot(o, o), 0.0004); float q = sqrt(k); float w = exp(((q * 0.62 + lift * (0.4 + 0.9 * a)) * scale) * 15.0) * smoothstep(0.0, 0.10, k); sumW += w; sumN += w * normalize(float3(-o.x, q * 1.3, -o.y));
                }
            }
            half4 frag(V i) : SV_Target
            {
                float2 uv = i.ws.xz * _Scale + _Time.y * 0.012; float d = distance(_WorldSpaceCameraPos.xz, i.ws.xz); float swell = ns(uv * 0.35 + 5.0) * 0.6 + ns(uv * 0.9) * 0.4;
                float sw = 1; float3 n = float3(0, 1, 0); domes(uv * 1.15, 1.0, sw, n, 0.35 * swell, 1.0); domes(uv * 2.7 + 3.3, 7.0, sw, n, 0.75 * swell, 0.55); float top = log(sw) / 15.0; n = normalize(n);
                float lit = saturate(dot(n, normalize(_PogoSunDir.xyz)) * 0.62 + 0.42); float shade = saturate(lit * 0.75 + saturate(top) * 0.45 + swell * 0.18 - 0.12);
                shade = lerp(shade, 0.72, saturate((d - 50) / 130)); half3 c = lerp(_Dark.rgb, _Light.rgb, smoothstep(0.12, 0.95, shade)); c = lerp(c, _PogoFogColor.rgb, smoothstep(30, 330, d));
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
}
