using UnityEngine;

namespace LT
{
    /// FRENZY: keep Gus eating without a pause and every bundle pays more. Any active way of feeding him counts.
    public static class Combo
    {
        public static float Value, Idle;
        static int stage;
        public static float Max => Game.I ? Game.I.St.F(Stat.ComboMax) : .5f;
        public static float Frac => Max > 0 ? Value / Max : 0;
        public static double Mult => 1 + Value;
        public static void Fed(float amount)
        {
            if (!Game.I || Game.I.S.Lvl("frenzy") == 0) return;
            Idle = 0;
            Value = Mathf.Min(Max, Value + amount * .06f * Game.I.St.F(Stat.ComboBuild));
            int s = Frac >= .999f ? 3 : Frac > .66f ? 2 : Frac > .33f ? 1 : 0;
            if (s > stage)
            {
                Sfx.Play("combo_" + s, .8f);
                if (s == 3)
                {
                    Game.I.S.Inc("combomax");
                    Game.Big("FRENZY!", "Gus pays +" + Num.Pct(Max) + " while you keep feeding him");
                }
            }
            stage = s;
        }
        public static void Tick(float dt)
        {
            Idle += dt;
            if (Frac >= .999f) Game.I.S.Max("combomaxt", 0);
            // a breath between sources (a dump, then the cannon) keeps it; walking back to the pile lets it go
            if (Idle > 2.5f) Value = Mathf.MoveTowards(Value, 0, dt * Max * .25f);
            if (Value <= 0) stage = 0;
        }
    }
}
