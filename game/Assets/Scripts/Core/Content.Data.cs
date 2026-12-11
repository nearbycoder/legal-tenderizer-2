using System;
using static LT.Stat;

namespace LT
{
    public static partial class Content
    {
        // ====================================================================== KNACKS (skill trees)
        static void KnackTrees()
        {
            K(Cat.Hands, 0, ("Loose Change", "coins", 3, 1, A(HandCap, 3)), ("Nimble", "hand-pointing", 5, 1, P(GrabSpeed, .07)),
              ("Juggler", "hands-clapping", 5, 1, P(GrabSize, .08)), ("Deep Cuffs", "t-shirt", 5, 1, P(HandCap, .08)),
              ("Magician", "magic-wand", 4, 2, M(GrabSize, 1.1)));
            K(Cat.Hands, 1, ("Warm-Up", "hand-palm", 5, 1, P(GrabSpeed, .06)),
              ("Stretch", "arrows-out-line-horizontal", 3, 1, A(Reach, .2)), ("Big Spoon", "heart", 4, 1, P(ArmfulSize, .2)),
              ("Breather", "wind", 4, 2, M(ArmfulCd, .92)));
            K(Cat.Hands, 2, ("Flick", "hand-arrow-down", 5, 1, P(DropSpeed, .12)), ("Sticky", "bandaids", 4, 1, P(HandCap, .08)),
              ("Pickpocket", "fingerprint", 4, 2, M(HandCap, 1.08)));
            K(Cat.Bucket, 0, ("Scooper", "pail", 5, 1, P(BucketRate, .05)),
              ("Tilt", "arrow-elbow-right-down", 5, 1, P(BucketRate, .05)), ("Momentum", "fast-forward", 5, 2, M(BucketRate, 1.05)));
            K(Cat.Bucket, 1, ("Wide Stance", "arrows-out-line-horizontal", 4, 1, P(BucketWidth, .07)),
              ("Pitcher", "baseball", 4, 1, P(HeavePay, .10)), ("Loose Shoulder", "timer", 4, 2, M(HeaveCd, .92)));
            K(Cat.Bucket, 2, ("Plough", "caret-double-right", 5, 1, P(BucketRate, .05)),
              ("Pail Scholar", "book-open", 4, 2, M(BucketRate, 1.05)));
            K(Cat.Shovel, 0, ("Broad Bite", "shovel", 5, 1, P(ScoopSize, .05)), ("Leverage", "scales", 5, 1, P(ScoopSize, .05)),
              ("Undertaker", "cross", 4, 2, M(ScoopSize, 1.05)));
            K(Cat.Shovel, 1, ("Tempo", "metronome", 5, 1, P(ScoopSpeed, .05)), ("Frenzy", "fire", 1, 3, Un(UFrenzy)),
              ("Aftershock", "circles-three", 4, 2, P(PoundSize, .15)));
            K(Cat.Shovel, 2, ("Edge Work", "knife", 4, 1, P(ScoopWidth, .06)), ("Quick Reset", "timer", 4, 2, M(PoundCd, .92)));
            K(Cat.Vacuum, 0, ("Deep Breath", "wind", 5, 1, P(VacRate, .05)), ("Vortex", "tornado", 5, 1, P(VacRate, .05)),
              ("Hurricane", "hurricane", 5, 2, M(VacRate, 1.05)));
            K(Cat.Vacuum, 1, ("Wide Funnel", "funnel", 4, 1, P(VacWidth, .08)), ("Reach Around", "ruler", 4, 1, P(VacRange, .08)),
              ("Ignore Smoke", "fire", 4, 2, P(OverPower, .12)));
            K(Cat.Vacuum, 2, ("Filter Cleaner", "funnel", 4, 1, P(VacRate, .05)), ("Cool Head", "thermometer-cold", 4, 2, M(OverCd, .92)));
            K(Cat.Cannon, 0, ("Trigger Finger", "hand-pointing", 5, 2, P(CannonRate, 0.045)), ("Hot Barrel", "flame", 5, 2, P(CannonRate, 0.045)),
              ("Sharpshooter", "crosshair", 4, 3, M(CannonRate, 1.045)));
            K(Cat.Cannon, 1, ("Long Shot", "ruler", 4, 2, P(CannonRange, .08)), ("Wide Load", "funnel", 4, 2, P(CannonWidth, .08)),
              ("Full Auto", "fire", 4, 3, P(BarragePower, .12)));
            K(Cat.Cannon, 2, ("Fast Hands", "timer", 4, 2, M(BarrageCd, .92)), ("Cannon Scholar", "book-open", 4, 3, M(CannonRate, 1.037)));
            K(Cat.Bag, 0, ("Packer", "package", 5, 1, P(BagCap, .05)), ("Squash It", "arrows-in", 5, 1, P(BagCap, .05)),
              ("Origami", "paper-plane", 5, 2, M(BagCap, 1.05)));
            K(Cat.Bag, 1, ("Extra Pouch", "bag", 5, 1, P(BagCap, .05)), ("Hoarder", "archive", 4, 2, M(BagCap, 1.05)));
            K(Cat.Dozer, 0, ("Lead Foot", "footprints", 5, 2, P(DozerSpeed, .04)), ("Bulldozing", "tractor", 5, 2, P(DozerRate, 0.024)),
              ("Road Rage", "fire", 4, 3, M(DozerRate, 1.024)));
            K(Cat.Dozer, 1, ("Wide Lane", "arrows-out-line-horizontal", 4, 2, P(DozerWidth, .06)),
              ("Hot Rod", "flame", 4, 2, P(NitroPower, .04)), ("Pit Stop", "wrench", 4, 3, M(NitroCd, .97)));
            K(Cat.Dozer, 2, ("Burnout", "hourglass", 4, 2, P(NitroTime, .04)), ("Dozer Scholar", "book-open", 4, 3, M(DozerRate, 1.02)));
            K(Cat.Hopper, 0, ("Stacker", "stack", 5, 2, P(HopperCap, 0.036)), ("Heaping", "mountains", 5, 2, P(HopperCap, 0.036)),
              ("Overflowing", "drop", 4, 3, M(HopperCap, 1.036)));
            K(Cat.Hopper, 1, ("Tipper", "arrow-elbow-right-down", 4, 2, P(DumpSpeed, .12)), ("Loadmaster", "package", 4, 3, M(HopperCap, 1.03)));
            K(Cat.Harvester, 0, ("Spinner", "arrows-clockwise", 5, 2, P(ReelRate, 0.024)), ("Reaper", "grains", 5, 2, P(ReelRate, 0.024)),
              ("Harvest Moon", "moon", 4, 3, M(ReelRate, 1.024)));
            K(Cat.Harvester, 1, ("Paddle Wax", "drop", 4, 2, P(DozerWidth, .05)), ("Farmhand", "book-open", 4, 3, M(ReelRate, 1.02)));
            K(Cat.Claw, 0, ("Firm Grip", "hand-fist", 5, 2, P(ClawSize, 0.015)), ("Death Grip", "skull", 5, 2, P(ClawSize, 0.015)),
              ("Claw Machine Wizard", "magic-wand", 4, 3, M(ClawSize, 1.015)));
            K(Cat.Claw, 1, ("Wide Grab", "arrows-out", 4, 2, P(ClawRadius, .06)), ("Big Prize", "gift", 4, 2, P(JackpotSize, .04)),
              ("Insert Coin", "coin", 4, 3, M(JackpotCd, .97)));
            K(Cat.Claw, 2, ("Arcade Kid", "game-controller", 4, 2, P(ClawSpeed, 0.017)), ("High Score", "trophy", 4, 3, M(ClawSize, 1.012)));
            K(Cat.Gantry, 0, ("Oil Can", "drop", 5, 2, P(ClawSpeed, 0.017)), ("Tracks", "train-simple", 5, 2, P(ClawSpeed, 0.017)),
              ("Express Line", "fast-forward", 4, 3, P(AutoClaw, .1)));
            K(Cat.Gantry, 1, ("Crane Operator", "identification-badge", 4, 2, P(AutoClaw, .08)), ("Foreman", "book-open", 4, 3, M(ClawSize, 1.012)));
            K(Cat.Magnet, 0, ("North Pole", "compass", 5, 2, P(MagnetPower, 0.024)), ("South Pole", "compass", 5, 2, P(MagnetPower, 0.024)),
              ("Field Theory", "atom", 4, 3, M(ClawSize, 1.012)));
            K(Cat.Magnet, 1, ("Gold Digger", "coins", 4, 2, P(GoldMult, .08)), ("Lodestar", "star", 4, 3, M(GoldMult, 1.06)));
            K(Cat.Drones, 0, ("Bird Seed", "grains", 5, 1, P(DroneLoad, .12)), ("Nest Egg", "egg", 4, 2, M(DroneLoad, 1.12)),
              ("Plus One", "plus-circle", 2, 3, A(DroneCount, 1)));
            K(Cat.Drones, 1, ("Tailwind", "wind", 5, 1, P(DroneSpeed, .08)), ("Conductor", "flag", 4, 2, P(RallyTime, .12)),
              ("Low Pressure", "gauge", 4, 2, M(PumpCd, .92)));
            K(Cat.Crew, 0, ("Team Spirit", "users-three", 5, 2, P(CrewRate, 0.018)), ("Lunch Break", "coffee", 5, 2, P(CrewRate, 0.018)),
              ("Employee of the Month", "medal", 4, 3, M(CrewRate, 1.018)));
            K(Cat.Crew, 1, ("Night Owl", "moon", 4, 2, P(OfflineRate, .05)), ("Whistleblower", "megaphone", 4, 2, P(OvertimeTime, .04)),
              ("Shop Steward", "handshake", 4, 3, M(OvertimeCd, .97)));
            K(Cat.Crew, 2, ("Sleep In", "bed", 4, 2, A(OfflineHours, .5)), ("Crew Scholar", "book-open", 4, 3, M(CrewRate, 1.015)));
            K(Cat.Belts, 0, ("Grease Monkey", "wrench", 5, 2, P(BeltRate, 0.013)), ("Rollers", "circles-four", 5, 2, P(BeltRate, 0.013)),
              ("Assembly Line", "conveyor", 4, 3, M(BeltRate, 1.012)));
            K(Cat.Belts, 1, ("Pressure Seal", "pipe", 4, 2, P(TubeRate, 0.025)), ("Logistics", "book-open", 4, 3, M(BeltRate, 1.01)));
            K(Cat.Shredder, 0, ("Gus Whisperer", "ear", 5, 1, P(ShredSpeed, .08)), ("Fine Cut", "scissors", 5, 1, P(Payout, .08)),
              ("Cross Cut", "grid-four", 5, 2, M(Payout, 1.07)));
            K(Cat.Shredder, 1, ("Snack Time", "cookie", 5, 1, P(ShredSpeed, .08)), ("Good Boy", "paw-print", 5, 1, P(Payout, .08)),
              ("Best Friends", "handshake", 4, 2, M(Payout, 1.08)));
            K(Cat.Shredder, 2, ("Combo Breaker", "fire", 4, 2, A(ComboMax, .08)), ("Hype Man", "megaphone", 4, 2, P(ComboBuild, .1)),
              ("Frenzy Scholar", "book-open", 4, 3, M(Payout, 1.06)));
            K(Cat.Move, 0, ("Light Feet", "footprints", 5, 1, P(Move, .03)), ("Getaway", "person-simple-run", 5, 1, P(Sprint, .04)),
              ("Parkour", "arrow-fat-up", 3, 1, P(Jump, .10)));
            K(Cat.Move, 1, ("Fuel Sipper", "gas-can", 4, 1, P(JetFuel, .12)), ("Afterburn", "flame", 4, 1, P(JetPower, .08)),
              ("Pit Crew", "wrench", 3, 2, P(JetRefuel, .2)));
            K(Cat.Luck, 0, ("Haggler", "chats", 5, 1, P(BundleValue, .08)), ("Forger", "pen-nib", 5, 1, P(BundleValue, .08)),
              ("Counterfeit Counter", "calculator", 6, 2, M(BundleValue, 1.08)));
            K(Cat.Luck, 1, ("Sharp Eye", "eye", 5, 1, A(CritChance, .008)), ("Big Finish", "star", 5, 1, A(CritMult, .25)),
              ("Horseshoe", "magnet", 5, 2, A(LuckyChance, .002)), ("Golden Touch", "sparkle", 3, 2, P(GoldMult, .15)));
            K(Cat.Luck, 2, ("Bookworm", "book-open", 5, 1, P(XP, .07)), ("Flow State", "waves", 5, 1, A(FlowMax, .05)),
              ("Keep It Going", "infinity", 4, 1, A(FlowHold, .25)), ("Compound Interest", "chart-line-up", 6, 2, M(Income, 1.08)));
            K(Cat.Boosts, 0, ("Savour It", "hourglass", 5, 1, A(BoostTime, 1)), ("Extra Spicy", "pepper", 5, 1, A(BoostPower, .05)),
              ("Overtime", "clock", 4, 2, A(BoostTime, 2)));
            K(Cat.Boosts, 1, ("Good Timing", "eye", 4, 1, P(BoostRate, .08)), ("Party Favour", "gift", 4, 1, P(EventRate, .08)),
              ("Discount Code", "tag", 4, 2, A(Discount, .03)));
            K(Cat.Heat, 0, ("Cool Customer", "snowflake", 4, 1, A(HeatResist, .05)), ("Adrenaline", "heartbeat", 4, 2, P(HeatPay, .12)),
              ("Getaway Driver", "steering-wheel", 3, 3, A(HeatResist, .08)));
            K(Cat.Heat, 1, ("Negotiator", "chats", 4, 2, P(ContractPay, .1)), ("Launderer", "washing-machine", 4, 2, P(NotesGain, .08)),
              ("Kingpin", "crown", 3, 3, M(Income, 1.05)));
        }

        // ====================================================================== FINDS (nine per wing)
        static Relic R(int w, string id, string name, string lore, Fx fx, string mesh = null) =>
            new Relic { wing = w, id = id, name = name, lore = lore, fx = fx, mesh = mesh ?? "R_" + id };
        public static readonly Relic[] Relics = {
            // W1: the first job's treasures, now in evidence
            R(0, "watch", "The Keeper's Watch", "Exhibit 41. Still never once late.", P(BoostTime, .15), "PocketWatch"),
            R(0, "penny", "First Lucky Cent", "Exhibit 7. Still smells of shoe.", P(LuckyChance, .5), "LuckyPenny"),
            R(0, "misprint", "The Misprint", "Exhibit 12. Still worth nothing. Still priceless.", M(BundleValue, 1.10), "Misprint"),
            R(0, "clip", "Tycoon's Clip", "Exhibit 3. Engraved: 'mine'. Not any more.", M(BagCap, 1.05), "MoneyClip"),
            R(0, "stamp", "PAID IN FULL", "Exhibit 19. Nobody ever was.", M(Payout, 1.10), "PaidStamp"),
            R(0, "pig", "Sir Oinks", "Exhibit 22. Retired. Still full. Still judging.", M(Income, 1.08), "Piggy"),
            R(0, "gem", "The Cold One", "Exhibit 30. Cut to one carat per crime.", P(CritMult, .20), "Diamond"),
            R(0, "hat", "Travel-Size Topper", "Exhibit 8. For very small occasions.", P(XP, .15), "TopHat"),
            R(0, "ledger", "The Last Ledger", "Exhibit 1. Final entry: 'good luck, you two.'", M(Income, 1.15), "KeeperBook"),
            // W2: the depot
            R(1, "thermos", "Driver's Thermos", "Still warm. Still coffee. Probably.", P(DozerSpeed, .05)),
            R(1, "keys", "Truck Keys", "Eleven keys. Opens zero trucks. Opens one heart.", M(HopperCap, 1.047)),
            R(1, "dice", "Fuzzy Dice", "From the cab of Truck 9. Lucky ever since.", A(LuckyChance, .002)),
            R(1, "route", "The Route Map", "Every stop, every Tuesday, in crayon.", M(DozerRate, 1.031)),
            R(1, "lunch", "Guard's Lunchbox", "Egg salad. Do not open it. You opened it.", P(CrewRate, 0.03)),
            R(1, "tacho", "The Tachograph", "Proof somebody drove too fast. Us, mostly.", P(NitroTime, .05)),
            R(1, "iron", "Tyre Iron", "Bent at a very specific angle.", M(Payout, 1.08)),
            R(1, "vest", "Tiny Armour Vest", "Fits a raccoon. Suspicious.", A(HeatResist, .1)),
            R(1, "hubcap", "Golden Hubcap", "Spinners. On an armoured truck. Bold.", M(Income, 1.1)),
            // W3: the casino
            R(2, "loaded", "The Loaded Die", "Always lands on six. Always.", P(CritChance, .2)),
            R(2, "ace", "Ace of Diamonds", "Found up a sleeve. Not ours.", M(BundleValue, 1.1)),
            R(2, "chip", "The Golden Chip", "One million dollars, if you can find the table.", P(GoldMult, .2)),
            R(2, "rake", "Croupier's Rake", "Velvet wants it back. Velvet can't have it.", M(ClawSize, 1.019)),
            R(2, "cigar", "High Roller's Humidor", "No cigars. Just more money.", M(Income, 1.08)),
            R(2, "ring", "Pinky Ring", "Fits a pinky. A raccoon's whole arm.", P(ClawSpeed, 0.028)),
            R(2, "cherry", "Slot Cherry", "From the jackpot reel. Sticky.", A(LuckyMult, 5)),
            R(2, "comp", "Platinum Comp Card", "Free buffet, forever. Gus is thrilled.", P(ShredSpeed, .15)),
            R(2, "wheel", "Roulette Ball", "Red or black? Yes.", M(CannonRate, 1.059)),
            // W4: the Mint
            R(3, "plate", "The First Plate", "The very first printing plate. Backwards, as is tradition.", M(BundleValue, 1.12)),
            R(3, "burin", "Engraver's Burin", "Carved every portrait. Tiny moustaches on three.", P(CritMult, .2)),
            R(3, "inkpot", "Bottomless Inkpot", "Dye-blue fingers forever.", M(BeltRate, 1.02)),
            R(3, "sheet", "Misprinted Sheet", "Every bill has Gus's face. Collectors weep.", M(Payout, 1.1)),
            R(3, "mug", "Director's Mug", "'World's Okayest Mint Director'.", P(XP, .2)),
            R(3, "serial", "Serial Stamp 000001", "The first number. The only number.", P(ContractPay, .25)),
            R(3, "lamp", "Watermark Lamp", "Shows the hidden face in every bill. It's frowning.", M(GoldMult, 1.1)),
            R(3, "foil", "Hologram Foil", "Shimmers in seven colours. Eight if you squint.", P(TubeRate, 0.05)),
            R(3, "coin", "Founding Coin", "The Mint's first coin. Struck crooked.", M(Income, 1.1)),
            // W5: the Reserve
            R(4, "origin", "The Origin Nugget", "The first gold the Mint ever owned.", M(Income, 1.12)),
            R(4, "jewel", "The Crown Jewel", "Off somebody's crown. They won't miss it. They will.", M(BundleValue, 1.12)),
            R(4, "ancient", "Ancient Coin", "Older than money. Somehow still money.", P(CritMult, .25)),
            R(4, "seal", "The Royal Seal", "It's a stamp, not an animal. Disappointing.", M(Payout, 1.12)),
            R(4, "egg", "Golden Goose Egg", "Don't ask what laid it.", A(LuckyMult, 10)),
            R(4, "ring2", "Vault Key Ring", "Every key in the Mint. And a bottle opener.", M(ClawSize, 1.024)),
            R(4, "everything", "The Ledger of Everything", "Every dollar ever, written down. Including ours.", M(Income, 1.1)),
            R(4, "statue", "Golden Gus", "A statue of Gus in solid gold. The Mint saw us coming.", M(Payout, 1.15)),
            R(4, "switch", "AUDIT's Off Switch", "Labelled 'DO NOT'. Labels aren't the boss of us.", P(HeatPay, .5)),
        };
        public static readonly Hat[] Hats = {
            new Hat { id = "none", name = "Bare Ears", perk = "Aerodynamic." },
            new Hat { id = "cap", mesh = "Hat_FlatCap", name = "Nickel's Spare", perk = "+5% move speed", fx = P(Move, .05) },
            new Hat { id = "cone", mesh = "Hat_TrafficCone", name = "Borrowed Cone", perk = "+10% shred speed", fx = P(ShredSpeed, .10) },
            new Hat { id = "chef", mesh = "Hat_ChefHat", name = "Let Him Cook", perk = "+10% XP", fx = P(XP, .10) },
            new Hat { id = "prop", mesh = "Hat_Propeller", name = "Spinny", perk = "+25% jetpack fuel", fx = P(JetFuel, .25) },
            new Hat { id = "hard", mesh = "Hat_HardHat", name = "Safety Third", perk = "+5% bag size", fx = M(BagCap, 1.05) },
            new Hat { id = "wiz", mesh = "Hat_Wizard", name = "Tax Wizard", perk = "+5% critical chance", fx = A(CritChance, .05) },
            new Hat { id = "sheriff", mesh = "Hat_Sheriff", name = "Deputised", perk = "+20% heat resistance", fx = A(HeatResist, .2) },
            new Hat { id = "police", mesh = "Hat_Police", name = "Undercover", perk = "+10% contract pay", fx = P(ContractPay, .1) },
            new Hat { id = "trucker", mesh = "Hat_Trucker", name = "Ten-Four", perk = "+4% dozer power", fx = M(DozerRate, 1.039) },
            new Hat { id = "goggles", mesh = "Hat_Goggles", name = "Penny's Spares", perk = "+6% hopper size", fx = M(HopperCap, 1.059) },
            new Hat { id = "visor", mesh = "Hat_Visor", name = "Dealer's Visor", perk = "+2% claw grab", fx = M(ClawSize, 1.024) },
            new Hat { id = "feathers", mesh = "Hat_Feathers", name = "Showstopper", perk = "+15% boost power", fx = A(BoostPower, .15) },
            new Hat { id = "fez", mesh = "Hat_Fez", name = "Fez of Fortune", perk = "Lucky bundles 5% more often", fx = P(LuckyChance, .05) },
            new Hat { id = "beret", mesh = "Hat_Beret", name = "Engraver's Beret", perk = "+10% bundle value", fx = M(BundleValue, 1.1) },
            new Hat { id = "paper", mesh = "Hat_PaperHat", name = "Pressman's Hat", perk = "+2% belt speed", fx = M(BeltRate, 1.02) },
            new Hat { id = "mortar", mesh = "Hat_Mortarboard", name = "Doctor of Crime", perk = "+20% XP", fx = P(XP, .2) },
            new Hat { id = "viking", mesh = "Hat_Viking", name = "Plunderer", perk = "+3% crew speed", fx = M(CrewRate, 1.029) },
            new Hat { id = "foil", mesh = "Hat_Foil", name = "Tinfoil Topper", perk = "AUDIT can't read your mind. +15% heat pay", fx = P(HeatPay, .15) },
            new Hat { id = "party", mesh = "Hat_Party", name = "Party Animal", perk = "+15% event length", fx = P(EventTime, .15) },
            new Hat { id = "laurel", mesh = "Hat_Laurel", name = "Golden Laurels", perk = "+10% payout", fx = M(Payout, 1.1) },
            new Hat { id = "halo", mesh = "Hat_Halo", name = "Totally Innocent", perk = "+10% income", fx = M(Income, 1.1) },
            new Hat { id = "top", mesh = "Hat_TopHat", name = "New Money", how = "Complete a Finds wall", perk = "+10% income",
                      fx = M(Income, 1.1) },
            new Hat { id = "gusears", mesh = "Hat_GusEars", name = "Gus Ears", how = "Evolve Gus into GUSZILLA", perk = "+15% payout",
                      fx = M(Payout, 1.15) },
            new Hat { id = "crown", mesh = "Hat_Crown", name = "King of Nothing Left", how = "Empty all five wings",
                      perk = "+20% income", fx = M(Income, 1.2) },
        };
        /// Which hat waits in each chest: five per wing, in order.
        public static readonly string[][] ChestHats = {
            new[] { "cone", "chef", "sheriff", "police", "prop" }, new[] { "hard", "trucker", "goggles", "wiz", "party" },
            new[] { "visor", "feathers", "fez", "cone", "chef" }, new[] { "beret", "paper", "mortar", "viking", "party" },
            new[] { "foil", "laurel", "halo", "viking", "mortar" },
        };
        /// Gold Teller prizes, in order, then cycling.
        public static readonly(string name, string desc, string icon, Fx fx, double cashSeconds)[] Prizes = {
            ("Petty Cash", "A very large petty", "bag", default, 60),
            ("Roomier Bag", "+5% bag size, forever", "bag", M(BagCap, 1.05), 0),
            ("Crisp Notes", "+8% bundle value, forever", "money-wavy", M(BundleValue, 1.08), 0),
            ("Fast Teeth", "+15% shred speed, forever", "gear-six", P(ShredSpeed, .15), 0),
            ("Windfall", "Someone left this here", "coins", default, 90),
            ("Steady Hands", "+2% critical chance, forever", "crosshair", A(CritChance, .02), 0),
            ("Good Press", "+8% income, forever", "chart-line-up", M(Income, 1.08), 0),
            ("Long Weekend", "+2s boosts, forever", "hourglass", A(BoostTime, 2), 0),
            ("Windfall", "It keeps happening", "coins", default, 120),
            ("Gus Treat", "+8% payout, forever", "cookie", M(Payout, 1.08), 0),
            ("Crew Bonus", "+2% crew speed, forever", "users-three", M(CrewRate, 1.023), 0),
            ("Claw Polish", "+2% claw grab, forever", "hand-grabbing", M(ClawSize, 1.019), 0),
            ("Engine Tune", "+3% dozer power, forever", "tractor", M(DozerRate, 1.031), 0),
            ("Jackpot", "The machine pays out", "coins", default, 180),
        };
    }
}
