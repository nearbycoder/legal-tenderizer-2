using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace LT
{
    /// The sequel's extra pages: Penny's crew, Old Dime's Black Market and the job board.
    public partial class Ui
    {
        Mate mateSel;
        Perk perkSel;

        ScrollView Grid(VisualElement mid)
        {
            var grid = new ScrollView(ScrollViewMode.Vertical) { horizontalScrollerVisibility = ScrollerVisibility.Hidden }.Cls("grid");
            mid.Add(grid);
            return grid;
        }
        VisualElement Card(ScrollView grid, string name, string icon, string title, bool first)
        {
            var e = grid.contentContainer.E("card" + (first ? " first" : ""), true);
            e.name = name;
            var r = e.E("row");
            r.E("disc").Ic(icon);
            r.L(title, "t h");
            e.E("grow");
            return e;
        }

        // ---------------- crew ----------------
        void CrewPage(VisualElement p)
        {
            var g = Game.I;
            var mid = p.E("grow shrink");
            var bar = mid.E("toolbar");
            bar.L("Penny's Crew", "h1 h grow");
            var rate = bar.L("", "sub");
            refresh += () => rate.Set(CrewWorks.I ? "Digging " + Num.Short(CrewWorks.I.Rate) + " bundles a second" : "");
            var grid = Grid(mid);
            var det = p.E("detail", true);
            bool first = true;
            foreach (var m in Content.Mates)
            {
                if (m.wing > g.S.wing + 1) continue;
                var e = Card(grid, "m-" + m.id, m.icon, m.name, first);
                first = false;
                mateSel ??= m;
                var pr = e.E("pips");
                var pips = new VisualElement[m.max];
                for (int i = 0; i < m.max; i++) pips[i] = pr.E("pip");
                var price = e.L("", "price h");
                e.Go(() =>
                     {
                         if (mateSel != m)
                         {
                             mateSel = m;
                             Sfx.Play("hover", .5f);
                             refresh();
                         }
                         else
                             Hire(m);
                     },
                     () =>
                     {
                         mateSel = m;
                         MateDetail(det);
                     });
                refresh += () =>
                {
                    int l = g.S.crew[m.index];
                    e.On("can", g.S.CanHire(m));
                    e.On("max", l >= m.max);
                    e.On("shut", m.wing > g.S.wing);
                    e.On("sel", mateSel == m);
                    price.Set(l >= m.max      ? "Maxed"
                              : m.wing > g.S.wing ? "Joins in wing " + (m.wing + 1)
                              : Notes(l == 0 ? m.hire : m.TrainCost(l)));
                    for (int i = 0; i < pips.Length; i++) pips[i].On("on", i < l);
                };
            }
            refresh += () => MateDetail(det);
        }
        void Hire(Mate m)
        {
            var g = Game.I;
            bool fresh = g.S.crew[m.index] == 0;
            if (!g.S.Hire(m))
            {
                Sfx.Play("deny", .6f);
                return;
            }
            Sfx.Play(fresh ? "crew_hire" : "level", .8f);
            if (fresh)
            {
                Game.Notify(m.icon, m.name.ToUpperInvariant() + " JOINS THE CREW", m.kind + ", " + m.job);
                Game.Say(m.intro, 5, m.id);
            }
            Game.Dirty();
            screenDirty = true;
        }
        void MateDetail(VisualElement d)
        {
            var m = mateSel;
            var g = Game.I;
            if (m == null) return;
            int l = g.S.crew[m.index];
            string key = $"m{m.id}{l}{g.S.notes}";
            if (key == detKey) return;
            detKey = key;
            d.Clear();
            var face = Face(m.id, "talk");
            var h = d.E("hero");
            h.E("seal");
            h.Ic(m.icon).style.backgroundImage = face;
            d.L(m.name, "t h");
            d.L(m.kind + " · " + m.job, "lv h");
            d.L("“" + m.intro + "”", "d");
            d.L(l == 0 ? "Not hired yet" : $"Level {l} of {m.max}", "lv h");
            var f = m.perk;
            var now = g.St[f.s];
            Line(d, "Perk", Content.FxText(f) + " per level", null);
            Line(d, "Digs", l == 0 ? "-" : Num.Short(g.St[Stat.CrewRate] * (1 + .45 * (l - 1))) + "/s",
                 l >= m.max ? null : Num.Short(g.St[Stat.CrewRate] * (1 + .45 * l)) + "/s");
            d.E("grow");
            if (l >= m.max)
            {
                d.L("Fully trained. Terrifyingly good at this.", "foot");
                return;
            }
            if (m.wing > g.S.wing)
            {
                d.L("Joins when you reach " + Wing.All[m.wing].The + ".", "foot");
                return;
            }
            int cost = l == 0 ? m.hire : m.TrainCost(l);
            d.B((l == 0 ? "Hire  " : "Train  ") + Notes(cost), () => Hire(m), g.S.CanHire(m) ? "wide" : "wide off").name = "detail-hire";
        }

        // ---------------- black market ----------------
        public static double LaunderPrice => Math.Max(250, Game.I.S.earned * .03 * Math.Pow(1.25, Game.I.S.Get("launder" + Wing.Index)));
        public static bool Launder()
        {
            var g = Game.I;
            double c = LaunderPrice;
            if (g.S.money < c) return false;
            g.S.money -= c;
            g.S.Inc("launder" + Wing.Index);
            g.S.GainNotes(1);
            Sfx.Play("coin_launder");
            Sfx.Play("prestige", .5f);
            Game.Dirty();
            return true;
        }
        /// Old Dime knows people. Spare Clean Notes buy a stretch of 1.5x everything, so notes stay worth earning once every
        /// perk is owned.
        public static int FavorPrice => (int)Math.Round((4 + 3 * Wing.Index) * Math.Pow(1.15, Math.Min(20, Game.I.S.Get("favor" + Wing.Index))));
        public static bool Favor()
        {
            var g = Game.I;
            int c = FavorPrice;
            if (g.S.notes < c) return false;
            g.S.notes -= c;
            g.S.Inc("favor" + Wing.Index);
            g.S.Inc("favors");
            g.AddBoost("all", "DIME'S FAVOR", "handshake", 1.5f, 1.6f);
            Sfx.Play("prestige", .6f);
            Game.Big("A FAVOR, CALLED IN", "Dime knows a guy. 1.5x everything for a while");
            Game.Dirty();
            return true;
        }
        void Market(VisualElement p)
        {
            var g = Game.I;
            var mid = p.E("grow shrink");
            var bar = mid.E("toolbar");
            bar.L("Old Dime's Black Market", "h1 h grow");
            var lb = bar.B("", () =>
                               {
                                   if (!Launder()) Sfx.Play("deny");
                                   screenDirty = true;
                               }, "small");
            lb.name = "launder";
            refresh += () => lb.Text("Launder " + Num.Money(LaunderPrice) + " for 1 note");
            var fb = bar.B("", () =>
                               {
                                   if (!Favor()) Sfx.Play("deny");
                                   screenDirty = true;
                               }, "small");
            fb.name = "favor";
            refresh += () => fb.Text("Call in a favor  " + Notes(FavorPrice));
            var grid = Grid(mid);
            var det = p.E("detail", true);
            bool first = true;
            foreach (var k in Content.Perks)
            {
                if (k.wing > g.S.wing + 1) continue;
                var e = Card(grid, "k-" + k.id, k.icon, k.name, first);
                first = false;
                perkSel ??= k;
                var price = e.L("", "price h");
                e.Go(() =>
                     {
                         if (perkSel != k)
                         {
                             perkSel = k;
                             Sfx.Play("hover", .5f);
                             refresh();
                         }
                         else
                             BuyPerk(k);
                     },
                     () =>
                     {
                         perkSel = k;
                         PerkDetail(det);
                     });
                refresh += () =>
                {
                    bool own = g.S.perks[k.index] > 0;
                    e.On("can", g.S.CanPerk(k));
                    e.On("max", own);
                    e.On("shut", k.wing > g.S.wing);
                    e.On("sel", perkSel == k);
                    price.Set(own ? "Owned" : k.wing > g.S.wing ? "In stock in wing " + (k.wing + 1) : Notes(k.cost));
                };
            }
            refresh += () => PerkDetail(det);
        }
        void BuyPerk(Perk k)
        {
            var g = Game.I;
            if (!g.S.BuyPerk(k))
            {
                Sfx.Play("deny", .6f);
                return;
            }
            g.S.Inc("perks");
            Sfx.Play("market_buy");
            string[] l = { "Pleasure doin' business.", "Don't tell nobody where you got it.", "No refunds. No receipts. No questions.",
                           "That one fell off a truck. A very specific truck." };
            Game.Say(Game.Turn("dime sold", l), 3, "dime");
            Game.Dirty();
            screenDirty = true;
        }
        void PerkDetail(VisualElement d)
        {
            var k = perkSel;
            var g = Game.I;
            if (k == null) return;
            bool own = g.S.perks[k.index] > 0;
            string key = $"k{k.id}{own}{g.S.notes}";
            if (key == detKey) return;
            detKey = key;
            d.Clear();
            Hero(d, k.icon);
            d.L(k.name, "t h");
            d.L(k.desc, "d");
            Line(d, Cap(Content.StatName(k.fx.s)), Content.Val(k.fx.s, g.St[k.fx.s]), own ? null : Content.FxText(k.fx));
            d.E("grow");
            if (own)
            {
                d.L("Yours for good. Dime says it was never here.", "foot");
                return;
            }
            if (k.wing > g.S.wing)
            {
                d.L("Dime gets this in when you reach " + Wing.All[k.wing].The + ".", "foot");
                return;
            }
            d.B("Buy  " + Notes(k.cost), () => BuyPerk(k), g.S.CanPerk(k) ? "wide" : "wide off").name = "detail-perk";
        }

        // ---------------- jobs ----------------
        void Jobs(VisualElement p)
        {
            var c = Contracts.I;
            var mid = p.E("grow shrink");
            var bar = mid.E("toolbar");
            bar.L("The Job Board", "h1 h grow");
            bar.L("One job at a time. Pays in cash and Clean Notes.", "sub");
            var grid = Grid(mid);
            var det = p.E("detail", true);
            if (c == null) return;
            if (c.active != null)
            {
                var j = c.active;
                var e = Card(grid, "job-active", j.icon, j.text, true);
                e.AddToClassList("sel");
                var t = e.L("", "price h");
                var bf = e.Bar().f;
                refresh += () =>
                {
                    if (c.active != j) return;
                    t.Set(Mathf.CeilToInt(j.left) + "s left");
                    bf.Frac((float)c.Progress(j));
                };
            }
            if (c.active == null && c.offers.Count == 0)
            {
                // the board waits for a few seconds of play after a scene load, so it can size the targets
                grid.L("Gus is still sizing you up. Jobs go up in a few seconds.", "d");
                refresh += () => { if (c.offers.Count > 0 && screen == "jobs") Open("jobs"); };
            }
            for (int i = 0; i < c.offers.Count; i++)
            {
                int k = i;
                var j = c.offers[i];
                var e = Card(grid, "job-" + i, j.icon, j.text, c.active == null && i == 0);
                // what Finish will pay, with the contract and Clean Notes bonuses
                double nn = Math.Max(1, Math.Round(j.notes * Game.I.St[Stat.NotesGain]));
                e.L(Num.Money(j.reward * Game.I.St[Stat.ContractPay]) + "  +" + nn + (nn > 1 ? " notes" : " note"), "price h");
                e.On("can", c.active == null);
                e.Go(() =>
                     {
                         if (c.active != null)
                         {
                             Sfx.Play("deny", .6f);
                             return;
                         }
                         c.Take(k);
                         Open(null);
                     });
            }
            det.Clear();
            Hero(det, "note-pencil");
            if (c.active != null)
            {
                det.L("On the job", "t h");
                det.L(c.active.text, "d");
                det.E("grow");
                det.B("Walk away from this job", () =>
                                                  {
                                                      c.Drop();
                                                      screenDirty = true;
                                                  }, "wide ghost").name = "drop-job";
            }
            else
            {
                det.L("Pick a job", "t h");
                det.L("The clock starts when you take it. Targets are set from how fast you've been going lately.", "d");
                Line(det, "Jobs done", Game.I.S.Get("contract").ToString("0"), null);
            }
        }
    }
}
