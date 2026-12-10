using System;
using System.Collections.Generic;
using System.Text;
using UnityEditor;

namespace LT.EditorTools
{
    /// Abstract playthrough used to tune costs. Models the four ways of collecting money at once: the best active one
    /// (hands and tools, the cannon or the Dozer) plus the claw and the crew working alongside, across all five wings.
    public static class EconomySim
    {
        /// The fraction of a wing still left when each level is reached, from the terrace sizes.
        static double[] Thresholds(Wing w)
        {
            int n = w.half.Length;
            double tot = 0;
            foreach (var h in w.half) tot += h * h;
            var th = new double[n];
            for (int i = 0; i < n; i++)
            {
                double below = 0;
                for (int j = i + 1; j < n; j++) below += w.half[j] * w.half[j];
                th[i] = i == n - 1 ? -1 : below / tot * .87;
            }
            return th;
        }

        /// Where the run is: which wing, how much is left there, deliveries, notes and crew.
        public class Run
        {
            public int wing, refill;
            public double rem, notes, t, contractT, heatT;
            public readonly List<string> log = new List<string>();
            public readonly double[] arrive = new double[5];
            public Run()
            {
                rem = Wing.All[0].total;
            }
            public double Cleared
            {
                get {
                    var w = Wing.All[wing];
                    double del = 0;
                    for (int i = 0; i < refill; i++) del += w.refills[i].amount;
                    return (w.total + del - rem) / w.Full;
                }
            }
        }

        public struct Rate
        {
            public double bundles, pay, xp, paws, wheels, claw, crew;
        }

        public static Rate Rates(GameState g, Run r, double skill)
        {
            var s = g.stats;
            var w = Wing.All[r.wing];
            double frac = Math.Max(0, r.rem / w.Full);
            double boostV = 1.45 + s[Stat.BoostPower] * .25, flow = 1 + s[Stat.FlowMax] * .5,
                   speed = s[Stat.Move] * s[Stat.Sprint] * (s.Has(Stat.UJet) ? 1.15 : 1),
                   dist = 10 + 24 * Math.Min(1, Math.Max(0, 1 - frac) * 6), travel = 2 * dist / speed + 2.5 / skill;
            double ot = s.Has(Stat.UOvertime) ? s[Stat.OvertimeTime] / Math.Max(10, s[Stat.OvertimeCd]) : 0;
            // ---- paws: one collect-and-deposit loop with the best tool
            double paws = 0;
            void Try(double rate, double cap, double burst)
            {
                rate *= flow * 1.2 * 1.15 * skill;
                double c = Math.Max(0, cap * 1.2 - burst) / rate, dep = Math.Max(.7, 5.0 / s[Stat.ShredSpeed]);
                double cy = c + travel + Math.Min(dep, cap / (6 * s[Stat.DropSpeed]));
                // HEAVE throws the whole load into Gus from wherever you stand: no walk back, just the cooldown and the aim
                if (s.Has(Stat.UHeave) && cap > s[Stat.HandCap] * 1.01) cy = Math.Min(cy, Math.Max(c, s[Stat.HeaveCd]) + 1.8 / skill);
                paws = Math.Max(paws, cap * 1.2 / cy);
            }
            double hc = s[Stat.HandCap], arm = s.Has(Stat.UArmful) ? hc * s[Stat.ArmfulSize] : 0;
            Try(s[Stat.GrabSpeed] * s[Stat.GrabSize], hc + arm, arm);
            if (s.Has(Stat.UBucket)) Try(s[Stat.BucketRate], s[Stat.BagCap] + hc, 0);
            if (s.Has(Stat.UShovel))
                Try(s[Stat.ScoopSize] * s[Stat.ScoopSpeed], s[Stat.BagCap], s.Has(Stat.UPound) ? s[Stat.ScoopSize] * s[Stat.PoundSize] : 0);
            if (s.Has(Stat.UVacuum)) Try(s[Stat.VacRate], s[Stat.BagCap], 0);
            if (s.Has(Stat.UCannon))
            {
                double bar = s.Has(Stat.UBarrage) ? 1 + (s[Stat.BarragePower] - 1) * 4.5 / Math.Max(8, s[Stat.BarrageCd]) : 1;
                paws = Math.Max(paws, s[Stat.CannonRate] * flow * skill * .55 * bar);
            }
            // ---- wheels
            double wheels = 0;
            if (s.Has(Stat.UDozer))
            {
                double nitro = s.Has(Stat.UNitro) ? 1 + (s[Stat.NitroPower] - 1) * s[Stat.NitroTime] / Math.Max(5, s[Stat.NitroCd]) : 1;
                double rd = s[Stat.DozerRate] * (s.Has(Stat.UHarvester) ? 1.6 * s[Stat.ReelRate] : 1) * nitro * .55 * flow * skill;
                double cap = s[Stat.HopperCap], fill = cap / rd;
                double back = s.Has(Stat.UAutoDump) ? .6 : 2 * dist / (s[Stat.DozerSpeed] * .8) + 2.2 / s[Stat.DumpSpeed];
                wheels = cap / (fill + back);
            }
            double active = Math.Max(paws, wheels);
            // ---- the claw works while you do
            double claw = 0;
            if (s.Has(Stat.UClaw))
            {
                double cs = s[Stat.ClawSpeed] * (1 + .6 * ot);
                double cyc = 2 * 14 / (7.5 * cs) + 2 * 7 / (6.5 * cs) + .55 / cs + .5;
                double bite = s[Stat.ClawSize] * (s.Has(Stat.UMagnet) ? 1 + .3 * s[Stat.MagnetPower] : 1) * (1 + .5 * ot) *
                              (s.Has(Stat.UJackpot) ? 1 + (s[Stat.JackpotSize] - 1) * cyc / Math.Max(10, s[Stat.JackpotCd]) : 1);
                double up = s[Stat.AutoClaw] > 0 ? .8 : .55;
                claw = Math.Floor(s[Stat.ClawCount]) * bite / cyc * up * 2; // measured in play: the gantry cycles about twice as fast as this model
            }
            // ---- the crew never stops
            double crew = 0, tube = s.Has(Stat.UTubes) ? s[Stat.TubeRate] : 1, otm = 1 + 2 * ot;
            if (s.Has(Stat.UCrew))
                foreach (var m in Content.Mates)
                {
                    int l = g.crew[m.index];
                    if (l > 0) crew += s[Stat.CrewRate] * (1 + .45 * (l - 1)) * tube * otm;
                }
            if (s.Has(Stat.UBelts)) crew += s[Stat.BeltRate] * Math.Floor(s[Stat.BeltCount]) * tube * otm;
            if (s.Has(Stat.UDrones)) crew += s[Stat.DroneCount] * s[Stat.DroneLoad] / (22 / s[Stat.DroneSpeed]);

            var o = new Rate { paws = paws, wheels = wheels, claw = claw, crew = crew };
            o.bundles = Math.Max(1e-3, active + claw + crew);
            var th = Thresholds(w);
            int d = 0;
            while (d < th.Length - 1 && frac < th[d]) d++;
            double dv = w.denom[d];
            double combo = g.Lvl("frenzy") > 0 ? 1 + s[Stat.ComboMax] * .45 : 1;
            o.pay = o.bundles * dv * 1.12 * g.ValueMult * (1 + (boostV - 1) * active / o.bundles) * combo *
                    (1 + s[Stat.CritChance] * (s[Stat.CritMult] - 1)) * (1 + s[Stat.LuckyChance] * (s[Stat.LuckyMult] - 1));
            o.xp = o.bundles * Math.Sqrt(dv);
            return o;
        }

        static void Knacks(GameState g)
        {
            for (int n = 0; n < 30; n++)
            {
                Knack pk = null;
                foreach (var k in Content.Knacks)
                    if (g.CanLearn(k) && (pk == null || g.kn[k.index] * 3 + k.row + k.price < g.kn[pk.index] * 3 + pk.row + pk.price))
                        pk = k;
                if (pk == null) break;
                g.Learn(pk);
            }
        }
        /// Spend Clean Notes the way a player would: hire anyone new, then the cheapest perk or training.
        static void Spend(GameState g)
        {
            for (int n = 0; n < 20; n++)
            {
                Mate bm = null;
                int bc = int.MaxValue;
                if (g.stats.Has(Stat.UCrew))
                    foreach (var m in Content.Mates)
                    {
                        if (!g.CanHire(m)) continue;
                        int c = g.crew[m.index] == 0 ? m.hire / 3 : m.TrainCost(g.crew[m.index]);
                        if (c < bc)
                        {
                            bc = c;
                            bm = m;
                        }
                    }
                Perk bp = null;
                foreach (var p in Content.Perks)
                    if (g.CanPerk(p) && (bp == null || p.cost < bp.cost))
                        bp = p;
                if (bp != null && (bm == null || bp.cost <= bc))
                    g.BuyPerk(bp);
                else if (bm != null)
                    g.Hire(bm);
                else
                    break;
            }
        }
        /// Clean Notes trickle in from the job board and security sweeps.
        static void Notes(GameState g, Run r, double dt)
        {
            if (g.upgradesBought >= 14 || r.wing > 0)
            {
                r.contractT += dt;
                while (r.contractT > 200)
                {
                    r.contractT -= 200;
                    g.GainNotes(1.2 * (1 + r.wing) * .75);
                }
            }
            if (r.wing > 0 || g.upgradesBought >= 40)
            {
                r.heatT += dt;
                while (r.heatT > 420)
                {
                    r.heatT -= 420;
                    g.GainNotes((1 + r.wing) * .7);
                }
            }
        }
        static readonly int[] ClearNotes = { 10, 25, 50, 90 };
        /// Shred `n` bundles out of the current wing; handles deliveries and riding the lift down.
        static void Dig(GameState g, Run r, double n, double leaveAt = .95)
        {
            r.rem -= n;
            var w = Wing.All[r.wing];
            if (r.refill < w.refills.Length && r.rem <= w.refills[r.refill].at)
            {
                r.rem += w.refills[r.refill].amount;
                r.log.Add($"{Num.Time(r.t)}  {w.key} delivery {r.refill + 1}");
                r.refill++;
            }
            if (r.wing < 4 && r.Cleared >= leaveAt)
            {
                g.GainNotes(ClearNotes[r.wing]);
                r.wing++;
                g.wing = r.wing;
                g.Recalc();
                r.refill = 0;
                r.rem = Wing.All[r.wing].total;
                r.arrive[r.wing] = r.t;
                r.log.Add($"{Num.Time(r.t)}  ARRIVE {Wing.All[r.wing].name}");
            }
        }
        static double Wt((double t, Upgrade u, int lvl) e) => e.u.max == 1 && e.u.id != "grip" ? (e.t < 900 ? 3 : 4) : 1;
        static double LevelAt(double min) => 1 + 12 * Math.Log(1 + min * .6) + .55 * min;

        /// Plays the authored schedule and writes the prices that make it true.
        public static string Design(double skill = 1)
        {
            var ev = new List<(double t, Upgrade u, int lvl)>();
            foreach (var u in Content.Upgrades)
                for (int i = 0; i < u.max; i++) ev.Add((u.TimeAt(i) * 60, u, i));
            ev.Sort((a, b) => a.t != b.t ? a.t.CompareTo(b.t) : a.u.index.CompareTo(b.u.index));
            var incs = new List<double>();
            var costs = new Dictionary<string, double[]>();
            foreach (var u in Content.Upgrades) costs[u.id] = new double[u.max];
            var g = new GameState();
            g.Recalc();
            var r = new Run();
            double xp = 0, xpPrev = 0, log = 0, endT = 0;
            int lv = 1, e = 0, late = 0;
            var xpc = new List<double>();
            var sb = new StringBuilder();
            while (e < ev.Count || r.rem > 0)
            {
                var c = Rates(g, r, skill);
                double next = e < ev.Count ? ev[e].t : r.t + 5, dt = Math.Max(0, next - r.t);
                // integrate in small steps so wing changes land at the right time
                double inc = c.pay;
                for (double left = dt; left > 0;)
                {
                    double h = Math.Min(left, 10);
                    left -= h;
                    c = Rates(g, r, skill);
                    inc = c.pay;
                    r.t += h;
                    xp += c.xp * h;
                    Dig(g, r, c.bundles * h);
                    Notes(g, r, h);
                    Spend(g);
                    if (r.wing == 4 && r.rem <= 0) break;
                }
                while (lv < LevelAt(r.t / 60))
                {
                    xpc.Add(Math.Max(lv == 1 ? 2 : xpc[^1] * 1.005, xp - xpPrev));
                    xpPrev = xp;
                    lv++;
                    g.points += GameState.PointsFor(lv);
                }
                Knacks(g);
                if (e < ev.Count)
                {
                    incs.Add(inc);
                    var (et, u, l) = ev[e];
                    if (u.wing > r.wing && late++ < 12)
                        sb.AppendLine($"  LATE {u.id}#{l} wants wing {u.wing + 1} at {Num.Time(et)}, still in wing {r.wing + 1}");
                    double W = 0;
                    for (int k = Math.Max(0, e - 60); k < Math.Min(ev.Count, e + 60); k++)
                        if (Math.Abs(ev[k].t - et) < 75) W += Wt(ev[k]);
                    double span = Math.Min(150, et + 75);
                    costs[u.id][l] = Balance.Nice(Math.Max(l > 0 ? costs[u.id][l - 1] * 1.12 : 1, inc * Wt(ev[e]) * span / W * .92));
                    if (u.wing > g.wing) g.wing = u.wing; // the schedule is the plan; price it as if it were on time
                    g.up[u.index]++;
                    g.Recalc();
                    g.wing = r.wing;
                    e++;
                }
                if (r.wing == 4 && r.rem <= 0 && endT == 0) endT = r.t;
                if (r.t > log)
                {
                    log += 900;
                    sb.AppendLine($"  [{Num.Time(r.t)}] w{r.wing + 1} {r.Cleared:P0} paws={Num.Short(c.paws)} wheels={Num.Short(c.wheels)} claw={Num.Short(c.claw)} crew={Num.Short(c.crew)} inc={Num.Short(inc)}/s lv={lv} notes={g.notes:0} crew={g.CrewLevels}");
                }
                if (r.t > 10 * 3600) break;
            }
            foreach (var l in r.log) sb.AppendLine(l);
            while (xpc.Count < 700) xpc.Add(xpc[^1] * 1.03);
            // cumulative spend along the schedule: how far along a player is, whatever order they buy in
            var sp = new double[ev.Count];
            for (int i = 0; i < ev.Count; i++) sp[i] = (i > 0 ? sp[i - 1] : 0) + costs[ev[i].u.id][ev[i].lvl];
            var data = new Balance.Data { inc = incs.ToArray(), t = ev.ConvertAll(x => x.t).ToArray(), xp = xpc.ToArray(), sp = sp,
                                          rows = new Balance.Row[Content.Upgrades.Count] };
            for (int i = 0; i < data.rows.Length; i++)
                data.rows[i] = new Balance.Row { id = Content.Upgrades[i].id, c = costs[Content.Upgrades[i].id] };
            System.IO.File.WriteAllText("Assets/Resources/balance.json", UnityEngine.JsonUtility.ToJson(data));
            AssetDatabase.ImportAsset("Assets/Resources/balance.json", ImportAssetOptions.ForceSynchronousImport);
            Balance.Apply(Content.Upgrades);
            sb.AppendLine("design end " + Num.Time(endT) + "  levels " + lv);
            return sb.ToString();
        }

        /// A greedy player with the designed prices: when do things actually happen, and how long are the dry spells?
        public static string Play(double skill = 1, bool verbose = true)
        {
            var g = new GameState();
            g.Recalc();
            var r = new Run();
            var sb = new StringBuilder();
            double nextLog = 0, lastBuy = 0, maxGap = 0, gapAt = 0, buyT = 0;
            var marks = new[] { "bucket", "shovel", "vac", "drones", "evo1", "dozer", "crew", "nitro", "harv", "evo2", "claw",
                                "cannon", "jackpot", "autoclaw", "belts", "tubes", "evo3", "evo4", "frenzy" };
            var seen = new HashSet<string>();
            var gaps = new double[5];
            const double step = 5;
            while (!(r.wing == 4 && r.rem <= 0) && r.t < 12 * 3600)
            {
                var c = Rates(g, r, skill);
                g.money += c.pay * step;
                g.earned += c.pay * step;
                g.shredded += (long)(c.bundles * step);
                g.AddXp(c.xp * step);
                r.t += step;
                Dig(g, r, c.bundles * step);
                Notes(g, r, step);
                Spend(g);
                buyT += step;
                if (buyT >= 20)
                {
                    buyT = 0;
                    for (int n = 0; n < 60; n++)
                    {
                        Upgrade pick = null;
                        foreach (var u in Content.Upgrades)
                            if (g.CanBuy(u) && (pick == null || Prio(g, u) < Prio(g, pick))) pick = u;
                        if (pick == null) break;
                        if (r.t - lastBuy > maxGap)
                        {
                            maxGap = r.t - lastBuy;
                            gapAt = r.t;
                        }
                        gaps[r.wing] = Math.Max(gaps[r.wing], r.t - lastBuy);
                        lastBuy = r.t;
                        g.Buy(pick);
                    }
                    Knacks(g);
                }
                foreach (var m in marks)
                    if (!seen.Contains(m) && g.Lvl(m) > 0)
                    {
                        seen.Add(m);
                        r.log.Add($"{Num.Time(r.t)}  {m}  (plan {Content.U[m].t0:0}m) w{r.wing + 1} {r.Cleared:P0} lvl={g.level}");
                    }
                if (verbose && r.t > nextLog)
                {
                    nextLog += 1200;
                    int left = 0;
                    foreach (var u in Content.Upgrades) left += u.max - g.up[u.index];
                    r.log.Add($"   [{Num.Time(r.t)}] w{r.wing + 1} {r.Cleared:P0} lvl={g.level} $={Num.Short(g.money)} paws={Num.Short(c.paws)} wheels={Num.Short(c.wheels)} claw={Num.Short(c.claw)} crew={Num.Short(c.crew)} upsLeft={left} notes={g.notes:0} crew={g.CrewLevels}");
                }
            }
            foreach (var l in r.log) sb.AppendLine(l);
            int l2 = 0, tot = 0;
            foreach (var u in Content.Upgrades)
            {
                l2 += u.max - g.up[u.index];
                tot += u.max;
            }
            sb.AppendLine($"DONE {Num.Time(r.t)} lvl={g.level} earned={Num.Short(g.earned)} upgrades {tot - l2}/{tot} knacks {g.knacksLearned} maxGap={maxGap:0}s at {Num.Time(gapAt)} gaps/wing={string.Join(",", Array.ConvertAll(gaps, x => x.ToString("0")))}");
            sb.AppendLine("arrivals " + string.Join(" ", Array.ConvertAll(r.arrive, x => Num.Time(x))));
            return sb.ToString();
        }
        /// Throughput of each pillar along the authored schedule, assuming each wing is reached on time.
        public static string Curve(params double[] mins)
        {
            var sb = new StringBuilder();
            foreach (var m in mins)
            {
                var g = new GameState();
                int w = 0;
                foreach (var u in Content.Upgrades)
                    for (int i = 0; i < u.max; i++)
                        if (u.TimeAt(i) <= m)
                        {
                            g.up[u.index]++;
                            w = Math.Max(w, u.wing);
                        }
                g.wing = w;
                foreach (var mt in Content.Mates)
                    if (mt.wing <= w)
                        g.crew[mt.index] = (int)Math.Clamp((m - (mt.wing == 0 ? 90 : 55 + mt.wing * 80)) / 15, 0, 8);
                g.Recalc();
                var r = new Run { wing = w, rem = Wing.All[w].Full * .5 };
                var c = Rates(g, r, 1);
                sb.AppendLine($"{m,4:0}m w{w + 1} paws={Num.Short(c.paws)} wheels={Num.Short(c.wheels)} claw={Num.Short(c.claw)} crew={Num.Short(c.crew)} total={Num.Short(c.bundles)} pay={Num.Short(c.pay)}");
            }
            return sb.ToString();
        }
        /// How many bundles the schedule digs between wing changes, if every wing starts on time.
        public static string Sizes(params double[] edges)
        {
            var sb = new StringBuilder();
            for (int k = 0; k + 1 < edges.Length; k++)
            {
                double sum = 0;
                for (double m = edges[k]; m < edges[k + 1]; m += .5)
                {
                    var g = new GameState();
                    foreach (var u in Content.Upgrades)
                        for (int i = 0; i < u.max; i++)
                            if (u.TimeAt(i) <= m)
                                g.up[u.index]++;
                    g.wing = k;
                    foreach (var mt in Content.Mates)
                        if (mt.wing <= k)
                            g.crew[mt.index] = (int)Math.Clamp((m - (mt.wing == 0 ? 90 : 55 + mt.wing * 80)) / 15, 0, 8);
                    g.Recalc();
                    var r = new Run { wing = k, rem = Wing.All[k].Full * Math.Max(.02, 1 - (m - edges[k]) / (edges[k + 1] - edges[k])) };
                    sum += Rates(g, r, 1).bundles * 30;
                }
                sb.AppendLine($"wing {k + 1} {edges[k]:0}-{edges[k + 1]:0}m digs {Num.Short(sum)} (now {Num.Short(Wing.All[k].Full)})");
            }
            return sb.ToString();
        }
        public static string StatCurve(Stat[] stats, params double[] mins)
        {
            var sb = new StringBuilder();
            sb.AppendLine("min  " + string.Join("  ", Array.ConvertAll(stats, x => x.ToString())));
            foreach (var m in mins)
            {
                var g = new GameState();
                foreach (var u in Content.Upgrades)
                    for (int i = 0; i < u.max; i++)
                        if (u.TimeAt(i) <= m)
                        {
                            g.up[u.index]++;
                            g.wing = Math.Max(g.wing, u.wing);
                        }
                g.Recalc();
                sb.AppendLine($"{m,4:0} " + string.Join("  ", Array.ConvertAll(stats, x => Num.Short(g.stats[x]))));
            }
            return sb.ToString();
        }
        static double Prio(GameState g, Upgrade u)
        {
            double c = g.Cost(u);
            if (u.max == 1) c *= .35;
            if (u.cat == Cat.Move || u.cat == Cat.Boosts || u.cat == Cat.Heat) c *= 2.5;
            return c;
        }
    }
}
