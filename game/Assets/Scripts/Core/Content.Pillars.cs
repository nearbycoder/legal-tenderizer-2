using static LT.Stat;

namespace LT
{
    public static partial class Content
    {
        // ====================================================================== WHEELS
        static void Wheels()
        {
            curWing = 1;
            // ---------------- DOZER ----------------
            Add(Cat.Dozer, "dozer", "Penny's Dozer", "tractor", 60, 60, 1, null,
                "A ride-on bulldozer, raccoon sized. Press [USE] to climb on, drive into the pile, dump at Gus.", Un(UDozer));
            Add(Cat.Dozer, "gears", "Lower Gears", "gear", 61, 90, 6, "dozer", "More push, less dignity.", M(DozerRate, 1.046));
            Add(Cat.Dozer, "blade2", "Wider Blade", "arrows-out-line-horizontal", 62, 92, 5, "dozer", "Clear a wider lane.",
                P(DozerWidth, .12), M(DozerRate, 1.016));
            Add(Cat.Dozer, "throttle", "Zip-Tied Throttle", "gauge", 63, 90, 5, "dozer", "Faster. The tie is load-bearing.",
                P(DozerSpeed, .08));
            Add(Cat.Dozer, "treads", "Grippy Treads", "footprints", 66, 96, 5, "gears", "Bite into the pile harder.",
                M(DozerRate, 1.039));
            Add(Cat.Dozer, "nitro", "NITRO", "flame", 76, 76, 1, "treads",
                "Signature move. Press [SIG] while driving: much faster, twice as hungry.", Un(UNitro));
            Add(Cat.Dozer, "nos", "Bigger Bottle", "flask", 77, 110, 4, "nitro", "NITRO hits harder.", P(NitroPower, .06));
            Add(Cat.Dozer, "nitrocd", "Quick Refill", "arrow-clockwise", 78, 110, 4, "nitro", "NITRO recharges sooner.",
                M(NitroCd, .94));
            Add(Cat.Dozer, "burn", "Long Burn", "hourglass", 80, 112, 4, "nitro", "NITRO lasts longer.", P(NitroTime, .08));
            Add(Cat.Dozer, "v8", "V8 Swap", "engine", 92, 150, 6, "treads", "It wasn't built for this. Neither were we.",
                M(DozerRate, 1.046));
            curWing = 2;
            Add(Cat.Dozer, "diesel", "Casino Diesel", "gas-can", 150, 260, 8, "v8", "Smells like cigars and bad decisions.",
                M(DozerRate, 1.039));
            curWing = 3;
            Add(Cat.Dozer, "plasma", "Plasma Blade", "lightning", 260, 425, 10, "diesel", "Cuts through cash like it owes us.",
                M(DozerRate, 1.039));
            // ---------------- HOPPER ----------------
            curWing = 1;
            Add(Cat.Hopper, "hop", "Bigger Hopper", "package", 61.5, 95, 6, "dozer", "Carry more per trip.",
                M(HopperCap, 1.17));
            Add(Cat.Hopper, "tip", "Quick Tip", "arrow-elbow-right-down", 62.5, 92, 5, "dozer", "Dump into Gus faster.",
                P(DumpSpeed, .3));
            Add(Cat.Hopper, "sides", "Raised Sides", "arrows-vertical", 70, 110, 6, "hop", "Plywood. Technically.",
                M(HopperCap, 1.116));
            Add(Cat.Hopper, "autodump", "Auto-Dump Chute", "pipe", 96, 96, 1, "sides",
                "A full hopper fires itself into Gus down a tube. No more driving back.", Un(UAutoDump));
            Add(Cat.Hopper, "tarp", "Tarpaulin Roof", "tent", 97, 150, 6, "autodump", "Stack it higher.", M(HopperCap, 1.087));
            curWing = 2;
            Add(Cat.Hopper, "trailer", "Tow Trailer", "truck-trailer", 150, 240, 6, "tarp", "A second hopper. It wobbles.",
                M(HopperCap, 1.116));
            curWing = 3;
            Add(Cat.Hopper, "silo", "Mobile Silo", "cylinder", 240, 400, 8, "trailer", "Load-bearing optimism.",
                M(HopperCap, 1.087));
            // ---------------- HARVESTER ----------------
            curWing = 1;
            Add(Cat.Harvester, "harv", "The Harvester", "grains", 116, 116, 1, "v8",
                "Penny bolted a spinning reel to the Dozer. It harvests money now. Like wheat, but crime.", Un(UHarvester));
            Add(Cat.Harvester, "reel", "Faster Reel", "arrows-clockwise", 117, 160, 6, "harv", "Spin it faster.",
                M(ReelRate, 1.046));
            Add(Cat.Harvester, "paddles", "More Paddles", "fan", 118, 170, 5, "harv", "More paddles, more money.",
                M(ReelRate, 1.039), P(DozerWidth, .06));
            Add(Cat.Harvester, "thresh", "Thresher Teeth", "tooth", 122, 180, 6, "reel", "It chews before Gus does.",
                M(ReelRate, 1.039));
            curWing = 2;
            Add(Cat.Harvester, "combine", "Combine Mode", "intersect", 180, 280, 8, "thresh", "Two machines. One greed.",
                M(ReelRate, 1.039));
            curWing = 3;
            Add(Cat.Harvester, "mega", "Mega Reel", "circle-notch", 280, 430, 10, "combine", "Visible from space. Probably.",
                M(ReelRate, 1.039));
        }

        // ====================================================================== CLAW
        static void Claws()
        {
            curWing = 2;
            // ---------------- CLAW ----------------
            Add(Cat.Claw, "claw", "The Big Claw", "hand-grabbing", 140, 140, 1, null,
                "An arcade claw on a ceiling crane. Pick the remote, aim at the pile, press [FIRE]. It always wins here.",
                Un(UClaw));
            Add(Cat.Claw, "grip2", "Stronger Grip", "hand-fist", 141, 175, 6, "claw", "Unlike the real ones, it holds on.",
                M(ClawSize, 1.036));
            Add(Cat.Claw, "fingers", "Longer Fingers", "arrows-out", 142, 176, 4, "claw", "A wider grab.", P(ClawRadius, .12),
                M(ClawSize, 1.012));
            Add(Cat.Claw, "winch", "Faster Winch", "arrow-fat-up", 143, 180, 5, "claw", "Up and down quicker.",
                P(ClawSpeed, 0.042));
            Add(Cat.Claw, "jackpot", "JACKPOT", "star", 158, 158, 1, "grip2",
                "Signature move. Press [SIG] with the remote: the next drop takes four times as much.", Un(UJackpot));
            Add(Cat.Claw, "prize", "Loaded Prize", "gift", 159, 195, 4, "jackpot", "JACKPOT grabs even more.",
                P(JackpotSize, .08));
            Add(Cat.Claw, "freeplay", "Free Play", "coin", 160, 195, 4, "jackpot", "JACKPOT recharges sooner.",
                M(JackpotCd, .95));
            Add(Cat.Claw, "twin", "Second Claw", "copy", 185, 185, 1, "jackpot", "Another claw on the gantry.",
                A(ClawCount, 1));
            Add(Cat.Claw, "talons", "Titanium Talons", "diamond", 188, 280, 8, "twin", "Hold on tighter. Take more.",
                M(ClawSize, 1.024));
            curWing = 3;
            Add(Cat.Claw, "triple", "Third Claw", "copy", 240, 240, 1, "talons", "Claws all the way down.", A(ClawCount, 1));
            Add(Cat.Claw, "hydro", "Hydraulic Grip", "drop", 280, 430, 10, "triple", "Fifty tonnes of polite squeezing.",
                M(ClawSize, 1.024));
            curWing = 4;
            Add(Cat.Claw, "quad", "Fourth Claw", "copy", 325, 325, 1, "hydro", "It's a claw party.", A(ClawCount, 1));
            // ---------------- GANTRY ----------------
            curWing = 2;
            Add(Cat.Gantry, "rails", "Greased Rails", "train-simple", 144, 180, 5, "claw", "The crane glides faster.",
                P(ClawSpeed, 0.035));
            Add(Cat.Gantry, "trolley", "Racing Trolley", "flag-checkered", 150, 200, 5, "rails", "Go-faster stripes, too.",
                P(ClawSpeed, 0.035));
            Add(Cat.Gantry, "autoclaw", "Auto-Claw", "robot", 198, 198, 1, "trolley",
                "Claws you aren't steering pick their own spots. Penny calls it 'self-checkout'.", A(AutoClaw, 1));
            Add(Cat.Gantry, "smarts", "Smarter Picks", "brain", 199, 260, 5, "autoclaw", "The auto-claw works quicker.",
                P(AutoClaw, .15));
            Add(Cat.Gantry, "weights", "Counterweights", "scales", 204, 290, 6, "trolley", "Heavier loads, same speed.",
                P(ClawSpeed, 0.028), M(ClawSize, 1.01));
            curWing = 3;
            Add(Cat.Gantry, "maglev", "Maglev Gantry", "magnet-straight", 290, 430, 8, "weights", "No friction. No mercy.",
                P(ClawSpeed, 0.021), M(ClawSize, 1.01));
            curWing = 4;
            Add(Cat.Gantry, "swarm", "Claw Swarm AI", "graph", 330, 430, 6, "smarts", "They talk to each other now.",
                P(AutoClaw, .15));
            // ---------------- MAGNET ----------------
            curWing = 2;
            Add(Cat.Magnet, "magnet", "Magnet Claw", "magnet", 172, 172, 1, "fingers",
                "Gold bundles, finds and golden notes leap to the claw.", Un(UMagnet));
            Add(Cat.Magnet, "coil", "Thicker Coils", "spiral", 173, 220, 6, "magnet", "Pull harder.", P(MagnetPower, 0.06),
                M(ClawSize, 1.012));
            Add(Cat.Magnet, "polarity", "Reverse Polarity", "arrows-left-right", 178, 230, 5, "magnet",
                "Nobody knows what it does. Gold is worth more.", M(GoldMult, 1.1));
            curWing = 3;
            Add(Cat.Magnet, "super", "Superconductor", "snowflake", 230, 330, 8, "coil", "Very cold. Very grabby.",
                P(MagnetPower, 0.045), M(ClawSize, 1.015));
            curWing = 4;
            Add(Cat.Magnet, "lodestone", "Quantum Lodestone", "atom", 330, 435, 8, "super", "It attracts money from other timelines.",
                M(ClawSize, 1.019));
        }

        // ====================================================================== CREW
        static void Crews()
        {
            curWing = 0;
            // ---------------- MAGPIES ----------------
            Add(Cat.Drones, "drones", "Magpie Drones", "drone", 43, 43, 1, "shovel",
                "They love shiny things. They bring them to Gus.", Un(UDrones));
            Add(Cat.Drones, "flock", "Bigger Flock", "bird", 44, 140, 12, "drones", "One more Magpie.", A(DroneCount, 1));
            Add(Cat.Drones, "claws", "Grabbier Feet", "hand-grabbing", 45, 130, 8, "drones", "Bigger loads.",
                M(DroneLoad, 1.14));
            Add(Cat.Drones, "wings", "Overclocked Wings", "fan", 46, 120, 6, "drones", "Faster flights.", P(DroneSpeed, .18));
            Add(Cat.Drones, "pump", "Pneumatic Siphon", "pipe", 51, 51, 1, "drones",
                "Empties your bag into Gus from anywhere, now and then.", Un(UPump));
            Add(Cat.Drones, "pressure", "More Pressure", "gauge", 52, 90, 6, "pump", "The siphon recharges sooner.",
                M(PumpCd, .84));
            curWing = 1;
            Add(Cat.Drones, "rally", "RALLY", "flag", 70, 70, 1, "flock", "Signature move. Hold [SIG], point, plunder.",
                Un(URally));
            Add(Cat.Drones, "chorus", "Louder Whistle", "speaker-high", 71, 100, 4, "rally",
                "RALLY lasts longer and recharges sooner.", P(RallyTime, .25), M(RallyCd, .88));
            curWing = 2;
            Add(Cat.Drones, "raven", "Raven Chassis", "bird", 140, 300, 10, "claws", "Bigger, darker, grabbier.",
                M(DroneLoad, 1.12));
            curWing = 4;
            Add(Cat.Drones, "murder", "A Murder of Magpies", "skull", 300, 440, 10, "raven", "That's the collective noun. Look it up.",
                M(DroneLoad, 1.12));
            // ---------------- CREW ----------------
            curWing = 1;
            Add(Cat.Crew, "crew", "Hire Help", "users-three", 82, 82, 1, null,
                "Your crew digs while you do other things. Even while the game is closed. Hire them in the Crew book.",
                Un(UCrew));
            Add(Cat.Crew, "shifts", "Double Shifts", "clock", 83, 120, 6, "crew", "Your crew digs faster.", M(CrewRate, 1.043));
            Add(Cat.Crew, "snacks", "Better Snacks", "cookie", 84, 125, 5, "crew", "Morale is a currency too.",
                M(CrewRate, 1.029));
            Add(Cat.Crew, "night", "Night Shift", "moon", 90, 200, 6, "crew", "Earn more while the game is closed.",
                P(OfflineRate, .1));
            Add(Cat.Crew, "hours", "Longer Nights", "hourglass", 95, 200, 5, "night", "The crew works longer while you're away.",
                A(OfflineHours, 1.5));
            Add(Cat.Crew, "overtime", "OVERTIME", "alarm", 128, 128, 1, "shifts",
                "Signature move. Press [SIG] with the whistle: the whole crew works three times as hard. Briefly.",
                Un(UOvertime));
            Add(Cat.Crew, "half", "Time and a Half", "timer", 129, 170, 4, "overtime", "OVERTIME lasts longer.",
                P(OvertimeTime, .08));
            Add(Cat.Crew, "union", "Union Rules", "handshake", 130, 170, 4, "overtime", "OVERTIME recharges sooner.",
                M(OvertimeCd, .95));
            curWing = 2;
            Add(Cat.Crew, "pension", "Pension Plan", "piggy-bank", 190, 330, 8, "snacks", "They're in it for the long haul.",
                M(CrewRate, 1.029));
            curWing = 4;
            Add(Cat.Crew, "guild", "Thieves' Guild", "shield", 330, 440, 8, "pension", "Dues are paid in loot.",
                M(CrewRate, 1.029));
            // ---------------- BELTS ----------------
            curWing = 3;
            Add(Cat.Belts, "belts", "Conveyor Belts", "conveyor", 228, 228, 1, null,
                "Penny's belts gnaw at the edge of the pile and carry it straight to Gus. Day and night.", Un(UBelts));
            Add(Cat.Belts, "beltspd", "Faster Belts", "fast-forward", 229, 270, 6, "belts", "Crank it.", M(BeltRate, 1.024));
            Add(Cat.Belts, "morebelt", "Another Belt", "plus-circle", 232, 400, 6, "belts", "Another line into Gus.",
                A(BeltCount, 1));
            Add(Cat.Belts, "tubes", "Pneumatic Tubes", "pipe", 248, 248, 1, "beltspd",
                "Pip and Squeak's tube network. Every crew member, belt and Magpie delivers faster.", Un(UTubes));
            Add(Cat.Belts, "widetube", "Wider Tubes", "circle", 249, 300, 6, "tubes", "All automation delivers more.",
                P(TubeRate, 0.075));
            Add(Cat.Belts, "bearings", "Ball-Bearing Rollers", "circles-four", 268, 360, 8, "beltspd", "Smooth operator.",
                M(BeltRate, 1.02));
            curWing = 4;
            Add(Cat.Belts, "hyperloop", "Money Hyperloop", "path", 355, 440, 8, "bearings", "It's a tube, but confident.",
                M(BeltRate, 1.02), P(TubeRate, 0.025));
        }

        // ====================================================================== EVERYTHING
        static void Shared()
        {
            curWing = 0;
            // ---------------- GUS ----------------
            Add(Cat.Shredder, "oil", "Oil Gus", "drop", 1.8, 10, 6, null, "Gus shreds faster. Gus is happy.", P(ShredSpeed, .30));
            Add(Cat.Shredder, "teeth", "Sharper Teeth", "tooth", 3, 20, 8, "oil", "Cleaner cuts pay better.", M(Payout, 1.28));
            Add(Cat.Shredder, "frenzy", "Feeding Frenzy", "fire", 5, 60, 6, "oil",
                "Keep feeding Gus without a pause to build a FRENZY combo. It pays more and more.", A(ComboMax, .25));
            Add(Cat.Shredder, "diet", "High-Fibre Diet", "carrot", 10, 26, 7, "teeth", "Gus shreds faster.", P(ShredSpeed, .35));
            Add(Cat.Shredder, "gold", "Gold Crowns", "crown", 20, 60, 8, "diet", "Dental work for a better payout.",
                M(Payout, 1.3));
            Add(Cat.Shredder, "evo1", "GUS PLUS", "arrow-fat-line-up", 30, 30, 1, "gold",
                "Gus evolves. Chrome. Rollers. Confidence. Pays half as much again.", A(GusForm, 1), M(Payout, 1.5));
            Add(Cat.Shredder, "stomach", "Second Stomach", "stack", 40, 90, 6, "evo1", "Gus shreds much faster.",
                P(ShredSpeed, .45));
            curWing = 1;
            Add(Cat.Shredder, "fuel", "Frenzy Fuel", "lightning", 60, 200, 6, "frenzy", "FRENZY builds faster.",
                P(ComboBuild, .2));
            Add(Cat.Shredder, "gourmet", "Refined Palate", "fork-knife", 60, 150, 8, "stomach",
                "He can taste the serial numbers. Better payout.", M(Payout, 1.3));
            Add(Cat.Shredder, "evo2", "DELUXE GUS", "arrow-fat-line-up", 104, 104, 1, "gourmet",
                "Gus evolves again. Racing stripes. A tiny crown. Shreds faster and pays far more.", A(GusForm, 1),
                M(Payout, 1.8), P(ShredSpeed, .5));
            curWing = 2;
            Add(Cat.Shredder, "feast", "Bottomless Gus", "infinity", 150, 300, 8, "evo2", "He is never full. Better payout.",
                M(Payout, 1.3));
            Add(Cat.Shredder, "evo3", "GUS SUPREME", "arrow-fat-line-up", 204, 204, 1, "feast",
                "Tail fins. A cape, somehow. Gus is now a lifestyle.", A(GusForm, 1), M(Payout, 2), P(ShredSpeed, .5));
            Add(Cat.Shredder, "maxfrenzy", "Frenzy Forever", "infinity", 160, 300, 6, "fuel", "A higher FRENZY ceiling.",
                A(ComboMax, .2));
            curWing = 4;
            Add(Cat.Shredder, "evo4", "GUSZILLA", "skull", 328, 328, 1, "evo3",
                "The final form. Monster-truck wheels, floodlights, a roar. Pays two and a half times as much.", A(GusForm, 1),
                M(Payout, 2.5), P(ShredSpeed, 1));
            Add(Cat.Shredder, "kaiju", "Kaiju Appetite", "fork-knife", 300, 440, 10, "feast", "Cities fear him. Banks fear him more.",
                M(Payout, 1.25));
            // ---------------- LEGS ----------------
            curWing = 0;
            Add(Cat.Move, "shoes", "Soft Soles", "sneaker", 1.5, 11, 6, null, "Sneak faster.", P(Move, .07));
            Add(Cat.Move, "sprint", "Running From the Law", "person-simple-run", 3.5, 14, 5, "shoes", "Sprint faster. Practice.",
                P(Sprint, .07));
            Add(Cat.Move, "springs", "Bunk-Bed Springs", "arrow-fat-up", 4.5, 14, 4, "shoes", "Jump higher.", P(Jump, .18));
            Add(Cat.Move, "jet", "Confiscated Jetpack", "rocket-launch", 27, 27, 1, "springs",
                "Hold [JUMP] in the air. It was Exhibit J.", Un(UJet));
            Add(Cat.Move, "tank", "Bigger Tank", "gas-can", 28, 50, 5, "jet", "More flight time.", P(JetFuel, .35));
            Add(Cat.Move, "nozzle", "Hot Nozzles", "flame", 29, 52, 4, "jet", "Climb and cruise faster.", P(JetPower, .18));
            Add(Cat.Move, "mix", "Fizzy Fuel Mix", "flask", 30, 48, 4, "jet", "Refuels faster.", P(JetRefuel, .5));
            Add(Cat.Move, "blur", "Just a Blur", "lightning", 50, 120, 5, "sprint", "Move faster.", P(Move, .08));
            curWing = 2;
            Add(Cat.Move, "rocket", "Rocket Boots", "boot", 150, 300, 5, "blur", "Matching set with the jetpack.", P(Move, .06),
                P(JetPower, .08));
            // ---------------- LUCK ----------------
            curWing = 0;
            Add(Cat.Luck, "ink", "Fresh Ink", "money-wavy", 1.6, 12, 8, null, "Every bundle is worth more.", M(BundleValue, 1.25));
            Add(Cat.Luck, "study", "Night School", "graduation-cap", 4, 20, 6, "ink", "More XP from shredding.", P(XP, .22));
            Add(Cat.Luck, "sweet", "Sweet Spot", "crosshair", 5, 24, 6, "ink", "More critical shreds.", A(CritChance, .015));
            Add(Cat.Luck, "flow", "In the Zone", "waves", 6, 26, 6, "ink", "Higher top FLOW speed.", A(FlowMax, .12));
            Add(Cat.Luck, "crit", "Haymaker", "hand-fist", 9, 36, 8, "sweet", "Critical shreds pay more.", A(CritMult, .6));
            Add(Cat.Luck, "clover", "Pressed Clover", "clover", 10, 36, 6, "sweet", "More lucky bundles.", A(LuckyChance, .003));
            Add(Cat.Luck, "plates", "Stolen Plates", "printer", 14, 50, 8, "ink", "Every bundle is worth more.",
                M(BundleValue, 1.3));
            Add(Cat.Luck, "offshore", "Offshore Account", "island", 30, 90, 8, "plates", "All income up.", M(Income, 1.3));
            Add(Cat.Luck, "tycoon", "Insider Tip", "newspaper", 52, 140, 8, "offshore", "Every bundle is worth more.",
                M(BundleValue, 1.3));
            curWing = 1;
            Add(Cat.Luck, "dice", "Loaded Dice", "dice-five", 60, 150, 5, "clover", "Lucky bundles pay more.", A(LuckyMult, 8));
            curWing = 2;
            Add(Cat.Luck, "mint", "Own the Mint", "bank", 140, 280, 8, "tycoon", "All income up.", M(Income, 1.3));
            Add(Cat.Luck, "fourleaf", "Four-Leaf Fortune", "clover", 150, 300, 6, "dice", "Luckier, and gold is worth more.",
                A(LuckyChance, .002), P(GoldMult, .1));
            curWing = 3;
            Add(Cat.Luck, "qe", "Quantitative Easing", "chart-line-up", 280, 440, 10, "mint",
                "We looked it up. It means more money.", M(Income, 1.25));
            // ---------------- BOOSTS ----------------
            curWing = 0;
            Add(Cat.Boosts, "fuse", "Long Fuse", "hourglass", 6.5, 40, 8, null, "Boosts last longer.", A(BoostTime, 2.5));
            Add(Cat.Boosts, "spot", "Bill Spotter", "binoculars", 8, 44, 7, "fuse", "Boost bills appear more often.",
                P(BoostRate, .14));
            Add(Cat.Boosts, "voltage", "Higher Voltage", "lightning", 12, 60, 8, "fuse", "Boosts hit harder.",
                A(BoostPower, .14));
            Add(Cat.Boosts, "party", "Party Planner", "confetti", 22, 50, 5, "spot", "Vault events happen more often.",
                P(EventRate, .15));
            Add(Cat.Boosts, "encore", "Encore", "repeat", 32, 56, 5, "party", "Vault events last longer.", P(EventTime, .2));
            curWing = 1;
            Add(Cat.Boosts, "surge", "Surge Protector Removed", "plug", 58, 100, 6, "voltage", "Boosts hit much harder.",
                A(BoostPower, .22));
            Add(Cat.Boosts, "billmag", "Bill Magnet", "magnet", 62, 140, 5, "spot", "Even more boost bills.", P(BoostRate, .1));
            curWing = 2;
            Add(Cat.Boosts, "overclk", "Overclocked Boosts", "cpu", 150, 300, 6, "surge", "Boosts hit harder still.",
                A(BoostPower, .15));
            curWing = 4;
            Add(Cat.Boosts, "eternal", "Eternal Flame", "fire", 300, 440, 6, "encore", "Boosts last much longer.",
                A(BoostTime, 2));
            // ---------------- HEAT ----------------
            curWing = 0;
            Add(Cat.Heat, "scanner", "Police Scanner", "radio", 18, 40, 3, null,
                "Hear the security sweeps coming. They hurt less.", A(HeatResist, .15));
            Add(Cat.Heat, "stache", "Fake Mustache", "mask-happy", 25, 60, 4, "scanner", "Nobody will ever know.",
                A(HeatResist, .1));
            Add(Cat.Heat, "fixer", "A Good Fixer", "briefcase", 20, 150, 6, null, "Contracts pay more.", P(ContractPay, .2));
            Add(Cat.Heat, "chaser", "Alarm Chaser", "siren", 40, 120, 6, "scanner", "Security events pay more when you beat them.",
                P(HeatPay, .25));
            curWing = 1;
            Add(Cat.Heat, "rates", "Old Dime's Rates", "handshake", 60, 300, 6, "fixer", "More Clean Notes from everything.",
                P(NotesGain, .1));
            curWing = 2;
            Add(Cat.Heat, "wave", "Heat Wave", "thermometer-hot", 150, 440, 6, "chaser", "Security events pay even more.",
                P(HeatPay, .2));
        }
    }
}
