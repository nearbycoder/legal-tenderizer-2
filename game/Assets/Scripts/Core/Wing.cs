using UnityEngine;

namespace LT
{
    /// One of the five vaults. Everything that changes between them lives here; the rest of the game reads Wing.Cur.
    public class Wing
    {
        public int id;
        public string key, name, sign, place, money, music, amb, ride;
        /// The name mid-sentence: "the Armored Depot", but "The Reserve" as is.
        public string The => name.StartsWith("The ") ? name : "the " + name;
        public long total;
        public float drop, duneAmp = 1, duneRise = 2.3f;
        public float[] half;
        public double[] denom;
        public string[] levels;
        public Color sky, equator, ground, fog, key2;
        public float fogStart = 18, fogDensity = .014f;
        public (long at, long amount, string say)[] refills;

        public static Wing Cur => All[Mathf.Clamp(Index, 0, All.Length - 1)];
        public static int Index;
        public static bool Chosen; // set before reloading the scene into a particular wing
        public static int Count => All.Length;
        public static long Grand
        {
            get {
                long s = 0;
                foreach (var w in All) s += w.Full;
                return s;
            }
        }
        /// Every bundle this wing will ever hold, deliveries included.
        public long Full
        {
            get {
                long s = total;
                foreach (var r in refills) s += r.amount;
                return s;
            }
        }
        /// Bundles in every wing before this one.
        public long Before
        {
            get {
                long s = 0;
                for (int i = 0; i < id; i++) s += All[i].Full;
                return s;
            }
        }
        static Color C(string h)
        {
            ColorUtility.TryParseHtmlString(h, out var c);
            return c;
        }

        /// The build scene that holds a wing (falls back to the first scene in builds that only have one).
        public static int SceneOf(int w) =>
            w < UnityEngine.SceneManagement.SceneManager.sceneCountInBuildSettings ? w : 0;

        public static readonly Wing[] All = {
            new Wing { id = 0, key = "w1", name = "Evidence Lockup", sign = "EVIDENCE LOCKUP", place = "Gilded County Sheriff's Dept.",
                       money = "Seized cash, bagged and tagged", music = "w1", amb = "ambient_w1", total = 300_000_000L, drop = 4,
                       half = new[] { 32f, 24f, 16f }, denom = new double[] { 1, 4, 15 },
                       levels = new[] { "EXHIBIT A", "EXHIBIT B", "COLD CASES" }, duneAmp = .9f, duneRise = 2.0f,
                       sky = C("#7f97a8"), equator = C("#55697a"), ground = C("#2e3640"), fog = C("#3b5566"),
                       fogDensity = .012f,
                       refills = new[] { (120_000_000L, 100_000_000L, "Sheriff's made another seizure. A hundred million more evidence. Lovely.") } },
            new Wing { id = 1, key = "w2", name = "Armored Depot", sign = "ARMORED DEPOT", place = "Ironclad Cash Logistics",
                       money = "Strapped bricks of twenties", music = "w2", amb = "ambient_w2", total = 30_000_000_000L, drop = 4,
                       half = new[] { 32f, 25f, 18f, 11f }, denom = new double[] { 40, 120, 400, 1500 },
                       levels = new[] { "LOADING BAY", "SORTING FLOOR", "STRONGROOM", "THE CAGE" }, duneAmp = 1.05f,
                       duneRise = 2.6f, sky = C("#b08a62"), equator = C("#7a5a40"), ground = C("#3a2a20"), fog = C("#6a4a30"),
                       fogDensity = .013f,
                       refills = new[] { (12_000_000_000L, 10_000_000_000L, "Trucks! Ten billion more coming in hot. Somebody's payday just got cancelled.") } },
            new Wing { id = 2, key = "w3", name = "The Lucky Lagoon", sign = "THE LUCKY LAGOON", place = "Casino count room",
                       money = "Cash and chip racks", music = "w3", amb = "ambient_w3", total = 360_000_000_000L, drop = 4,
                       half = new[] { 32f, 26f, 20f, 14f, 8f }, denom = new double[] { 6e3, 2e4, 7e4, 2.5e5, 9e5 },
                       levels = new[] { "THE FLOOR", "HIGH LIMIT", "WHALE ROOM", "THE HOUSE", "THE HOUSE ALWAYS WINS" },
                       duneAmp = 1.15f, duneRise = 2.8f, sky = C("#a77ab8"), equator = C("#6a3b7a"), ground = C("#2a1636"),
                       fog = C("#5a2a6a"), fogDensity = .015f,
                       refills = new[] { (90_000_000_000L, 110_000_000_000L, "Somebody hit the jackpot upstairs. A hundred and ten billion more. Not us. Yet.") } },
            new Wing { id = 3, key = "w4", name = "The Press Hall", sign = "THE PRESS HALL", place = "The Evergreen Mint",
                       money = "Uncut sheets, still warm", music = "w4", amb = "ambient_w4", total = 1_100_000_000_000L, drop = 4.5f,
                       half = new[] { 32f, 27f, 22f, 17f, 12f }, denom = new double[] { 2e6, 6e6, 2e7, 7e7, 2.5e8 },
                       levels = new[] { "PROOFING", "PLATE ROOM", "INTAGLIO", "THE CURING VATS", "MASTER PLATES" },
                       duneAmp = 1.25f, duneRise = 3.0f, sky = C("#86b096"), equator = C("#4f7a5e"), ground = C("#1e3326"),
                       fog = C("#3e6a4c"), fogDensity = .016f,
                       refills = new[] { (200_000_000_000L, 180_000_000_000L, "The presses woke up. A hundred and eighty billion fresh ones. They're still warm, partner."),
                                         (70_000_000_000L, 100_000_000_000L, "AUDIT's printing more out of spite. A hundred billion. Spiteful robot.") } },
            new Wing { id = 4, key = "w5", name = "The Reserve", sign = "THE RESERVE", place = "Beneath the Evergreen Mint",
                       money = "Gold-banded bricks", music = "w5", amb = "ambient_w5", total = 4_500_000_000_000L, drop = 4,
                       half = new[] { 32f, 27f, 22f, 17f, 12f, 7f }, denom = new double[] { 8e8, 2.5e9, 8e9, 2.5e10, 8e10, 3e11 },
                       levels = new[] { "THE NAVE", "THE GALLERY", "THE CRYPT", "THE TREASURY", "THE SANCTUM", "THE CORE" },
                       duneAmp = 1.35f, duneRise = 3.2f, sky = C("#c9a66a"), equator = C("#8a6a3a"), ground = C("#3a2a16"),
                       fog = C("#7a5a30"), fogDensity = .013f, refills = new (long, long, string)[0] },
        };
    }
}
