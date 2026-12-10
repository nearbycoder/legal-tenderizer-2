using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace LT
{
    /// Plays the real game through the input layer: used to verify pacing and that a run can be finished.
    /// Uses every way of collecting: paws and tools, the Dozer, the cannon, the claw remote, the crew and the job board,
    /// and rides the lift from wing to wing. It survives scene reloads.
    public class Bot : MonoBehaviour
    {
        public static string LogPath;
        public static Bot I;
        public float skill = 1;
        int mode; // 0 collect, 1 deposit, 2 drive, 3 cannon
        Vector3 lastP, aim, dzTarget;
        float menuT, miss, stuckT, modeT, shopT, logT, aimT, clawT, jobT, dzStuck, dzBack, liftT, tick;
        public int stucks, trips, rescues, wingSeen = -1;
        double lastShred = -1;
        float seenTask = -1;
        readonly HashSet<string> seen = new HashSet<string>();
        public static Bot Run(string log)
        {
            LogPath = log;
            File.WriteAllText(log, "");
            // what the player is told, with the time, for judging how the story is paced
            Game.Tip += (t, _, who) => Log($"say {who}: {t}");
            Game.Banner += (t, d) => Log($"big {t}: {d}");
            In.Bot = true;
            var b = new GameObject("Bot").AddComponent<Bot>();
            DontDestroyOnLoad(b.gameObject);
            return b;
        }
        void Awake() => I = this;
        public static bool Dark;
        /// -lt-story keeps the director's scenes and conversations; -lt-snaps saves a picture every few minutes of play.
        public static bool StoryOn;
        public static string SnapDir;
        float snapAt;
        /// Start a test run from inside the editor's play mode: no save is touched, frames step at a fixed rate.
        public static string Begin(string log, bool dark = true)
        {
            Game.NoSave = true;
            Game.WipeSave();
            In.Bot = true;
            Dark = dark;
            Director.I.Begin(false);
            Director.I.StopAllCoroutines();
            Director.I.Busy = false;
            In.Scene = false;
            Ui.HudHidden = false;
            AudioListener.volume = 0;
            Time.captureDeltaTime = 1 / 30f;
            Run(log);
            return "bot running";
        }
        void LateUpdate()
        {
            if (Dark && Camera.main && Camera.main.enabled) Camera.main.enabled = false;
            if (SnapDir != null) Shot.Keep();
            if (SnapDir != null && Game.I && Game.I.playing && Game.I.S.played >= snapAt)
            {
                snapAt = (float)Game.I.S.played + 240;
                Shot.Take(Path.Combine(SnapDir, $"{Game.I.S.played / 60:000}.png"), 960, 540, 2);
            }
        }
        public static void Log(string s)
        {
            if (LogPath != null) File.AppendAllText(LogPath, $"[{Num.Time(Game.I ? Game.I.S.played : 0)}] {s}\n");
        }
        static readonly string[] Marks = { "armful", "bucket", "shovel", "drones", "vac", "evo1", "dozer", "nitro", "crew",
                                           "autodump", "harv", "evo2", "claw", "cannon", "jackpot", "magnet", "autoclaw",
                                           "evo3", "belts", "tubes", "evo4", "frenzy", "overtime" };
        void Update()
        {
            var g = Game.I;
            var p = Player.I;
            var t = Tools.I;
            if (!g || !p || !t || !g.playing || g.S == null) return;
            float dt = Time.deltaTime;
            In.bFire = In.bAlt = In.bJump = In.bSprint = false;
            In.bMove = Vector2.zero;
            if (Wing.Index != wingSeen)
            {
                wingSeen = Wing.Index;
                mode = 0;
                modeT = 0;
                Log($"=== WING {Wing.Index + 1} {Wing.Cur.name} money={Num.Money(g.S.money)} notes={g.S.notes:0} lvl={g.S.level}");
            }
            if (Director.I.Busy) return;
            // a page someone else opened (Dime's market, Penny's crew book): read it, then close it like a player would
            if (In.Menu && Ui.I.screen != null)
            {
                menuT += dt;
                if (menuT > .6f)
                {
                    menuT = 0;
                    Ui.I.Open(null);
                }
                return;
            }
            menuT = 0;
            foreach (var m in Marks)
                if (!seen.Contains(m) && Content.U.ContainsKey(m) && g.S.Lvl(m) > 0)
                {
                    seen.Add(m);
                    Log($"unlock {m} (plan {Content.U[m].t0:0}m) cleared={Story.Cleared:P1}");
                }
            if (Director.I.task != seenTask)
            {
                seenTask = Director.I.task;
                Log("task " + Director.I.Current?.text);
            }
            logT -= dt;
            if (logT < 0)
            {
                logT = 120;
                Log($"w{Wing.Index + 1} cleared={Story.Cleared:P1} lvl={g.S.level} {Num.Money(g.S.money)} rate={Num.Money(g.recentRate)}/s " +
                    $"sp0={Num.Short(g.S.Get("sp0"))} sp1={Num.Short(g.S.Get("sp1"))} sp2={Num.Short(g.S.Get("sp2"))} sp3={Num.Short(g.S.Get("sp3"))} " +
                    $"notes={g.S.notes:0} crew={g.S.CrewLevels} perks={g.S.MarketOwned} jobs={g.S.Get("contract")} heat={g.S.Get("heatwin")}/{g.S.Get("heat")} " +
                    $"ups={g.S.upgradesBought} ach={g.S.done.Count} gov={g.S.gov:0.000} mode={mode} stuck={stucks} rescue={rescues} fps={1 / Mathf.Max(.001f, Time.unscaledDeltaTime):0}");
                // the chosen way of moving money did nothing for two minutes: say where everything is
                double sum = mode == 2 ? g.S.Get("sp1") + 1e15 : g.S.shredded;
                if (sum <= lastShred && g.S.played > 300)
                    Log($"STALL pos={p.transform.position} ride={(p.riding ? p.riding.name : "-")} drive={Dozer.Driving} dz={(Dozer.I ? Dozer.I.transform.position.ToString() : "-")} " +
                        $"hop={(Dozer.I ? Dozer.I.hopper.count : 0)} hand={g.hand.count} bag={g.bag.count} busy={Director.I.Busy} scene={In.Scene} menu={In.Menu} prompt={World.I.prompt} task={Director.I.Current?.text}");
                lastShred = sum;
            }
            Shop(g, dt);
            Crew(g, t, dt);
            Jobs(g, dt);
            if (Director.I.LiftReady && (Story.Cleared >= .97f || (liftT += dt) > 240))
            {
                Log($"lift at cleared={Story.Cleared:P1}");
                if (Dozer.Driving) Dozer.I.Dismount();
                Director.I.TakeLift();
                return;
            }
            if (g.cleared)
            {
                if (seen.Add("cleared")) Log("CLEARED shredded=" + g.S.shredded + " lvl=" + g.S.level + " ach=" + g.S.done.Count);
                return;
            }
            modeT += dt;
            // walk-up interactions: finds, notes, chests, Old Dime the first time
            var pr = World.I.prompt;
            if (World.I.focus != null && pr != null &&
                (pr.StartsWith("Pocket") || pr.StartsWith("Take") || pr.StartsWith("Open") || pr.StartsWith("Insert") ||
                 pr.StartsWith("Talk to Old Dime") && g.S.Get("metdime") == 0))
            {
                In.bInteract = true;
                modeT = Mathf.Min(modeT, 5); // open it first; climbing into the Dozer the same frame turned USE into "hop out"
            }
            if (g.S.Get("metdime") == 0 && Director.I.Current != null && Director.I.Current.text.Contains("evidence cage"))
            {
                if (Dozer.Driving) Dozer.I.Dismount();
                var at = Cast.DimeAt + new Vector3(1.6f, 0, 0);
                if ((p.transform.position - at).magnitude > 1.5f)
                    Walk(p, at, dt);
                else
                    Look(p, Cast.DimeAt + Vector3.up, dt * 10);
                return;
            }
            if (World.I.Bills > 0 && (mode == 0 || mode == 3) && Random.value < dt * .5f)
            {
                Look(p, World.I.BillPos, 1);
                In.bFire = true;
                return;
            }
            // pick the best way to move money right now
            int want = Best(g);
            if (want == 2 && mode != 2 && mode != 1)
            {
                mode = 2;
                modeT = 0;
            }
            else if (want == 3 && mode == 2)
            {
                Dozer.I.Dismount();
                mode = 3;
            }
            else if (want == 3 && mode == 0)
                mode = 3;
            switch (mode)
            {
                case 2: Drive(g, p, dt); break;
                case 3: CannonMode(g, p, t, dt); break;
                case 1: Deposit(g, p, t, dt); break;
                default: Collect(g, p, t, dt); break;
            }
        }

        /// 0 hands and tools, 2 the Dozer, 3 the cannon.
        static int Best(Game g)
        {
            var s = g.St;
            double cannon = s.Has(Stat.UCannon) ? s[Stat.CannonRate] * .55 : 0;
            double dozer = s.Has(Stat.UDozer)
                               ? s[Stat.DozerRate] * (s.Has(Stat.UHarvester) ? 1.6 * s[Stat.ReelRate] : 1) * .5 *
                                 (s.Has(Stat.UAutoDump) ? 1 : .55)
                               : 0;
            if (cannon <= 0 && dozer <= 0) return 0;
            return dozer >= cannon ? 2 : 3;
        }

        void Shop(Game g, float dt)
        {
            shopT -= dt;
            if (shopT > 0) return;
            shopT = 25 / skill;
            Ui.I.BuyAll();
            for (int n = 0; n < 40; n++)
            {
                Knack pk = null;
                foreach (var k in Content.Knacks)
                    if (g.S.CanLearn(k) && (pk == null || g.S.kn[k.index] * 3 + k.row + k.price < g.S.kn[pk.index] * 3 + pk.row + pk.price))
                        pk = k;
                if (pk == null) break;
                g.S.Learn(pk);
            }
            // Clean Notes: hire anyone new, then the cheapest perk or training
            for (int n = 0; n < 20; n++)
            {
                Mate bm = null;
                int bc = int.MaxValue;
                if (g.St.Has(Stat.UCrew))
                    foreach (var m in Content.Mates)
                    {
                        if (!g.S.CanHire(m)) continue;
                        int c = g.S.crew[m.index] == 0 ? m.hire / 3 : m.TrainCost(g.S.crew[m.index]);
                        if (c < bc)
                        {
                            bc = c;
                            bm = m;
                        }
                    }
                Perk bp = null;
                if (g.S.Get("metdime") > 0)
                    foreach (var k in Content.Perks)
                        if (g.S.CanPerk(k) && (bp == null || k.cost < bp.cost))
                            bp = k;
                if (bp != null && (bm == null || bp.cost <= bc))
                {
                    g.S.BuyPerk(bp);
                    g.S.Inc("perks");
                }
                else if (bm != null)
                {
                    if (g.S.crew[bm.index] == 0) Log("hire " + bm.name);
                    g.S.Hire(bm);
                }
                else
                    break;
            }
            // launder spare cash when it's cheap compared with what we have
            if (g.S.Get("metdime") > 0)
                for (int n = 0; n < 3 && g.S.money > Ui.LaunderPrice * 6; n++)
                    Ui.Launder();
            // once the perks run out, spare notes go on Dime's favors
            if (g.S.Get("metdime") > 0 && g.S.notes > Ui.FavorPrice * 4 && !g.boosts.Exists(b => b.id == "all")) Ui.Favor();
            Game.Dirty();
        }

        void Crew(Game g, Tools t, float dt)
        {
            if (t.Overtime()) Log("overtime");
            clawT -= dt;
            if (clawT > 0 || !g.St.Has(Stat.UClaw) || !ClawRig.I) return;
            clawT = (g.St[Stat.AutoClaw] > 0 ? 8 : 2.5f) / skill;
            if (ClawRig.I.Busy >= (int)g.St[Stat.ClawCount]) return;
            if (t.cd[5] <= 0 && t.SigOwned(5) && !t.jackpotArmed) t.jackpotArmed = true;
            var near = new Vector3(Random.Range(-26f, 26f), 0, Random.Range(-26f, 26f));
            if (Pile.I.FindMoney(near, out var at, 5, (uint)Random.Range(1, 99999))) ClawRig.I.Order(at, true);
        }

        void Jobs(Game g, float dt)
        {
            jobT -= dt;
            if (jobT > 0 || !Contracts.I || !Contracts.Open || Contracts.I.active != null) return;
            jobT = 20;
            var o = Contracts.I.offers;
            int best = -1;
            for (int i = 0; i < o.Count; i++)
            {
                string k = o[i].kind;
                bool doable = k == "shred" || k == "combo" || k == "boost" || k == "sp3" || k == "sp2" || k == "claw" ||
                              (k == "sp1" || k == "dump") && Best(g) == 2 || k == "sp0" && Best(g) != 2;
                if (doable && (best < 0 || o[i].reward > o[best].reward)) best = i;
            }
            if (best >= 0)
            {
                Log("job " + o[best].text);
                Contracts.I.Take(best);
            }
        }

        // ---------------- paws ----------------
        void Collect(Game g, Player p, Tools t, float dt)
        {
            int best = t.Owned(3) ? 3 : t.Owned(2) ? 2 : t.Owned(1) ? 1 : 0;
            double load = g.hand.count + g.bag.count;
            bool full = best == 0 ? g.HandRoom <= 0 : g.BagRoom <= 0;
            aimT -= dt;
            if (aimT <= 0 || Pile.I.CountAt(aim.x, aim.z) == 0)
            {
                aimT = 5;
                var from = p.transform.position;
                if (from.z < -31.5f) from = new Vector3(from.x, 0, -31.2f);
                var rnd = Random.insideUnitCircle * (Pile.I.Remaining > 3e6 ? 5 : 0);
                if (!Pile.I.FindMoney(from + new Vector3(rnd.x, 0, Mathf.Abs(rnd.y)), out aim, 1))
                {
                    if (load > 0) Switch(1);
                    return;
                }
            }
            var d = aim - p.transform.position;
            d.y = 0;
            if (d.magnitude > 1.9f)
                Walk(p, aim, dt);
            else
            {
                stuckT = 0;
                Look(p, new Vector3(aim.x, Pile.I.HeightAt(aim.x, aim.z), aim.z), dt * 14);
                miss = t.hasHit ? 0 : miss + dt;
                if (miss > .35f) In.bMove = new Vector2(0, 1);
                if (miss > 1.5f)
                {
                    aimT = 0;
                    miss = 0;
                }
            }
            In.bFire = t.hasHit && !t.atGus || d.magnitude < 2.2f;
            if (t.slot != best) In.bSlot = best;
            int sig = Tools.SigOf(t.slot);
            if (t.SigOwned(sig) && t.cd[sig] <= 0 && t.slot != 1 && t.hasHit && Random.value < dt * 2 * skill) In.bAlt = true;
            if (full || (modeT > 90 && load > 0)) Switch(1);
            if (modeT > 120)
            {
                modeT = 0;
                Rescue(p);
            }
        }
        void Switch(int m)
        {
            mode = m;
            modeT = 0;
            aimT = 0;
        }
        void Deposit(Game g, Player p, Tools t, float dt)
        {
            double load = g.hand.count + g.bag.count;
            var gus = Shredder.I.transform.position + new Vector3(0, 0, 3.6f);
            if (load == 0 && modeT > .3f)
            {
                Switch(0);
                trips++;
                if (World.I.notesHeld > 0)
                {
                    p.Teleport(World.I.teller.position + World.I.teller.forward * 1.9f);
                    Look(p, World.I.teller.position + Vector3.up * 1.4f, 1);
                }
                return;
            }
            if (p.transform.position.y < -3 && p.transform.position.z > -32 && World.I.seenLevel > 0 && modeT < 1)
            {
                World.I.Express(-1);
                return;
            }
            Vector3 via = gus;
            if (p.transform.position.z > -31.8f) via = new Vector3(Mathf.Clamp(p.transform.position.x, -2.5f, 7), 0, -33.5f);
            var d = gus - p.transform.position;
            d.y = 0;
            if (d.magnitude > 1.2f && !t.atGus)
                Walk(p, via, dt);
            else
            {
                Look(p, Shredder.I.mouth.position, dt * 14);
                In.bFire = true;
            }
            if (t.atGus) In.bFire = true;
            if (modeT > 40)
            {
                modeT = 0;
                Rescue(p);
            }
        }

        // ---------------- cannon ----------------
        void CannonMode(Game g, Player p, Tools t, float dt)
        {
            if (g.hand.count + g.bag.count > 0 && modeT < 1)
            {
                Switch(1);
                return;
            }
            if (t.slot != 4) In.bSlot = 4;
            aimT -= dt;
            if (aimT <= 0 || Pile.I.CountAt(aim.x, aim.z) == 0)
            {
                aimT = 4;
                var from = p.transform.position;
                if (from.z < -31.5f) from = new Vector3(from.x, 0, -31.2f);
                if (!Pile.I.FindMoney(from, out aim, 2)) return;
            }
            var d = aim - p.transform.position;
            d.y = 0;
            float range = g.St.F(Stat.CannonRange) * .8f;
            if (d.magnitude > range)
                Walk(p, aim, dt);
            else
            {
                stuckT = 0;
                Look(p, new Vector3(aim.x, Pile.I.HeightAt(aim.x, aim.z), aim.z), dt * 12);
                In.bFire = true;
                if (t.SigOwned(4) && t.cd[4] <= 0 && Random.value < dt * skill) In.bAlt = true;
                miss = t.hasHit ? 0 : miss + dt;
                if (miss > 1.2f)
                {
                    aimT = 0;
                    miss = 0;
                    In.bMove = new Vector2(0, 1);
                }
            }
            if (modeT > 150)
            {
                modeT = 0;
                Rescue(p);
            }
        }

        // ---------------- the Dozer ----------------
        void Drive(Game g, Player p, float dt)
        {
            var dz = Dozer.I;
            if (!dz) return;
            if (!Dozer.Driving)
            {
                // empty pockets first, then walk to the Dozer and climb on
                if (g.hand.count + g.bag.count > 0)
                {
                    Switch(1);
                    return;
                }
                var at = dz.transform.position - dz.transform.right * 1.6f;
                if ((p.transform.position - at).magnitude > 2.2f)
                {
                    Walk(p, at, dt);
                    if (modeT > 30)
                    {
                        modeT = 0;
                        p.Teleport(at + Vector3.up * .2f);
                        dz.Mount(); // r17 stood 4 minutes beside a dozer it couldn't path to
                    }
                }
                else
                {
                    Look(p, dz.transform.position + Vector3.up, dt * 10);
                    if (World.I.prompt != null && World.I.prompt.StartsWith("Drive")) In.bInteract = true;
                    else if (modeT > 6) dz.Mount();
                }
                return;
            }
            bool home = dz.Full && !g.St.Has(Stat.UAutoDump);
            var mouth = Shredder.I.mouth.position;
            if (home || dz.hopper.count > 0 && Vector2.Distance(new Vector2(dz.transform.position.x, dz.transform.position.z), new Vector2(mouth.x, mouth.z)) < 7)
                dzTarget = new Vector3(mouth.x, 0, mouth.z + 4.5f);
            else
            {
                aimT -= dt;
                if (aimT <= 0 || Pile.I.CountAt(dzTarget.x, dzTarget.z) == 0 || dzTarget.z < -31)
                {
                    aimT = 6;
                    var from = dz.BladePoint;
                    if (from.z < -31) from.z = -28;
                    if (!Pile.I.FindMoney(from + dz.transform.forward * 3, out dzTarget, 3, (uint)Random.Range(1, 9999))) return;
                    float lim = VaultLayout.Half - 2.6f;
                    dzTarget.x = Mathf.Clamp(dzTarget.x, -lim, lim);
                    dzTarget.z = Mathf.Clamp(dzTarget.z, -lim, lim);
                }
            }
            // steer
            var to = dzTarget - dz.transform.position;
            to.y = 0;
            float ang = Vector3.SignedAngle(dz.transform.forward, to, Vector3.up);
            float steer = Mathf.Clamp(ang / 35, -1, 1), go = Mathf.Abs(ang) > 100 ? .3f : 1;
            if (to.magnitude < 1.2f && home) go = 0;
            if (dzBack > 0)
            {
                dzBack -= dt;
                In.bMove = new Vector2(-steer, -1);
            }
            else
                In.bMove = new Vector2(steer, go);
            if (Mathf.Abs(dz.speed) < .3f && go > 0)
            {
                dzStuck += dt;
                if (dzStuck > 1.5f)
                {
                    dzStuck = 0;
                    dzBack = .9f;
                    stucks++;
                    if (++tick > 6)
                    {
                        tick = 0;
                        rescues++;
                        Log($"rescue dozer at {dz.transform.position} target={dzTarget} speed={dz.speed:0.0}");
                        var w = dzTarget;
                        w.y = Pile.I.HeightAt(w.x, w.z);
                        w -= (dzTarget - dz.transform.position).normalized * 2;
                        float lim = VaultLayout.Half - 2.6f;
                        w.x = Mathf.Clamp(w.x, -lim, lim);
                        w.z = Mathf.Clamp(w.z, -lim, lim);
                        w.y = Pile.I.HeightAt(w.x, w.z);
                        dz.transform.position = w;
                    }
                }
            }
            else
                dzStuck = 0;
            if (Tools.I.cd[8] <= 0 && g.St.Has(Stat.UNitro) && !home && Random.value < dt * skill) In.bAlt = true;
            // dumping happens on its own near Gus; wait for the hopper to empty
            if (home && to.magnitude < 3) In.bMove = Vector2.zero;
        }

        // ---------------- moving about ----------------
        void Look(Player p, Vector3 at, float k)
        {
            var d = at - p.cam.transform.position;
            var q = Quaternion.LookRotation(d).eulerAngles;
            float pi = q.x > 180 ? q.x - 360 : q.x;
            p.yaw = Mathf.LerpAngle(p.yaw, q.y, Mathf.Clamp01(k));
            p.pitch = Mathf.Lerp(p.pitch, pi, Mathf.Clamp01(k));
        }
        void Walk(Player p, Vector3 to, float dt)
        {
            Look(p, to + Vector3.up * .3f, dt * 10);
            var yawD = Mathf.Abs(Mathf.DeltaAngle(
                p.yaw, Quaternion.LookRotation(new Vector3(to.x - p.transform.position.x, 0, to.z - p.transform.position.z) +
                                               Vector3.forward * .001f).eulerAngles.y));
            if (yawD < 60) In.bMove = new Vector2(0, 1);
            In.bSprint = true;
            stuckT += dt;
            if (stuckT > .5f)
            {
                if ((p.transform.position - lastP).magnitude < .35f)
                {
                    if (Time.frameCount % 20 < 10) In.bJump = true;
                    if (stuckT > 4)
                    {
                        stucks++;
                        stuckT = 0;
                        Rescue(p);
                    }
                }
                else
                    stuckT = 0;
                if (stuckT == 0) lastP = p.transform.position;
            }
            if (Game.I.St.Has(Stat.UJet) && to.y > p.transform.position.y + 1) In.bJump = Time.frameCount % 40 > 3;
        }
        void Rescue(Player p)
        {
            rescues++;
            Log($"rescue mode={mode} at {p.transform.position} ground={Player.Ground(p.transform.position.x, p.transform.position.z):0.0} aim={aim} drive={Dozer.Driving}");
            Vector3 to = mode == 1 ? Shredder.I.transform.position + new Vector3(0, .1f, 4.5f) : aim;
            if (mode != 1) to.y = Player.Ground(to.x, to.z) + .3f;
            p.Teleport(to);
        }
    }
}
