using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace LT
{
    /// The heads-up display, dialogue and everything that pops up while playing. Menus live in Menus.cs.
    [DefaultExecutionOrder(90)]
    public partial class Ui : MonoBehaviour
    {
        public static Ui I;
        public static bool HudHidden;
        public UIDocument doc;
        public VisualElement Hud => hud;

        /// Parts of the display that can be tapped on a touchscreen.
        public struct Tap
        {
            public VisualElement e;
            public string id;
            public int slot;
        }
        public readonly List<Tap> Taps = new List<Tap>();

        class Slot
        {
            public VisualElement e, cd, icon, sig;
            public Label cdt;
        }
        class Carry
        {
            public VisualElement box, f;
            public Label t;
            public double n = double.NaN, cap; // what the label shows, so it is only rewritten when that changes
        }
        class Row
        {
            public VisualElement e, f;
            public Label a, b;
            public int seen, secs = int.MaxValue;
            public double ka = double.NaN;
        }
        class Pop
        {
            public Label l;
            public Vector3 w;
            public float t;
        }

        VisualElement root, hud, view, left, right, boosts, slots, banner, toasts, tip, talk, flash, taskBox, taskIc, pops, arc,
            arcP, cross, promptBox, flowBox, fuelBox, sigBox, keys, tipFace, talkFace, lvlBox;
        Label tipN, count, clock, cash, lvl, payLine, taskK, taskT, taskN, banB, banS, tipT, talkT, talkN, talkGo, promptT,
            pointsB, buysB, sigT, flowT;
        VisualElement xpF, taskF, vaultF, flowF, fuelF, comboBox, comboF;
        Label comboT;
        readonly Slot[] sl = new Slot[Tools.Slots];
        Carry handC, bagC, hopC;
        VisualElement jobBox, jobF, heatBox, heatF;
        Label jobT, jobN, heatT;
        void JobTick()
        {
            var c = Contracts.I;
            var j = c ? c.active : null;
            jobBox.On("out", j == null);
            if (j != null)
            {
                jobT.Set(j.text);
                int js = Mathf.CeilToInt(j.left);
                if (js != jobS)
                {
                    jobS = js;
                    jobN.Set(js + "s");
                }
                jobF.Frac((float)c.Progress(j));
            }
            var h = Heat.I;
            bool on = h && h.active;
            heatBox.On("out", !on);
            if (!on) return;
            if (h.boss)
            {
                double f = Math.Max(0, h.bossHp / Math.Max(1, h.bossMax));
                if (f != heatHp)
                {
                    heatHp = f;
                    heatS = int.MinValue;
                    heatT.Set("A.U.D.I.T.  " + Num.Pct(f));
                }
                heatF.Frac((float)(h.bossHp / Math.Max(1, h.bossMax)));
                heatBox.On("spot", h.spotted > .3f);
            }
            else
            {
                int k = Mathf.CeilToInt(h.left) * 2 + (h.spotted > .05f ? 1 : 0);
                if (k != heatS)
                {
                    heatS = k;
                    heatHp = double.NaN;
                    heatT.Set((h.spotted > .05f ? "SPOTTED  " : "SWEEP  ") + Mathf.CeilToInt(h.left) + "s");
                }
                heatF.Frac(h.spotted);
                heatBox.On("spot", h.spotted > .3f);
            }
        }
        readonly Dictionary<string, Row> rows = new Dictionary<string, Row>();
        readonly List<Label> tokens = new List<Label>();
        readonly Queue<Action> toastQ = new Queue<Action>();
        readonly List<Pop> popL = new List<Pop>();
        int toastLive;
        double shownCash, payAcc;
        float popT, bannerT, tipLeft, tipType, payT, payLineT;
        bool payCrit, payLuck, dirty = true;
        Vector3 payAt;
        string tipFull = "", promptRaw, taskRaw;
        (string t, float s, string who) tipWait;
        // what each label was last built from: the text is only made again when that changes
        int lvlK = -1, clockK = -1, comboK = -1, jobS = int.MinValue, heatS = int.MinValue, tipShown = -1;
        long countK = -1;
        double cashK = double.NaN, flowK = double.NaN, heatHp = double.NaN, taskV = double.NaN;
        TaskDef taskFor;
        bool taskDone;

        void Awake()
        {
            I = this;
            root = doc.rootVisualElement;
            root.styleSheets.Add(Resources.Load<StyleSheet>("UI/Main"));
            root.Cls("root");
            root.pickingMode = PickingMode.Ignore;
            BuildHud();
            BuildMenus();
            Game.Toast += OnToast;
            Game.Banner += OnBanner;
            Game.Paid += OnPaid;
            Game.LevelUp += OnLevel;
            Game.Unlocked += OnAch;
            Game.Changed += OnChanged;
            Game.Tip += OnTip;
            Director.OnFlash += OnFlash;
            In.Changed += OnDevice;
            In.Unplugged += OnUnplugged;
            OnDevice();
        }
        void OnDestroy()
        {
            Game.Toast -= OnToast;
            Game.Banner -= OnBanner;
            Game.Paid -= OnPaid;
            Game.LevelUp -= OnLevel;
            Game.Unlocked -= OnAch;
            Game.Changed -= OnChanged;
            Game.Tip -= OnTip;
            Director.OnFlash -= OnFlash;
            In.Changed -= OnDevice;
            In.Unplugged -= OnUnplugged;
        }
        void OnChanged()
        {
            dirty = true;
            screenDirty = true;
        }

        // ---------------- fitting the screen ----------------
        Vector4 fitted;
        float insetL, insetR;
        /// Everything is drawn for 1920x1080 and grows to fit. Phones get bigger text and buttons, and keep clear of the notch.
        /// Runs once the HUD is built (OnDevice), so the notch insets reach it.
        void Fit()
        {
            var ps = doc.panelSettings;
            var rt = ps.targetTexture;
            float w = rt ? rt.width : Screen.width, h = rt ? rt.height : Screen.height;
            bool phone = In.Device == Device.Touch && (Small ?? (Screen.dpi > 0 && Mathf.Min(w, h) / Screen.dpi < 4.6f));
            float k = Mathf.Clamp(TestScale ?? Settings.Ui, .8f, 1.3f) * (phone ? 1.34f : 1);
            var safe = rt ? new Rect(0, 0, w, h) : Screen.safeArea;
            var now = new Vector4(w, h, k, safe.x + safe.width * 7);
            if (now == fitted) return;
            fitted = now;
            ps.screenMatchMode = PanelScreenMatchMode.Expand;
            ps.referenceResolution = new Vector2Int(Mathf.RoundToInt(1920 / k), Mathf.RoundToInt(1080 / k));
            float s = Mathf.Max(1920 / k / w, 1080 / k / h);
            root.style.paddingLeft = root.style.paddingRight = 0;
            insetL = safe.x * s;
            insetR = (w - safe.xMax) * s;
            hud.style.left = insetL;
            hud.style.right = insetR;
            // the shades, the payouts and the crosshair belong to the picture, so they still span the whole screen
            view.style.left = -insetL;
            view.style.right = -insetR;
            root.On("compact", h * s < 900);
            root.On("tall", h > w);
            root.On("narrow", safe.width * s < 1650); // the Duo's screens, small windows, split-screen iPads and notched phones
            Inset();
        }
        /// Lets screenshots pretend to be a phone.
        public static bool? Small;
        /// Lets tests try a menu size without changing the player's settings.
        public static float? TestScale;

        void OnDevice()
        {
            if (hud == null) return;
            bool t = In.Device == Device.Touch;
            root.On("touch", t);
            root.On("pad", In.Device == Device.Pad);
            root.On("keysmouse", In.Device == Device.Keys);
            if (t)
            {
                left.Add(tip); // under the boosts, not over them
                right.Insert(1, keys);
            }
            else
            {
                hud.Add(tip);
                hud.Add(keys);
            }
            foreach (var l in tokens) l.Set(In.Say((string)l.userData));
            promptRaw = taskRaw = null;
            dirty = true;
            Fit();
            if (screen == "shop" || screen == "knacks" || screen == "settings" || screen == "pause") Open(screen);
        }
        void OnUnplugged()
        {
            if (Game.I && Game.I.playing && screen == null && !Director.I.Busy)
            {
                Open("pause");
                Game.Notify("game-controller", "CONTROLLER UNPLUGGED", "Plug it back in, or carry on with keyboard and mouse.");
            }
        }
        void OnApplicationFocus(bool on)
        {
            if (!on && !In.Bot && !Application.isEditor && !Album.On && Game.I && Game.I.playing && screen == null &&
                !Director.I.Busy)
                Open("pause");
        }

        /// A label whose [NAMES] turn into pictures of the right buttons, and follow the player when they change controller.
        Label Token(VisualElement p, string t, string c)
        {
            var l = p.L(In.Say(t), c);
            l.userData = t;
            tokens.Add(l);
            return l;
        }

        static readonly string[] SlotIcon = { "hand", "pail", "shovel", "vacuum", "wind", "hand-grabbing", "megaphone" };
        void BuildHud()
        {
            hud = root.E("fill hud");
            view = hud.E("fill");
            view.E("topshade");
            view.E("footshade");
            pops = view.E("fill");
            cross = view.E("cross");

            var top = hud.E("top");
            var plate = top.E("plate");
            plate.Ic("money");
            var cg = plate.E("cg");
            cg.L("BUNDLES LEFT", "tiny h");
            count = cg.L("1,000,000,000", "count h");
            vaultF = cg.Bar("vault").f;
            var ck = plate.E("clockbox");
            ck.L("TIME", "tiny h");
            clock = ck.L("0:00", "clock h");

            right = hud.E("right");
            var w = right.E("wallet");
            cash = w.L("$0", "cash h");
            var r = w.E("row");
            lvlBox = r.E("lvl");
            lvl = lvlBox.L("1", "h");
            xpF = r.Bar("xp").f;
            payLine = right.L("", "payline h");
            toasts = right.E("toasts");

            left = hud.E("left");
            taskBox = left.E("task out");
            taskIc = taskBox.E("disc").Ic("target");
            var tg = taskBox.E("grow shrink");
            taskK = tg.L("NEXT JOB", "tiny h");
            var tr = tg.E("row");
            taskT = tr.L("", "t h grow pic");
            taskN = tr.L("", "n h");
            taskF = tg.Bar().f;
            jobBox = left.E("task job out");
            jobBox.E("disc").Ic("note-pencil");
            var jg = jobBox.E("grow shrink");
            jg.L("JOB", "tiny h");
            var jr = jg.E("row");
            jobT = jr.L("", "t h grow");
            jobN = jr.L("", "n h");
            jobF = jg.Bar().f;
            heatBox = hud.E("heat out");
            heatT = heatBox.L("", "h");
            heatF = heatBox.Bar().f;
            boosts = left.E("boosts");

            var tray = hud.E("tray");
            sigBox = tray.E("move");
            sigT = sigBox.L("", "h pic");
            slots = tray.E("slots");
            for (int i = 0; i < Tools.Slots; i++)
            {
                var s = sl[i] = new Slot { e = slots.E("slot") };
                s.cd = s.e.E("cd");
                s.icon = s.e.Ic(SlotIcon[i]);
                s.cdt = s.e.L("", "cdt h");
                s.sig = s.e.E("dot");
                s.e.L((i + 1).ToString(), "num h");
                Taps.Add(new Tap { e = s.e, slot = i });
            }

            var mid = hud.E("mid");
            flowBox = mid.E("flow");
            flowT = flowBox.L("FLOW", "h");
            flowF = flowBox.Bar().f;
            fuelBox = mid.E("flow fuel");
            fuelBox.L("FUEL", "h");
            fuelF = fuelBox.Bar().f;
            comboBox = mid.E("flow combo");
            comboT = comboBox.L("FRENZY", "h");
            comboF = comboBox.Bar().f;
            Carry C(string ic)
            {
                var c = new Carry { box = mid.E("carry") };
                c.box.Ic(ic);
                var g = c.box.E("grow");
                c.t = g.L("", "ct h");
                c.f = g.Bar().f;
                return c;
            }
            bagC = C("bag");
            handC = C("hand");
            hopC = C("package");

            keys = hud.E("keys");
            Label Hint(string id, string tok, string t, string ic, string badge)
            {
                var h = keys.E("hint h-" + id);
                h.Ic(ic, "ti");
                Token(h, tok, "pic");
                h.L(t, "h tx");
                Taps.Add(new Tap { e = h, id = id, slot = -1 });
                return badge == null ? null : h.L("", "badge " + badge);
            }
            buysB = Hint("shop", "[SHOP]", "Upgrades", "shopping-bag", "m");
            pointsB = Hint("knacks", "[KNACKS]", "Knacks", "sparkle", "");
            Hint("ledger", "[LEDGER]", "Ledger", "book-open", null);
            Hint("pause", "[PAUSE]", "Pause", "pause", null);

            promptBox = hud.E("prompt");
            promptT = promptBox.E("pill").L("", "h pic");
            arc = hud.E("arc");
            arc.E("y");
            arc.E("g");
            arcP = arc.E("p");

            banner = hud.E("banner out");
            banB = banner.L("", "b h");
            banS = banner.L("", "s h");

            tip = hud.E("tip out");
            tipFace = tip.E("face").E("im");
            tipFace.style.backgroundImage = Resources.Load<Texture2D>("Portraits/nickel_talk");
            var bb = tip.E("bubble");
            tipN = bb.L("NICKEL", "n h");
            tipT = bb.L("", "tx");

            talk = root.E("talk out");
            talkFace = talk.E("im");
            var tb = talk.E("tb");
            talkN = tb.L("NICKEL", "n h");
            talkT = tb.L("", "tx");
            talkGo = Token(tb, "[NEXT]", "go pic");
            flash = root.E("sweep");
        }

        // ---------------- money and messages ----------------
        void OnPaid(double v, bool crit, bool lucky, Vector3 at)
        {
            payAcc += v;
            payCrit |= crit;
            payLuck |= lucky;
            payAt = at;
            if (payT <= 0) payT = .14f;
        }
        void FlushPay()
        {
            popT = .09f;
            cash.AddToClassList("pop");
            if (payCrit || payLuck)
            {
                PayLine((payLuck ? "LUCKY!  +" : "CRITICAL!  +") + Num.Money(payAcc), payLuck ? "luck" : "crit");
                Sfx.Play(payLuck ? "lucky" : "crit", .7f);
            }
            if (popL.Count < 12)
            {
                var l = pops.L("+" + Num.Money(payAcc), "floating-payout h" + (payLuck ? " luck" : payCrit ? " crit" : ""));
                popL.Add(new Pop { l = l, w = payAt + new Vector3(UnityEngine.Random.Range(-1.1f, 1.1f),
                                                                  UnityEngine.Random.Range(.3f, .9f), .6f) });
            }
            Sfx.Play("cash", .42f, .08f);
            payAcc = 0;
            payCrit = payLuck = false;
        }
        void PayLine(string t, string c)
        {
            payLine.Set(t);
            payLine.On("crit", c == "crit");
            payLine.On("luck", c == "luck");
            payLine.On("up", c == "up");
            payLine.AddToClassList("on");
            payLineT = 2;
        }
        void OnLevel(int n)
        {
            int p = n * GameState.PointsFor(Game.I.S.level);
            PayLine($"LEVEL {Game.I.S.level}!  +{p} knack point{(p == 1 ? "" : "s")}", "up");
            lvlBox.AddToClassList("pop");
            lvlBox.schedule.Execute(() => lvlBox.RemoveFromClassList("pop")).StartingIn(220);
        }
        void OnToast(string ic, string t, string d) => Toast(ic, t, d, "");
        void OnAch(Achievement a) => Toast("trophy", a.name, a.desc, "medal");
        void Toast(string ic, string t, string d, string c)
        {
            void Go()
            {
                toastLive++;
                var e = toasts.E("toast out " + c);
                e.Ic(ic);
                var g = e.E("grow shrink");
                g.L(t, "t h");
                g.L(In.Say(d), "d");
                e.schedule.Execute(() => e.RemoveFromClassList("out")).StartingIn(30);
                e.schedule.Execute(() => e.AddToClassList("out")).StartingIn(4800);
                e.schedule
                    .Execute(() =>
                             {
                                 e.RemoveFromHierarchy();
                                 toastLive--;
                                 if (toastQ.Count > 0 && HudUp) toastQ.Dequeue()();
                             })
                    .StartingIn(5150);
            }
            // while a menu hides the HUD, toasts wait their turn instead of expiring unseen
            if (toastLive < ToastRoom && HudUp)
                Go();
            else if (toastQ.Count < 8)
                toastQ.Enqueue(Go);
        }
        static int ToastRoom => In.Device == Device.Touch ? 2 : 3;
        // a menu opened this frame (CONTROLLER UNPLUGGED opens the pause box) only hides the HUD at the next Update
        bool HudUp => screen == null && !hud.ClassListContains("hide");
        void OnBanner(string t, string s)
        {
            banB.Set(t);
            banS.Set(s);
            banS.Show(!string.IsNullOrEmpty(s));
            banner.RemoveFromClassList("out");
            bannerT = 3;
        }
        /// For the film rig: drops the toasts and the banner that waited while the HUD was hidden, so a shot of play
        /// starts clean.
        public void Hush()
        {
            toastQ.Clear();
            banner.AddToClassList("out");
            bannerT = -2;
        }
        // a tip held back by a menu counts too, so the radio doesn't replace it before it is heard
        public bool TipShowing => tipLeft > 0 || tipWait.t != null;
        /// The name over a speech bubble.
        public static string Who(string who)
        {
            switch (who)
            {
                case "gus": return Game.I && Game.I.St[Stat.GusForm] >= 1 ? Content.GusName.ToUpperInvariant() : "GUS";
                case "penny": return "PENNY";
                case "dime": return "OLD DIME";
                case "hoyt": return "SHERIFF HOYT";
                case "audit": return "A.U.D.I.T.";
                case "tannoy": return Wing.Cur.sign.ToUpperInvariant();
                case "nickel": return "NICKEL";
            }
            foreach (var m in Content.Mates)
                if (m.id == who)
                    return m.name.ToUpperInvariant();
            return who.ToUpperInvariant();
        }
        /// A speaker's portrait, falling back to their talking face, then to an icon.
        public static Texture2D Face(string who, string face)
        {
            Texture2D t = null;
            if (face != null) t = Resources.Load<Texture2D>("Portraits/" + who + "_" + face);
            if (!t) t = Resources.Load<Texture2D>("Portraits/" + who + (who == "gus" ? "_hungry" : "_talk"));
            if (!t)
                t = X.Tex(who == "tannoy" ? "megaphone" : who == "hoyt" ? "siren" : who == "audit" ? "eye" : "paw-print");
            return t;
        }
        void OnTip(string t, float s, string who)
        {
            // said inside a menu: voice and bubble wait together until the player is back in play
            if (screen != null)
            {
                tipWait = (t, s, who);
                return;
            }
            tipFull = t;
            tipType = 0;
            tipShown = -1;
            tipN.Set(Who(who));
            tip.On("gus", who == "gus");
            tip.On("tannoy", who == "tannoy" || who == "hoyt" || who == "audit");
            tipFace.style.backgroundImage = Face(who, null);
            float v = Voice.Say(t, who);
            tipLeft = Mathf.Max(s, 2.2f + t.Length * .055f, v + .6f);
            tip.RemoveFromClassList("out");
            if (v <= 0 && who == "nickel") Sfx.Play("nickel", .5f, .12f);
        }
        Color flashC;
        float flashT, flashD;
        void OnFlash(Color c, float t)
        {
            flashC = c;
            flashT = flashD = t;
        }
        public void Fade(float a, Color c)
        {
            flashT = 0;
            flash.style.backgroundColor = c;
            flash.style.opacity = a;
        }

        // ---------------- conversations ----------------
        /// Full-width dialogue used for the intro and ending. A face is "smile" for Nickel or "gus_happy" for Gus.
        public IEnumerator Dialogue(params(string face, string text)[] lines)
        {
            In.Scene = true;
            talk.RemoveFromClassList("out");
            // a tip still up would sit under the speaker's portrait
            tipLeft = 0;
            tip.AddToClassList("out");
            foreach (var l in lines)
            {
                int us = l.face.IndexOf('_');
                string who = us < 0 ? "nickel" : l.face.Substring(0, us), face = us < 0 ? l.face : l.face.Substring(us + 1);
                talkN.Set(Who(who));
                talkFace.style.backgroundImage = Face(who, face);
                talkFace.AddToClassList("hop");
                float n = 0, v = Voice.Say(l.text, who), t = 0;
                int shown = -1;
                if (In.Bot) Bot.Log($"talk {who}: {l.text}");
                talkT.text = "";
                if (v <= 0) Sfx.Play("nickel", .6f, .12f);
                yield return null;
                talkFace.RemoveFromClassList("hop");
                while (true)
                {
                    if (screen != null)
                    {
                        yield return null;
                        continue;
                    } // paused over the top of a conversation
                    float p = n, dt = In.Bot ? Time.deltaTime : Time.unscaledDeltaTime; // a test run steps game time
                    t += dt;
                    n += dt * (v > 0 ? Mathf.Clamp(l.text.Length / v * 1.15f, 14, 60) : 46);
                    if (v <= 0 && (int)(p / 9) != (int)(n / 9) && n < l.text.Length) Sfx.Play("nickel", .35f, .2f);
                    int k = Mathf.Min((int)n, l.text.Length);
                    if (k != shown)
                    {
                        shown = k;
                        talkT.Set(l.text.Substring(0, k));
                    }
                    talkGo.On("ready", n >= l.text.Length);
                    if (In.Bot ? n > l.text.Length + 12 : In.Next)
                    {
                        if (n >= l.text.Length) break;
                        n = 9999;
                    }
                    yield return null;
                }
                Voice.Stop();
            }
            while (screen != null) yield return null;
            EndDialogue();
            In.Hush();
            yield return null;
        }
        public void EndDialogue()
        {
            talk.AddToClassList("out");
            In.Scene = false;
        }

        VisualElement cap, ttl;
        Label capA, capB, ttlT;
        public void Caption(string a, string b, bool counter = false)
        {
            if (cap == null)
            {
                cap = root.E("caption");
                capA = cap.L("", "ca h");
                capB = cap.L("", "cb h");
            }
            cap.Show(a != null);
            cap.On("cnt", counter);
            if (a != null)
            {
                capA.Set(a);
                capB.Set(b);
                cap.BringToFront(); // over a fade to black, which the controller hints bring forward
            }
        }
        public void Title(string a)
        {
            if (ttl == null)
            {
                ttl = root.E("fill endtitle");
                ttlT = ttl.L("", "h");
            }
            ttl.Show(a != null);
            if (a != null)
            {
                ttlT.Set(a);
                ttl.BringToFront();
            }
        }

        // ---------------- every frame ----------------
        void Update()
        {
            var g = Game.I;
            if (!g) return;
            float dt = Time.unscaledDeltaTime;
            if (Time.frameCount % 12 == 0) Fit();
            Menus();
            bool show = g.playing && !HudHidden && screen == null;
            if (hud.ClassListContains("hide") == show) hud.Show(show);
            if (show)
                while (toastQ.Count > 0 && toastLive < ToastRoom) toastQ.Dequeue()();
            if (show && !In.Scene && tipWait.t != null)
            {
                var w = tipWait;
                tipWait = default;
                OnTip(w.t, w.s, w.who);
            }
            if (flashT > 0)
            {
                flashT -= dt;
                flash.style.backgroundColor = new Color(flashC.r, flashC.g, flashC.b);
                flash.style.opacity = flashC.a * Mathf.Clamp01(flashT / flashD);
            }
            if (show) bannerT -= dt; // a banner raised behind a menu waits for the HUD
            if (bannerT < 0 && bannerT > -1)
            {
                banner.AddToClassList("out");
                bannerT = -2;
            }
            if (tipLeft > 0 && screen == null)
            {
                tipLeft -= dt;
                tipType += dt * 48;
                int n = Mathf.Min((int)tipType, tipFull.Length);
                if (n != tipShown)
                {
                    tipShown = n;
                    tipT.Set(tipFull.Substring(0, n));
                }
                if (tipLeft <= 0) tip.AddToClassList("out");
            }
            if (payT > 0)
            {
                payT -= dt;
                if (payT <= 0 && payAcc > 0) FlushPay();
            }
            if (popT > 0)
            {
                popT -= dt;
                if (popT <= 0) cash.RemoveFromClassList("pop");
            }
            if (payLineT > 0)
            {
                payLineT -= dt;
                if (payLineT <= 0) payLine.RemoveFromClassList("on");
            }
            if (!g.playing) return;

            var s = g.S;
            var t = Tools.I;
            shownCash =
                Math.Abs(shownCash - s.money) < 1 ? s.money : shownCash + (s.money - shownCash) * (1 - Math.Exp(-11 * dt));
            double c = shownCash < 100 ? Math.Round(shownCash) : shownCash;
            if (c != cashK)
            {
                cashK = c;
                cash.Set(Num.Money(c));
            }
            if (s.level != lvlK)
            {
                lvlK = s.level;
                lvl.Set(lvlK.ToString());
            }
            xpF.Frac((float)(s.xp / GameState.XpNeed(s.level)));
            // every digit counts down until thirteen of them would run into the clock; then the short form.
            // Ten to twelve digits are set a little smaller, so they keep inside the plate.
            long left = World.I.TotalLeft;
            if (left != countK)
            {
                countK = left;
                count.Set(left < 1_000_000_000_000L ? Num.Full(left) : Num.Short(left));
                count.On("long", left >= 1_000_000_000L && left < 1_000_000_000_000L);
            }
            vaultF.Frac(Story.Cleared);
            if ((int)s.played != clockK)
            {
                clockK = (int)s.played;
                clock.Set(Num.Time(s.played));
            }
            if (!show) return;
            Carries(g, t);
            Task();
            JobTick();
            Boosts(g);
            cross.On("hot", t.atGus || World.I.focus != null);
            string pr = In.Scene ? null : World.I.prompt;
            promptBox.Show(pr != null);
            if (pr != promptRaw)
            {
                promptRaw = pr;
                if (pr != null) promptT.Set((World.I.focus?.use != null ? In.Say("[USE] ") : "") + In.Say(pr));
            }
            arc.Show(t.charge > 0);
            if (t.charge > 0) arcP.style.left = Length.Percent(Mathf.PingPong(t.arc, 1) * 100);
            flowBox.On("on", g.flow > .03f);
            double fl = Math.Round(g.flow, 2);
            if (fl != flowK)
            {
                flowK = fl;
                flowT.Set("FLOW  +" + Num.Pct(fl));
            }
            flowF.Frac(g.flow / g.St.F(Stat.FlowMax));
            fuelBox.Show(g.St.Has(Stat.UJet) && Player.I.fuel < .995f);
            fuelF.Frac(Player.I.fuel);
            bool frenzy = Combo.Value > .01f;
            comboBox.Show(frenzy);
            if (frenzy)
            {
                int ck = Mathf.RoundToInt(Combo.Value * 100);
                if (ck != comboK)
                {
                    comboK = ck;
                    comboT.Set($"FRENZY  x{1 + ck / 100f:0.00}");
                }
                comboF.Frac(Combo.Frac);
                comboBox.On("on", Combo.Frac > .95f);
            }
            if (Time.frameCount % 5 == 0 || dirty) SlotsTick(t);
            if (dirty || Time.frameCount % 30 == 0)
            {
                dirty = false;
                int can = 0;
                foreach (var u in Content.Upgrades)
                    if (s.CanBuy(u)) can++;
                buysB.Show(can > 0);
                buysB.Set(can.ToString());
                pointsB.Show(s.points > 0);
                pointsB.Set(s.points.ToString());
            }
        }
        void SlotsTick(Tools t)
        {
            bool drive = Dozer.Driving;
            slots.Show(!drive);
            for (int i = 0; i < Tools.Slots; i++)
            {
                var s = sl[i];
                int q = Tools.SigOf(i);
                bool own = t.Owned(i), sig = t.SigOwned(q);
                s.e.Show(i < 4 || own);
                s.e.On("on", t.slot == i);
                s.e.On("cool", t.cd[q] > 0);
                s.e.On("locked", !own);
                s.icon.SetIcon(own ? SlotIcon[i] : "lock-simple");
                s.sig.Show(own && sig && t.slot != i);
                s.sig.On("wait", t.cd[q] > 0);
                s.cd.style.height = Length.Percent(t.CdFrac(q) * 100);
                s.cdt.Set(t.cd[q] > 0 ? Mathf.CeilToInt(t.cd[q]).ToString() : "");
            }
            int k = drive ? 8 : Tools.SigOf(t.slot);
            bool has = t.SigOwned(k);
            sigBox.On("on", has);
            if (!has) return;
            bool wait = t.cd[k] > 0, over = k == 3 && t.over > 0;
            sigBox.On("wait", wait);
            sigT.Set(wait                        ? $"{Tools.SigName[k]}  {Mathf.CeilToInt(t.cd[k])}s"
                     : over                      ? $"OVERLOAD  {Mathf.CeilToInt(t.over)}s"
                     : In.Device == Device.Touch ? Tools.SigName[k]
                                                 : In.Say("[SIG] " + Tools.SigName[k]));
        }
        void Carries(Game g, Tools t)
        {
            void C(Carry c, double n, double cap, bool vis)
            {
                c.box.Show(vis);
                if (!vis) return;
                if (n != c.n || cap != c.cap)
                {
                    c.n = n;
                    c.cap = cap;
                    c.t.Set(cap < 100000 ? Num.Full((long)n) + " / " + Num.Full((long)cap) : Num.Short(n) + " / " + Num.Short(cap));
                }
                c.f.Frac((float)(n / cap));
                c.box.On("full", n >= cap);
            }
            bool bag = g.St.Has(Stat.UBucket);
            C(bagC, g.bag.count, g.BagCap, bag && (t.UsesBag || g.bag.count > 0));
            bool drive = Dozer.Driving;
            C(handC, g.hand.count, g.HandCap, !drive && (!t.UsesBag && t.slot < 4 || g.hand.count > 0));
            if (Dozer.I) C(hopC, Dozer.I.hopper.count, Dozer.I.Cap, drive || Dozer.I.hopper.count > 0);
            else hopC.box.Show(false);
        }
        void Task()
        {
            var d = Director.I;
            var tk = d.Current;
            taskBox.On("out", tk == null || d.swapping);
            if (tk == null) return;
            if (taskRaw != tk.text)
            {
                taskRaw = tk.text;
                taskT.Set(In.Say(tk.text));
            }
            if (tk != taskFor || tk.done != taskDone)
            {
                taskFor = tk;
                taskDone = tk.done;
                taskV = double.NaN;
                taskK.Set(tk.done ? "DONE!" : $"JOB {d.task + 1} OF {d.Tasks}");
                taskIc.SetIcon(tk.done ? "check-fat" : tk.icon);
            }
            taskBox.On("done", tk.done);
            float v = Mathf.Min(tk.goal, tk.now);
            if (Math.Floor(v) != taskV)
            {
                taskV = Math.Floor(v);
                taskN.Set(tk.goal == 100            ? Mathf.FloorToInt(v) + "%"
                          : tk.goal > 1 && tk.count ? $"{Num.Full((long)v)} / {Num.Full((long)tk.goal)}"
                                                    : "");
            }
            taskF.Frac(v / tk.goal);
        }
        void Boosts(Game g)
        {
            // a row's words are only made again when what they say changes: ka for the name, secs for the time left
            Row R(string id, string ic, float f, int secs, string c = "")
            {
                if (!rows.TryGetValue(id, out var r))
                {
                    var e = boosts.E("boost " + c);
                    e.E("disc").Ic(ic);
                    var x = e.E("grow");
                    var top = x.E("row");
                    r = rows[id] = new Row { e = e, a = top.L("", "b1 h grow"), b = top.L("", "b2 h") };
                    r.f = x.Bar().f;
                }
                if (secs != r.secs)
                {
                    r.secs = secs;
                    r.b.Set(secs == int.MinValue ? "" : secs + "s");
                }
                r.f.parent.Show(f >= 0);
                r.f.Frac(f);
                r.seen = Time.frameCount;
                return r;
            }
            foreach (var b in g.boosts)
            {
                var r = R(b.id, b.icon, b.left / b.dur, Mathf.CeilToInt(b.left));
                double m = Math.Round(b.mult, 2);
                if (m == r.ka) continue;
                r.ka = m;
                r.a.Set(b.id == "bag" ? "Bigger bag" : Num.Short(m) + "x " + BoostName(b.id));
            }
            var w = World.I;
            if (w.evt != null)
            {
                var r = R(w.evt, w.evt == "gold" ? "crown" : w.evt == "sale" ? "tag" : "package", w.crateHeld ? -1 : w.evtLeft / w.evtDur,
                          w.crateHeld ? int.MinValue : Mathf.CeilToInt(w.evtLeft), "ev");
                double k = w.evt == "sale" ? g.S.discount : w.crateHeld ? 1 : 0;
                if (k != r.ka)
                {
                    r.ka = k;
                    r.a.Set(w.evt == "gold"   ? "Gold rush"
                            : w.evt == "sale" ? "Prices -" + Num.Pct(g.S.discount)
                            : w.crateHeld     ? "Feed it to Gus!"
                                              : "Jackpot crate");
                }
            }
            if (Flock.I.Rallying)
                R("rally", "bird", Flock.I.RallyLeft / g.St.F(Stat.RallyTime), Mathf.CeilToInt(Flock.I.RallyLeft)).a.Set("Rally");
            if (w.notesHeld > 0)
            {
                var r = R("notes", "money-wavy", -1, int.MinValue, "note");
                if (w.notesHeld != r.ka)
                {
                    r.ka = w.notesHeld;
                    r.a.Set(w.notesHeld + " golden note" + (w.notesHeld > 1 ? "s" : ""));
                }
            }
            string dead = null;
            foreach (var r in rows)
                if (r.Value.seen != Time.frameCount) dead = r.Key;
            if (dead != null)
            {
                rows[dead].e.RemoveFromHierarchy();
                rows.Remove(dead);
            }
        }
        static string BoostName(string id) => id switch { "money" => "money",
                                                          "value" => "bundle value",
                                                          "speed" => "speed",
                                                          "shred" => "shredder",
                                                          "frenzy" => "frenzy",
                                                          "all" => "everything",
                                                          "warp" => "cooldowns",
                                                          _ => id };
        // the floating amounts follow the camera, which the Dozer's seat moves after every Update: place them last
        void LateUpdate()
        {
            if (Game.I && Game.I.playing) Pops(Time.unscaledDeltaTime);
        }
        void Pops(float dt)
        {
            var cam = Player.I.cam;
            float W = pops.layout.width, H = pops.layout.height; // zero while a menu hides the HUD, and the frame after
            for (int i = popL.Count - 1; i >= 0; i--)
            {
                var p = popL[i];
                p.t += dt;
                if (p.t > 1.1f)
                {
                    p.l.RemoveFromHierarchy();
                    popL.RemoveAt(i);
                    continue;
                }
                var v = cam.WorldToViewportPoint(p.w + Vector3.up * (p.t * 1.3f));
                // moved, not laid out again: a translate only redraws
                p.l.style.translate = new Translate((v.x - .03f) * W, (1 - v.y) * H);
                float s = p.t < .12f ? p.t / .12f * 1.25f : 1.25f - Mathf.Min(.25f, (p.t - .12f) * 1.5f);
                p.l.style.scale = new Scale(Vector3.one * s);
                p.l.style.opacity = v.z > 0 && W > 0 ? Mathf.Clamp01((1.1f - p.t) * 2.5f) : 0;
            }
        }
    }
}
