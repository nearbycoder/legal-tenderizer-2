using static LT.Stat;

namespace LT
{
    /// A critter you can hire. Hiring and training cost Clean Notes; every level adds their perk and digs faster.
    public class Mate
    {
        public string id, name, kind, job, intro, model, icon;
        public int wing, hire, max = 8;
        public Fx perk;
        public string[] barks;
        public int index;
        public int TrainCost(int lvl) => System.Math.Max(1, (int)System.Math.Round(hire * .25 * System.Math.Pow(1.2, lvl)));
    }
    /// A permanent perk from Old Dime's Black Market, paid for in Clean Notes.
    public class Perk
    {
        public string id, name, desc, icon;
        public int cost, wing;
        public Fx fx;
        public int index;
    }

    public static partial class Content
    {
        static Fx Pm(Stat s, double v) => new Fx(s, Op.Pct, v);
        static Fx Mm(Stat s, double v) => new Fx(s, Op.Mul, v);
        static Fx Am(Stat s, double v) => new Fx(s, Op.Add, v);
        public static readonly Mate[] Mates = Numbered(new[] {
            new Mate { id = "tater", name = "Tater", kind = "Badger", job = "Digger", wing = 1, hire = 3, model = "Tater",
                       icon = "shovel", perk = Pm(CrewRate, 0.036),
                       intro = "Tater. I dig. You point. We get along.",
                       barks = new[] { "Dig dig dig.", "Found a coin. Keeping it.", "Tater likes this job.", "Hole's getting deep. Good." } },
            new Mate { id = "mops", name = "Mops", kind = "Rabbit", job = "Getaway Driver", wing = 1, hire = 5, model = "Mops",
                       icon = "steering-wheel", perk = Pm(DozerRate, 0.04),
                       intro = "Mops. I drive. Fast. Do you need fast? You look like you need fast.",
                       barks = new[] { "Vroom. That's a technical term.", "Mirrors, signal, steal.", "I could drive this blindfolded. I won't. Probably." } },
            new Mate { id = "velvet", name = "Velvet", kind = "Cat", job = "Croupier", wing = 2, hire = 8, model = "Velvet",
                       icon = "cards", perk = Pm(ClawSize, 0.025),
                       intro = "Velvet. I ran the tables here for nine years. Nine lives, nine years. I'm due a change.",
                       barks = new[] { "The house always wins, darling. We're the house now.", "Place your bets.", "Purrfectly legal. Mostly." } },
            new Mate { id = "quill", name = "Quill", kind = "Porcupine", job = "Accountant", wing = 2, hire = 12, model = "Quill",
                       icon = "calculator", perk = Mm(Income, 1.05),
                       intro = "Quill. Accountant. I've audited everyone in this building. They're all crooks. I want in.",
                       barks = new[] { "Carry the one...", "Tax season never ends.", "That's a rounding error. In our favour." } },
            new Mate { id = "bolt", name = "Bolt", kind = "Squirrel", job = "Mechanic", wing = 3, hire = 18, model = "Bolt",
                       icon = "wrench", perk = Pm(BeltRate, 0.025),
                       intro = "Bolt! Mechanic! I fix things! Fast! Sorry! Coffee!",
                       barks = new[] { "Tightened it! Everything! All of it!", "That noise is normal. Probably!", "Nuts! I mean bolts!" } },
            new Mate { id = "pip", name = "Pip & Squeak", kind = "Mice", job = "Tube Runners", wing = 3, hire = 25, model = "PipSqueak",
                       icon = "pipe", perk = Pm(TubeRate, 0.05),
                       intro = "I'm Pip. I'm Squeak. We run the tubes. We finish each other's... sandwiches.",
                       barks = new[] { "Wheee! Tube!", "Package for Gus!", "Squeak, you're on my tail. Literally." } },
            new Mate { id = "dime", name = "Old Dime", kind = "Opossum", job = "The Fence", wing = 0, hire = 40, model = "OldDime",
                       icon = "handshake", perk = Pm(NotesGain, .1),
                       intro = "Me? Work? At my age? ...Make it worth my while, kid.",
                       barks = new[] { "Back in my day we stole with our hands.", "*plays dead* ...is it gone?", "Cash is king, kid. I'm the kingmaker." } },
        });
        static Mate[] Numbered(Mate[] m)
        {
            for (int i = 0; i < m.Length; i++) m[i].index = i;
            return m;
        }

        public static readonly Perk[] Perks = BuildPerks();
        static Perk[] BuildPerks()
        {
            var l = new System.Collections.Generic.List<Perk>();
            void Pk(int w, string id, string name, string desc, string icon, int cost, Fx fx) =>
                l.Add(new Perk { wing = w, id = id, name = name, desc = desc, icon = icon, cost = cost, fx = fx, index = l.Count });
            Pk(0, "m_ink", "Forged Ink", "Every bundle is worth 15% more.", "pen-nib", 1, Mm(BundleValue, 1.15));
            Pk(0, "m_gus", "Black-Market Oil", "Gus shreds 20% faster.", "drop", 1, Pm(ShredSpeed, .2));
            Pk(0, "m_xp", "Correspondence Course", "25% more XP.", "graduation-cap", 1, Pm(XP, .25));
            Pk(0, "m_bag", "Smuggler's Lining", "Bag holds 20% more.", "bag", 1, Mm(BagCap, 1.2));
            Pk(0, "m_fast", "Stolen Sneakers", "Move 8% faster.", "sneaker", 1, Pm(Move, .08));
            Pk(0, "m_crit", "Weighted Gloves", "+3% critical chance.", "hand-fist", 2, Am(CritChance, .03));
            Pk(0, "m_inc", "Cayman Connection", "All income +20%.", "island", 2, Mm(Income, 1.2));
            Pk(0, "m_boost", "Bootleg Batteries", "Boosts hit 15% harder.", "battery-charging", 2, Am(BoostPower, .15));
            Pk(1, "m_dozer", "Hot-Wired Engine", "Dozer power +25%.", "engine", 3, Mm(DozerRate, 1.093));
            Pk(1, "m_hop", "Extra Plywood", "Hopper holds 25% more.", "package", 3, Mm(HopperCap, 1.143));
            Pk(1, "m_crew", "Hard Hats", "Crew digs 20% faster.", "users-three", 4, Mm(CrewRate, 1.056));
            Pk(1, "m_away", "Unpaid Overtime", "Earn 15% more while the game is closed.", "moon", 4, Pm(OfflineRate, .15));
            Pk(1, "m_drone", "Magpie Seed", "Magpies carry 25% more.", "bird", 4, Mm(DroneLoad, 1.25));
            Pk(1, "m_pay", "Gold Fillings", "Gus pays 25% more.", "tooth", 4, Mm(Payout, 1.25));
            Pk(1, "m_heat", "Bribed Guard", "+15% heat resistance.", "hand-coins", 4, Am(HeatResist, .15));
            Pk(1, "m_ct", "Fixer's Rolodex", "Contracts pay 30% more.", "address-book", 4, Pm(ContractPay, .3));
            Pk(2, "m_claw", "Rigged Machine", "The claw grabs 25% more.", "hand-grabbing", 6, Mm(ClawSize, 1.057));
            Pk(2, "m_cannon", "Hollow Points", "The cannon fires 25% faster.", "megaphone", 6, Mm(CannonRate, 1.182));
            Pk(2, "m_luck", "Marked Cards", "Lucky bundles appear twice as often.", "cards", 7, Mm(LuckyChance, 2));
            Pk(2, "m_combo", "Adrenaline Shots", "FRENZY tops out 20% higher.", "syringe", 7, Am(ComboMax, .2));
            Pk(2, "m_gold", "Fool's Gold", "Golden bundles are worth 30% more.", "coins", 8, Mm(GoldMult, 1.3));
            Pk(2, "m_reel", "Greased Reel", "Harvester reel +25%.", "grains", 8, Mm(ReelRate, 1.093));
            Pk(2, "m_inc2", "Swiss Account", "All income +30%.", "bank", 10, Mm(Income, 1.3));
            Pk(2, "m_notes", "Laundry Detergent", "+20% Clean Notes from everything.", "washing-machine", 10, Pm(NotesGain, .2));
            Pk(3, "m_belt", "Turbo Rollers", "Belts run 30% faster.", "conveyor", 13, Mm(BeltRate, 1.057));
            Pk(3, "m_tube", "Vacuum Seals", "All automation delivers 15% more.", "pipe", 13, Pm(TubeRate, 0.075));
            Pk(3, "m_crew2", "Crew Bonus Scheme", "Crew digs 30% faster.", "currency-circle-dollar", 14, Mm(CrewRate, 1.082));
            Pk(3, "m_auto", "Claw Firmware", "The auto-claw works 25% faster.", "cpu", 14, Pm(AutoClaw, .25));
            Pk(3, "m_value", "Counterfeit Plates", "Every bundle is worth 30% more.", "printer", 16, Mm(BundleValue, 1.3));
            Pk(3, "m_pay2", "Diamond Teeth", "Gus pays 30% more.", "diamond", 18, Mm(Payout, 1.3));
            Pk(3, "m_heatpay", "Thrill Junkie", "Security events pay 50% more.", "siren", 18, Pm(HeatPay, .5));
            Pk(3, "m_away2", "Graveyard Shift", "+4h of earnings while away.", "moon-stars", 20, Am(OfflineHours, 4));
            Pk(4, "m_claw2", "Claw of Midas", "The claw grabs 40% more.", "hand-grabbing", 25, Mm(ClawSize, 1.088));
            Pk(4, "m_dozer2", "Gold-Plated Blade", "Dozer power +40%.", "tractor", 25, Mm(DozerRate, 1.144));
            Pk(4, "m_cannon2", "Golden Gun", "The cannon fires 40% faster.", "megaphone", 25, Mm(CannonRate, 1.287));
            Pk(4, "m_belt2", "Golden Belts", "Belts run 40% faster.", "conveyor", 27, Mm(BeltRate, 1.073));
            Pk(4, "m_inc3", "The Long Con", "All income +50%.", "crown", 32, Mm(Income, 1.5));
            Pk(4, "m_all", "Dime's Blessing", "Everything pays 25% more. He means it.", "hand-heart", 40, Mm(Payout, 1.25));
            return l.ToArray();
        }
    }
}
