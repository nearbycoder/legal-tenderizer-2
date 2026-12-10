using System;
using System.Collections.Generic;
using static LT.Stat;

namespace LT
{
    public class Upgrade
    {
        public string id, name, desc, icon, req;
        public Cat cat;
        public int max, wing;
        public double t0, t1;
        public Fx[] fx;
        public int index;
        public double[] costs;
        public double CostAt(int lvl) => costs == null || lvl >= costs.Length ? 1e300 : costs[lvl];
        public double TimeAt(int lvl) => max == 1 ? t0 : t0 + (t1 - t0) * lvl / (max - 1);
        public Pillar Pillar => Content.PillarOf(cat);
    }
    public class Knack
    {
        public string id, name, icon;
        public Cat cat;
        public int col, row, max, price;
        public Fx fx;
        public int index;
        public bool special;
    }
    public class Relic
    {
        public string id, name, lore, mesh;
        public int wing;
        public Fx fx;
    }
    public class Hat
    {
        public string id, name, perk, mesh, how = "Buried in a chest";
        public Fx fx;
    }
    public class Achievement
    {
        public string id, name, desc;
        public Func<GameState, double> value;
        public double goal;
        public int index;
    }

    /// All authored game data. Costs are tuned against EconomySim. Times (t0, t1) are minutes into a relaxed playthrough.
    public static partial class Content
    {
        public static readonly List<Upgrade> Upgrades = new List<Upgrade>();
        public static readonly Dictionary<string, Upgrade> U = new Dictionary<string, Upgrade>();
        public static readonly List<Knack> Knacks = new List<Knack>();
        public static readonly List<Achievement> Achievements = new List<Achievement>();
        public static readonly string[] CatName = { "Hands", "Pail",   "Shovel", "Vacuum",    "Bag",  "Gus",    "Legs",
                                                    "Magpies", "Luck", "Boosts", "Cannon",    "Dozer", "Hopper", "Harvester",
                                                    "Claw",  "Gantry", "Magnet", "Crew",      "Belts", "Heat" };
        public static readonly string[] CatIcon = { "hand",  "pail",       "shovel", "vacuum", "tote",   "gear",
                                                    "person-simple-run", "drone", "clover", "lightning", "megaphone",
                                                    "tractor", "package", "grains", "hand-grabbing", "crane", "magnet",
                                                    "users-three", "conveyor", "siren" };
        public static readonly string[] GusForms = { "Gus", "Gus Plus", "Deluxe Gus", "Gus Supreme", "GUSZILLA" };
        public static string GusName => GusForms[UnityEngine.Mathf.Clamp(Game.I && Game.I.S != null ? (int)Game.I.St[Stat.GusForm] : 0, 0, 4)];
        public static readonly string[] PillarName = { "Paws", "Wheels", "Claw", "Crew", "Everything" };
        public static readonly string[] PillarIcon = { "paw-print", "tractor", "hand-grabbing", "users-three", "star-four" };
        public static readonly Cat[][] PillarCats = {
            new[] { Cat.Hands, Cat.Bucket, Cat.Shovel, Cat.Vacuum, Cat.Cannon, Cat.Bag },
            new[] { Cat.Dozer, Cat.Hopper, Cat.Harvester },
            new[] { Cat.Claw, Cat.Gantry, Cat.Magnet },
            new[] { Cat.Drones, Cat.Crew, Cat.Belts },
            new[] { Cat.Shredder, Cat.Luck, Cat.Boosts, Cat.Move, Cat.Heat },
        };
        /// Every category in the order the sidebars show them, pillar by pillar.
        public static readonly int[] CatOrder = Order();
        static int[] Order()
        {
            var o = new List<int>();
            foreach (var p in PillarCats)
                foreach (var c in p) o.Add((int)c);
            return o.ToArray();
        }
        /// The category this many steps along the sidebars' order, wrapping round.
        public static int CatStep(int c, int d)
        {
            int i = Math.Max(0, Array.IndexOf(CatOrder, c));
            return CatOrder[((i + d) % CatOrder.Length + CatOrder.Length) % CatOrder.Length];
        }
        public static Pillar PillarOf(Cat c)
        {
            for (int p = 0; p < PillarCats.Length; p++)
                if (Array.IndexOf(PillarCats[p], c) >= 0) return (Pillar)p;
            return Pillar.Shared;
        }
        static Fx A(Stat s, double v) => new Fx(s, Op.Add, v);
        static Fx P(Stat s, double v) => new Fx(s, Op.Pct, v);
        static Fx M(Stat s, double v) => new Fx(s, Op.Mul, v);
        static Fx Un(Stat s) => new Fx(s, Op.Flag, 1);
        static int curWing;
        // The late times were written against a longer plan, with the Reserve running from 5:28 to 7:20. Playing, the Reserve
        // opens near 4:20 and the game ends near 5:30, so a tenth of the shop was priced for after the credits and the last
        // two wings had little to buy. Map the authored times onto the real wings, the last few just past the plan's end so
        // the final stretch of the Reserve still has something to save up for.
        static readonly double[] Wrote = { 0, 140, 228, 328, 440 }, Plays = { 0, 140, 204, 262, 345 };
        public static double Plan(double t)
        {
            for (int i = 1; i < Wrote.Length; i++)
                if (t <= Wrote[i]) return Plays[i - 1] + (t - Wrote[i - 1]) * (Plays[i] - Plays[i - 1]) / (Wrote[i] - Wrote[i - 1]);
            return Plays[^1] + (t - Wrote[^1]) * (Plays[^1] - Plays[^2]) / (Wrote[^1] - Wrote[^2]);
        }
        static void Add(Cat c, string id, string name, string icon, double t0, double t1, int max, string req, string desc,
                        params Fx[] fx)
        {
            t0 = Plan(t0);
            t1 = Plan(t1);
            var u = new Upgrade { cat = c,   id = id,     name = name, icon = icon,           t0 = t0, t1 = t1, max = max,
                                  req = req, desc = desc, fx = fx,     index = Upgrades.Count, wing = curWing };
            Upgrades.Add(u);
            U[id] = u;
        }
        static void K(Cat c, int col, params(string name, string icon, int max, int price, Fx fx)[] n)
        {
            for (int i = 0; i < n.Length; i++)
                Knacks.Add(new Knack { cat = c, col = col, row = i, id = $"{(int)c}.{col}.{i}", name = n[i].name,
                                       icon = n[i].icon, max = n[i].max, price = n[i].price, fx = n[i].fx, index = Knacks.Count,
                                       special = n[i].fx.op == Op.Flag });
        }

        static Content()
        {
            Paws();
            Wheels();
            Claws();
            Crews();
            Shared();
            KnackTrees();
            BuildAchievements();
            Balance.Apply(Upgrades);
        }

        // ====================================================================== PAWS
        static void Paws()
        {
            curWing = 0;
            // ---------------- HANDS ----------------
            Add(Cat.Hands, "grip", "Fingerless Gloves", "hand-palm", 0.4, 0.4, 1, null, "Prison issue. Very breathable.",
                A(HandCap, 4));
            Add(Cat.Hands, "quick", "Jailhouse Reflexes", "hand-pointing", 1, 8, 6, "grip", "Two years of pinching pudding cups.",
                P(GrabSpeed, .22));
            Add(Cat.Hands, "pockets", "Prison Pockets", "pants", 1.3, 10, 8, "grip", "Orange is the new storage.",
                M(HandCap, 1.45));
            Add(Cat.Hands, "two", "Two-Fisted", "hands-clapping", 2.5, 13, 10, "quick", "Each grab takes more bundles.",
                M(GrabSize, 1.45));
            Add(Cat.Hands, "long", "Long Arm of the Law", "arrows-out-line-horizontal", 3, 11, 4, "pockets",
                "Reach further. Ironic, given the circumstances.", A(Reach, .45));
            Add(Cat.Hands, "butter", "Slippery Paws", "hand-arrow-down", 4, 12, 5, "two", "Drop bundles into Gus faster.",
                P(DropSpeed, .40));
            Add(Cat.Hands, "sleeves", "Stuffed Jumpsuit", "t-shirt", 6, 15, 8, "two", "One size fits all of it.",
                M(HandCap, 1.5));
            Add(Cat.Hands, "armful", "ARMFUL", "person-arms-spread", 7.5, 7.5, 1, "sleeves",
                "Signature move. Press [SIG] for one enormous hug.", Un(UArmful));
            Add(Cat.Hands, "bear", "Bear Hug", "heart", 8.5, 17, 5, "armful", "ARMFUL grabs a bigger heap.", P(ArmfulSize, .3));
            Add(Cat.Hands, "wind", "Second Wind", "wind", 9, 17, 5, "armful", "ARMFUL recharges sooner.", M(ArmfulCd, .86));
            Add(Cat.Hands, "octopus", "Octopus Technique", "hand-grabbing", 10, 19, 8, "armful",
                "Nobody knows how. Grab far more each time.", M(GrabSize, 1.5), M(HandCap, 1.2));
            Add(Cat.Hands, "pick", "Pickpocket Diploma", "graduation-cap", 14, 28, 6, "octopus",
                "Accredited. Not by anyone real.", P(GrabSpeed, .3), M(GrabSize, 1.2));
            // ---------------- PAIL ----------------
            Add(Cat.Bucket, "bucket", "The Trusty Pail (Again)", "pail", 8.5, 8.5, 1, "armful",
                "It was in evidence. Of course it was. Hold [FIRE] to plough through cash.", Un(UBucket));
            Add(Cat.Bucket, "rim", "Sharpened Rim", "knife", 9.1, 21, 6, "bucket", "Scoop faster.", M(BucketRate, 1.14));
            Add(Cat.Bucket, "wide", "Wide Mouth", "arrows-out-line-horizontal", 9.6, 22, 4, "bucket", "Scoop a wider patch.",
                P(BucketWidth, .16), M(BucketRate, 1.05));
            Add(Cat.Bucket, "swing", "Good Rhythm", "metronome", 10.5, 25, 5, "rim", "Find the groove. Scoop faster.",
                M(BucketRate, 1.12));
            Add(Cat.Bucket, "heave", "HEAVE", "arrow-bend-up-right", 14, 14, 1, "swing",
                "Signature move. Hold [SIG], then let go in the gold to hurl the whole load at Gus.", Un(UHeave));
            Add(Cat.Bucket, "arc", "Perfect Arc", "target", 15, 29, 5, "heave", "HEAVE pays a bigger trick-shot bonus.",
                P(HeavePay, .20));
            Add(Cat.Bucket, "elbow", "Elbow Grease", "drop", 15.5, 29, 4, "heave", "HEAVE recharges sooner.", M(HeaveCd, .84));
            Add(Cat.Bucket, "tin", "Double-Dip Bottom", "stack", 16, 33, 6, "heave", "It is somehow deeper now.",
                M(BucketRate, 1.12));
            Add(Cat.Bucket, "champ", "Pail Champion", "trophy", 20, 40, 6, "tin", "Regional finalist. Bucket division.",
                M(BucketRate, 1.1), P(BucketWidth, .05));
            // ---------------- SHOVEL ----------------
            Add(Cat.Shovel, "shovel", "Gravedigger's Friend", "shovel", 23, 23, 1, "heave",
                "Huge bites of the pile with every swing.", Un(UShovel));
            Add(Cat.Shovel, "blade", "Broader Blade", "arrows-out-line-horizontal", 23.6, 39, 5, "shovel",
                "Every scoop takes more.", M(ScoopSize, 1.06), P(ScoopWidth, .07));
            Add(Cat.Shovel, "backswing", "Lazy Backswing", "timer", 24.5, 41, 5, "shovel", "Swing more often.",
                P(ScoopSpeed, .06));
            Add(Cat.Shovel, "dig", "Dig Dug Deeper", "caret-double-down", 26, 45, 5, "blade", "Every scoop takes more.",
                M(ScoopSize, 1.06));
            Add(Cat.Shovel, "pound", "GROUND POUND", "hammer", 29, 29, 1, "dig",
                "Signature move. Press [SIG] to slam a crater straight into your bag.", Un(UPound));
            Add(Cat.Shovel, "crater", "Crater Maker", "circles-three", 30, 47, 5, "pound", "GROUND POUND blasts out more.",
                P(PoundSize, .15));
            Add(Cat.Shovel, "shock", "Shock Absorbers", "arrows-vertical", 31, 47, 4, "pound",
                "GROUND POUND recharges sooner.", M(PoundCd, .84));
            Add(Cat.Shovel, "titan", "Titanium Edge", "diamond", 32, 53, 5, "pound", "Every scoop takes more.",
                M(ScoopSize, 1.06));
            Add(Cat.Shovel, "spade", "Royal Spade", "crown", 50, 92, 6, "titan", "Knighted for services to digging.",
                M(ScoopSize, 1.08));
            // ---------------- VACUUM ----------------
            Add(Cat.Vacuum, "vac", "Le Suck 4000", "vacuum", 37, 37, 1, "pound",
                "One thousand more than last time. A vortex. For money. Hold [FIRE].", Un(UVacuum));
            Add(Cat.Vacuum, "motor", "Bigger Motor", "engine", 37.6, 54, 6, "vac", "Suck harder.", M(VacRate, 1.05));
            Add(Cat.Vacuum, "bell", "Trumpet Bell", "megaphone", 38.5, 55, 4, "vac", "A wider mouth.", P(VacWidth, .15),
                M(VacRate, 1.04));
            Add(Cat.Vacuum, "hose", "Longer Hose", "ruler", 39, 53, 4, "vac", "Pulls from further away.", P(VacRange, .15));
            Add(Cat.Vacuum, "turbine", "Jet Turbine", "fan", 41, 61, 6, "motor", "Suck much harder.", M(VacRate, 1.05));
            Add(Cat.Vacuum, "overload", "OVERLOAD", "fire", 45, 45, 1, "turbine",
                "Signature move. Press [SIG] and ignore the red light for a few seconds.", Un(UOverload));
            Add(Cat.Vacuum, "redlight", "Tape Over the Light", "warning", 46, 63, 4, "overload", "OVERLOAD is stronger.",
                P(OverPower, .25));
            Add(Cat.Vacuum, "coolant", "Coolant Loop", "thermometer-cold", 47, 63, 4, "overload",
                "OVERLOAD lasts longer and recharges sooner.", P(OverTime, .25), M(OverCd, .88));
            Add(Cat.Vacuum, "blackhole", "Pocket Black Hole", "planet", 49, 74, 5, "overload",
                "Insurance will not cover this.", M(VacRate, 1.10));
            curWing = 1;
            Add(Cat.Vacuum, "cyclone", "Cyclone Separator", "hurricane", 75, 130, 6, "blackhole",
                "Spins the money twice as fast as the dust.", M(VacRate, 1.08));
            // ---------------- BAG ----------------
            curWing = 0;
            Add(Cat.Bag, "bag", "Bottomless-ish Bag", "bag", 9.5, 19, 6, "bucket", "The bag holds more.", M(BagCap, 1.30));
            Add(Cat.Bag, "seams", "Triple Stitching", "needle", 13, 29, 6, "bag", "The bag holds more.", M(BagCap, 1.20));
            Add(Cat.Bag, "wheels", "Tiny Wheels", "tire", 19, 33, 4, "seams", "A full bag, but make it nimble.",
                P(Move, .05), M(BagCap, 1.04));
            Add(Cat.Bag, "expand", "Clown Car Lining", "arrows-out", 24, 44, 6, "shovel", "Physics has left the chat.",
                M(BagCap, 1.10));
            Add(Cat.Bag, "fold", "Folded Space", "cube", 38, 59, 6, "vac", "There is a small town in here.", M(BagCap, 1.12));
            Add(Cat.Bag, "singular", "Event Horizon Pouch", "planet", 49, 79, 6, "fold",
                "Nothing escapes. Not even receipts.", M(BagCap, 1.12));
            curWing = 1;
            Add(Cat.Bag, "tardis", "Bigger on the Inside", "door", 95, 200, 8, "singular", "It's a police box. Ironic again.",
                M(BagCap, 1.12));
            curWing = 3;
            Add(Cat.Bag, "pocketdim", "Pocket Dimension", "circle-half", 230, 330, 8, "tardis",
                "A whole universe of lint. And money.", M(BagCap, 1.12));
            curWing = 4;
            Add(Cat.Bag, "infbag", "The Infinite Tote", "infinity", 330, 430, 8, "pocketdim", "Reusable. Forever.",
                M(BagCap, 1.12));
            // ---------------- CANNON ----------------
            curWing = 2;
            Add(Cat.Cannon, "cannon", "The Money Cannon", "megaphone", 150, 150, 1, "vac",
                "Penny built it from a leaf blower and spite. Hold [FIRE]: it inhales cash and fires it straight into Gus.",
                Un(UCannon));
            Add(Cat.Cannon, "drum", "Bigger Drum", "disc", 151, 182, 6, "cannon", "Fire faster.", M(CannonRate, 1.089));
            Add(Cat.Cannon, "choke", "Tight Choke", "crosshair", 152, 176, 4, "cannon", "Reach further into the pile.",
                P(CannonRange, .2));
            Add(Cat.Cannon, "spread", "Wide Intake", "funnel", 153, 178, 4, "cannon", "Inhale a wider patch.",
                P(CannonWidth, .15), M(CannonRate, 1.022));
            Add(Cat.Cannon, "rifling", "Rifled Barrel", "spiral", 156, 200, 6, "drum", "Spin it. Fire faster.",
                M(CannonRate, 1.074));
            Add(Cat.Cannon, "barrage", "BARRAGE", "fire", 168, 168, 1, "rifling",
                "Signature move. Press [SIG] and the cannon goes full auto for a few glorious seconds.", Un(UBarrage));
            Add(Cat.Cannon, "ammo", "Ammo Belt", "dots-nine", 169, 200, 4, "barrage", "BARRAGE fires harder.",
                P(BarragePower, .25));
            Add(Cat.Cannon, "shroud", "Barrel Shroud", "thermometer-cold", 170, 200, 4, "barrage", "BARRAGE recharges sooner.",
                M(BarrageCd, .85));
            Add(Cat.Cannon, "gatling", "Gatling Conversion", "fan", 190, 260, 6, "barrage", "Six barrels. Why not.",
                M(CannonRate, 1.089));
            curWing = 3;
            Add(Cat.Cannon, "rail", "Rail Cannon", "lightning", 255, 330, 6, "gatling", "Magnets, mostly. And attitude.",
                M(CannonRate, 1.089), P(CannonRange, .1));
            curWing = 4;
            Add(Cat.Cannon, "mintcond", "Mint Condition", "sparkle", 330, 425, 7, "rail", "Polished to a crime.",
                M(CannonRate, 1.089));
        }
    }
}
