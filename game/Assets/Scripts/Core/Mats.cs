using UnityEngine;

namespace LT
{
    /// Materials made at run time. Shader.Find only finds shaders a build already carries, and nothing in the scenes uses URP's
    /// own Lit or Unlit, so in a player it returned null and every crew member, claw, belt and the audit boss threw instead
    /// of appearing. These copy templates kept in Resources/Mats, which also keeps the variants they need in the build.
    /// Lit and LitGlow are the game's own LT/Prop, so they take the room's ambient, fog and roll-off; Unlit and UnlitAdd are URP's Unlit.
    public static class Mats
    {
        static Material lit, glow, unlit, add;
        static Material T(ref Material m, string n) => m ? m : (m = Resources.Load<Material>("Mats/" + n));

        public static Material Lit(Color c, float metal = 0, float smooth = .5f)
        {
            var m = new Material(T(ref lit, "Lit")) { color = c };
            m.SetFloat("_Metallic", metal);
            m.SetFloat("_Smooth", smooth);
            return m;
        }
        public static Material Glow(Color c, Color emission)
        {
            var m = new Material(T(ref glow, "LitGlow")) { color = c };
            m.SetColor("_Emission", emission);
            return m;
        }
        public static Material Unlit(Color c) => new Material(T(ref unlit, "Unlit")) { color = c };
        /// Transparent and additive: light cones, which should brighten whatever they cross. The queue is set here because URP's
        /// Unlit material GUI puts the template's saved 3100 back to 3000 whenever it validates the material.
        public static Material Add(Color c) => new Material(T(ref add, "UnlitAdd")) { color = c, renderQueue = 3100 };
        /// Transparent and laid over what's behind: scan lines. Added light can only brighten, so a red line over a green pile
        /// came out yellow; blended, it stays red on any pile. Same shader variant as Add, only the blend state differs.
        public static Material Fade(Color c)
        {
            var m = Add(c);
            m.SetFloat("_Blend", 0);
            m.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            m.SetFloat("_DstBlendAlpha", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            return m;
        }
    }
}
