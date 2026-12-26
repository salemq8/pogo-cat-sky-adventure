// The best run so far, driving along as a see-through car made of light.
Shader "PogoCat/Ghost"
{
    Properties { _Color ("Colour", Color) = (0.45,0.9,1,1) _Near ("Fade close to the camera", Float) = 3 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-20" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite On Cull Back
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
            half4 _Color; float _Near;
            CBUFFER_END
            struct A { float4 p : POSITION; float3 n : NORMAL; };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; };
            V vert(A i) { V o; o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 frag(V i) : SV_Target
            {
                float3 v = _WorldSpaceCameraPos - i.ws; float d = length(v); half f = 1 - saturate(abs(dot(normalize(i.n), v / d))); f = f * f; half up = saturate(i.n.y * 0.5 + 0.5), line1 = smoothstep(0.55, 1, sin(i.ws.y * 38 - _Time.y * 5) * 0.5 + 0.5) * 0.12;
                half k = saturate((d - _Near) / 4) * 0.9; half a = saturate(0.16 + 0.55 * f + line1) * k; return half4(_Color.rgb * (0.20 + 0.10 * up + 0.95 * f + line1) * k, a * 0.75);
            }
            ENDHLSL
        }
    }
}
