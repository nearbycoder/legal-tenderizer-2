#ifndef LT_LIGHTING_INCLUDED
#define LT_LIGHTING_INCLUDED
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
half3 _LT_Sky, _LT_Equator, _LT_Ground; float4 _LT_Fog; half4 _LT_FogColor;

half3 LTAmbient(float3 p, half3 n)
{
    half up = n.y * .5 + .5;
    half3 c = up > .5 ? lerp(_LT_Equator, _LT_Sky, (up - .5) * 2) : lerp(_LT_Ground, _LT_Equator, up * 2);
    return c * lerp(1.0, .72, saturate(-p.y / 22.0));   // deeper levels read a touch dimmer
}
half3 LTFog(half3 c, float3 p)
{
    float d = distance(p, _WorldSpaceCameraPos); float f = 1 - exp(-max(0, d - _LT_Fog.x) * _LT_Fog.y);
    return lerp(c, _LT_FogColor.rgb, f * _LT_FogColor.a);
}
// Bright metal fades toward white the way film does. Without this, gold clips to lemon yellow.
half3 LTRollOff(half3 c, half amount)
{
    half peak = max(c.r, max(c.g, c.b));
    half t = saturate((peak - .55) / (peak + 1.4)) * amount;
    c = lerp(c, half3(1, .74, .40) * peak, t);
    return c * lerp(1, 1 / (1 + max(0, peak - .8) * 1.1), amount);
}
// URP's UniversalFragmentPBR written out (n must be unit length), so the money's extra sun and wrap light share the one
// main-light shadow lookup, and a lamp that can't reach the pixel skips its shadow and BRDF. One sun: no extra directional lights.
half4 LTShade(float3 posWS, float4 posCS, half3 n, half3 albedo, half metallic, half smooth, half ao, half3 emission, half3 gi, half wrap, half sun = 1)
{
    InputData inputData = (InputData)0; inputData.positionWS = posWS; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(posCS);   // the light loop reads both
    half3 v = GetWorldSpaceNormalizeViewDir(posWS); half al = 1; BRDFData b; InitializeBRDFData(albedo, metallic, half3(0, 0, 0), smooth, al, b);
    AmbientOcclusionFactor o = CreateAmbientOcclusionFactor(inputData.normalizedScreenSpaceUV, ao);
    half3 c = GlobalIllumination(b, b, 0, gi, o.indirectAmbientOcclusion, posWS, n, v, inputData.normalizedScreenSpaceUV) + emission;
    Light ml = GetMainLight(TransformWorldToShadowCoord(posWS), posWS, half4(1, 1, 1, 1)); ml.color *= o.directAmbientOcclusion;
    c += LightingPhysicallyBased(b, ml, n, v);
    if (sun != 1 || wrap > 0)
    {
        half nl = dot(n, ml.direction), d = saturate(nl);
        c += albedo * ml.color * ml.shadowAttenuation * ((1 - metallic) * d * (sun - 1) * .96 + max(0, saturate((nl + wrap) / (1 + wrap)) - d) * .5);
    }
    #if defined(_ADDITIONAL_LIGHTS)
    LIGHT_LOOP_BEGIN(GetAdditionalLightsCount())
        #if USE_CLUSTER_LIGHT_LOOP
        int li = lightIndex;
        #else
        int li = GetPerObjectLightIndex(lightIndex);
        #endif
        Light l = GetAdditionalPerObjectLight(li, posWS);
        UNITY_BRANCH if (l.distanceAttenuation * dot(n, l.direction) > 0)
        {
            l.shadowAttenuation = AdditionalLightShadow(li, posWS, l.direction, half4(1, 1, 1, 1), half4(0, 0, 0, 0));
            l.color *= o.directAmbientOcclusion;
            c += LightingPhysicallyBased(b, l, n, v);
        }
    LIGHT_LOOP_END
    #endif
    #if REAL_IS_HALF
    c = min(c, HALF_MAX);
    #endif
    return half4(LTFog(LTRollOff(c, metallic), posWS), 1);
}
#endif
