using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;
using Random = UnityEngine.Random;

namespace LT
{
    /// The sequel's trailer and the site's wing loops: `-lt-film <folder> -sequel [-only T01,L2] [-draft]`, or
    /// `Film.Begin(folder, "T01,L2", draft)` from the editor while it plays. Every shot names the wing it is filmed in, and
    /// the wing's scene is loaded when the next shot needs another one.
    public partial class Film
    {
        static bool sequel;

        /// Films from inside the editor's play mode (the built player stops drawing while the screen is locked).
        public static void Begin(string folder, string onlyShots = null, bool quick = false)
        {
            dir = folder;
            only = string.IsNullOrEmpty(onlyShots) ? null : onlyShots.Split(',');
            draft = quick;
            sequel = true;
            System.IO.Directory.CreateDirectory(dir);
            Game.NoSave = true;
            var g = new GameObject("Film");
            DontDestroyOnLoad(g);
            g.AddComponent<Film>();
        }
        public static bool Done { get; private set; }

        /// Opens a wing as a fresh heist and gets it ready for the camera.
        IEnumerator Enter(int w)
        {
            Time.captureDeltaTime = 0;
            Game.NoSave = true;
            Game.WipeSave();
            Director.DevWing = true;
            Wing.Index = w;
            Wing.Chosen = true;
            Director.AutoBegin = true;
            SceneManager.LoadScene(Wing.SceneOf(w));
            yield return null;
            yield return new WaitForSecondsRealtime(3);
            while (!Player.I || !World.I || !Pile.I || !Director.I) yield return null;
            cam = Player.I.cam;
            nickelHome = default;
            drained = false;
            props.Clear();
            hidden.Clear();
            if (!focusVol)
            {
                var vol = focusVol = new GameObject("Film focus").AddComponent<Volume>();
                vol.isGlobal = true;
                vol.priority = 100;
                focus = vol.profile.Add<DepthOfField>();
                focus.mode.Override(DepthOfFieldMode.Bokeh);
                focus.focalLength.Override(50);
            }
            Shot.UiOn(wide, high);
            if (FindFirstObjectByType<AutoQuality>() is AutoQuality aq) aq.enabled = false;
            // the wing's AutoQuality set its own size while the scene loaded
            if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset urp) urp.renderScale = draft ? 1 : 1.5f;
            FindFirstObjectByType<PileRenderer>().quality = 1.6f / Settings.Quality;
            In.Bot = true;
            Director.I.StopAllCoroutines();
            Ui.I.StopAllCoroutines();
            Ui.I.EndDialogue();
            Director.I.Busy = false;
            Director.I.task = 15;
            Ui.HudHidden = true;
            World.I.deliveries = 2;
            if (Heat.I)
            {
                Heat.I.StopAllCoroutines();
                Heat.I.active = Heat.I.boss = false;
            }
            for (int i = 0; i < 3; i++) yield return null;
        }

        /// Everything a player would own by the end of this wing, the crew included.
        void Kit(int w, float minutes)
        {
            Owns(minutes);
            var g = Game.I;
            foreach (var m in Content.Mates)
                if (m.wing <= w)
                    g.S.crew[m.index] = Math.Max(g.S.crew[m.index], 4);
            g.S.Recalc();
            Game.Dirty();
        }
        static readonly float[] WingMinutes = { 40, 95, 150, 205, 330 };

        IEnumerable<(string name, int wing, float secs, Func<IEnumerator> play)> Sequel()
        {
            Transform mouth() => Shredder.I.mouth;

            // ---- Act 1: two years ago they shredded a billion bundles. You know what they keep in an evidence room?
            IEnumerator Lockup()
            {
                Kit(0, 0);
                Tidy();
                hand = .05f;
                aperture = 2.2f;
                K(0, On(-3, -27, 1.1f), V(2, 1.5f, 6), 38);
                K(4, On(-1, -21, 1.7f), V(1, 2.4f, 12), 44);
                K(8, On(1, -14, 2.6f), V(0, 3.4f, 20), 52);
                yield return W(.1f);
            }
            yield return ("T01", 0, 8, Lockup);
            IEnumerator Whisper()
            {
                Kit(0, 0);
                Speaks("nickel", "02");
                hand = .03f;
                aperture = 4;
                var n = World.I.nickel.position;
                var f = World.I.nickel.forward;
                var side = Vector3.Cross(Vector3.up, f);
                K(0, n + f * 2.3f + side * .5f + Vector3.up * 1.2f, n + Vector3.up * 1.0f, 38);
                K(4.5f, n + f * 1.6f + side * .3f + Vector3.up * 1.15f, n + Vector3.up * 1.05f, 36);
                yield return null;
            }
            yield return ("T02", 0, 4.5f, Whisper);
            // ---- this time there are five vaults: each hall, a quick push in
            IEnumerator Hall(int w)
            {
                Kit(w, WingMinutes[w]);
                Tidy();
                hand = .05f;
                K(0, V(0, 7.5f, 27), V(0, 1.5f, -30), 62);
                K(2.5f, V(0, 6.5f, 20), V(0, 1.5f, -34), 58);
                yield return null;
            }
            for (int w = 0; w < 5; w++)
            {
                int ww = w;
                yield return ("T03_" + (w + 1), w, 2.5f, () => Hall(ww));
            }

            // ---- Act 2, the drop: paws and the money cannon
            IEnumerator Paws(float minutes, int slot, bool alt, params (float, float, float)[] look)
            {
                Kit(0, minutes);
                Eyes(On(0, -22), look);
                clock = -1.4f;
                yield return null;
                In.bSlot = slot;
                yield return W(.6f);
                In.bFire = !alt;
                In.bAlt = alt;
            }
            yield return ("T04", 0, 8, () => Paws(40, 0, false, (-2, 10, 24), (3, -10, 30), (6, 8, 28), (9, -6, 26)));
            IEnumerator Cannon()
            {
                Kit(2, WingMinutes[2] + 15); // the cannon comes late in the third wing
                Tidy();
                Eyes(On(1, -33), (-2, -14, 26), (1, -4, 22), (3.5f, 8, 20), (6, 16, 24));
                clock = -1.6f;
                yield return null;
                In.bSlot = 4;
                yield return W(.6f);
                In.bFire = true;
                float barrageAt = clock + .9f;
                for (;;) // the first shots set off a story beat, which would take the trigger away
                {
                    In.bAlt = clock > barrageAt && clock < barrageAt + .1f; // BARRAGE: full auto
                    if (In.Blocked)
                    {
                        Director.I.StopAllCoroutines();
                        Ui.I.StopAllCoroutines();
                        Ui.I.EndDialogue();
                        Director.I.Busy = false;
                        In.Scene = false;
                        if (Ui.I.screen != null) Ui.I.Open(null);
                        Ui.HudHidden = true;
                    }
                    yield return null;
                }
            }
            yield return ("T05", 2, 6, Cannon);

            // ---- wheels: the Harvester ploughs into the money
            IEnumerator Plough()
            {
                Kit(1, WingMinutes[1]);
                Tidy();
                var d = Dozer.I;
                Player.I.enabled = true;
                d.Mount();
                d.transform.position = On(-6, -22);
                d.yaw = 15;
                Player.I.yaw = 15;
                clock = -1.2f;
                yield return null;
                In.bMove = new Vector2(.15f, 1);
                Free();
                var at = d.transform.position;
                follow = () =>
                {
                    var t = d.transform;
                    at = Vector3.Lerp(at, t.position, 1 - Mathf.Exp(-6 * Time.deltaTime));
                    var swing = Quaternion.Euler(0, t.eulerAngles.y + 150 - clock * 9, 0);
                    return (at + swing * V(0, 0, 6.5f) + Vector3.up * 2.4f, at + Vector3.up * .9f, 50);
                };
                for (;;)
                {
                    In.bMove = new Vector2(Mathf.Sin(clock * .7f) * .35f, 1);
                    yield return null;
                }
            }
            yield return ("T06", 1, 8, Plough);
            // Penny: I built you a bulldozer
            IEnumerator Penny()
            {
                Kit(1, WingMinutes[1]);
                Speaks("penny", "04");
                hand = .03f;
                aperture = 4;
                var p = Cast.I.penny;
                var f = p.forward;
                var side = Vector3.Cross(Vector3.up, f);
                K(0, p.position + f * 2.1f - side * .45f + Vector3.up * .95f, p.position + Vector3.up * .78f, 36);
                K(5, p.position + f * 1.6f - side * .25f + Vector3.up * .9f, p.position + Vector3.up * .8f, 34);
                yield return null;
            }
            yield return ("T07", 1, 5, Penny);

            // ---- the claw
            IEnumerator Grab()
            {
                Kit(2, WingMinutes[2]);
                Tidy();
                hand = .06f;
                var target = On(4, -6);
                K(0, target + V(-4.5f, 3.2f, -5.5f), target + V(0, 2.2f, 0), 50);
                clock = -.2f;
                yield return null;
                ClawRig.I.Order(target, true);
                yield return null;
                var head = ClawRig.I.Head;
                if (head)
                {
                    // chase the grabber down to the money and back up, a few metres off and never inside the pile
                    var p = head.position;
                    follow = () =>
                    {
                        p = Vector3.Lerp(p, head.position, 1 - Mathf.Exp(-3 * Time.deltaTime));
                        var c = p + Quaternion.Euler(0, 215 + clock * 5, 0) * V(0, 0, 4.2f) + Vector3.up * .6f;
                        c.y = Mathf.Max(c.y, Pile.I.HeightAt(c.x, c.z) + 1.4f);
                        return (c, p + Vector3.down * .4f, 50);
                    };
                }
                yield return W(3.6f);
                ClawRig.I.Order(On(-5, -2), true);
            }
            yield return ("T08", 2, 8, Grab);

            // ---- the crew and their belts
            IEnumerator Crew()
            {
                Kit(3, WingMinutes[3]);
                hand = .06f;
                clock = -6; // let them walk out and start digging
                yield return W(.1f);
                var rc = CrewWorks.I.GetComponentsInChildren<Raccoon>().FirstOrDefault();
                var at = rc ? rc.transform.position : On(0, -24);
                if (rc)
                {
                    var t = rc.transform;
                    var p = t.position;
                    follow = () =>
                    {
                        p = Vector3.Lerp(p, t.position, 1 - Mathf.Exp(-4 * Time.deltaTime));
                        var swing = Quaternion.Euler(0, 200 + clock * 4, 0);
                        var c = p + swing * V(0, 0, 2.8f) + Vector3.up * 1.3f;
                        c.y = Mathf.Max(c.y, Pile.I.HeightAt(c.x, c.z) + 1.1f); // they dig down; the camera stays up
                        return (c, p + Vector3.up * .45f, 40);
                    };
                }
                else
                {
                    K(0, at + V(-2, 1.4f, -2.6f), at + V(0, .5f, 0), 40);
                    K(8, at + V(-1.2f, 1.2f, -2.8f), at + V(.3f, .45f, 0), 38);
                }
                while (clock < 0) yield return null;
            }
            yield return ("T09", 3, 8, Crew);
            IEnumerator Belts()
            {
                Kit(3, 240); // the belts come late in the fourth wing
                Tidy();
                hand = .05f;
                clock = -4;
                yield return W(.1f);
                var strip = CrewWorks.I.GetComponentsInChildren<Transform>().FirstOrDefault(x => x.name.Contains("Belt"));
                var at = strip ? strip.position : V(0, 0, -30);
                K(0, at + V(5, 3, 2), at + V(0, .3f, 3), 50);
                K(8, at + V(3, 2.4f, -1), at + V(0, .3f, -2), 46);
                while (clock < 0) yield return null;
            }
            yield return ("T10", 3, 8, Belts);

            // ---- GUS IS STILL HUNGRY: GUSZILLA, closer with every word
            IEnumerator Hungry()
            {
                Kit(4, WingMinutes[4]);
                Speaks("gus", "06");
                Game.I.hand.count = 900000;
                Player.I.transform.position = V(0, 0, -38);
                var m = mouth().position;
                void Look(float t, Vector3 from, float fov, float roll)
                {
                    keys.Clear();
                    K(t, from, m, fov, roll);
                    K(t + 1.4f, Vector3.Lerp(from, m, .07f), m, fov, roll * .6f);
                    shake = .7f;
                }
                Look(0, m + V(1.4f, -1, 7), 52, 0);
                // each cut lands just before a word of the take: GUS .18, IS 1.29, STILL 2.04, HUNGRY 3.17
                while (clock < 1.2f) yield return null;
                Look(1.2f, m + V(-1.8f, -.6f, 5.6f), 50, -5);
                while (clock < 1.95f) yield return null;
                Look(1.95f, m + V(.6f, .2f, 4.4f), 52, 4);
                while (clock < 3.08f) yield return null;
                Look(3.08f, m + V(0, .1f, 3.4f), 56, 0);
                for (int i = 0; i < 6; i++)
                {
                    shake = .8f;
                    yield return W(.2f);
                }
            }
            yield return ("T11", 4, 4.2f, Hungry);
            IEnumerator Feast()
            {
                Kit(4, WingMinutes[4]);
                Tidy();
                Shredder.I.Feeding(true);
                stage.StartCoroutine(Every(.04f, () =>
                {
                    Shredder.I.Chew(40000, Random.value < .3f, Random.value < .25f);
                    Fly.Send(mouth().position + V(Random.Range(-2.5f, 2.5f), 2.5f, 8), .5f, mouth(), Vector3.zero, 22, 0,
                             Random.value < .35f, .6f, 1.1f, 1, 1);
                }));
                var m = mouth().position;
                K(0, m + V(-3, .5f, 8), m + V(0, .4f, 0), 54);
                K(8, m + V(2.5f, 1.4f, 9.5f), m + V(0, .6f, 0), 58, 3);
                yield return null;
                shake = .6f;
            }
            yield return ("T12", 4, 8, Feast);

            // ---- Act 3, the hush: AUDIT is counting, Dime plays dead
            IEnumerator Audit()
            {
                Kit(4, WingMinutes[4]);
                Tidy();
                var boss = typeof(Heat).GetMethod("Boss", BindingFlags.Instance | BindingFlags.NonPublic);
                Heat.I.StartCoroutine((IEnumerator)boss.Invoke(Heat.I, null));
                yield return null;
                Ui.I.StopAllCoroutines();
                Ui.I.EndDialogue();
                Ui.HudHidden = true;
                hand = .04f;
                aperture = 2;
                var a = V(0, VaultLayout.CeilingY - 4.6f, 0);
                K(0, On(0, -12, 1.6f), a, 40);
                K(4, On(0, -9, 1.9f), a, 34);
            }
            yield return ("T13", 4, 4, Audit);
            IEnumerator Dime()
            {
                Kit(0, 0);
                Speaks("dime", "08");
                hand = .03f;
                aperture = 4;
                var p = Cast.I.dime;
                var f = p.forward;
                var side = Vector3.Cross(Vector3.up, f);
                K(0, p.position + f * 2.2f + side * .4f + Vector3.up * .95f, p.position + Vector3.up * .75f, 36);
                K(4.5f, p.position + f * 1.7f + side * .2f + Vector3.up * .9f, p.position + Vector3.up * .75f, 34);
                yield return null;
            }
            yield return ("T14", 0, 4.5f, Dime);
            // ---- three point six trillion bundles: up and over the Reserve
            IEnumerator Crane()
            {
                Kit(4, WingMinutes[4]);
                Tidy();
                hand = .05f;
                K(0, On(0, -26, 1), V(0, 3, 10), 50);
                K(5, V(0, 16, -30), V(0, -2, 6), 66);
                yield return null;
            }
            yield return ("T15", 4, 5, Crane);

            // ---- Act 4: the final drop, and the title over GUSZILLA in the Reserve
            IEnumerator Gold()
            {
                Kit(4, WingMinutes[4]);
                Pile.I.allGold = true;
                Eyes(On(0, -20), (0, 10, 14), (2, -8, 22), (4, 6, 18));
                clock = -1.2f;
                yield return null;
                In.bSlot = 3;
                yield return W(.6f);
                In.bFire = true;
            }
            yield return ("T16", 4, 4, Gold);
            IEnumerator Final()
            {
                Kit(4, WingMinutes[4]);
                Tidy();
                Shredder.I.Feeding(true);
                stage.StartCoroutine(Every(.07f, () =>
                {
                    Shredder.I.Chew(20000, Random.value < .3f);
                    Fly.Send(mouth().position + V(Random.Range(-3f, 3f), 3, 9), .5f, mouth(), Vector3.zero, 18, 0,
                             Random.value < .3f, .6f, 1.1f, 1, 1);
                }));
                hand = .04f;
                var m = mouth().position;
                K(0, V(0, 2.2f, -33), m + V(0, .8f, 0), 52);
                K(14.5f, V(0, 3.8f, -25), m + V(0, 1.5f, 0), 60); // runs under the title to 71.5
                yield return null;
            }
            yield return ("T17", 4, 14.5f, Final);

            // ---- the site: one quiet loop per wing, and the frame behind "Play now"
            IEnumerator Play()
            {
                Kit(0, 12);
                yield return null; // what Kit unlocked is announced on the next frame, while the HUD is still hidden
                // so those toasts and banners wait in the queue, and the vault's name card stays up once Enter has
                // stopped the director: none of them belong in a picture of play
                Ui.I.Hush();
                Ui.I.Caption(null, null);
                hud = true;
                Ui.HudHidden = false;
                Eyes(On(0, -26), (0, 6, 20), (4, -4, 24));
                clock = -2;
                yield return null;
                In.bSlot = 0;
                yield return W(.6f);
                In.bFire = true;
            }
            yield return ("P1", 0, 2, Play);

            // ---- the site's wing loops: close enough to see who is doing the work, and nothing flies past the lens
            Bounds Size(Transform t)
            {
                var rs = t.GetComponentsInChildren<Renderer>().Where(r => r.enabled && r.gameObject.activeInHierarchy).ToArray();
                var b = rs.Length > 0 ? rs[0].bounds : new Bounds(t.position, Vector3.one * 3);
                foreach (var r in rs) b.Encapsulate(r.bounds);
                return b;
            }
            Vector3 Above(Vector3 c, float clear)
            {
                if (Pile.InBounds(c.x, c.z)) c.y = Mathf.Max(c.y, Pile.I.HeightAt(c.x, c.z) + clear);
                return c;
            }
            // Gus eating: the money comes in over his shoulder, from the side away from the camera
            IEnumerator Feed(int w, float side, float near, float far, float lift, float fov)
            {
                Kit(w, WingMinutes[w]);
                Tidy();
                Shredder.I.Feeding(true);
                var m = mouth().position;
                var b = Size(Shredder.I.model ? Shredder.I.model : Shredder.I.transform);
                float h = Mathf.Max(b.size.y, 1.5f);
                stage.StartCoroutine(Every(.04f, () =>
                {
                    Shredder.I.Chew(20000, Random.value < .25f, Random.value < .15f);
                    var from = m + V(-side * Random.Range(.2f, 1.3f) * h, Random.Range(0, .3f) * h, Random.Range(.8f, 1.5f) * h);
                    Fly.Send(Above(from, .2f), .25f * h, mouth(), Vector3.zero, 4, 0, Random.value < .3f, 1.1f, .5f * h, 1.3f, .9f);
                }));
                hand = .04f;
                var at = V(b.center.x, Mathf.Lerp(b.min.y, b.max.y, .52f), b.center.z);
                K(0, Above(at + V(side * far * h * .55f, lift * h, far * h), 1), at, fov);
                K(8, Above(at + V(side * near * h * .4f, lift * h * .8f, near * h), 1), at, fov - 2);
                yield return null;
                shake = .2f;
            }
            yield return ("S1", 0, 8, () => Feed(0, -1, 1.9f, 2.4f, .22f, 44));
            yield return ("S5", 4, 8, () => Feed(4, -1, 1.55f, 1.85f, .08f, 50));

            // the Harvester, seen from ahead as it ploughs toward Gus
            IEnumerator Harvest()
            {
                Kit(1, WingMinutes[1]);
                Tidy();
                var d = Dozer.I;
                Player.I.enabled = true;
                d.Mount();
                d.transform.position = On(-3, 6);
                d.yaw = 186;
                Player.I.yaw = 186;
                clock = -1.5f;
                yield return null;
                In.bMove = new Vector2(.1f, 1);
                Free();
                var at = d.transform.position;
                follow = () =>
                {
                    var t = d.transform;
                    at = Vector3.Lerp(at, t.position, 1 - Mathf.Exp(-5 * Time.deltaTime));
                    var swing = Quaternion.Euler(0, t.eulerAngles.y + 38 - clock * 5, 0);
                    var c = Above(at + swing * V(0, 0, 6.2f) + Vector3.up * 1.5f, 1.2f);
                    return (c, at + Vector3.up * .8f + t.forward * -1.2f, 46);
                };
                for (;;)
                {
                    In.bMove = new Vector2(Mathf.Sin(clock * .5f) * .25f, 1);
                    yield return null;
                }
            }
            yield return ("S2", 1, 8, Harvest);

            // the Claw, close: down into the money and up again with a fistful
            IEnumerator Claw()
            {
                Kit(2, WingMinutes[2]);
                Tidy();
                var target = On(-4, 4);
                Time.timeScale = .3f; // slow motion, so the grab stays on screen for the whole loop
                clock = -3.95f;
                yield return null;
                ClawRig.I.Order(target, true);
                yield return null;
                var head = ClawRig.I.Head;
                var p = head ? head.position : target;
                bool grabbed = false;
                float cap = 2.2f;
                follow = () =>
                {
                    if (head) p = Vector3.Lerp(p, head.position, 1 - Mathf.Exp(-3 * Time.deltaTime));
                    float ground = Pile.InBounds(p.x, p.z) ? Pile.I.HeightAt(p.x, p.z) : target.y;
                    if (p.y < ground + 1.2f) grabbed = true; // on the way up, the camera tilts up with the catch
                    cap = Mathf.Lerp(cap, grabbed ? 6 : 2.2f, 1 - Mathf.Exp(-4 * Time.deltaTime));
                    var look = V(p.x, Mathf.Min(p.y - .5f, ground + cap), p.z);
                    var c = V(p.x, ground, p.z) + Quaternion.Euler(0, 196 + clock * 3, 0) * V(0, 0, 5.6f) + Vector3.up * 2.4f;
                    return (Above(c, 1.8f), look, 46);
                };
                yield return W(5.4f);
                ClawRig.I.Order(On(-5, -2), true);
            }
            yield return ("S3", 2, 1.75f, Claw);

            // the crew at work, from in front of the one in charge of the shot
            IEnumerator Diggers()
            {
                Kit(3, 240);
                Tidy();
                hand = .05f;
                clock = -7;
                yield return W(.1f);
                var rc = CrewWorks.I.GetComponentsInChildren<Raccoon>().OrderBy(r => Mathf.Abs(r.transform.position.x)).FirstOrDefault();
                if (!rc) yield break;
                var t = rc.transform;
                var p = t.position;
                var face = t.forward;
                follow = () =>
                {
                    p = Vector3.Lerp(p, t.position, 1 - Mathf.Exp(-2.5f * Time.deltaTime));
                    face = Vector3.Slerp(face, t.forward, 1 - Mathf.Exp(-.6f * Time.deltaTime));
                    var c = p + Quaternion.Euler(0, 32 - clock * 4, 0) * Vector3.ProjectOnPlane(face, Vector3.up).normalized * 3f;
                    return (Above(c + Vector3.up * 2.4f, 2.2f), p + Vector3.up * .6f, 40);
                };
                while (clock < 0) yield return null;
            }
            yield return ("S4", 3, 8, Diggers);
        }
    }
}
