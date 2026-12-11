using System;
using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Short timed jobs off the board. Three on offer, one at a time, paid in cash and Clean Notes.
    public class Contracts : MonoBehaviour
    {
        public static Contracts I;
        [Serializable]
        public class Job
        {
            public string kind, text, icon;
            public double goal, start, reward;
            public int notes;
            public float time, left;
        }
        public readonly List<Job> offers = new List<Job>();
        [NonSerialized] public Job active;
        public static bool Open => Game.I && Game.I.S != null && (Game.I.S.upgradesBought >= 14 || Game.I.S.wing > 0);
        /// Bundles per second each way of collecting has been managing lately, so targets stay fair.
        readonly double[] pace = new double[5];
        readonly double[] last = new double[5];
        float sample, peakCombo;

        void Awake() => I = this;

        double Count(string kind)
        {
            var s = Game.I.S;
            return kind switch {
                "sp0" => s.Get("sp0"), "sp1" => s.Get("sp1"), "sp2" => s.Get("sp2"), "sp3" => s.Get("sp3"),
                "dump" => s.Get("dump"), "claw" => s.Get("claw"), "boost" => s.Get("boost"),
                "combo" => peakCombo, _ => s.shredded,
            };
        }

        void Update()
        {
            var g = Game.I;
            if (!g || !g.playing || Director.I.Busy) return;
            float dt = Time.deltaTime;
            sample += dt;
            if (sample > 5)
            {
                for (int i = 0; i < 5; i++)
                {
                    double now = i < 4 ? g.S.Get("sp" + i) : g.S.shredded;
                    double r = Math.Max(0, now - last[i]) / sample;
                    if (last[i] > 0) pace[i] = pace[i] <= 0 ? r : pace[i] * .9 + r * .1;
                    last[i] = now;
                }
                sample = 0;
            }
            // pace starts empty after every scene load; jobs written before the first reading asked for a few hundred bundles
            if (!Open || pace[4] <= 0) return;
            while (offers.Count < 3) offers.Add(Make());
            if (active == null) return;
            peakCombo = Mathf.Max(peakCombo, Combo.Value + 1);
            active.left -= dt;
            if (Progress(active) >= 1)
                Finish(true);
            else if (active.left <= 0)
                Finish(false);
        }
        public double Progress(Job j) => j.kind == "combo" ? Count("combo") / j.goal : (Count(j.kind) - j.start) / j.goal;

        Job Make()
        {
            var g = Game.I;
            var st = g.St;
            var kinds = new List<string> { "shred", "sp0", "boost" };
            if (st.Has(Stat.UDozer)) kinds.AddRange(new[] { "sp1", "dump" });
            if (st.Has(Stat.UClaw)) kinds.AddRange(new[] { "sp2", "claw" });
            if (st.Has(Stat.UCrew) || st.Has(Stat.UDrones)) kinds.Add("sp3");
            if (g.S.Lvl("frenzy") > 0) kinds.Add("combo");
            foreach (var o in offers) kinds.Remove(o.kind);
            if (kinds.Count == 0) kinds.Add("shred");
            string k = kinds[UnityEngine.Random.Range(0, kinds.Count)];
            // a stretch, not a wall: most jobs should land if you lean in. The crew can only be pushed with OVERTIME, so its
            // jobs ask for less
            float hard = k == "sp3" ? UnityEngine.Random.Range(.8f, 1.1f) : UnityEngine.Random.Range(.9f, 1.35f);
            float t = new[] { 60f, 90f, 120f }[UnityEngine.Random.Range(0, 3)];
            double total = Math.Max(pace[4], 5);
            double P(int i) => pace[i] > 0 ? pace[i] : total * .4;
            var j = new Job { kind = k, time = t };
            switch (k)
            {
                case "sp0": j.goal = Round(P(0) * t * hard); j.text = $"Shred {Num.Short(j.goal)} by hand"; j.icon = "hand"; break;
                case "sp1": j.goal = Round(P(1) * t * hard); j.text = $"Shred {Num.Short(j.goal)} with the Dozer"; j.icon = "tractor"; break;
                case "sp2": j.goal = Round(P(2) * t * hard); j.text = $"Shred {Num.Short(j.goal)} with the Claw"; j.icon = "hand-grabbing"; break;
                case "sp3": j.goal = Round(P(3) * t * hard); j.text = $"Let the crew shred {Num.Short(j.goal)}"; j.icon = "users-three"; break;
                case "dump": j.goal = Mathf.Max(2, Mathf.RoundToInt(t / 40 * hard)); j.text = $"Dump {j.goal} hopper loads into Gus"; j.icon = "package"; break;
                case "claw": j.goal = Mathf.Max(3, Mathf.RoundToInt(t / 12 * hard)); j.text = $"Make {j.goal} claw grabs"; j.icon = "crosshair"; break;
                case "boost": j.goal = Mathf.Max(1, Mathf.RoundToInt(t / 70 * hard)); j.text = $"Pop {j.goal} boost bill" + (j.goal > 1 ? "s" : ""); j.icon = "lightning"; t = j.time = 150; break;
                case "combo":
                    j.goal = Math.Round(1 + st[Stat.ComboMax] * Mathf.Clamp(.5f * hard, .45f, .8f), 2);
                    j.text = $"Reach FRENZY x{j.goal:0.00}"; j.icon = "fire"; break;
                default: j.goal = Round(total * t * hard); j.text = $"Shred {Num.Short(j.goal)} bundles"; j.icon = "confetti"; break;
            }
            j.text += $" in {t:0}s";
            j.reward = Math.Max(500, g.Pace * t * .45 * hard);
            j.notes = Mathf.RoundToInt((1 + g.S.wing) * (hard > 1.2f ? 1.5f : 1));
            return j;
        }
        static double Round(double v)
        {
            v = Math.Max(10, v);
            double p = Math.Pow(10, Math.Floor(Math.Log10(v)) - 1);
            return Math.Ceiling(v / p) * p;
        }

        public void Take(int i)
        {
            if (active != null || i < 0 || i >= offers.Count) return;
            active = offers[i];
            offers.RemoveAt(i);
            active.start = Count(active.kind);
            active.left = active.time;
            peakCombo = 0;
            Sfx.Play("contract_new");
            // the job card on the left says it; the toast is only for the first few, while the board is new
            if (Game.I.S.Get("contract") < 3) Game.Notify(active.icon, "JOB TAKEN", active.text);
            Game.Dirty();
        }
        public void Drop()
        {
            if (active == null) return;
            active = null;
            Game.Dirty();
        }
        void Finish(bool won)
        {
            var g = Game.I;
            var j = active;
            active = null;
            if (won)
            {
                double cash = j.reward * g.St[Stat.ContractPay];
                g.Bonus(cash);
                double nn = g.S.GainNotes(j.notes);
                g.S.Inc("contract");
                Sfx.Play("contract_done");
                string pay = $"+{Num.Money(cash)}  +{nn} Clean Note" + (nn > 1 ? "s" : "");
                // a job lands every couple of minutes: the big banner for the first ten, then a toast
                if (g.S.Get("contract") <= 10) Game.Big("JOB DONE!", pay);
                else Game.Notify(j.icon, "JOB DONE", pay);
                Vfx.Jackpot(Player.I.transform.position + Player.I.transform.forward * 2 + Vector3.up);
            }
            else
            {
                Sfx.Play("contract_fail");
                Game.Notify("x", "JOB MISSED", j.text);
            }
            Game.Dirty();
        }
    }
}
