# Legal Tenderizer 2: Mint Condition — design

Two years after the Gilded Trust job. The first game ended in a cell, with Nickel whispering
"You know what they keep in an evidence room?". This game starts in that evidence room.

## The pitch
Five vaults, nearly 4 trillion bundles, four ways to move money, one very hungry shredder.

## Story (five wings, one heist that keeps escalating)
| # | Wing | Where | Bundles | Money looks like | Introduces |
|---|------|-------|---------|------------------|------------|
| 1 | **Evidence Lockup** | Gilded County Sheriff's basement | 400 M | cash in evidence bags | Paws & tools again, Gus reunion, Old Dime |
| 2 | **Armored Depot** | Cash-in-transit warehouse | 40 B | strapped bricks of twenties | **Wheels**: the Dozer, Penny |
| 3 | **The Lucky Lagoon** | Casino count room | 420 B | cash and chip racks | **Claw**: a giant claw machine on a gantry |
| 4 | **The Press Hall** | The Evergreen Mint's printing floor | 800 B | uncut sheets, fresh and warm | **Crew**: conveyors, hired critters |
| 5 | **The Reserve** | Under the Mint, art-deco cathedral | 2.7 T | gold-banded bricks and bullion | Everything, the AUDIT boss, the ending |

Total: 3.56 trillion bundles in the piles, 3.96 trillion counting the mid-wing deliveries. Each wing is its own scene (`Game.unity`, `Game_W2..W5.unity`), built by `SceneBuilder.BuildAll()` from that wing's kit in `Art/Models/Env/W<n>`.

Each wing is a full LT1-sized vault (64 m square, terraced) with its own floor plan, palette,
dressing, music, events, relics and a "set piece" when it is cleared. Gus travels with you on
a freight lift that connects the wings (the hub/dock area at the vault's mouth).

## Characters
- **Nickel** (raccoon) — your partner. Chatty schemer, loves Gus, sentimental about "the crew".
  Arc: wanted one perfect job alone; ends up with a family of misfits.
- **Gus** (shredder) — third person, always hungry. Evolves through five bodies as you upgrade
  him: Gus, Gus Plus, Deluxe Gus, Gus Supreme, GUSZILLA.
- **Penny** (raccoon, Nickel's niece) — inventor. Builds the Dozer, the Claw, conveyors. Runs
  the crew. Fast-talking, competent, unimpressed by Nickel.
- **Old Dime** (opossum) — ancient fence, cellmate in wing 1. Runs the Black Market (permanent
  perks for Clean Notes). Plays dead when nervous. Speaks in old-timey crook slang.
- **Sheriff Hoyt** — the LT1 sheriff. Radio-only antagonist for wings 1–3. Calls in Heat events.
- **AUDIT** (Automated Unified Detection and Inventory Terminal) — the Mint's AI. Polite,
  passive-aggressive, counts everything. Antagonist for wings 4–5 and the final boss.
- **The Crew** — six recruitable critters you rescue/hire across the wings, each with a job,
  a passive perk, levels and their own lines: Tater (badger, digger), Quill (porcupine,
  accountant), Mops (rabbit, driver), Bolt (squirrel, mechanic), Velvet (cat, croupier),
  Pip & Squeak (mice twins, tube runners). Old Dime can be hired too.
- **Magpies** — the drones are back.

## Four ways to collect money (each a pillar with its own upgrade categories and skill tree)
1. **Paws** — by hand and with tools: hands, pail, shovel, vacuum and the new **Money Cannon**
   (inhale a stream and fire it straight into Gus from range). Signature moves as in LT1.
2. **Wheels** — the **Dozer**, a drivable mini bulldozer with a hopper. Push into the pile,
   fill the hopper, dump at Gus. Becomes the **Harvester** (spinning reel). Nitro, hover.
3. **Claw** — a ceiling gantry claw you steer from anywhere with Penny's remote. Aim, drop,
   lift a crater out of the pile and carry it to Gus. Later: magnet claw, twin claws, auto-claw.
4. **Crew** — automation: Magpies, hired crew members digging, conveyor belts gnawing at the
   pile edge into Gus. Earns while you play elsewhere and while the game is closed.

## Progression layers (5× LT1)
- **Upgrades**: 188 upgrades (978 levels) over 20 categories in 4 pillars + shared (Gus, Bag, Legs,
  Luck, Boosts, Heat). Priced by EconomySim against a target schedule.
- **Knacks**: a skill tree per category, 142 knacks.
- **Gus Evolution**: five forms, each a big payout and speed jump and a new model.
- **Crew**: hire, level up and equip crew members.
- **Black Market** (Old Dime): Clean Notes from clearing wings, contracts and laundering.
  Permanent perks.
- **Contracts**: a board of short timed jobs ("Shred 2 M with the Dozer in 90s") with
  rewards. Always three offered.
- **Collections**: 45 finds (9 per wing), 24 hats (20 in chests), 137 achievements.
- **Heat**: security events (lockdown, sweep, audit) that are dangerous fun, not punishment.

## Pacing targets
- A wing every ~60–110 minutes; a full clear in about 6–8 hours for a person, ~4 for the bot.
- Something to buy at least every 60 seconds; a new toy, character or set piece every ~10 min.
