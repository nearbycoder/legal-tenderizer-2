using System;
using System.Collections.Generic;

namespace LT
{
    /// Prices and XP thresholds derived by EconomySim.Design(). Text asset so it can be regenerated without recompiling.
    public static class Balance
    {
        [Serializable]
        public class Row
        {
            public string id;
            public double[] c;
        }
        [Serializable]
        public class Data
        {
            public Row[] rows;
            public double[] xp, inc, t, sp;
        }
        public static Data D;
        /// The level the plan expects after this many minutes of relaxed play.
        public static double LevelAt(double min) => 1 + 12 * Math.Log(1 + min * .6) + .55 * min;
        public static void Apply(List<Upgrade> ups)
        {
            var ta = UnityEngine.Resources.Load<UnityEngine.TextAsset>("balance");
            if (!ta) return;
            D = UnityEngine.JsonUtility.FromJson<Data>(ta.text);
            foreach (var r in D.rows)
                foreach (var u in ups)
                    if (u.id == r.id) u.costs = r.c;
        }
        public static double XpNeed(int lvl) => D != null && D.xp != null && lvl <= D.xp.Length
                                                    ? D.xp[lvl - 1]
                                                    : (D?.xp != null ? D.xp[^1] * Math.Pow(1.06, lvl - D.xp.Length)
                                                                     : 5 * Math.Pow(1.092, lvl - 1));
        /// Income per second the authored schedule expects once n upgrades are owned.
        public static double Income(int n) => D?.inc == null || D.inc.Length == 0 ? 0 : D.inc[Math.Min(n, D.inc.Length - 1)];
        /// Authored time (seconds) of the n-th upgrade.
        public static double Time(int n) => D?.t == null || D.t.Length == 0 ? 0 : D.t[Math.Min(n, D.t.Length - 1)];
        /// How many upgrades into the authored schedule a player is, judged by money spent rather than by how many
        /// upgrades they own (buying a pile of cheap levels shouldn't count as late-game progress).
        public static int Progress(double spent, int owned)
        {
            var s = D?.sp;
            if (s == null || s.Length == 0) return owned;
            int lo = 0, hi = s.Length;
            while (lo < hi)
            {
                int m = (lo + hi) / 2;
                if (s[m] <= spent) lo = m + 1;
                else hi = m;
            }
            return lo;
        }
        public static double Nice(double v)
        {
            if (v < 10) return Math.Max(1, Math.Round(v));
            double e = Math.Pow(10, Math.Floor(Math.Log10(v)) - 1);
            return Math.Round(v / e) * e;
        }
    }
}
