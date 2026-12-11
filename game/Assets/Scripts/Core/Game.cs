using System;
using System.Collections.Generic;
using System.Globalization;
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
        public static bool HasSave => NoSave ? memSave != null : File.Exists(SaveFile) || File.Exists(SaveFile + ".bak");
        public static bool NoSave;
        /// Test runs never touch the real save; they keep theirs in memory so they can still ride the lift between wings.
        /// True for the one frame the game spends in the wrong wing's scene before loading the right one.
        public static bool Switching;
        static string memSave;
        static byte[] memPile;
        /// One way of writing numbers ("1.50m", "1,500,000") whatever the computer's region is set to.
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Culture() =>
            CultureInfo.DefaultThreadCurrentCulture = CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;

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
        static readonly string[] SpKey = { "sp0", "sp1", "sp2", "sp3" }, PwKey = { "pw0", "pw1", "pw2", "pw3", "pw4" };
        /// Feeds bundles to Gus. Each chunk rolls once for crit and lucky. src is who brought them: paws, wheels, claw or crew.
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
            S.Inc(SpKey[src], l.count);
            // which of the four ways have paid in this wing, one bit each
            int pw = (int)S.Get(PwKey[S.wing]), bit = 1 << src;
            if ((pw & bit) == 0) S.Inc(PwKey[S.wing], bit);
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
                Save(false);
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
        double lapseAt;
        /// The timelapse runs to several MB, so the 45 s autosave (lapse false) only writes it every five minutes.
        public void Save(bool lapse = true)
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
                Put(SaveFile, System.Text.Encoding.UTF8.GetBytes(JsonUtility.ToJson(d)));
                Put(PileFile, Pile.I.Serialize());
                if (Timelapse.I && (lapse || S.played - lapseAt > 300))
                {
                    Timelapse.I.Save();
                    lapseAt = S.played;
                }
            }
            catch (Exception e)
            {
                Debug.LogWarning("save failed: " + e.Message);
            }
        }
        /// Writes beside the old file, then swaps it in and keeps the old one as .bak: a crash or a closed tab in the middle
        /// of a save costs one autosave, not the heist.
        static void Put(string f, byte[] b)
        {
            File.WriteAllBytes(f + ".tmp", b);
            if (File.Exists(f))
            {
                File.Delete(f + ".bak");
                File.Move(f, f + ".bak");
            }
            File.Move(f + ".tmp", f);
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
            var d = Read();
            if (d == null) return false;
            var s = d.s;
            try
            {
                if (s.up.Length != Content.Upgrades.Count) Array.Resize(ref s.up, Content.Upgrades.Count);
                if (s.kn.Length != Content.Knacks.Count) Array.Resize(ref s.kn, Content.Knacks.Count);
                if (s.crew == null || s.crew.Length != Content.Mates.Length) Array.Resize(ref s.crew, Content.Mates.Length);
                if (s.perks == null || s.perks.Length != Content.Perks.Length) Array.Resize(ref s.perks, Content.Perks.Length);
                s.Recalc();
            }
            catch (Exception e)
            {
                Debug.LogWarning("load failed: " + e.Message);
                return false;
            }
            if (s.wing != Wing.Index)
            {
                if (Director.DevWing) return false;
                // the title stood in another vault than the save's: go on in the save's own, rather than start again
                Wing.Index = s.wing;
                Wing.Chosen = Switching = Director.AutoBegin = true;
                UnityEngine.SceneManagement.SceneManager.LoadScene(Wing.SceneOf(s.wing));
                return false;
            }
            bool fresh = s.freshWing;
            var pile = fresh ? null : ReadPile(s.wing);
            // nothing above touched the game, so a save that won't load can't leave half of itself behind
            S = s;
            S.freshWing = false;
            hand = d.hand;
            bag = d.bag;
            cleared = false; /* an emptied vault replays its ending */
            if (d.gold != null && d.gold.Length == 32) Pile.I.gold = d.gold;
            if (pile != null) Pile.I.Deserialize(pile);
            if (fresh) S.Max("in" + S.wing, S.played);
            if (Dozer.I && !fresh) Dozer.I.hopper = new Load { count = d.hopC, value = d.hopV };
            double now = DateTimeOffset.UtcNow.ToUnixTimeSeconds();
            AwaySecs = S.awayAt > 0 && !fresh ? Math.Max(0, now - S.awayAt) : 0;
            S.awayAt = now; // paid from here on: a tab that wakes later (Woke) only counts the time since
            arrived = fresh;
            if (World.I && !fresh)
                try
                {
                    World.I.Import(d.world);
                }
                catch (Exception e)
                {
                    Debug.LogWarning("world load failed: " + e.Message);
                }
            if (Timelapse.I && !fresh) Timelapse.I.Load();
            if (Player.I && d.pos != Vector3.zero && !fresh) Player.I.Teleport(d.pos + Vector3.up * .2f);
            Dirty();
            return true;
        }
        static SaveData Parse(string t)
        {
            try
            {
                var d = JsonUtility.FromJson<SaveData>(t);
                var s = d?.s;
                return s != null && s.level >= 1 && s.wing >= 0 && s.wing < Wing.Count && s.counterKeys != null &&
                               s.counterVals != null && s.counterKeys.Count == s.counterVals.Count
                           ? d
                           : null;
            }
            catch
            {
                return null;
            }
        }
        /// The newest save that reads back whole: the last one written, else the one Put kept before it, which is then
        /// copied back so the next save's swap can't throw the good copy away.
        static SaveData Read()
        {
            if (NoSave) return Parse(memSave);
            var d = Peek(SaveFile);
            if (d != null) return d;
            d = Peek(SaveFile + ".bak");
            if (d != null) Mend(SaveFile);
            return d;
        }
        static SaveData Peek(string f)
        {
            try
            {
                return File.Exists(f) ? Parse(File.ReadAllText(f)) : null;
            }
            catch
            {
                return null;
            }
        }
        static bool Whole(byte[] b) => b != null && b.Length == VaultLayout.N * VaultLayout.N * 4;
        static byte[] Vault(string f)
        {
            try
            {
                var b = File.Exists(f) ? File.ReadAllBytes(f) : null;
                return Whole(b) ? b : null;
            }
            catch
            {
                return null;
            }
        }
        /// The vault that goes with the save: the newer file if it's whole, else the one before it, which pairs with the save
        /// before and counts only if that one is from this wing too (the lift's save holds the last wing's vault). Neither
        /// means the fresh pile stays, rather than half a file or another wing's copied over it.
        static byte[] ReadPile(int wing)
        {
            if (NoSave) return Whole(memPile) ? memPile : null;
            var m = Vault(PileFile);
            if (m != null) return m;
            var b = Peek(SaveFile + ".bak");
            if (b == null || b.s.wing != wing || b.s.freshWing) return null;
            var k = Vault(PileFile + ".bak");
            if (k != null) Mend(PileFile);
            return k;
        }
        static void Mend(string f)
        {
            try
            {
                File.Copy(f + ".bak", f, true);
            }
            catch (Exception e)
            {
                Debug.LogWarning("save repair failed: " + e.Message);
            }
        }
        /// Which vault the saved heist is in, so the title screen already stands in it.
        static int PeekWing() => Read()?.s.wing ?? 0;
        public static void WipeSave()
        {
            if (NoSave)
            {
                memSave = null;
                memPile = null;
                return;
            }
            foreach (var f in new[] { SaveFile, PileFile, Path.Combine(Dir, "lapse.bin") })
                foreach (var x in new[] { "", ".bak", ".tmp" })
                    try
                    {
                        File.Delete(f + x);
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
            else if (!away) Woke();
        }
        void OnApplicationFocus(bool here)
        {
            if (!here && Fickle) Save();
            else if (here) Woke();
        }
        /// A phone or tab that was only put to sleep gets the crew's night shift too, not just one the system closed. It saves
        /// straight away, so a later kill can't pay the same hours twice.
        void Woke()
        {
            if (!Fickle || !playing || !Director.I || Director.I.Busy || !CrewWorks.I || S.awayAt <= 0) return;
            double s = DateTimeOffset.UtcNow.ToUnixTimeSeconds() - S.awayAt;
            if (s <= 60) return;
            Director.I.PayAway(s);
            Save();
        }
    }
}
