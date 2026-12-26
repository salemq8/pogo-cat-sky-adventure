// The protection of a car: a dome of separate hexagon panels. They fly in one after the other, light up where something hits, and burst outwards when it breaks.
Shader "PogoCat/Shield"
{
    Properties
    {
        _Color ("Panel", Color) = (0.30,0.80,1,1)
        _Hot ("Edges", Color) = (0.85,1,1,1)
        _Open ("Built up", Range(0,1)) = 1
        _Burst ("Bursting", Range(0,1)) = 0
        _Dim ("Brightness", Range(0,2)) = 1
        _Hit ("Direction and age of the last hit", Vector) = (0,1,0,9)
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+5" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Color, _Hot; float4 _Hit; float _Open, _Burst, _Dim;
            CBUFFER_END
            // d: distance from the middle of the panel (0..1), a random number, how high the panel sits (0..1). c: middle of the panel
            struct A { float4 p : POSITION; float3 n : NORMAL; float4 d : TEXCOORD0; float3 c : TEXCOORD1; };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 d : TEXCOORD2; };
            float3 Spin(float3 v, float3 k, float a) { float s, c; sincos(a, s, c); return v * c + cross(k, v) * s + k * dot(k, v) * (1 - c); }
            V vert(A i)
            {
                V o; float3 off = i.p.xyz - i.c, n = i.n; float delay = i.d.z * 0.55 + i.d.y * 0.12, k = saturate((_Open - delay) / 0.33), e = 1 - k, grow = k * (1 + 1.9 * e * e * k);
                float ang = acos(clamp(dot(normalize(i.c), normalize(_Hit.xyz)), -1, 1)), q = (ang - _Hit.w * 5.5) * 3.2, wave = exp(-q * q) * exp(-_Hit.w * 2.6);
                float3 ax = normalize(float3(i.d.y - 0.5, 0.4, frac(i.d.y * 7.3) - 0.5)); float b = _Burst, turn = e * 2.6 + b * (5 + 6 * i.d.y); off = Spin(off, ax, turn); n = Spin(n, ax, turn);
                float3 p = i.c * (1 + e * 0.75) + off * grow * (1 - b * b) * (1 + wave * 0.35) - float3(0, e * 0.5, 0) + normalize(i.c + float3(0, 0.25, 0)) * (wave * 0.16 + (1 - (1 - b) * (1 - b)) * (1.5 + 1.7 * i.d.y)) - float3(0, b * b * 1.3, 0);
                o.ws = TransformObjectToWorld(p); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(n); o.d = float4(i.d.xyz, wave + e * 0.6 * step(0.001, k) + b * 0.5 * (1 - b)); return o;
            }
            half4 frag(V i, bool face : SV_IsFrontFace) : SV_Target
            {
                float3 v = GetWorldSpaceNormalizeViewDir(i.ws), n = normalize(i.n); half f = pow(saturate(1 - abs(dot(n, v))), 1.9); float w = fwidth(i.d.x) * 1.2; half edge = smoothstep(0.86 - w, 0.93, i.d.x) + 0.35 * smoothstep(0.45, 0.95, i.d.x);
                half sweep = pow(saturate(sin(i.d.z * 5 - _Time.y * 2.6 + i.d.y * 0.7)), 10); half gleam = 0.5 + 0.5 * sin(_Time.y * 2 + i.d.y * 40); half front = face ? 1 : 0.42, glow = i.d.w;
                half3 col = _Color.rgb * (0.05 + 0.42 * f + 0.10 * gleam * f + 0.22 * sweep) + _Hot.rgb * edge * (0.16 + 0.62 * f + 0.45 * sweep) + (_Hot.rgb * 0.8 + _Color.rgb * 0.5) * glow * (0.35 + edge);
                half a = saturate(0.05 + 0.26 * f + edge * (0.10 + 0.25 * f) + glow * 0.4); half k = _Dim * front * (1 - _Burst * _Burst); return half4(col * k, a * k);
            }
            ENDHLSL
        }
    }
}
