using UnityEngine;

namespace LT
{
    /// Materials made at run time. Shader.Find only finds shaders a build already carries, and nothing in the scenes uses URP's
    /// own Lit or Unlit, so in a player it returned null and every crew member, claw, belt and the audit boss threw instead
    /// of appearing. These copy templates kept in Resources/Mats, which also keeps the variants they need in the build.
    public static class Mats
    {
        static Material lit, glow, unlit, add;
        static Material T(ref Material m, string n) => m ? m : (m = Resources.Load<Material>("Mats/" + n));

        public static Material Lit(Color c, float metal = 0, float smooth = .5f)
        {
            var m = new Material(T(ref lit, "Lit")) { color = c };
            m.SetFloat("_Metallic", metal);
            m.SetFloat("_Smoothness", smooth);
            return m;
        }
        public static Material Glow(Color c, Color emission)
        {
            var m = new Material(T(ref glow, "LitGlow")) { color = c };
            m.SetColor("_EmissionColor", emission);
            return m;
        }
        public static Material Unlit(Color c) => new Material(T(ref unlit, "Unlit")) { color = c };
        /// Transparent and additive: light cones and scan lines.
        public static Material Add(Color c) => new Material(T(ref add, "UnlitAdd")) { color = c };
    }
}
