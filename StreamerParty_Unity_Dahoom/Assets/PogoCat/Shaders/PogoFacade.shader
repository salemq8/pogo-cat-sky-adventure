// Walls of the city buildings. UV counts windows (x) and floors (y), vertex alpha picks the kind of wall, everything is drawn here: glass that mirrors the sky, mullions, slabs, arches, lattice, stone, mud.
Shader "PogoCat/Facade"
{
    Properties
    {
        _Night ("Lit windows", Range(0,1)) = 0
        _Reflect ("Reflection", Range(0,2)) = 1
        _Rim ("Rim light", Range(0,2)) = 0.25
        _Flood ("Floodlight", Range(0,1)) = 0
        _Tint ("Tint", Color) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half _Night, _Reflect, _Rim, _Flood; half4 _Tint;
        CBUFFER_END
        half4 _PogoFogColor, _PogoLowColor, _PogoShadowTint, _PogoSkyLight, _PogoGroundLight, _PogoRimColor, _PogoZenith; float4 _PogoFogParams;
        half3 Decode(half3 c) { return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878); }
        ENDHLSL

        Pass
        {
            Name "Forward" Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct A { float4 p : POSITION; float3 n : NORMAL; half4 c : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; half4 c : COLOR; float2 uv : TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.ws = TransformObjectToWorld(i.p.xyz); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.uv = i.uv; return o;
            }

            float Hash(float2 p) { p = frac(p * float2(123.34, 345.45) + 0.37); p += dot(p, p + 34.345); return frac(p.x * p.y); }
            float Noise(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(Hash(i), Hash(i + float2(1, 0)), f.x), lerp(Hash(i + float2(0, 1)), Hash(i + 1), f.x), f.y); }
            // stripes of width w round every whole number, averaged over the pixel so that they never flicker
            float Stripe(float x, float w, float a) { a = max(a, 1e-4); x += 0.5; float p = x + a * 0.5, q = x - a * 0.5, k = 0.5 - w * 0.5; return saturate((floor(p) * w + clamp(frac(p) - k, 0, w) - floor(q) * w - clamp(frac(q) - k, 0, w)) / a); }
            float Cov(float d, float a) { return saturate(d / max(a, 1e-4) + 0.5); }

            half3 Sky(float3 r)
            {
                half3 c = lerp(lerp(_PogoFogColor.rgb, _PogoZenith.rgb, 0.42 * (1 - _Night)), _PogoZenith.rgb, pow(saturate(r.y * 1.25), 0.55)); float2 q = r.xz / max(0.18, r.y + 0.22); float cl = Noise(q * 1.7 + 3.1) * 0.6 + Noise(q * 4.1) * 0.4; c = lerp(c, _PogoFogColor.rgb * 0.75 + 0.25 * _PogoRimColor.rgb, smoothstep(0.52, 0.80, cl) * smoothstep(0.02, 0.25, r.y) * 0.55 * (1 - _Night * 0.7));
                float az = atan2(r.x, r.z) * 5.1; float h = Hash(float2(floor(az * 2.3), 1.7)) * 0.16 + Hash(float2(floor(az), 5.1)) * 0.10; half3 town = lerp(_PogoGroundLight.rgb * 0.8, _PogoFogColor.rgb, 0.45); c = lerp(c, town, (1 - smoothstep(h, h + 0.02, r.y)) * 0.6);
                return lerp(_PogoGroundLight.rgb * 0.75 + _PogoFogColor.rgb * 0.12, c, smoothstep(-0.10, 0.03, r.y));
            }

            half4 frag(V i) : SV_Target
            {
                half3 base = Decode(i.c.rgb) * _Tint.rgb; float kind = i.c.a * 255.0 / 16.0 + 0.01; int style = (int)floor(kind); float knob = frac(kind) * 16;
                float3 n = normalize(i.n), v = GetWorldSpaceNormalizeViewDir(i.ws); float2 uv = i.uv, id = floor(uv), f = frac(uv), a = max(fwidth(uv), 1e-4); float near = saturate(1.7 - 1.5 * max(a.x, a.y));
                float rnd = lerp(0.5, Hash(id), near), rn2 = lerp(0.5, Hash(id + 17.3), near); float rowRnd = lerp(0.5, Hash(float2(id.y, 3.3)), saturate(1.7 - 1.5 * a.y));
                half3 wall = base, tint = base; float pane = 0, lit = 0, dim = 1, frame = 0; half3 frameCol = lerp(base, half3(0.78, 0.83, 0.88), 0.62); float wob = 0.018, power = 1; float litShare = 0.34, mash = 0, vary = 1, pick = rnd, pickNear = near, flood = _Flood, glow = 1;
                [branch] if (style == 0) { pane = 1; frame = max(Stripe(uv.x, 0.07, a.x) * 0.72, Stripe(uv.y, 0.13, a.y)); dim = 1 - 0.30 * Stripe(uv.y - 0.86, 0.22, a.y);
                    // the quiet kind: more mirror, and the rooms light up in rows, not one by one
                    if (knob < 6) { float sh2 = Hash(float2(id.y, 2.2)) * 6, long_ = 3 + floor(Hash(float2(id.y, 9.4)) * 5); pickNear = saturate(1.7 - 1.5 * max(a.x / long_, a.y)); pick = lerp(0.5, Hash(float2(floor((uv.x + sh2) / long_), id.y + 31)), pickNear); litShare = 0.20; glow = 1.55; power = 1.35; frame *= 0.8; wob = 0.010; vary = 0.5; } }
                else if (style == 1) { float w = Stripe(uv.y - 0.60, 0.52, a.y); pane = w; frame = w * Stripe(uv.x, 0.08, a.x); frameCol = base * 0.75; tint = half3(0.055, 0.105, 0.15); wall = base * (1 - 0.22 * Stripe(uv.y - 0.29, 0.10, a.y)); litShare = 0.5; }
                else if (style == 2) { float w = Stripe(uv.x - 0.5, 0.50, a.x) * Stripe(uv.y - 0.53, 0.56, a.y), o = Stripe(uv.x - 0.5, 0.62, a.x) * Stripe(uv.y - 0.53, 0.68, a.y); pane = w; frame = w * max(Stripe(uv.x - 0.5, 0.05, a.x), Stripe(uv.y - 0.68, 0.045, a.y)); frameCol = 0.75; tint = half3(0.06, 0.11, 0.155); wall = lerp(base, lerp(base, 1, 0.35), o * near) * (1 - 0.16 * Stripe(uv.y, 0.05, a.y)); wall *= 1 - 0.25 * near * Stripe(uv.x - 0.5, 0.62, a.x) * Stripe(uv.y - 0.175, 0.05, a.y); }
                else if (style == 3) { pane = 1; frame = max(Stripe(uv.x, 0.035, a.x), Stripe(uv.y, 0.055, a.y)) * 0.42; power = 1.35; litShare = 0.16; wob = 0.006; vary = 0.3; }
                else if (style == 4)
                {
                    // four layers of metal lace, denser in places, like the screen of the tower in Doha
                    float d1 = uv.x + uv.y, d2 = uv.x - uv.y, b1 = max(fwidth(d1), 1e-4), b2 = max(fwidth(d2), 1e-4), big = Noise(uv * 0.13 + 4), w = 0.20 + 0.20 * big; float m = max(Stripe(d1, w, b1), Stripe(d2, w, b2)); float2 c = float2(frac(d1), frac(d2)) - 0.5; float fine = saturate(1.5 - 1.6 * max(b1, b2)), q = length(c), star = max(Cov(0.05 + 0.03 * big - abs(q - 0.27), b1), Cov(0.11 - q, b1) * step(0.45, big)); m = max(m, star * fine + (1 - fine) * 0.45);
                    float half2 = max(Stripe(d1 * 0.25, 0.09, b1 * 0.25), Stripe(d2 * 0.25, 0.09, b2 * 0.25)); m = max(m, half2); pane = 1 - m; tint = half3(0.035, 0.05, 0.075); wall = base * (0.90 + 0.22 * half2); power = 0.8; litShare = 0; mash = 0.55 + 0.75 * Noise(uv * 0.21 + 9);
                }
                else if (style == 5) { float r = Stripe(uv.x, 0.42, a.x); pane = (1 - r) * (1 - Stripe(uv.y, 0.16, a.y)); wall = lerp(base * 0.62, base * (1 - 0.12 * saturate(near) * (f.x > 0.5 ? 1 : 0)), r); tint = half3(0.06, 0.12, 0.17); }
                else if (style == 6) { float b = Stripe(uv.y * 2, 0.40, a.y * 2); pane = 1 - b; wall = half3(0.60, 0.64, 0.68); frame = (1 - b) * Stripe(uv.x, 0.05, a.x); }
                else if (style == 7) { float row = id.y, u = uv.x + frac(row * 0.5); float jt = max(Stripe(uv.y, 0.055, a.y), Stripe(u, 0.035, a.x)); float hs = lerp(0.5, Hash(float2(floor(u), row)), near); wall = base * (0.94 + 0.10 * hs) * (1 - 0.17 * jt); }
                else if (style == 8) { float2 q = uv * float2(1.0, 1.0); float s = Noise(q * 2.3) * 0.55 + Noise(q * 7.0) * 0.30 * near + Noise(float2(q.x * 9.0, q.y * 0.7)) * 0.30; wall = base * (0.80 + 0.34 * s) * (1 - 0.07 * Stripe(uv.y * 1.6, 0.10, a.y * 1.6)); }
                else if (style == 9)
                {
                    float x = f.x - 0.5, y = f.y, w0 = 0.60 + 0.20 * sqrt(saturate(1 - x * x / 0.0576)), w1 = 0.63 + 0.25 * sqrt(saturate(1 - x * x / 0.1024)), w = Cov(0.24 - abs(x), a.x) * Cov(y - 0.16, a.y) * Cov(w0 - y, a.y), o = Cov(0.32 - abs(x), a.x) * Cov(y - 0.10, a.y) * Cov(w1 - y, a.y);
                    pane = lerp(0.28, w, near); frame = pane * near * max(Stripe(uv.x - 0.5, 0.035, a.x), max(Stripe(uv.y - 0.58, 0.03, a.y), Stripe(uv.y - 0.36, 0.02, a.y))); frameCol = lerp(base, half3(0.35, 0.22, 0.13), 0.6); tint = half3(0.06, 0.10, 0.14); wall = lerp(base * (1 - 0.10 * Stripe(uv.y, 0.04, a.y)), lerp(base, 1, 0.45), o * near); wall *= 1 - 0.30 * near * Cov(0.36 - abs(x), a.x) * Stripe(uv.y - 0.085, 0.025, a.y); litShare = 0.62;
                }
                else if (style == 10 && knob < 4)
                {
                    // planks of a wooden ship: x in metres along the ship, y counts the strakes. Knob 1 is varnished, 2 a dry deck
                    float paint = smoothstep(0.22, 0.50, min(base.r, min(base.g, base.b))), u = uv.x * 0.46 + Hash(float2(id.y, 2.7)) * 5, one = floor(u + 0.5), tone = lerp(0.5, Hash(float2(one, id.y + 4.1)), near);
                    float seam = Stripe(uv.y, 0.11, a.y), butt = Stripe(u, 0.014, a.x * 0.46), lip = Stripe(uv.y - 0.14, 0.14, a.y);
                    float g1 = lerp(0.5, Noise(float2(uv.x * 1.6 + one * 3.7, uv.y * 6)), saturate(1.6 - 1.2 * max(a.x * 1.6, a.y * 6))), g2 = lerp(0.5, Noise(float2(uv.x * 5 + one, uv.y * 23)), saturate(1.6 - 1.2 * max(a.x * 5, a.y * 23)));
                    float2 q = float2((frac(uv.x * 2.4) - 0.5) / 2.4, (abs(f.y - 0.5) - 0.24) * 0.14); float nail = Cov(0.012 - length(q), max(a.x, a.y * 0.14)) * near;
                    wall = base * lerp(0.80 + 0.36 * tone, 0.97 + 0.05 * tone, paint) * (1 + ((g1 - 0.5) * 0.34 + (g2 - 0.5) * 0.28) * lerp(1, 0.20, paint));
                    wall *= (1 - lerp(0.62, 0.24, paint) * max(seam, butt * 0.8)) * (1 + 0.16 * lip * (1 - paint)) * (1 - 0.5 * nail);
                    pane = knob < 1.5 ? 0.17 : 0; tint = wall * 0.6; power = 0.55; litShare = 0; wob = 0.03; vary = 0;
                }
                else if (style == 10)
                {
                    float fr = max(Stripe(uv.x, 0.16, a.x), Stripe(uv.y, 0.13, a.y)), fine = saturate(1.6 - 6 * max(a.x, a.y)); float d1 = uv.x * 5 + uv.y * 6, d2 = uv.x * 5 - uv.y * 6, l = max(Stripe(d1, 0.46, fwidth(d1)), Stripe(d2, 0.46, fwidth(d2))); l = lerp(0.70, l, fine);
                    wall = base * lerp(lerp(0.34, 0.92, l), 1.12, fr); pane = (1 - fr) * (1 - l) * 0.65; tint = base * 0.16; power = 0.15; litShare = 0.55;
                }
                else if (style == 11)
                {
                    bool up = fmod(abs(id.x + id.y), 2) < 0.5; float y = up ? f.y : 1 - f.y, k = 0.30 + 0.62 * Hash(id + 5.1), x = abs(f.x - 0.5), d = min((1 - y) * 0.5 - x, y * 0.72) - 0.5 * (1 - k) * 0.42; pane = lerp(0.26, Cov(d, max(a.x, a.y)), near); tint = half3(0.05, 0.12, 0.18); wall = base * (0.93 + 0.07 * rn2) * (1 - 0.10 * Stripe(uv.y, 0.03, a.y)); litShare = 0.5;
                }
                else if (style == 12) { float2 q = float2(uv.x * 2 + frac(id.y * 0.5) + step(0.5, f.y) * 0.5, uv.y * 2); float jt = max(Stripe(q.y, 0.14, a.y * 2), Stripe(q.x, 0.08, a.x * 2)); wall = base * (1 - 0.22 * jt); }
                else if (style == 14) { float jt = max(Stripe(uv.y, 0.05, a.y), Stripe(uv.x, 0.035, a.x)), hs = lerp(0.5, Hash(float2(id.y, 7.1)), near); wall = base * (0.96 + 0.06 * hs) * (1 - 0.20 * jt); tint = base * 0.62 * (1 - 0.3 * jt); pane = 0.50; power = 1.25; litShare = 0; wob = 0.006; vary = 0.3; flood = _Flood * (1 + max(0, knob - 8) * 0.30); }
                else if (style == 15)
                {
                    // a hotel room behind its balcony: two glass doors with a curtain, a wall of teak, light inside
                    float g = Stripe(uv.x - 0.42, 0.62, a.x) * Stripe(uv.y - 0.44, 0.80, a.y), slat = Stripe(uv.x * 9, 0.24, a.x * 9); pane = g; frame = g * max(Stripe(uv.x - 0.42, 0.035, a.x), Stripe(uv.y - 0.80, 0.04, a.y)); frameCol = half3(0.62, 0.64, 0.66); float cur = near * step(0.45, rn2) * Stripe(uv.x - (rn2 > 0.72 ? 0.20 : 0.64), 0.16, a.x); tint = lerp(half3(0.06, 0.10, 0.14), half3(0.62, 0.56, 0.48), cur); wall = base * (1 - 0.16 * slat); litShare = 0.50; vary = 1.2; dim = saturate(dot(base, half3(0.6, 0.3, 0.1)) * 3.2);
                }
                else { pane = Stripe(uv.x - 0.5, 0.84, a.x) * Stripe(uv.y - 0.46, 0.74, a.y); frame = pane * Stripe(uv.y - 0.68, 0.035, a.y); tint = half3(0.05, 0.10, 0.14); litShare = 0.85; frameCol = 0.7; wall = base; }

                Light L = GetMainLight(TransformWorldToShadowCoord(i.ws)); half ndl = dot(n, L.direction), sh = smoothstep(-0.45, 0.525, ndl) * L.shadowAttenuation, ao = 1;
                #if defined(_SCREEN_SPACE_OCCLUSION)
                    AmbientOcclusionFactor q = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(i.cs)); ao = q.indirectAmbientOcclusion; sh *= lerp(1, q.directAmbientOcclusion, 0.5);
                #endif
                half up2 = n.y * 0.5 + 0.5; half3 light = lerp(_PogoGroundLight.rgb, _PogoSkyLight.rgb, up2) * ao + L.color * sh + _PogoShadowTint.rgb * (1 - sh) * 0.35;
                half fr0 = pow(saturate(1 - dot(n, v)), 3.2); half3 solid = wall * light + _PogoRimColor.rgb * fr0 * _Rim * (0.4 + 0.6 * sh) * lerp(wall, 1, 0.3) + wall * flood * half3(1.0, 0.90, 0.74);
                float3 nn = normalize(n + (float3(rnd, rn2, frac(rnd * 7.3 + rn2)) - 0.5) * wob * near), r = reflect(-v, nn); half ndv = saturate(dot(nn, v)), fres = 0.34 + 0.66 * pow(1 - ndv, 3);
                half3 env = Sky(r) * lerp(0.62, 1, saturate(sh + 0.25)); half3 gl = tint * light * 0.62 * (1 + (rn2 - 0.5) * 0.24 * vary) + env * lerp(saturate(tint * 1.9 + 0.10), 1, 0.35 + 0.4 * fr0) * fres * _Reflect * power * 0.92;
                gl *= dim; gl += L.color * L.shadowAttenuation * smoothstep(0.996, 0.9995, dot(r, L.direction)) * 1.6 * step(0.5, power);
                half share = litShare * _Night * (rowRnd > 0.86 ? 1.6 : 1), on = lerp(share, step(1 - share, pick), pickNear); half3 warm = lerp(half3(1.0, 0.44, 0.13), half3(1.0, 0.70, 0.36), frac(rn2 * 3.7)); warm *= (0.42 + 0.62 * rn2) * glow; gl = lerp(gl, gl * 0.45 + warm, on * _Night); gl += half3(1.0, 0.46, 0.13) * mash * _Night * 1.05;
                half3 col = lerp(solid, lerp(gl, frameCol * light, frame), pane);
                float d = distance(_WorldSpaceCameraPos, i.ws); half fog = saturate((d - _PogoFogParams.x) * _PogoFogParams.y); fog = 1 - exp2(-fog * fog * 3.0); half low = saturate((_PogoFogParams.z - i.ws.y) * _PogoFogParams.w);
                col = lerp(col, _PogoLowColor.rgb, low * 0.85); col = lerp(col, _PogoFogColor.rgb, fog); return half4(col, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0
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
            ZWrite On ColorMask R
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
            ZWrite On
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
