Shader "PogoCat/Sky"
{
    Properties
    {
        _Top ("Top", Color) = (0.2,0.5,0.9,1) _Mid ("Middle", Color) = (0.5,0.8,1,1) _Horizon ("Horizon", Color) = (1,0.95,0.85,1) _Bottom ("Below", Color) = (0.7,0.85,1,1)
        _SunColor ("Sun", Color) = (1,0.95,0.8,1) _SunSize ("Sun size", Range(0.9,0.99999)) = 0.9985 _Glow ("Glow", Range(0,2)) = 0.5 _Stars ("Stars", Range(0,1)) = 0 _Wisps ("High clouds", Range(0,1)) = 0.35 _Aurora ("Aurora", Range(0,1)) = 0
    }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" } Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Top, _Mid, _Horizon, _Bottom, _SunColor; float _SunSize, _Glow, _Stars, _Wisps, _Aurora;
            CBUFFER_END
            float4 _PogoSunDir;
            struct V { float4 cs : SV_POSITION; float3 d : TEXCOORD0; };
            V vert(float4 p : POSITION) { V o; o.cs = TransformObjectToHClip(p.xyz); o.d = p.xyz; return o; }
            float h2(float2 p) { p = frac(p * float2(123.34, 456.21)); p += dot(p, p + 45.32); return frac(p.x * p.y); }
            float ns(float2 p) { float2 i = floor(p), f = frac(p); f = f*f*(3-2*f); return lerp(lerp(h2(i), h2(i+float2(1,0)), f.x), lerp(h2(i+float2(0,1)), h2(i+1), f.x), f.y); }
            float fbm(float2 p) { float s = 0, a = 0.5; for (int k = 0; k < 4; k++) { s += a * ns(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }
            half4 frag(V i) : SV_Target
            {
                float3 d = normalize(i.d); float y = d.y;
                half3 c = lerp(_Horizon.rgb, _Mid.rgb, smoothstep(0.0, 0.22, y)); c = lerp(c, _Top.rgb, smoothstep(0.15, 0.85, y));
                c = lerp(c, _Bottom.rgb, smoothstep(0.02, -0.30, y));
                float s = dot(d, normalize(_PogoSunDir.xyz));
                if (y > 0.015)
                {
                    float2 uv = d.xz / (y + 0.18); float w = fbm(uv * float2(1.1, 2.6) + _Time.y * 0.006);
                    w = smoothstep(0.50, 0.80, w) * smoothstep(0.02, 0.22, y); c = lerp(c, lerp(_Horizon.rgb, half3(1,1,1), 0.5) * 1.02, w * _Wisps);
                    if (_Aurora > 0)
                    {
                        float band = fbm(normalize(d.xz + 1e-5) * 2.2 + float2(7.3, 3.1 + _Time.y * 0.03)); float b = exp(-pow((y - 0.24 - band * 0.28) * 7.0, 2.0)) * (0.55 + 0.45 * sin(atan2(d.x, d.z) * 26 + band * 9));
                        c += half3(0.16, 0.75, 0.62) * b * _Aurora * 0.5 + half3(0.5, 0.25, 0.8) * exp(-pow((y - 0.42 - band * 0.28) * 6.0, 2.0)) * _Aurora * 0.22;
                    }
                    if (_Stars > 0)
                    {
                        float2 g = float2(atan2(d.x, d.z) * 28 * 1.0, asin(y) * 34); float2 id = floor(g); float r = h2(id); float2 o = frac(g) - 0.5 - (float2(h2(id + 3.1), h2(id + 7.7)) - 0.5) * 0.7;
                        float tw = 0.7 + 0.3 * sin(_Time.y * (1 + r * 3) + r * 40); c += _Stars * step(0.72, r) * smoothstep(0.10 * r, 0.0, length(o)) * tw * smoothstep(0.03, 0.25, y) * 1.5;
                    }
                }
                c += _SunColor.rgb * (pow(saturate(s), 9) * 0.22 + pow(saturate(s), 90) * 0.35) * _Glow;
                c = lerp(c, _SunColor.rgb * 1.6, smoothstep(_SunSize, _SunSize + 0.0006, s));
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
}
