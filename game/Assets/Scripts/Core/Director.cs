using System;
using System.Collections;
using UnityEngine;

namespace LT
{
    public class TaskDef
    {
        public string text, icon;
        public float goal = 1;
        public bool count;
        public Func<float> f;
        public bool done;
        public string say;
        public float now;
    }

    /// Story beats: menu, intro, tutorial tasks, ending.
    [DefaultExecutionOrder(-5)]
    public class Director : MonoBehaviour
    {
        public static Director I;
        public int task;
        public bool Busy, swapping;
        TaskDef[] T;
        public static event Action<Color, float> OnFlash;
        public static void Flash(Color c, float t) => OnFlash?.Invoke(c, t);
        /// Dev and test runs may start a fresh game in any wing.
        public static bool DevWing;
        Transform nickel;
        Raccoon paws;
        Vector3 np, home;
        GameObject sign;
        public int Tasks => T?.Length ?? 0;
        public TaskDef Current => T != null && task < T.Length ? T[task] : null;
        void Awake() { I = this; }
        public static bool AutoBegin;
        float radioT = 150;
        int formSeen = -1;
        void Start()
        {
            if (Game.Switching) return;
            var g = Game.I;
            nickel = World.I.nickel;
            paws = nickel.GetComponent<Raccoon>();
            np = home = nickel.position;
            if (!AutoBegin)
            {
                np = new Vector3(1.75f, 0, -34.6f);
                sign = GameObject.Find("Sign_Trust");
                if (sign) sign.SetActive(false);
            }
            T = Story.Tasks(Wing.Index, this);
            Ui.HudHidden = false;
            chestBeam = null;
            if (AutoBegin)
            {
                AutoBegin = false;
                Begin(true);
                return;
            }
            Ui.I.Open("menu");
            Sfx.Music = "menu";
            Player.I.enabled = false;
            ViewModel.I.gameObject.SetActive(false);
        }
        public void Begin(bool load)
        {
            var g = Game.I;
            Ui.I.Open(null);
            bool ok = load && g.LoadGame();
            if (Game.Switching) return; // the save is in another wing, and LoadGame is taking us there
            if (!load) Game.WipeSave();
            if (!ok && Wing.Index != 0 && !DevWing)
            {
                // a new heist always starts in the first wing
                Wing.Index = 0;
                Wing.Chosen = true;
                AutoBegin = true;
                UnityEngine.SceneManagement.SceneManager.LoadScene(0);
                return;
            }
            if (Record.Crown && !g.S.hats.Contains("crown")) g.S.hats.Add("crown");
            g.playing = true;
            if (sign) sign.SetActive(true);
            np = home;
            nickel.position = home;
            var pl = Player.I;
            pl.cam.transform.localPosition = Vector3.zero;
            pl.cam.transform.localRotation = Quaternion.identity;
            pl.enabled = true;
            ViewModel.I.gameObject.SetActive(true);
            Sfx.Music = "game";
            Ui.I.Open(null);
            Flash(Color.black, 1.2f);
            formSeen = (int)g.St[Stat.GusForm];
            if (!ok || g.arrived)
                StartCoroutine(Arrive(Wing.Index));
            else
            {
                Game.Say(Wing.Index == 0 ? "Back again? Gus missed you. I also missed you. A normal amount."
                                         : "Welcome back to " + Wing.Cur.The + ". Nobody noticed. Probably.", 5);
                if (g.AwaySecs > 60 && CrewWorks.I) StartCoroutine(Away(g.AwaySecs));
            }
        }
        /// The night shift for a phone or tab that slept rather than closed (Game.Woke).
        public void PayAway(double secs) => StartCoroutine(Away(secs));
        IEnumerator Away(double secs)
        {
            yield return new WaitForSeconds(2.5f);
            var g = Game.I;
            double cash = CrewWorks.I.PayAway(secs);
            g.AwaySecs = 0;
            if (cash <= 0) yield break;
            Sfx.Play("offline_payout");
            Game.Big("NIGHT SHIFT", "While you were out, the crew shredded " + Num.Money(cash));
            Vfx.Jackpot(Shredder.I.mouth.position + Vector3.forward);
            Game.Say("The crew kept at it while you were gone. Gus is in a food coma. A rich one.", 5, "penny");
        }
        /// Title card, then the wing's opening scene.
        IEnumerator Arrive(int w)
        {
            Busy = true;
            Ui.HudHidden = true;
            var pl = Player.I;
            var g = Game.I;
            g.arrived = false;
            pl.Teleport(new Vector3(2.4f, .1f, -40.4f));
            pl.yaw = Quaternion.LookRotation(np - pl.transform.position).eulerAngles.y;
            pl.pitch = 8;
            if (w > 0) Sfx.Play("lift_arrive");
            Ui.I.Title(Wing.Cur.sign);
            Ui.I.Caption("WING " + (w + 1) + " OF 5", Wing.Cur.place);
            yield return new WaitForSeconds(2.6f);
            Ui.I.Title(null);
            Ui.I.Caption(null, null);
            yield return new WaitForSeconds(.4f);
            yield return Ui.I.Dialogue(Story.Intro(w));
            Busy = false;
            Ui.HudHidden = false;
            if (w == 0) Game.Say("Walk around a bit first. Get a feel for crime. Again.", 5);
            g.Save();
        }
        int chat;
        public void Chat()
        {
            var l = Story.Chat(Wing.Index);
            Game.Say(l[chat++ % l.Length], 4);
            paws.Cheer();
        }

        GameObject chestBeam;
        static readonly int PlayerId = Shader.PropertyToID("_LT_Player");
        static readonly string[] MidKey = { "mid0", "mid1", "mid2", "mid3", "mid4" },
                                 LiftKey = { "lift0", "lift1", "lift2", "lift3", "lift4" };
        void Update()
        {
            var g = Game.I;
            float dt = Time.deltaTime;
            var pl = Player.I;
            if (nickel) nickel.position = np;
            Shader.SetGlobalVector(PlayerId, pl.transform.position);
            if (!g.playing)
            {
                float a = Time.unscaledTime * .12f;
                pl.cam.transform.position = new Vector3(-.35f + Mathf.Sin(a) * .55f, 1.62f + Mathf.Sin(a * .7f) * .12f,
                                                        -38.4f + Mathf.Sin(a * .5f) * .25f);
                pl.cam.transform.rotation = Quaternion.LookRotation(new Vector3(-.5f, 1.45f, -30) - pl.cam.transform.position);
                pl.cam.fieldOfView = 58;
                return;
            }
            if (Busy) return;
            Beats(g, dt);
            var t = Current;
            if (t != null && !t.done)
            {
                t.now = Mathf.Max(0, t.f());
                if (t.now >= t.goal && task < T.Length - 1) StartCoroutine(Done(t));
            }
            if (Wing.Index == 0 && task == 5 && World.I.Bills == 0 && !swapping && Game.I.S.Get("boost") == 0) World.I.SpawnBill(true);
            bool cb = Wing.Index == 0 && task == 10 && !World.I.ChestOpen(0);
            if (cb && !chestBeam)
            {
                chestBeam = new GameObject("ChestBeam");
                Vfx.Beam(chestBeam.transform, new Color(1.6f, 1.1f, .4f, .8f), .9f, 10);
            }
            if (!cb && chestBeam) Destroy(chestBeam);
            if (chestBeam)
            {
                var p = World.I.ChestPos(0);
                p.y = Pile.I.HeightAt(p.x, p.z) - .2f;
                chestBeam.transform.position = p;
            }
        }
        IEnumerator Done(TaskDef t)
        {
            t.done = true;
            paws.Cheer();
            Sfx.Play("task");
            yield return new WaitForSeconds(1.1f);
            swapping = true;
            yield return new WaitForSeconds(.4f);
            task++;
            while (task < T.Length - 1 && T[task].f() >= T[task].goal) task++;
            swapping = false;
            if (T[task].say != null) Game.Say(T[task].say, 6);
        }

        // ---------------- the wing's big moments ----------------
        bool finaleRun;
        void Beats(Game g, float dt)
        {
            var s = g.S;
            // Gus changes shape
            int form = (int)g.St[Stat.GusForm];
            if (formSeen >= 0 && form > formSeen)
            {
                formSeen = form;
                StartCoroutine(Evolve(form));
                return;
            }
            formSeen = form;
            float cl = Story.Cleared;
            // halfway through, a word from the crew (never over the top of a sweep)
            if (cl >= .5f && s.Get(MidKey[Wing.Index]) == 0 && !Heat.On)
            {
                s.Inc(MidKey[Wing.Index]);
                StartCoroutine(Scene(Story.Mid(Wing.Index)));
                return;
            }
            // the lift opens near the end of a wing
            if (Wing.Index < 4 && cl >= Story.LiftAt && s.Get(LiftKey[Wing.Index]) == 0)
            {
                s.Inc(LiftKey[Wing.Index]);
                StartCoroutine(Scene(Story.LiftOpen(Wing.Index)));
                Sfx.Play("wing_clear");
                Sfx.Play("wing_open", .8f);
                Game.Big("THE LIFT IS OPEN", "Ride it down to " + Wing.All[Wing.Index + 1].The + " whenever you're ready");
                return;
            }
            if (Wing.Index == 4 && !finaleRun && Pile.I.Remaining == 0)
            {
                finaleRun = true;
                g.cleared = true;
                StartCoroutine(Finale());
                return;
            }
            // chatter on the radio
            radioT -= dt;
            if (radioT <= 0 && !Ui.I.TipShowing)
            {
                radioT = UnityEngine.Random.Range(220f, 340f);
                // in turn, so every line plays before one repeats (and the count is saved, so a reload doesn't restart it)
                var r = Story.Radio(Wing.Index);
                Game.Say(Game.Turn("radio" + Wing.Index, r), 5, Story.RadioWho(Wing.Index));
                Sfx.Play(Wing.Index >= 3 ? "audit_beep" : "notify", .6f);
            }
        }
        public bool LiftReady => Wing.Index < 4 && Game.I.S.Get(LiftKey[Wing.Index]) > 0;
        IEnumerator Scene((string, string)[] lines)
        {
            if (lines.Length == 0) yield break;
            Busy = true;
            yield return Ui.I.Dialogue(lines);
            Busy = false;
        }
        IEnumerator Evolve(int form)
        {
            Busy = true;
            var gus = Shredder.I;
            var pl = Player.I;
            pl.yaw = Quaternion.LookRotation(gus.transform.position - pl.transform.position).eulerAngles.y;
            pl.pitch = 4;
            Sfx.Play("gus_evolve");
            Flash(Color.white, 1.2f);
            gus.Evolve(form);
            Vfx.Jackpot(gus.mouth.position);
            Player.I.Shake(.6f);
            Game.Big(Content.GusForms[Mathf.Clamp(form, 0, 4)].ToUpperInvariant(), "Gus evolved");
            yield return new WaitForSeconds(1.4f);
            yield return Ui.I.Dialogue(Story.Evolve(form));
            Busy = false;
        }

        /// Down the freight lift to the next wing. Money, upgrades, crew and knacks all come along.
        public void TakeLift() => StartCoroutine(Lift());
        IEnumerator Lift()
        {
            var g = Game.I;
            int w = Wing.Index;
            if (w >= 4 || Busy) yield break;
            Busy = true;
            Ui.HudHidden = true;
            float cl = Story.Cleared;
            int notes = new[] { 10, 25, 50, 90 }[w] + (cl >= .999f ? new[] { 5, 12, 25, 45 }[w] : 0);
            yield return Ui.I.Dialogue(Story.Leave(w));
            Sfx.Play("lift_start");
            var loop = Sfx.Loop("lift_loop");
            // a caption, not a banner: the HUD is hidden for the ride, and the scene load clears it
            Ui.I.Caption("+" + Math.Max(1, Math.Round(notes * g.St[Stat.NotesGain])) + " CLEAN NOTES", "Old Dime's waiting at the bottom");
            for (float u = 0; u < 1; u += Time.deltaTime / 2.5f)
            {
                Ui.I.Fade(u, Color.black);
                Player.I.Shake(.15f);
                // the hum follows its volume every frame (Sfx keeps it quiet while paused), and dies away before the scene changes
                if (Time.timeScale > 0) loop.Set(u < .8f ? .8f : 0, 1);
                yield return null;
            }
            Ui.I.Fade(1, Color.black);
            loop.Set(0, 1);
            // paid together with the wing change and the save, so a quit mid-ride can't pay twice
            if (cl >= .999f) g.S.Inc("wingclear" + w);
            g.S.Inc("wingdone" + w);
            g.S.GainNotes(notes);
            g.S.wing = w + 1;
            g.S.freshWing = true;
            g.Save();
            Wing.Index = w + 1;
            Wing.Chosen = true;
            AutoBegin = true;
            UnityEngine.SceneManagement.SceneManager.LoadScene(Wing.SceneOf(w + 1));
        }

        IEnumerator Finale()
        {
            Busy = true;
            yield return new WaitForSeconds(1.5f);
            yield return Ui.I.Dialogue(Story.Finale);
            Busy = false;
            LT.Ending.I.Play();
        }
    }
}
