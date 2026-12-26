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
        _Wave ("Wind (needs _WAVE)", Float) = 2.4
        _Matte ("Highlights follow the painted tone", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _MainTex_ST; half4 _Color; half _VertexColor, _Rim, _Gloss, _Emission, _Softness, _Cloud, _Cull, _Matte; float _Wave;
        CBUFFER_END
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        half4 _PogoFogColor, _PogoLowColor, _PogoShadowTint, _PogoSkyLight, _PogoGroundLight, _PogoRimColor; float4 _PogoFogParams; // x start, y 1/range, z low height, w 1/low range
        half3 Decode(half3 c) { return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); }
        // cloth in the wind: uv.x says how far a point may move (metres), uv.y when it does. y of the answer: how the fold is lit
        float2 Wind(float2 uv) { float t = _Time.y * _Wave - uv.y * 5.0 + dot(UNITY_MATRIX_M._m03_m23, float2(0.37, 0.61)); return float2(uv.x * (sin(t) + 0.42 * sin(t * 1.83 + uv.y * 3.0)), 1 + saturate(uv.x * 7) * 0.16 * cos(t)); }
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
            #pragma multi_compile_local_vertex _ _WAVE
            #pragma multi_compile_local_fragment _ _CAR_PAINT
            #pragma shader_feature_local_fragment _ _PANES
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct A { float4 p : POSITION; float3 n : NORMAL; half4 c : COLOR; float2 uv : TEXCOORD0; float2 pane : TEXCOORD1; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; half4 c : COLOR; float4 uv : TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                #if defined(_WAVE)
                    float2 wind = Wind(i.uv); i.p.xyz += i.n * wind.x; i.c.rgb *= wind.y;
                #endif
                o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.uv = float4(i.uv * _MainTex_ST.xy + _MainTex_ST.zw, i.pane); return o;
            }
            #if defined(_PANES)
                // smoked windscreen and rear window as drawn: a light band lies towards the far edge, so it wanders across the pane as the camera goes round the car.
                // p.x across the pane, p.y 1 + way down (windscreen) or 3 + way down (rear window). Curves c0 + c1 b + c2 b^2 read in the drawings: seen straight, from the one side, from the other
                static const half3 PaneL[6] = { half3(0.1995,-0.2759,0.1118), half3(0.1245,-0.1066,0.0444), half3(0.3986,0.4803,-0.1862), half3(0.2687,-0.3300,0.1039), half3(0.2791,-0.2933,0.1060), half3(0.2791,0.3425,-0.0668) };
                static const half3 PaneR[6] = { half3(0.5349,-0.5241,0.1721), half3(0.5761,-0.5428,0.2452), half3(0.7894,0.2679,-0.1294), half3(0.6236,-0.4883,0.1317), half3(0.7302,-0.4278,0.1357), half3(0.7893,0.1424,-0.0066) };
                static const half3 PaneL2[2] = { half3(0.8891,-0.5751,0.1811), half3(0.9835,-0.4516,0.1141) }; static const half3 PaneR2[2] = { half3(0.9940,-0.5732,0.1731), half3(1.0498,-0.3160,0.0172) };
                half Side(float d) { return saturate(d / max(fwidth(d) * 1.3, 0.0001) + 0.5); }
                half3 Pane(float2 p, float3 cam)
                {
                    int back = p.y > 2.5 ? 1 : 0; float b = p.y - 1 - 2 * back; float a = cam.x / max(length(cam.xz), 0.01) * (back ? -1 : 1); int o = back * 3;
                    half m = smoothstep(0.05, 0.70, a), n = smoothstep(0.05, 0.70, -a), s = 1 - m - n; half3 q = half3(1, b, b * b);
                    half l = Side(p.x - dot(q, PaneL[o] * s + PaneL[o + 1] * n + PaneL[o + 2] * m)), r = Side(dot(q, PaneR[o] * s + PaneR[o + 1] * n + PaneR[o + 2] * m) - p.x);
                    half two = Side(p.x - dot(q, PaneL2[back])) * Side(dot(q, PaneR2[back]) - p.x) * s * 0.65; half k = max(max(l * r, two), 0.3 * lerp(1 - l, 1 - r, m));
                    return Decode(lerp(half3(30, 37, 44) - half3(11, 13, 15.5) * b, half3(77, 90.5, 106) - half3(31, 36, 41) * b, k) / 255);
                }
            #endif
            half4 frag(V i, bool face : SV_IsFrontFace) : SV_Target
            {
                half3 albedo = _Color.rgb * lerp(half3(1,1,1), Decode(i.c.rgb), _VertexColor);
                #if defined(_ALBEDO_MAP)
                    albedo *= SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy).rgb;
                #endif
                #if defined(_PANES)
                    if (i.uv.w > 0.5) albedo = _Color.rgb * Pane(i.uv.zw, TransformWorldToObject(_WorldSpaceCameraPos));
                #endif
                half3 coat = lerp(half3(1,1,1), saturate(albedo * 16), _Matte);     // matte paint: the sun's sheen lies on the light areas and leaves the drawn lines dark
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
                col += _PogoRimColor.rgb * fr * _Rim * (0.35 + 0.65 * up) * (0.4 + 0.6 * lit) * lerp(albedo, 1, 0.35) * coat;
                half3 h = normalize(L.direction + v); half sp = pow(saturate(dot(n, h)), lerp(12, 160, _Gloss)) * _Gloss;
                col += L.color * sp * lit * 0.9 * coat;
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
            #pragma multi_compile_local_vertex _ _WAVE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 vert(A i) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(i);
                #if defined(_WAVE)
                    i.p.xyz += i.n * Wind(i.uv).x;
                #endif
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
            #pragma multi_compile_local_vertex _ _WAVE
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            float4 vert(A i) : SV_POSITION
            {
                UNITY_SETUP_INSTANCE_ID(i);
                #if defined(_WAVE)
                    i.p.xyz += i.n * Wind(i.uv).x;
                #endif
                return TransformObjectToHClip(i.p.xyz);
            }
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
            #pragma multi_compile_local_vertex _ _WAVE
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 n : TEXCOORD0; };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i);
                #if defined(_WAVE)
                    i.p.xyz += i.n * Wind(i.uv).x;
                #endif
                o.cs = TransformObjectToHClip(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); return o;
            }
            half4 frag(V i) : SV_Target { return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
