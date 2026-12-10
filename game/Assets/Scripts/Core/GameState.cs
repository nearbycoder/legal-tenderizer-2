using System;
using System.Collections.Generic;

namespace LT
{
    /// Pure progression state: no Unity dependencies, so the balance simulator can run it headlessly.
    [Serializable]
    public class GameState
    {
        public double money, earned, spent, xp, played, gov = 1;
        public long shredded;
        public int level = 1, points, upgradesBought, knacksLearned;
        public int[] up = new int[Content.Upgrades.Count], kn = new int[Content.Knacks.Count];
        public List<string> relics = new List<string>(), hats = new List<string> { "none", "cap" }, done = new List<string>(),
                            prizes = new List<string>();
        public string hat = "cap";
        public int wing;
        public double notes;
        public int[] crew = new int[Content.Mates.Length], perks = new int[Content.Perks.Length];
        public int contractsDone;
        public double awayAt; // unix seconds when last saved, for earnings while away
        public bool freshWing; // just rode the lift: the new wing's pile starts full
        public List<string> counterKeys = new List<string>();
        public List<double> counterVals = new List<double>();
        [NonSerialized]
        Dictionary<string, double> counters;
        [NonSerialized]
        public StatSheet stats = new StatSheet();
        [NonSerialized]
        public double discount;
        Dictionary<string, double> C
        {
            get {
                if (counters == null)
                {
                    counters = new Dictionary<string, double>();
                    for (int i = 0; i < counterKeys.Count; i++) counters[counterKeys[i]] = counterVals[i];
                }
                return counters;
            }
        }
        public double Get(string k) => C.TryGetValue(k, out var v) ? v : 0;
        public void Inc(string k, double v = 1) => C[k] = Get(k) + v;
        public void Max(string k, double v)
        {
            if (v > Get(k)) C[k] = v;
        }
        public void Flush()
        {
            counterKeys.Clear();
            counterVals.Clear();
            foreach (var p in C)
            {
                counterKeys.Add(p.Key);
                counterVals.Add(p.Value);
            }
        }
        public int Lvl(string id) => up[Content.U[id].index];

        public void Recalc()
        {
            stats ??= new StatSheet();
            Fill(stats);
        }
        void Fill(StatSheet t)
        {
            t.Clear();
            foreach (var u in Content.Upgrades)
                if (up[u.index] > 0)
                    foreach (var f in u.fx) t.Apply(f, up[u.index]);
            foreach (var k in Content.Knacks)
                if (kn[k.index] > 0) t.Apply(k.fx, kn[k.index]);
            foreach (var r in Content.Relics)
                if (relics.Contains(r.id)) t.Apply(r.fx, 1);
            foreach (var h in Content.Hats)
                if (h.id == hat && h.mesh != null) t.Apply(h.fx, 1);
            foreach (var m in Content.Mates)
                if (crew[m.index] > 0) t.Apply(m.perk, crew[m.index]);
            foreach (var p in Content.Perks)
                if (perks[p.index] > 0) t.Apply(p.fx, 1);
            foreach (var p in prizes)
                if (int.TryParse(p, out int pi))
                {
                    var pr = Content.Prizes[pi % Content.Prizes.Length];
                    if (pr.cashSeconds == 0) t.Apply(pr.fx, 1);
                }
            t.Bake();
        }
        /// The stats you would have with one more level of something, for the shop's before and after.
        public StatSheet With(Upgrade u, Knack k)
        {
            if (u != null) up[u.index]++;
            if (k != null) kn[k.index]++;
            var t = new StatSheet();
            Fill(t);
            if (u != null) up[u.index]--;
            if (k != null) kn[k.index]--;
            return t;
        }
        public bool Revealed(Upgrade u) => u.wing <= wing && (u.req == null || up[Content.U[u.req].index] > 0);
        public bool WingLocked(Upgrade u) => u.wing > wing;
        public int crewHired
        {
            get {
                int n = 0;
                foreach (var c in crew)
                    if (c > 0) n++;
                return n;
            }
        }
        public int CrewLevels
        {
            get {
                int n = 0;
                foreach (var c in crew) n += c;
                return n;
            }
        }
        public int MarketOwned
        {
            get {
                int n = 0;
                foreach (var c in perks) n += c;
                return n;
            }
        }
        /// Clean Notes come in whole numbers, boosted by perks.
        public double GainNotes(double n)
        {
            n = Math.Max(1, Math.Round(n * stats[Stat.NotesGain]));
            notes += n;
            Inc("notesall", n);
            return n;
        }
        public bool CanHire(Mate m) => m.wing <= wing && crew[m.index] < m.max && notes >= (crew[m.index] == 0 ? m.hire : m.TrainCost(crew[m.index]));
        public bool Hire(Mate m)
        {
            if (!CanHire(m)) return false;
            notes -= crew[m.index] == 0 ? m.hire : m.TrainCost(crew[m.index]);
            crew[m.index]++;
            Recalc();
            return true;
        }
        public bool CanPerk(Perk p) => p.wing <= wing && perks[p.index] == 0 && notes >= p.cost;
        public bool BuyPerk(Perk p)
        {
            if (!CanPerk(p)) return false;
            notes -= p.cost;
            perks[p.index] = 1;
            Recalc();
            return true;
        }
        public double Cost(Upgrade u) => Math.Max(1, Math.Floor(u.CostAt(up[u.index]) * (1 - discount)));
        public bool CanBuy(Upgrade u) => Revealed(u) && up[u.index] < u.max && money >= Cost(u);
        public bool Buy(Upgrade u)
        {
            if (!CanBuy(u)) return false;
            double c = Cost(u);
            money -= c;
            spent += c;
            up[u.index]++;
            upgradesBought++;
            Recalc();
            return true;
        }
        public bool KnackOpen(Knack k) => k.row == 0 || kn[k.index - 1] > 0;
        public bool CanLearn(Knack k) => KnackOpen(k) && kn[k.index] < k.max && points >= k.price;
        public bool Learn(Knack k)
        {
            if (!CanLearn(k)) return false;
            points -= k.price;
            kn[k.index]++;
            knacksLearned++;
            Recalc();
            return true;
        }
        public static double XpNeed(int lvl) => Balance.XpNeed(lvl);
        public static int PointsFor(int lvl) => lvl < 40 ? 1 : lvl < 90 ? 2 : 3;
        public int AddXp(double v)
        {
            xp += v * stats[Stat.XP];
            int n = 0;
            while (xp >= XpNeed(level) && n < 400)
            {
                xp -= XpNeed(level);
                level++;
                points += PointsFor(level);
                n++;
            }
            return n;
        }
        /// Expected $ per unit of face value, ignoring boosts.
        public double ValueMult => stats[Stat.BundleValue] * stats[Stat.Payout] * stats[Stat.Income];
    }
}
