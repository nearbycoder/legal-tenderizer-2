using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace LT
{
    public struct Load
    {
        public long count;
        public double value;
        public int denom;
        public bool gold;
        public void Add(Haul h)
        {
            count += h.count;
            value += h.value;
            if (h.count > 0)
            {
                denom = h.denom;
                gold = h.gold;
            }
        }
        public Load Take(long n)
        {
            n = Math.Min(n, count);
            var r = new Load { count = n, value = count > 0 ? value * ((double)n / count) : 0, denom = denom, gold = gold };
            count -= n;
            value -= r.value;
            if (count == 0) value = 0;
            return r;
        }
    }
    public class Boost
    {
        public string id, name, icon;
        public float mult, left, dur;
    }

    /// Central game hub. Owns progression, carried loads, boosts and events. Everything else talks through here.
    [DefaultExecutionOrder(-100)]
    public class Game : MonoBehaviour
    {
        public static Game I { get; private set; }
        [NonSerialized]
        public GameState S;
        public Load hand, bag;
        public readonly List<Boost> boosts = new List<Boost>();
        public float flow, flowIdle;
        public bool playing, cleared;
        public static event Action<string, string, string> Toast; // icon, title, text
        public static event Action<string, string> Banner;
        public static event Action<double, bool, bool, Vector3> Paid;
        public static event Action<int> LevelUp;
        public static event Action<Achievement> Unlocked;
        public static event Action Changed;
        public static event Action<string, float, string> Tip; // small speech bubbles: text, seconds, who
        public StatSheet St => S.stats;
        double pendingCheck;
        float saveT;
        public double recentRate, slowRate;
        double rateAcc;
        float rateT;
        public static string TestDir;
        public static string Dir => TestDir ?? Application.persistentDataPath;
        public static string SaveFile => Path.Combine(Dir, "heist2.json");
        public static string PileFile => Path.Combine(Dir, "vault2.bin");
        public static bool HasSave => NoSave ? memSave != null : File.Exists(SaveFile);
        public static bool NoSave;
        /// Test runs never touch the real save; they keep theirs in memory so they can still ride the lift between wings.
        /// True for the one frame the game spends in the wrong wing's scene before loading the right one.
        public static bool Switching;
        static string memSave;
        static byte[] memPile;

        void Awake()
        {
            I = this;
            if (!Wing.Chosen) Wing.Index = PeekWing();
            VaultLayout.Use(Wing.Cur);
            // every wing is its own scene: if we woke up in the wrong one, go to the right one
            int want = Wing.SceneOf(Wing.Index);
            if (want != UnityEngine.SceneManagement.SceneManager.GetActiveScene().buildIndex)
            {
                Wing.Chosen = true;
                Switching = true;
                UnityEngine.SceneManagement.SceneManager.LoadScene(want);
            }
            else
                Switching = false;
            S = new GameState();
            S.Recalc();
        }
        public static void Say(string t, float s = 6, string who = "nickel") => Tip?.Invoke(t, s, who);
        /// The next of a set of lines, in turn: everything gets heard before anything repeats. The place is kept in the save.
        public static string Turn(string key, string[] l)
        {
            if (l.Length == 0) return "";
            if (!I || I.S == null) return l[UnityEngine.Random.Range(0, l.Length)];
            int k = (int)I.S.Get("turn " + key);
            I.S.Inc("turn " + key);
            return l[k % l.Length];
        }
        public static void Notify(string i, string t, string d) => Toast?.Invoke(i, t, d);
        public static void Big(string t, string d) => Banner?.Invoke(t, d);
        /// A banner for something the player does on purpose: shown the first few times, to say what it was. After that
        /// the sound and the sparks are enough, and a banner every few seconds would bury the ones that matter.
        public static void BigFirst(string t, string d, int times = 3)
        {
            if (I && I.S != null)
            {
                if (I.S.Get("banner " + t) >= times) return;
                I.S.Inc("banner " + t);
            }
            Big(t, d);
        }
        public static void Dirty() => Changed?.Invoke();

        // ---- multipliers ----
        static bool Body(string id) => id == "speed" || id == "bag" || id == "frenzy";
        /// "All" boosts stack once per formula, and only lightly on physical stats, so they can't empty the vault by themselves.
        public float Mult(string id, bool all = true)
        {
            float m = 1;
            foreach (var b in boosts)
                if (b.id == id)
                    m *= b.mult;
                else if (all && b.id == "all")
                    m *= Body(id) ? 1 + (b.mult - 1) * .3f : b.mult;
            return m;
        }
        public float SpeedMult => Mult("speed");
        public float CollectMult => (1 + flow) * Mult("speed") * Mult("frenzy", false);
        public double BagCap => S.stats[Stat.BagCap] * Mult("bag");
        public double HandCap => Math.Floor(S.stats[Stat.HandCap] * Mult("bag"));
        public long BagRoom => Math.Max(0, (long)BagCap - bag.count);
        public long HandRoom => Math.Max(0, (long)HandCap - hand.count);

        public void AddBoost(string id, string name, string icon, float baseMult, float durMult = 1)
        {
            bool body = Body(id);
            float pw = St.F(Stat.BoostPower), m = 1 + (baseMult - 1) * (body ? 1 + (pw - 1) * .2f : pw),
                  d = St.F(Stat.BoostTime) * durMult;
            var b = boosts.Find(x => x.id == id);
            if (b == null)
            {
                b = new Boost { id = id };
                boosts.Add(b);
            }
            b.name = name;
            b.icon = icon;
            b.mult = Mathf.Max(b.mult, m);
            b.left = b.dur = Mathf.Max(b.left * .5f, 0) + d;
            S.Inc("boost");
            Sfx.Play("boost");
            Dirty();
        }
        public void FlowTick()
        {
            flowIdle = 0;
            flow = Mathf.Min(St.F(Stat.FlowMax), flow + Time.deltaTime * St.F(Stat.FlowMax) / 7f * St.F(Stat.FlowBuild));
        }

        // ---- income ----
        public double Price(double face) => face * S.ValueMult * Mult("money") * Mult("value", false) * S.gov;
        /// Feeds bundles to Gus. Each chunk rolls once for crit and lucky.
        public double Shred(Load l, Vector3 at, bool quiet = false, int src = 0)
        {
            if (l.count <= 0) return 0;
            double v = Price(l.value) * Combo.Mult;
            bool crit = UnityEngine.Random.value < St[Stat.CritChance], lucky = UnityEngine.Random.value < St[Stat.LuckyChance];
            if (crit)
            {
                v *= St[Stat.CritMult];
                S.Inc("crit");
            }
            if (lucky)
            {
                v *= St[Stat.LuckyMult];
                S.Inc("lucky");
            }
            S.shredded += l.count;
            S.Inc("sp" + src, l.count);
            govRaw += v / S.gov;
            govIdle = 0;
            v = Soften(v);
            Earn(v);
            if (!quiet) Paid?.Invoke(v, crit, lucky, at);
            int up = S.AddXp(l.count * Math.Sqrt(l.value / Math.Max(1, l.count)) * XpPull());
            if (up > 0)
            {
                LevelUp?.Invoke(up);
                Sfx.Play("level_up2");
                Dirty();
            }
            return v;
        }
        public void Earn(double v)
        {
            S.money += v;
            S.earned += v;
            rateAcc += v;
            S.Max("peak", S.money);
            if (S.Lvl("bucket") == 0) S.Max("barehands", S.earned >= 1e6 ? 1 : 0);
        }
        /// What shredding pays per second right now, on the authored curve (after the governor), not counting bonuses.
        public double Pace => Math.Max(Balance.Income(Stage) * S.gov, 1);
        /// Where the player is on the authored schedule, by money spent.
        public int Stage => Balance.Progress(S.spent, S.upgradesBought);
        /// A lump payout the governor should count as income, so bonuses feel big without outrunning the curve.
        public void Bonus(double v)
        {
            Earn(v);
            govRaw += v / S.gov;
        }
        public bool TryBuy(Upgrade u)
        {
            if (!S.Buy(u)) return false;
            Sfx.Play("buy");
            Dirty();
            return true;
        }

        // ---- pacing governor: quietly keeps income near the authored curve, so skilled digging pays off without ending the game
        // an hour early ----
        double govRaw, govT, govIdle, credit = 60, over;
        const double Knee = 25;
        /// Soft limiter. Income up to a budget that refills with time is paid in full; anything past it still pays, with
        /// diminishing returns.
        double Soften(double v)
        {
            double want = Balance.Income(Stage);
            if (want <= 0 || S.upgradesBought < 6) return v;
            double x = v / want, full = Math.Min(x, credit);
            credit -= full;
            x -= full;
            if (x <= 0) return v;
            double F(double o) => Knee * (Math.Pow(1 + o / Knee, .35) - 1);
            double a = F(over);
            over += x;
            return want * (full + F(over) - a);
        }
        double xpPace = -1;
        /// Levels follow the plan. XP arrives in steps (a new wing's bills are worth far more than the last one's), so
        /// on its own it hands out a burst of levels as each wing opens and none in its last stretch. A player above the
        /// level their playtime and progress call for earns XP a little slower, one below it a little faster.
        double XpPull()
        {
            double played = Math.Max(120, S.played);
            double ratio = Math.Clamp(Balance.Time(Stage) / played, .6, 1.8);
            if (xpPace < 0) xpPace = ratio;
            double target = Balance.LevelAt(played * xpPace / 60);
            // steep on purpose: a new wing's first bills are worth many times the last wing's, and a gentle pull let that
            // run a dozen levels ahead and then sit still for the wing's last stretch
            return Math.Clamp(Math.Pow(1.3, target - S.level), .02, 6);
        }
        void PaceXp(float dt)
        {
            // how fast this player moves through the plan, smoothed over ten minutes so a lull between purchases
            // doesn't read as slowing down
            double ratio = Math.Clamp(Balance.Time(Stage) / Math.Max(120, S.played), .6, 1.8);
            xpPace = xpPace < 0 ? ratio : xpPace + (ratio - xpPace) * Math.Min(1, dt / 600);
        }
        void Govern(float dt)
        {
            PaceXp(dt);
            double lead = Balance.Time(Stage) * .7 / Math.Max(60, S.played);
            credit = Math.Min(credit + dt * 1.5 * (lead > 1 ? Math.Pow(lead, -3) : 1), 110);
            over *= Math.Exp(-dt / 45);
            govIdle += dt;
            if (govIdle > 70 || S.upgradesBought < 4)
            {
                if (govIdle > 70)
                {
                    govRaw = govT = 0;
                }
                return;
            }
            govT += dt;
            if (govT < 60 || govIdle > dt * 1.5f) return;
            double want = Balance.Income(Stage);
            if (want <= 0 || govRaw <= 0) return;
            // a minute of income against the plan, nudged gently: deposits are lumpy, and a twitchy governor makes every
            // load pay something different
            double k = Math.Pow(govRaw / govT / want, -.6), ahead = Balance.Time(Stage) * .66 / S.played;
            if (ahead > 1) k *= Math.Pow(ahead, -2);
            k = Math.Max(.1, Math.Min(3, k));
            S.gov = Math.Max(.05, Math.Min(3, Math.Exp(Math.Log(S.gov) * .7 + Math.Log(k) * .3)));
            govRaw = govT = 0;
        }
        void Update()
        {
            if (!playing) return;
            float dt = Time.deltaTime;
            if (!cleared && !Director.I.Busy)
            {
                S.played += dt;
                Govern(dt);
            }
            for (int i = boosts.Count - 1; i >= 0; i--)
            {
                boosts[i].left -= dt;
                if (boosts[i].left <= 0) boosts.RemoveAt(i);
            }
            flowIdle += dt;
            Combo.Tick(dt);
            if (flowIdle > St.F(Stat.FlowHold)) flow = Mathf.MoveTowards(flow, 0, dt * 2.2f);
            rateT += dt;
            if (rateT > 1)
            {
                recentRate = recentRate * .7 + rateAcc / rateT * .3;
                slowRate = slowRate * .985 + rateAcc / rateT * .015;
                rateAcc = 0;
                rateT = 0;
                CheckAchievements();
            }
            saveT += dt;
            if (saveT > 45)
            {
                saveT = 0;
                Save();
            }
        }
        public void CheckAchievements()
        {
            foreach (var a in Content.Achievements)
                if (!S.done.Contains(a.id) && a.value(S) >= a.goal)
                {
                    S.done.Add(a.id);
                    Unlocked?.Invoke(a);
                    Sfx.Play("achieve2");
                }
        }

        // ---- persistence ----
        public void Save()
        {
            if (!playing) return;
            S.Flush();
            S.awayAt = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
            try
            {
                var d = new SaveData { s = S,
                                       hand = hand,
                                       bag = bag,
                                       gold = Pile.I.gold,
                                       world = World.I ? World.I.Export() : null,
                                       pos = Player.I ? Player.I.transform.position : Vector3.zero,
                                       cleared = cleared };
                if (Dozer.I)
                {
                    d.hopC = Dozer.I.hopper.count;
                    d.hopV = Dozer.I.hopper.value;
                }
                if (NoSave)
                {
                    memSave = JsonUtility.ToJson(d);
                    memPile = Pile.I.Serialize();
                    return;
                }
                File.WriteAllText(SaveFile, JsonUtility.ToJson(d));
                File.WriteAllBytes(PileFile, Pile.I.Serialize());
                if (Timelapse.I) Timelapse.I.Save();
            }
            catch (Exception e)
            {
                Debug.LogWarning("save failed: " + e.Message);
            }
        }
        [Serializable]
        class SaveData
        {
            public GameState s;
            public long handC, bagC, hopC;
            public double handV, bagV, hopV;
            public Vector4[] gold;
            public string world;
            public Vector3 pos;
            public bool cleared;
            [NonSerialized]
            Load h, b;
            public Load hand
            {
                set {
                    handC = value.count;
                    handV = value.value;
                }
                get => new Load { count = handC, value = handV };
            }
            public Load bag
            {
                set {
                    bagC = value.count;
                    bagV = value.value;
                }
                get => new Load { count = bagC, value = bagV };
            }
        }
        /// Seconds the game was closed since the last save; the crew's night shift pays for it once play starts.
        public double AwaySecs;
        /// True right after riding the lift into a new wing, until its opening scene has played.
        public bool arrived;
        public bool LoadGame()
        {
            try
            {
                var d = JsonUtility.FromJson<SaveData>(NoSave ? memSave : File.ReadAllText(SaveFile));
                S = d.s;
                if (S.up.Length != Content.Upgrades.Count) Array.Resize(ref S.up, Content.Upgrades.Count);
                if (S.kn.Length != Content.Knacks.Count) Array.Resize(ref S.kn, Content.Knacks.Count);
                if (S.crew == null || S.crew.Length != Content.Mates.Length) Array.Resize(ref S.crew, Content.Mates.Length);
                if (S.perks == null || S.perks.Length != Content.Perks.Length) Array.Resize(ref S.perks, Content.Perks.Length);
                S.Recalc();
                hand = d.hand;
                bag = d.bag;
                cleared = false; /* an emptied vault replays its ending */
                if (d.gold != null && d.gold.Length == 32) Pile.I.gold = d.gold;
                if (S.wing != Wing.Index) throw new Exception("the save is in another wing");
                if (!S.freshWing && (NoSave ? memPile != null : File.Exists(PileFile))) Pile.I.Deserialize(NoSave ? memPile : File.ReadAllBytes(PileFile));
                bool fresh = S.freshWing;
                S.freshWing = false;
                if (Dozer.I && !fresh) Dozer.I.hopper = new Load { count = d.hopC, value = d.hopV };
                AwaySecs = S.awayAt > 0 && !fresh ? Math.Max(0, DateTimeOffset.UtcNow.ToUnixTimeSeconds() - S.awayAt) : 0;
                arrived = fresh;
                if (World.I && !fresh) World.I.Import(d.world);
                if (Timelapse.I && !fresh) Timelapse.I.Load();
                if (Player.I && d.pos != Vector3.zero && !fresh) Player.I.Teleport(d.pos + Vector3.up * .2f);
                Dirty();
                return true;
            }
            catch (Exception e)
            {
                Debug.LogWarning("load failed: " + e.Message);
                return false;
            }
        }
        [Serializable]
        class WingOnly
        {
            public GameState s;
        }
        /// Which vault the saved heist is in, so the title screen already stands in it.
        static int PeekWing()
        {
            try
            {
                if (!HasSave) return 0;
                var t = NoSave ? memSave : File.ReadAllText(SaveFile);
                int k = t.IndexOf("\"wing\":", StringComparison.Ordinal);
                if (k < 0) return 0;
                k += 7;
                int e = k;
                while (e < t.Length && char.IsDigit(t[e])) e++;
                return Mathf.Clamp(int.Parse(t.Substring(k, e - k)), 0, Wing.Count - 1);
            }
            catch
            {
                return 0;
            }
        }
        public static void WipeSave()
        {
            if (NoSave)
            {
                memSave = null;
                memPile = null;
                return;
            }
            try
            {
                File.Delete(SaveFile);
                File.Delete(PileFile);
            }
            catch
            {
            }
        }
        void OnApplicationQuit() => Save();
        // a phone or a browser tab can close the game without a word
        static bool Fickle => Application.isMobilePlatform || Application.platform == RuntimePlatform.WebGLPlayer;
        void OnApplicationPause(bool away)
        {
            if (away && Fickle) Save();
        }
        void OnApplicationFocus(bool here)
        {
            if (!here && Fickle) Save();
        }
    }
}
