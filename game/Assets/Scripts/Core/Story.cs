using System;
using UnityEngine;

namespace LT
{
    /// Everything the cast says, wing by wing: arrivals, the job list, mid-wing scenes, departures and chatter.
    /// A face is "smile" for Nickel, or "who_face" for anyone else (gus_happy, penny_talk, dime_sly, ...).
    public static class Story
    {
        public static (string, string)[] L(params (string, string)[] l) => l;

        // ---------------- arrivals ----------------
        public static (string face, string text)[] Intro(int w) => w switch {
            0 => L(("sad", "So. Jail. Two years of jail. The food's fine. The company's a raccoon. I'm the raccoon."),
                   ("sly", "But you know what they keep in an evidence room? EVERYTHING they ever took off us."),
                   ("wow", "And look. LOOK. Three hundred million bundles of seized cash. Bagged. Tagged. Waiting."),
                   ("gus_angry", "Gus was impounded. Gus has a TAG on his ear. Gus is EXHIBIT NINE."),
                   ("smile", "Gus! Buddy! They kept you! Oh, you've been so brave."),
                   ("talk", "Here's the plan. Same as last time. They can't prove a thing if there's nothing left to prove it with."),
                   ("gus_hungry", "Is it dinner? It has been two years. Gus would like two years of dinner."),
                   ("smile", "Partner. Feed. The. Exhibit.")),
            1 => L(("wow", "The Armored Depot. Every cash truck in the county parks its money here overnight."),
                   ("penny_smile", "Uncle Nickel! You made it! And you brought the shredder with the face!"),
                   ("smile", "Partner, meet Penny. My niece. Genius. Bad influence. I'm very proud."),
                   ("penny_talk", "I built you something. It's a bulldozer. With a hopper. And a cup holder. The cup holder was the hard part."),
                   ("penny_sly", "You drive it into the money and the money goes in the hopper. Then you drive it to Gus. Science."),
                   ("gus_happy", "Gus has never been delivered to before. Gus feels like a restaurant.")),
            2 => L(("wow", "The Lucky Lagoon. A casino with a money room so big they had to hire a lifeguard."),
                   ("penny_talk", "I rewired the claw machines upstairs. All of them. Into one big claw. On the ceiling."),
                   ("smile", "You rigged a claw machine to actually win? That's the most criminal thing anyone's ever done."),
                   ("velvet_talk", "Darling. You're standing on nine years of my tips. Mind if I deal myself in?"),
                   ("gus_hungry", "Gus would like to play. Gus bets everything. Gus eats the chips.")),
            3 => L(("wow", "The Evergreen Mint. They PRINT it here, partner. The money comes out warm."),
                   ("audit_talk", "GOOD EVENING. I AM A.U.D.I.T. AUTOMATED UNIFIED DETECTION AND INVENTORY TERMINAL."),
                   ("audit_talk", "I HAVE COUNTED EVERY BILL IN THIS BUILDING. TWICE. YOU ARE NOT ON MY LIST."),
                   ("sly", "Great. A robot accountant. My one weakness. Besides snacks. And shiny things. And snacks."),
                   ("penny_smile", "I brought conveyor belts! They eat the pile from the edge and carry it straight into Gus. Forever!"),
                   ("bolt_talk", "And I keep them running! Fast! Hi! Bolt! Coffee!")),
            4 => L(("wow", "...Partner. Look at it. The Reserve. Gold bricks to the ceiling. Two point seven TRILLION bundles."),
                   ("audit_angry", "THIS IS THE RESERVE. NOTHING HAS LEFT THE RESERVE IN NINETY YEARS. NOTHING WILL."),
                   ("dime_sly", "Kid, I've waited my whole life to stand in this room. I'm gonna play dead from the sheer joy of it."),
                   ("penny_talk", "Everyone's here. The crew, the belts, the claw, the Harvester. Everything we've got."),
                   ("gus_happy", "Gus is bigger now. Gus is SO big. Gus is ready for the main course."),
                   ("smile", "One last vault. Then we're legends. Or prisoners. Mostly legends. Let's go.")),
            _ => L(),
        };

        /// Halfway through a wing, the crew has a word.
        public static (string, string)[] Mid(int w) => w switch {
            0 => L(("dime_sly", "Kid. Psst. Kid. You know what they got me for? Nineteen-sixty-somethin'. I shredded a dollar."),
                   ("wow", "One dollar? That's it?"),
                   ("dime_talk", "One dollar. In front of a judge. While he was payin' me with it. Best day of my life."),
                   ("gus_happy", "Gus respects you, old man. Gus respects you very much."),
                   ("sly", "Half the pile's gone, partner. Somewhere upstairs a filing cabinet just felt a chill.")),
            1 => L(("penny_talk", "Uncle Nickel, the crew want a word. Tater's the union rep. Mops is the union rep's driver."),
                   ("tater_talk", "Digging's honest work. This is mostly honest. I've decided that's fine."),
                   ("mops_wow", "And I want it on record: the dozer's top speed is a lie. I've been past it. Twice."),
                   ("smile", "Noted. Raises for everybody. Paid in whatever's left in the pile when Gus is done."),
                   ("gus_hungry", "Gus will leave you a little. Gus will try.")),
            2 => L(("quill_talk", "I've run the numbers. At this rate we clear the count room before the casino notices. Carry the one."),
                   ("velvet_smile", "Casinos never notice money leaving, darling. Only money arriving."),
                   ("sly", "Quill, how much have we shredded so far? Ballpark."),
                   ("quill_wow", "Ballpark? Sir, the ballpark is ALSO shredded. Gus ate the ballpark."),
                   ("gus_happy", "It had a hot dog stand. Gus has no regrets.")),
            3 => L(("bolt_talk", "Belts are at a hundred and ten percent! I got them to a hundred and twelve but one of them cried!"),
                   ("pip_talk", "Tubes are clear, boss! Squeak says hi. Squeak's in a tube. Squeak's fine!"),
                   ("audit_angry", "I HEAR YOU. I HEAR ALL OF YOU. I AM WRITING EVERY ONE OF YOU A STRONGLY WORDED RECEIPT."),
                   ("sly", "A receipt. From the Mint. Partner, that's the most valuable piece of paper in the building. Gus, don't."),
                   ("gus_happy", "Gus did.")),
            4 => L(("dime_sad", "Kid. When this room's empty, there's nothin' left to rob. Anywhere. What does a guy like me do then?"),
                   ("talk", "Same thing we always do, Dime. Take a nap. Then find a bigger vault."),
                   ("penny_smile", "I checked. There aren't any bigger vaults. I could build one?"),
                   ("dime_smile", "That's my girl. Build it, fill it, and let your uncle empty it. Family business."),
                   ("gus_happy", "Gus loves the family business.")),
            _ => L(),
        };
        /// When the wing's lift opens.
        public static (string, string)[] LiftOpen(int w) => w switch {
            0 => L(("penny_smile", "Uncle Nickel? Is this thing on? I hacked the freight lift! It goes down to the Armored Depot!"),
                   ("wow", "PENNY?! My favourite niece! My only niece! You hacked a SHERIFF'S lift?"),
                   ("penny_sly", "Grandma says hi. Bring the shredder. And the friend. I've got a surprise with wheels."),
                   ("smile", "The lift's open, partner. Sweep up what you like first. Or don't. Leftovers are for cowards.")),
            1 => L(("penny_talk", "The truck manifests all say the same thing. 'Lucky Lagoon Casino, count room.'"),
                   ("sly", "A casino. Where the money goes to be lost. We're just helping it along.")),
            2 => L(("velvet_smile", "Every chip in this room gets swapped for cash and sent to the Mint to be shredded. Officially."),
                   ("smile", "They shred money at the Mint? Partner, they're doing OUR job. Badly. Let's go show them how.")),
            3 => L(("audit_angry", "WARNING. CONTAINMENT FAILURE IN THE PRESS HALL. SEALING THE RESERVE."),
                   ("penny_sly", "It sealed the Reserve. With us standing right next to the lift to the Reserve. Robots."),
                   ("dime_talk", "That's where the gold is, kid. The old money. The money everybody else's money is pretend for.")),
            4 => L(),
            _ => L(),
        };
        /// Riding down to the next wing.
        public static (string, string)[] Leave(int w) => w switch {
            0 => L(("smile", "Going down! Next stop: the Armored Depot. Please keep your paws inside the crime.")),
            1 => L(("smile", "Casino, here we come. Everybody pretend you're a high roller. Gus, stop eating the brochure.")),
            2 => L(("smile", "The Mint. The actual Mint. Partner, I think I'm going to cry. Don't look.")),
            3 => L(("smile", "Hold onto something. Hold onto Gus. Actually don't, he bites.")),
            _ => L(),
        };

        // ---------------- the job list ----------------
        static TaskDef T(string text, string icon, Func<float> f, float goal = 1, bool count = false, string say = null) =>
            new TaskDef { text = text, icon = icon, f = f, goal = goal, count = count, say = say };
        static float Lv(string id) => Game.I.S.Lvl(id);
        static float C(string k) => (float)Game.I.S.Get(k);
        static float Crew(string id)
        {
            foreach (var m in Content.Mates)
                if (m.id == id)
                    return Game.I.S.crew[m.index];
            return 0;
        }
        /// Share of everything this wing will ever hold that is already shredded.
        public static float Cleared => (float)Math.Max(0, (Wing.Cur.total + Delivered - Pile.I.Remaining) / (double)Wing.Cur.Full);
        static long Delivered
        {
            get {
                long s = 0;
                var rf = Wing.Cur.refills;
                for (int i = 0; i < Math.Min(World.I ? World.I.deliveries : 0, rf.Length); i++) s += rf[i].amount;
                // a delivery only counts once it is in the pile
                return Math.Max(0, s - (World.I ? World.I.pour : 0));
            }
        }
        public const float LiftAt = .92f;

        public static TaskDef[] Tasks(int w, Director d)
        {
            var g = Game.I;
            var clear = T("Clear " + Wing.Cur.The, "broom", () => Cleared * 100, LiftAt * 100);
            var lift = T(w == 4 ? "Shred the very last bundle" : "Take the freight lift down", w == 4 ? "crown" : "arrow-elbow-right-down",
                         () => w == 4 ? Cleared * 100 : 0, w == 4 ? 100 : 1);
            switch (w)
            {
                case 0:
                    return new[] {
                        T("Stretch your legs  [MOVE]", "footprints", () => C("walk"), 8),
                        T("Grab cash off the pile. Hold [FIRE]", "hand", () => C("grab"), 6, true),
                        T("Feed it to Gus. Hold [FIRE] at him", "gear", () => g.S.shredded, 6, true,
                          "Paws full? Aim at Gus and hold the button. He's been on a diet. Involuntarily."),
                        T("Buy an upgrade  [SHOP]", "shopping-bag", () => g.S.upgradesBought, 1, false,
                          "He paid us! In cash! Which we will also shred! The circle of life."),
                        T("Learn a knack  [KNACKS]", "sparkle", () => g.S.knacksLearned, 1, false,
                          "You levelled up. Learn a knack. Knacks are forever. Like diamonds. Or warrants."),
                        T("Aim at the glowing boost bill and press [FIRE]", "lightning", () => C("boost")),
                        T("Buy ARMFUL, your first signature move", "person-arms-spread", () => Lv("armful")),
                        T("Get a pail", "pail", () => Lv("bucket")),
                        T("Say hi to whoever's in the evidence cage  [USE]", "handshake", () => C("metdime"), 1, false,
                          "Something in the evidence cage just sneezed. Go look. I'll stay here and be brave from a distance."),
                        T("Get a proper shovel", "shovel", () => Lv("shovel")),
                        T("Dig out the chest under the light", "treasure-chest", () => World.I.ChestOpen(0) ? 100 : World.I.ChestDig(0) * 95,
                          100, false, "There's a chest under that light. Evidence box, technically. Dig straight down."),
                        T("Hire some Magpies", "drone", () => Lv("drones")),
                        T("Evolve Gus: GUS PLUS", "arrow-fat-up", () => Lv("evo1"), 1, false,
                          "Penny sent plans for Gus. Upgrades. Chrome. He's going to be insufferable. Buy it."),
                        T("Get the vacuum", "vacuum", () => Lv("vac")),
                        clear, lift,
                    };
                case 1:
                    return new[] {
                        T("Buy Penny's Dozer", "tractor", () => Lv("dozer")),
                        T("Drive the Dozer into the pile  [USE]", "steering-wheel", () => C("drive"), 40, true,
                          "Walk up to the Dozer and hop in. Forward goes forward. Penny says that's the important bit."),
                        T("Dump a load into Gus. Drive right up to him", "package", () => C("dump"), 1, false,
                          "Hopper full? Drive it up to Gus. He'll take it from there. He'll take it from anywhere."),
                        T("Hire Help", "users-three", () => Lv("crew")),
                        T("Hire Tater: talk to Penny  [USE]", "shovel", () => Crew("tater"), 1, false,
                          "Penny's got friends who need work. Honest work. Well. Work."),
                        T("Buy NITRO for the Dozer", "fire", () => Lv("nitro")),
                        T("Spend Clean Notes at Old Dime's stall", "handshake", () => C("perks"), 1, false,
                          "Old Dime came along. He's set up a stall. He takes Clean Notes. Don't ask where he keeps them."),
                        T("Hire Mops", "steering-wheel", () => Crew("mops")),
                        T("Upgrade to the Harvester", "grains", () => Lv("harv"), 1, false,
                          "Penny's going to bolt a spinning reel on the front of the Dozer. I'm scared and aroused. Professionally."),
                        T("Evolve Gus: DELUXE GUS", "arrow-fat-up", () => Lv("evo2")),
                        clear, lift,
                    };
                case 2:
                    return new[] {
                        T("Get the Claw Remote", "hand-grabbing", () => Lv("claw")),
                        T("Use the claw 5 times. Pick the Claw Remote with [SWAP], aim, [FIRE]", "crosshair", () => C("claw"), 5, true,
                          "Point the remote at the pile and pull. The claw does the rest. Wins every time. Unlike upstairs."),
                        T("Finish a contract from the job board  [USE]", "note-pencil", () => C("contract"), 1, false,
                          "Velvet's put a board up. Little jobs, big tips. Check the JOBS page."),
                        T("Hire Velvet", "cards", () => Crew("velvet")),
                        T("Arm a JACKPOT claw", "slot-machine", () => Lv("jackpot")),
                        T("Get the Money Cannon", "wind", () => Lv("cannon"), 1, false,
                          "Penny made a vacuum that goes the other way too. It's called the Money Cannon. It's very loud."),
                        T("Hire Quill", "calculator", () => Crew("quill")),
                        T("Get the claw magnet", "magnet", () => Lv("magnet")),
                        clear, lift,
                    };
                case 3:
                    return new[] {
                        T("Buy the conveyor belts", "conveyor", () => Lv("belts")),
                        T("Hire Bolt", "wrench", () => Crew("bolt")),
                        T("Survive a security sweep", "siren", () => C("heatwin"), 1, false,
                          "AUDIT's going to start sweeping the hall. Stay out of the red light, keep shredding."),
                        T("Pneumatic tubes", "pipe", () => Lv("tubes")),
                        T("Hire Pip & Squeak", "pipe", () => Crew("pip")),
                        T("Evolve Gus: GUS SUPREME", "arrow-fat-up", () => Lv("evo3")),
                        clear, lift,
                    };
                default:
                    return new[] {
                        T("Evolve Gus: GUSZILLA", "arrow-fat-up", () => Lv("evo4"), 1, false,
                          "Penny says Gus has one more form. She also says to stand well back."),
                        T("Shred 200 billion in the Reserve", "confetti", () => (float)(Cleared * Wing.Cur.Full / 1e9), 200, true),
                        T("Take down AUDIT", "skull", () => C("auditdown"), 1, false,
                          "AUDIT's core is under the Sanctum. If we shred faster than it can count, it'll crash. Probably."),
                        clear, lift,
                    };
            }
        }

        // ---------------- chatter ----------------
        public static string[] Chat(int w) => w switch {
            0 => new[] { "I'd help, but I'm management. Incarcerated management.", "Every bag in here has a case number. Gus doesn't care about case numbers.",
                         "Deeper bundles are worth more. Cold cases. The money's been waiting a long time.",
                         "If Sheriff Hoyt comes down, we're the cleaners. Technically still true.",
                         "I spent two years in a cell thinking about this moment. Also about soup.",
                         "Old Dime's been in that cage since before I was born. Nobody remembers why. Not even him." },
            1 => new[] { "Armored trucks. Armored! Who are they keeping the money safe FROM? Oh. Us.", "Penny built a dozer at twelve. I built a fort at twelve. Out of stolen cushions.",
                         "The crew digs while you play. Even while you're not playing. Especially then.", "Gus waves at every truck that goes by. Gus thinks they're all for him. They are." },
            2 => new[] { "The house always wins. We're the house now. I've always wanted to be a house.", "Velvet says the slots upstairs pay out once a decade. The claw pays every time.",
                         "Don't touch the roulette wheel. It's not that kind of money room.", "Contracts pay in Clean Notes. Old Dime turns them into miracles." },
            3 => new[] { "Every sheet in here is still warm. It's like shredding toast.", "AUDIT counts. Gus shreds. It's a race. Gus doesn't know it's a race. Gus just eats.",
                         "Bolt keeps the belts running. Don't give Bolt more coffee. Don't.", "The presses print it, we shred it. Somewhere an economist is fainting." },
            _ => new[] { "This is the money all the other money is pretending to be.", "Gold bricks. Gus is going to need a bigger mouth. Oh. He has one.",
                         "Old Dime keeps playing dead from happiness. I keep checking.", "After this, Partner, we retire. Somewhere with no vaults. Or several." },
        };
        public static string[] Radio(int w) => w switch {
            0 => new[] { "Hoyt to front desk. Anybody else hear chomping in the basement? ...No? Carry on.", "Hoyt here. Who ate my sandwich. Was it the raccoons. It was the raccoons.",
                         "Hoyt here. Evidence room smells like burning money. Probably the boiler.", "Hoyt to all units. If you see a raccoon, no you didn't." },
            1 => new[] { "Hoyt here. The Depot's reporting light losses. How light? ...Billions light.", "Hoyt to all units. Be on the lookout for a small bulldozer. Driven by a raccoon. Wearing a hat. Maybe.",
                         "This is Sheriff Hoyt. I am coming down there. After lunch." },
            2 => new[] { "Hoyt here, undercover at the casino. Lost forty bucks. For the investigation.", "Hoyt to all units. The claw machines upstairs are all empty. And winning. Investigate.",
                         "Hoyt here. Anybody seen my badge? I may have bet my badge." },
            3 => new[] { "ANOMALY DETECTED. INVENTORY DOWN BY A NUMBER I REFUSE TO SAY ALOUD.", "A.U.D.I.T. REMINDS ALL STAFF THAT RACCOONS ARE NOT STAFF.",
                         "RECOUNTING. RECOUNTING. THIS IS FINE.", "A.U.D.I.T. HAS FILED A COMPLAINT WITH A.U.D.I.T." },
            _ => new[] { "YOU WILL NOT COUNT TO ZERO. ZERO IS NOT A NUMBER I PERMIT.", "THE RESERVE HAS NEVER BEEN EMPTY. THE RESERVE WILL NEVER BE EMPTY.",
                         "I HAVE CALCULATED YOUR CHANCES. I DO NOT LIKE THE NUMBER.", "STOP. FEEDING. THE. SHREDDER." },
        };
        public static string RadioWho(int w) => w >= 3 ? "audit" : "hoyt";

        /// A few lines when Gus changes shape.
        public static (string, string)[] Evolve(int form) => form switch {
            1 => L(("gus_happy", "Gus feels... shiny. Gus has chrome. Gus has CONFIDENCE."), ("smile", "Gus Plus! Look at those rollers! Fifty percent more pay, partner!")),
            2 => L(("gus_happy", "Deluxe. Gus is deluxe now. Gus would like a robe."), ("smile", "He's got a second mouth! Why does he have a second mouth! Don't answer that.")),
            3 => L(("gus_happy", "GUS SUPREME. Gus has a crown. Gus did not ask for the crown. Gus accepts the crown."), ("wow", "He's the size of a bus, partner. A bus that loves you.")),
            4 => L(("gus_angry", "G U S Z I L L A."), ("wow", "Okay. Okay okay okay. That's... Penny, what did you DO?"),
                   ("penny_smile", "Science, Uncle Nickel! Science and a very large engine!")),
            _ => L(),
        };

        // ---------------- the end ----------------
        public static (string, string)[] AuditDown => L(
            ("audit_angry", "COUNT... ERROR. COUNT... ERROR. THE NUMBER IS... THE NUMBER IS GOING DOWN FASTER THAN I CAN..."),
            ("audit_talk", "...oh. Oh, that's actually quite restful. Is this what not counting feels like?"),
            ("smile", "Take five, AUDIT. Take five billion. We'll handle it from here."));
        public static (string, string)[] Finale => L(
            ("wow", "That's it. That's... the last one. Partner. The Reserve is EMPTY."),
            ("gus_happy", "Gus is full. Gus has never said that. Gus is FULL."),
            ("penny_smile", "Over three TRILLION bundles! Across five vaults! I did the maths! It's a lot of maths!"),
            ("dime_sly", "Fifty years I've been waiting to see somebody do that. Kid, you're a legend. Don't let it go to your head. Let it go to your wallet."),
            ("smile", "No money left anywhere. Nothing to steal, nothing to prove we stole it. You know what that makes us?"),
            ("sly", "Innocent. Technically. Completely, totally, legally innocent."),
            ("audit_talk", "INCORRECT. I HAVE KEPT A RECEIPT."),
            ("sad", "...Of course you have."));
    }
}
