// Soft stylised lighting used by everything solid in the game. Vertex colours carry the art.
Shader "PogoCat/Toon"
{
    Properties
    {
        _Color ("Tint", Color) = (1,1,1,1)
        [NoScaleOffset] _MainTex ("Painted colour (needs _ALBEDO_MAP)", 2D) = "white" {}
        _VertexColor ("Use vertex colour", Range(0,1)) = 1
        _Rim ("Rim light", Range(0,2)) = 0.45
        _Gloss ("Gloss", Range(0,1)) = 0.0
        _Emission ("Emission", Range(0,4)) = 0
        _Softness ("Terminator softness", Range(0.02,1)) = 0.45
        _Cloud ("Cloud translucency", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _MainTex_ST; half4 _Color; half _VertexColor, _Rim, _Gloss, _Emission, _Softness, _Cloud, _Cull;
        CBUFFER_END
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        half4 _PogoFogColor, _PogoLowColor, _PogoShadowTint, _PogoSkyLight, _PogoGroundLight, _PogoRimColor; float4 _PogoFogParams; // x start, y 1/range, z low height, w 1/low range
        half3 Decode(half3 c) { return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); }
        ENDHLSL

        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_local_fragment _ _ALBEDO_MAP
            #pragma multi_compile_local_fragment _ _CAR_PAINT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct A { float4 p : POSITION; float3 n : NORMAL; half4 c : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; half4 c : COLOR; float2 uv : TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.uv = i.uv * _MainTex_ST.xy + _MainTex_ST.zw; return o;
            }
            half4 frag(V i, bool face : SV_IsFrontFace) : SV_Target
            {
                half3 albedo = _Color.rgb * lerp(half3(1,1,1), Decode(i.c.rgb), _VertexColor);
                #if defined(_ALBEDO_MAP)
                    albedo *= SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv).rgb;
                #endif
                float3 n = normalize(i.n) * (face ? 1 : -1); float3 v = GetWorldSpaceNormalizeViewDir(i.ws);
                Light L = GetMainLight(TransformWorldToShadowCoord(i.ws));
                half ndl = dot(n, L.direction);
                half lit = smoothstep(-_Softness, _Softness * 0.9 + 0.12, ndl + _Cloud * 0.35);
                lit *= lerp(L.shadowAttenuation, 1, _Cloud * 0.6);
                half ao = 1;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    AmbientOcclusionFactor f = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.cs)); ao = f.indirectAmbientOcclusion; lit *= lerp(1, f.directAmbientOcclusion, 0.5);
                #endif
                half up = n.y * 0.5 + 0.5;
                half3 ambient = lerp(_PogoGroundLight.rgb, _PogoSkyLight.rgb, up) * ao;
                half3 col = albedo * (ambient + L.color * lit + _PogoShadowTint.rgb * (1 - lit) * 0.35);
                half fr = pow(saturate(1 - dot(n, v)), 3.2);
                col += _PogoRimColor.rgb * fr * _Rim * (0.35 + 0.65 * up) * (0.4 + 0.6 * lit) * lerp(albedo, 1, 0.35);
                half3 h = normalize(L.direction + v); half sp = pow(saturate(dot(n, h)), lerp(12, 160, _Gloss)) * _Gloss;
                col += L.color * sp * lit * 0.9;
                #if defined(_CAR_PAINT)
                    // clear coat over dark metallic paint: a drawn sky, horizon and soft cloud band mirrored in the bodywork, so black still shows its shape
                    float3 r = reflect(-v, n); half fres = 0.07 + 0.93 * pow(saturate(1 - dot(n, v)), 4.0);
                    half3 env = lerp(_PogoGroundLight.rgb * 0.55, lerp(_PogoFogColor.rgb, _PogoSkyLight.rgb, saturate(r.y * 1.5)), smoothstep(-0.06, 0.10, r.y));
                    half band = smoothstep(0.50, 0.60, r.y) * (1 - smoothstep(0.74, 0.86, r.y)); half shade = lerp(0.45, 1, lit) * ao;
                    col += env * (fres * 1.10 + 0.018) * shade + (_PogoFogColor.rgb * 0.6 + 0.4) * band * 0.13 * shade;
                    half sun = saturate(dot(r, L.direction)); col += L.color * lit * (smoothstep(0.985, 0.994, sun) * 0.9 + pow(sun, 24) * 0.16);
                #endif
                col += albedo * _Emission;
                float d = distance(_WorldSpaceCameraPos, i.ws);
                half fog = saturate((d - _PogoFogParams.x) * _PogoFogParams.y); fog = 1 - exp2(-fog * fog * 3.0);
                half low = saturate((_PogoFogParams.z - i.ws.y) * _PogoFogParams.w);
                col = lerp(col, _PogoLowColor.rgb, low * 0.85);
                col = lerp(col, _PogoFogColor.rgb, fog);
                return half4(col, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0 Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            struct A { float4 p : POSITION; float3 n : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 vert(A i) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(i);
                float3 ws = TransformObjectToWorld(i.p.xyz); float3 n = TransformObjectToWorldNormal(i.n);
                float4 cs = TransformWorldToHClip(ApplyShadowBias(ws, n, _LightDirection));
                #if UNITY_REVERSED_Z
                    cs.z = min(cs.z, UNITY_NEAR_CLIP_VALUE);
                #else
                    cs.z = max(cs.z, UNITY_NEAR_CLIP_VALUE);
                #endif
                return cs;
            }
            half4 frag() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" }
            ZWrite On ColorMask R Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            struct A { float4 p : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 vert(A i) : SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); return TransformObjectToHClip(i.p.xyz); }
            half frag() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals" Tags { "LightMode"="DepthNormals" }
            ZWrite On Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            struct A { float4 p : POSITION; float3 n : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 n : TEXCOORD0; };
            V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); o.cs = TransformObjectToHClip(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 frag(V i) : SV_Target { return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
