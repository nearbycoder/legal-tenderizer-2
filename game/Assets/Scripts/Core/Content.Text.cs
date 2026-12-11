using System;
using static LT.Stat;

namespace LT
{
    public static partial class Content
    {
        static void Ac(string id, string name, string desc, Func<GameState, double> v, double goal) =>
            Achievements.Add(new Achievement { id = id, name = name, desc = desc, value = v, goal = goal,
                                               index = Achievements.Count });
        static void Tier(string id, Func<GameState, double> v, params(double g, string n, string d)[] t)
        {
            foreach (var x in t) Ac(id + x.g.ToString("0"), x.n, x.d, v, x.g);
        }
        /// How many of the four ways have paid in this wing: Game.Shred sets one bit for each.
        static double Ways(GameState s)
        {
            int m = (int)s.Get("pw" + s.wing);
            return (m & 1) + (m >> 1 & 1) + (m >> 2 & 1) + (m >> 3 & 1);
        }
        static void BuildAchievements()
        {
            Tier("hand", s => s.Get("grab"), (1, "Petty Theft", "Pocket your first bundle"),
                 (500, "Sticky Fingers", "Make 500 grabs by hand"), (5000, "Repeat Offender", "Make 5,000 grabs by hand"),
                 (20000, "Habitual", "Make 20,000 grabs by hand"));
            Tier("shred", s => s.shredded, (1, "Destroying Evidence", "Feed Gus his first bundle"),
                 (1e6, "Ream Dream", "Shred a million bundles"), (1e8, "Confetti Cannon", "Shred 100 million bundles"),
                 (1e9, "Legal Tenderizer", "Shred a billion bundles. Again."), (1e10, "Ten-Figure Shredder", "Shred 10 billion bundles"),
                 (1e11, "Ticker Tape Parade", "Shred 100 billion bundles"), (5e11, "Halfway to Ruin", "Shred 500 billion bundles"),
                 (1e12, "Mint Condition", "Shred a trillion bundles"));
            Tier("earn", s => s.earned, (1000, "Pocket Money", "Earn $1k"), (1e6, "Six Zeroes", "Earn $1m"),
                 (1e9, "Old Money", "Earn $1b"), (1e12, "GDP Incident", "Earn $1t"), (1e15, "Economists Hate This", "Earn $1qa"),
                 (1e18, "Money Is Fake", "Earn $1qi"), (1e21, "Hyperinflation", "Earn $1sx"), (1e24, "Post-Scarcity", "Earn $1sp"),
                 (1e27, "Numbers Stop Meaning Things", "Earn $1oc"));
            Tier("spend", s => s.spent, (1e6, "Retail Therapy", "Spend $1m"), (1e12, "Business Expense", "Spend $1t"),
                 (1e18, "It's Deductible", "Spend $1qi"), (1e24, "Stimulus Package", "Spend $1sp"));
            Tier("lvl", s => s.level, (5, "Getting the Hang of It", "Reach level 5"), (25, "Career Criminal", "Reach level 25"),
                 (50, "Journeyman", "Reach level 50"), (100, "Made Raccoon", "Reach level 100"),
                 (200, "Legend of the Bins", "Reach level 200"), (250, "Most Wanted", "Reach level 250"));
            Tier("up", s => s.upgradesBought, (1, "Reinvesting", "Buy an upgrade"),
                 (50, "Accessory to the Crime", "Buy 50 upgrade levels"), (250, "Fully Kitted", "Buy 250 upgrade levels"),
                 (800, "No Receipt Needed", "Buy 800 upgrade levels"), (978, "Everything Store", "Buy every upgrade level"));
            Tier("kn", s => s.knacksLearned, (1, "Quick Study", "Learn a knack"), (50, "Bag of Tricks", "Learn 50 knacks"),
                 (200, "Master of Trades", "Learn 200 knacks"), (400, "Polymath", "Learn 400 knacks"));
            Tier("boost", s => s.Get("boost"), (1, "Catch That Bill", "Catch a boost bill"),
                 (50, "Thrill Seeker", "Catch 50 boost bills"), (200, "Adrenaline Budget", "Catch 200 boost bills"));
            Tier("crit", s => s.Get("crit"), (1, "Clean Cut", "Land a critical shred"),
                 (1000, "Surgical", "Land 1,000 critical shreds"), (10000, "Precision Instrument", "Land 10,000 critical shreds"));
            Tier("lucky", s => s.Get("lucky"), (1, "Somebody Up There", "Shred a lucky bundle"),
                 (500, "House Always Loses", "Shred 500 lucky bundles"));
            Tier("relic", s => s.relics.Count, (1, "Finders Keepers", "Dig up a find"), (9, "Curator", "Dig up nine finds"),
                 (27, "Museum Piece", "Dig up 27 finds"), (45, "The Whole Collection", "Dig up all 45 finds"));
            Tier("note", s => s.Get("note"), (1, "Golden Ticket", "Feed the Gold Teller"),
                 (25, "Valued Customer", "Feed the Gold Teller 25 times"), (75, "Private Banking", "Feed the Gold Teller 75 times"));
            Tier("chest", s => s.Get("chest"), (1, "X Marks the Spot", "Open a buried chest"),
                 (10, "Treasure Hunter", "Open ten chests"), (25, "Every Last Trinket", "Open all 25 chests"));
            Tier("crate", s => s.Get("crate"), (1, "Special Delivery", "Feed Gus a jackpot crate"),
                 (15, "Return to Sender", "Feed Gus 15 jackpot crates"));
            Tier("drone", s => s.Get("drone"), (1, "Bird Brain", "Magpies deliver a load"),
                 (1000, "Air Traffic", "Magpies deliver 1,000 loads"), (10000, "Murder of Magpies", "Magpies deliver 10,000 loads"));
            Tier("move", s => s.Get("sig"), (1, "Signature Style", "Use a signature move"),
                 (100, "Show-Off", "Use signature moves 100 times"), (1000, "Signature Collection", "Use signature moves 1,000 times"));
            Tier("jump", s => s.Get("jump"), (200, "Leg Day", "Jump 200 times"), (2000, "Kangaroo Court", "Jump 2,000 times"));
            Tier("fly", s => s.Get("fly"), (120, "Unlicensed Pilot", "Fly for two minutes"),
                 (1200, "Frequent Flyer", "Fly for twenty minutes"));
            Tier("walk", s => s.Get("walk"), (1000, "Pacing", "Walk 1 km"), (10000, "Getaway Training", "Walk 10 km"),
                 (42195, "Marathon Heist", "Walk a marathon"));
            Tier("ride", s => s.Get("ride"), (1, "Free Ride", "Hitch a lift on a Magpie"));
            Tier("drive", s => s.Get("drive"), (100, "Learner's Permit", "Drive the Dozer 100 m"),
                 (5000, "Road Warrior", "Drive the Dozer 5 km"), (25000, "Long Haul", "Drive the Dozer 25 km"));
            Tier("dump", s => s.Get("dump"), (1, "Tip It", "Dump a hopper into Gus"), (500, "Dump Truck", "Dump 500 hoppers"));
            Tier("nitro", s => s.Get("nitro"), (1, "Need for Greed", "Fire the NITRO"), (100, "Fast and Furious-ish", "Fire NITRO 100 times"));
            Tier("clawg", s => s.Get("claw"), (1, "It Actually Grabbed It", "Win a claw grab"),
                 (500, "Arcade Regular", "Win 500 claw grabs"), (5000, "Claw Machine Champion", "Win 5,000 claw grabs"));
            Tier("cannon", s => s.Get("cannonsec"), (60, "Point and Shoot", "Fire the Money Cannon for a minute"),
                 (1800, "Artillery", "Fire the Money Cannon for half an hour"));
            Tier("crewh", s => s.crewHired, (1, "Hiring Manager", "Hire a crew member"), (4, "The Gang's All Here", "Hire four crew"),
                 (7, "Full Payroll", "Hire every crew member"));
            Tier("crewl", s => s.CrewLevels, (10, "Team Building", "Raise crew levels 10 times"),
                 (40, "Corporate Retreat", "Raise crew levels 40 times"), (56, "Dream Team", "Max out the whole crew"));
            Tier("ct", s => s.Get("contract"), (1, "Freelancer", "Finish a contract"), (25, "Contractor", "Finish 25 contracts"),
                 (100, "Fixer's Favourite", "Finish 100 contracts"));
            Tier("heat", s => s.Get("heatwin"), (1, "Laying Low", "Survive a security event"),
                 (20, "Can't Touch This", "Survive 20 security events"));
            Tier("notes", s => s.Get("notesall"), (10, "Laundry Day", "Earn 10 Clean Notes"),
                 (250, "Spin Cycle", "Earn 250 Clean Notes"), (2000, "Money Launderer", "Earn 2,000 Clean Notes"));
            Tier("mk", s => s.MarketOwned, (1, "Black Market Regular", "Buy from Old Dime"),
                 (20, "Preferred Customer", "Buy 20 Black Market perks"), (38, "Dime's Best Friend", "Buy every Black Market perk"));
            Tier("combo", s => s.Get("combomax"), (1, "On a Roll", "Fill the FRENZY meter"),
                 (60, "Unstoppable", "Fill the FRENZY meter 60 times"));
            Tier("vacs", s => s.Get("vacsec"), (1200, "Deep Clean", "Run the vacuum for 20 minutes"));
            Tier("wing", s => s.wing + (s.Get("wingclear" + s.wing) > 0 ? 1 : 0), (1, "Case Closed", "Finish the Evidence Lockup"),
                 (2, "Off the Truck", "Finish the Armored Depot"), (3, "The House Loses", "Finish the Lucky Lagoon"),
                 (4, "Out of Print", "Finish the Press Hall"), (5, "Gold Standard", "Empty the Reserve"));
            Tier("gus", s => s.stats[GusForm], (1, "Gus Plus", "Evolve Gus once"), (2, "Deluxe", "Evolve Gus twice"),
                 (3, "Supreme Leader", "Evolve Gus three times"), (4, "Kaiju", "Evolve Gus into GUSZILLA"));
            Ac("bucket", "Pail Rider", "Unlock the pail", s => s.Lvl("bucket"), 1);
            Ac("shovel", "Groundskeeper", "Unlock the shovel", s => s.Lvl("shovel"), 1);
            Ac("vac", "Nature Abhors", "Unlock the vacuum", s => s.Lvl("vac"), 1);
            Ac("cannonu", "Big Guns", "Unlock the Money Cannon", s => s.Lvl("cannon"), 1);
            Ac("dozeru", "Behind the Wheel", "Unlock the Dozer", s => s.Lvl("dozer"), 1);
            Ac("harvu", "Reap What You Sow", "Unlock the Harvester", s => s.Lvl("harv"), 1);
            Ac("clawu", "Claw Enforcement", "Unlock the Big Claw", s => s.Lvl("claw"), 1);
            Ac("beltu", "Industrial Revolution", "Unlock the conveyor belts", s => s.Lvl("belts"), 1);
            Ac("jet", "Not a Flight Risk", "Unlock the jetpack", s => s.Lvl("jet"), 1);
            Ac("dr", "Flock Together", "Unlock the Magpies", s => s.Lvl("drones"), 1);
            Ac("bare", "Bare-Knuckle Banking", "Earn $1m before buying the pail", s => s.Get("barehands"), 1);
            Ac("deliv", "Hide!", "Survive a delivery", s => s.Get("delivery"), 1);
            Ac("sigs", "Full Repertoire", "Learn all nine signature moves",
               s => s.Lvl("armful") + s.Lvl("heave") + s.Lvl("pound") + s.Lvl("overload") + s.Lvl("rally") + s.Lvl("barrage") +
                    s.Lvl("nitro") + s.Lvl("jackpot") + s.Lvl("overtime"), 9);
            Ac("four", "Four Ways to Win", "Collect money with paws, wheels, claw and crew in one wing", Ways, 4);
            Ac("away", "Passive Income", "Come back to money your crew made while you were away", s => s.Get("offline"), 1);
            Ac("clear", "Spotless", "Shred the very last bundle in a wing", s => s.Get("cleared"), 1);
            Ac("fast", "In and Out", "Empty a wing in under an hour", s => s.Get("clearedfast"), 1);
            Ac("audit", "Audited", "Defeat AUDIT", s => s.Get("auditdown"), 1);
            Ac("end", "Follow the Money", "See the ending", s => s.Get("ending"), 1);
            Ac("pet", "Who's a Good Shredder", "Pat Gus", s => s.Get("pat"), 1);
            Ac("dime", "Playing Possum", "Startle Old Dime", s => s.Get("startle"), 1);
            Ac("hats", "Mad Hatter", "Own 15 hats", s => s.hats.Count, 15);
        }

        /// A stat as the shop shows it: "6 bundles", "12s", "x1.5".
        public static string Val(Stat s, double v)
        {
            switch (s)
            {
            case HandCap:
            case GrabSize:
            case ScoopSize:
            case BagCap:
            case DroneLoad:
            case DroneCount:
            case HopperCap:
            case ClawSize:
            case ClawCount:
            case BeltCount:
            case GusForm:
                return Num.Short(Math.Floor(v));
            case BucketRate:
            case VacRate:
            case GrabSpeed:
            case CannonRate:
            case DozerRate:
            case CrewRate:
            case BeltRate:
                return Num.Short(v) + "/s";
            case CritChance:
            case LuckyChance:
            case FlowMax:
            case Discount:
            case ComboMax:
            case HeatResist:
            case OfflineRate:
                return Num.Pct(v);
            case Reach:
            case VacRange:
            case BucketWidth:
            case ScoopWidth:
            case VacWidth:
            case Jump:
            case CannonRange:
            case CannonWidth:
            case DozerWidth:
            case ClawRadius:
                return v.ToString("0.0") + "m";
            case ArmfulCd:
            case HeaveCd:
            case PoundCd:
            case OverCd:
            case RallyCd:
            case PumpCd:
            case OverTime:
            case RallyTime:
            case BoostTime:
            case FlowHold:
            case JetFuel:
            case BarrageCd:
            case NitroCd:
            case NitroTime:
            case JackpotCd:
            case OvertimeCd:
            case OvertimeTime:
                return v.ToString("0.0") + "s";
            case OfflineHours:
                return v.ToString("0.#") + "h";
            case HeavePay:
                return "+" + Num.Pct(v - 1);
            case Stat.Move:
            case DozerSpeed:
                return v.ToString("0.0") + "m/s";
            default:
                return "x" + Num.Short(Math.Round(v, 2));
            }
        }
        static bool Percenty(Stat s) => s == CritChance || s == LuckyChance || s == FlowMax || s == BoostPower || s == Discount ||
                                        s == ComboMax || s == HeatResist || s == AutoClaw;
        public static string FxText(Fx f, double lv = 1)
        {
            string n = StatName(f.s);
            switch (f.op)
            {
            case Op.Flag:
                return "Unlocks " + n;
            case Op.Mul:
            {
                double v = Math.Pow(f.v, lv);
                return (v >= 1 ? "+" : "") + Num.Pct(v - 1) + " " + n;
            }
            case Op.Pct:
                return (f.v >= 0 ? "+" : "") + Num.Pct(f.v * lv) + " " + n;
            default:
                double a = f.v * lv;
                if (Percenty(f.s)) return "+" + Num.Pct(a) + " " + n;
                if (f.s == GusForm) return "Gus evolves";
                string unit = f.s == Reach                          ? "m"
                              : f.s == OfflineHours                 ? "h"
                              : f.s == BoostTime || f.s == FlowHold ? "s"
                              : f.s == CritMult || f.s == LuckyMult ? "x"
                                                                    : "";
                return "+" + a.ToString("0.##") + unit + " " + n;
            }
        }
        public static string StatName(Stat s) => s switch {
            GrabSpeed => "grab speed", GrabSize => "bundles per grab", HandCap => "bundles in hand", Reach => "reach",
            DropSpeed => "drop speed", ArmfulSize => "ARMFUL size", ArmfulCd => "ARMFUL cooldown", BucketRate => "scoop speed",
            BucketWidth => "scoop width", HeaveCd => "HEAVE cooldown", HeavePay => "HEAVE bonus", ScoopSize => "bundles per scoop",
            ScoopSpeed => "swing speed", ScoopWidth => "dig width", PoundSize => "GROUND POUND size",
            PoundCd => "GROUND POUND cooldown", VacRate => "suction", VacRange => "suction range", VacWidth => "nozzle width",
            OverPower => "OVERLOAD power", OverTime => "OVERLOAD time", OverCd => "OVERLOAD cooldown", BagCap => "bag size",
            ShredSpeed => "shred speed", Payout => "Gus payout", Stat.Move => "move speed", Sprint => "sprint speed",
            Jump => "jump height", JetFuel => "jetpack fuel", JetPower => "jetpack thrust", JetRefuel => "refuel speed",
            DroneCount => "Magpie", DroneLoad => "Magpie load", DroneSpeed => "Magpie speed", RallyTime => "RALLY time",
            RallyCd => "RALLY cooldown", PumpCd => "siphon cooldown", BundleValue => "bundle value", Income => "all income",
            CritChance => "critical chance", CritMult => "critical payout", LuckyChance => "lucky chance",
            LuckyMult => "lucky payout", XP => "XP", FlowMax => "max FLOW", FlowBuild => "FLOW build-up", FlowHold => "FLOW memory",
            BoostTime => "boost time", BoostPower => "boost power", BoostRate => "boost bills", EventRate => "event frequency",
            EventTime => "event length", ChestCash => "chest cash", Discount => "sale discount", GoldMult => "golden bundle value",
            CannonRate => "cannon fire rate", CannonRange => "cannon range", CannonWidth => "cannon intake",
            BarrageCd => "BARRAGE cooldown", BarragePower => "BARRAGE power", DozerRate => "dozer power",
            DozerWidth => "blade width", DozerSpeed => "dozer speed", HopperCap => "hopper size", DumpSpeed => "dump speed",
            NitroCd => "NITRO cooldown", NitroPower => "NITRO power", NitroTime => "NITRO time", ReelRate => "harvester reel",
            ClawSize => "claw grab", ClawRadius => "claw width", ClawSpeed => "claw speed", ClawCount => "claw",
            MagnetPower => "magnet pull", JackpotCd => "JACKPOT cooldown", JackpotSize => "JACKPOT size",
            AutoClaw => "auto-claw speed", CrewRate => "crew speed", BeltCount => "belt",
            BeltRate => "belt speed", OfflineRate => "earnings while away", OfflineHours => "away time",
            OvertimeCd => "OVERTIME cooldown", OvertimeTime => "OVERTIME time", TubeRate => "automation delivery",
            GusForm => "Gus's form", ComboMax => "max FRENZY", ComboBuild => "FRENZY build-up",
            HeatResist => "heat resistance", HeatPay => "security event pay", ContractPay => "contract pay",
            NotesGain => "Clean Notes", UArmful => "ARMFUL", UBucket => "the pail", UHeave => "HEAVE", UShovel => "the shovel",
            UPound => "GROUND POUND", UVacuum => "the vacuum", UOverload => "OVERLOAD", UJet => "the jetpack",
            UDrones => "Magpie drones", URally => "RALLY", UPump => "the siphon", UFrenzy => "the Frenzy boost",
            UCannon => "the Money Cannon", UBarrage => "BARRAGE", UDozer => "the Dozer", UNitro => "NITRO",
            UHarvester => "the Harvester", UAutoDump => "the auto-dump chute", UClaw => "the Big Claw", UJackpot => "JACKPOT",
            UMagnet => "the magnet claw", UCrew => "your crew", UBelts => "conveyor belts", UOvertime => "OVERTIME",
            UTubes => "pneumatic tubes", _ => s.ToString() };
    }
}
