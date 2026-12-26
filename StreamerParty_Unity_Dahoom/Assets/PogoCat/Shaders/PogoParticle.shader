// Unlit, vertex coloured sprite whose shape is computed from UV: 0 soft disc, 1 ring, 2 star, 3 streak, 4 heart-ish puff.
Shader "PogoCat/Particle"
{
    Properties { _Shape ("Shape", Float) = 0 _Color ("Tint", Color) = (1,1,1,1) [Enum(Alpha,10,Additive,1)] _Dst ("Blend", Float) = 10 [Enum(Off,0,LEqual,4,Always,8)] _ZT ("ZTest", Float) = 4 _Thickness ("Ring thickness", Range(0.02,0.5)) = 0.12 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend SrcAlpha [_Dst] ZWrite Off Cull Off ZTest [_ZT] Offset -1, -1
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Color; float _Shape, _Dst, _ZT, _Thickness;
            CBUFFER_END
            struct A { float4 p : POSITION; half4 c : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 cs : SV_POSITION; half4 c : COLOR; float2 uv : TEXCOORD0; };
            V vert(A i) { V o; o.cs = TransformObjectToHClip(i.p.xyz); o.c = i.c * _Color; o.uv = i.uv * 2 - 1; return o; }
            half4 frag(V i) : SV_Target
            {
                float r = length(i.uv), a; 
                if (_Shape < 0.5) a = smoothstep(1, 0.35, r);
                else if (_Shape < 1.5) { float w = fwidth(r) * 1.5; a = smoothstep(1, 1 - w - 0.02, r) * smoothstep(1 - _Thickness - w - 0.02, 1 - _Thickness, r) + 0.18 * smoothstep(1, 0, r); }
                else if (_Shape < 2.5) { float an = atan2(i.uv.y, i.uv.x); float k = 0.62 + 0.38 * cos(an * 5); float w = fwidth(r) * 1.5; a = smoothstep(k + w, k - w, r); }
                else if (_Shape < 3.5) a = pow(saturate(1 - abs(i.uv.y)), 1.5) * pow(saturate(1 - abs(i.uv.x)), 0.8);
                else if (_Shape < 4.5) a = smoothstep(1, 0.88, r);
                else { float2 q = abs(i.uv); a = step(q.x, 0.95) * step(q.y, 0.62); }
                return half4(i.c.rgb, i.c.a * saturate(a));
            }
            ENDHLSL
        }
    }
}
