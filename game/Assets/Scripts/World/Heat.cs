using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Security events. Searchlights (and later AUDIT's scan beams) sweep the vault: stay out of them and keep shredding
    /// for a fat bonus. In the last wing AUDIT itself has to be out-shredded.
    public class Heat : MonoBehaviour
    {
        public static Heat I;
        public static bool On => I && I.active;
        public bool active, boss;
        public float spotted, left;
        float nextT = 300, pulse;
        readonly List<Transform> lights = new List<Transform>();
        readonly List<Vector3> vel = new List<Vector3>();
        Light red;
        static Material scanMat, lightMat; // every sweep's beams share these
        AudioHandle alarm, press;
        Transform core, eye, lid;
        readonly List<Transform> dials = new();
        Material iris;
        Quaternion eyeRest;
        public GameObject auditPrefab;
        public double bossHp, bossMax;
        double lastShred;
        int phase;
        bool scan;

        void Awake() => I = this;

        void Update()
        {
            var g = Game.I;
            if (!g || !g.playing || g.cleared) return;
            float dt = Time.deltaTime;
            alarm ??= Sfx.Loop("alarm_loop");
            alarm.Set(active ? .18f : 0, 1);
            // AUDIT's printing press thrums the whole time it's awake
            press ??= Sfx.Loop("press_loop");
            press.Set(boss ? .3f : 0, .9f + phase * .08f);
            Sfx.Heat = active && !boss;
            if (red)
            {
                red.intensity = active ? (18 + Mathf.Sin(Time.time * 6) * 10) * Gfx.LampDim : Mathf.MoveTowards(red.intensity, 0, dt * 40);
                // faded out it would still be a lamp over the whole bank; and once off, a level change (Gfx.Look) that sets its
                // brightness again must not bring it back
                red.enabled = active || red.enabled && red.intensity > 0;
            }
            if (!active)
            {
                if (Director.I.Busy || Wing.Index == 0 && g.S.upgradesBought < 40) return;
                nextT -= dt;
                if (Wing.Index == 4 && g.S.Get("auditdown") == 0 && Story.Cleared > .45f && g.S.Lvl("evo4") > 0)
                {
                    StartCoroutine(Boss());
                    return;
                }
                if (nextT <= 0 && Pile.I.Remaining > 1e5) StartCoroutine(Sweep());
                return;
            }
        }

        Light Red()
        {
            if (red) return red;
            red = new GameObject("AlarmLight").AddComponent<Light>();
            red.transform.position = new Vector3(0, VaultLayout.CeilingY - 1, 0);
            red.type = LightType.Point;
            red.range = 80;
            red.color = new Color(1, .1f, .05f);
            red.shadows = LightShadows.None;
            return red;
        }

        Transform Beam(bool line)
        {
            var g = GameObject.CreatePrimitive(line ? PrimitiveType.Cube : PrimitiveType.Cylinder);
            Destroy(g.GetComponent<Collider>());
            g.name = line ? "ScanBeam" : "Searchlight";
            g.transform.SetParent(transform, false);
            if (!scanMat || !lightMat)
            {
                scanMat = Mats.Fade(new Color(1, .15f, .1f, .45f));
                lightMat = Mats.Add(new Color(1, .95f, .7f, .22f));
            }
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = line ? scanMat : lightMat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            if (!line)
            {
                var l = new GameObject("Spot").AddComponent<Light>();
                l.transform.SetParent(g.transform, false);
                l.transform.localPosition = Vector3.up * .9f;
                l.transform.localRotation = Quaternion.Euler(90, 0, 0);
                l.type = LightType.Spot;
                l.spotAngle = 30;
                l.range = 40;
                l.intensity = 60;
                l.color = new Color(1, .93f, .75f);
                Gfx.Lamp(l);
            }
            return g.transform;
        }

        float Radius => 3.2f + Wing.Index * .4f;
        /// Is the player standing in a searchlight or touching a scan beam?
        bool Seen(Vector3 p)
        {
            for (int i = 0; i < lights.Count; i++)
            {
                var t = lights[i];
                if (scan)
                {
                    if (Mathf.Abs(p.z - t.position.z) < .6f) return true;
                }
                else if (new Vector2(p.x - t.position.x, p.z - t.position.z).magnitude < Radius) return true;
            }
            return false;
        }
        void Move(float dt)
        {
            for (int i = 0; i < lights.Count; i++)
            {
                var t = lights[i];
                var p = t.position;
                if (scan)
                {
                    p.z += vel[i].z * dt;
                    if (Mathf.Abs(p.z) > VaultLayout.Half - 1) vel[i] = -vel[i];
                    float y = Pile.I.HeightAt(0, Mathf.Clamp(p.z, -31, 31));
                    t.position = new Vector3(0, Mathf.Max(y, VaultLayout.Bottom) + 1, p.z);
                    t.localScale = new Vector3(VaultLayout.Half * 2, 2.5f, .15f);
                    continue;
                }
                // drift toward the player a little, so the lights feel like they're hunting
                var pl = Player.I.transform.position;
                var want = (new Vector3(pl.x, 0, pl.z) - new Vector3(p.x, 0, p.z)).normalized;
                vel[i] = Vector3.Lerp(vel[i], vel[i].normalized * 4.5f + want * 1.5f, dt * .5f);
                p += vel[i] * dt;
                if (Mathf.Abs(p.x) > VaultLayout.Half - 3) vel[i] = new Vector3(-vel[i].x, 0, vel[i].z);
                if (Mathf.Abs(p.z) > VaultLayout.Half - 3) vel[i] = new Vector3(vel[i].x, 0, -vel[i].z);
                p.x = Mathf.Clamp(p.x, -VaultLayout.Half + 2, VaultLayout.Half - 2);
                p.z = Mathf.Clamp(p.z, -VaultLayout.Half + 2, VaultLayout.Half - 2);
                float h = Pile.I.HeightAt(p.x, p.z);
                float top = VaultLayout.CeilingY - .5f;
                t.position = new Vector3(p.x, (h + top) / 2, p.z);
                t.localScale = new Vector3(Radius * 2, (top - h) / 2, Radius * 2);
            }
        }
        void Clear()
        {
            foreach (var t in lights) Destroy(t.gameObject);
            lights.Clear();
            vel.Clear();
        }

        IEnumerator Sweep()
        {
            var g = Game.I;
            active = true;
            scan = Wing.Index >= 3;
            spotted = 0;
            Red();
            g.S.Inc("heat");
            Sfx.Play(scan ? "audit_scan" : "siren_far");
            Sfx.Play("lockdown");
            string who = Story.RadioWho(Wing.Index);
            int k = (int)g.S.Get("heat");
            Game.Big(scan ? "AUDIT SCAN" : "SECURITY SWEEP", k <= 3 ? "Stay out of the light and keep shredding. Make it to the end for a bonus" : "Stay out of the light");
            // a different call each sweep, and after the first few only every other sweep gets one
            string[] calls = scan ? new[] { "SCANNING FOR ANOMALIES. ANOMALIES, PLEASE STAND STILL.", "A.U.D.I.T. REMINDS ALL STAFF THAT RACCOONS ARE NOT STAFF.", "I HAVE CALCULATED YOUR CHANCES. I DO NOT LIKE THE NUMBER." }
                                  : Wing.Index == 0 ? new[] { "Hoyt here. Gonna take a little look around the basement. With my big flashlight.", "All units: sweep the vault. Anything with a tail, I want it.", "This is Sheriff Hoyt. I am coming down there. After lunch." }
                                                    : new[] { "All units: sweep the vault. Anything with a tail, I want it.", "This is Sheriff Hoyt. I am coming down there. After lunch.", "Hoyt here. Gonna take a little look around the basement. With my big flashlight." };
            if (k <= 3 || k % 2 == 0) Game.Say(calls[(k - 1) % calls.Length], 5, who);
            int n = scan ? 1 + Wing.Index / 3 : 2 + Wing.Index / 2;
            for (int i = 0; i < n; i++)
            {
                lights.Add(Beam(scan));
                var p = scan ? new Vector3(0, 0, -30 + i * 30) : new Vector3(UnityEngine.Random.Range(-20f, 20f), 0, UnityEngine.Random.Range(-20f, 20f));
                lights[i].position = p;
                vel.Add(scan ? new Vector3(0, 0, (i % 2 == 0 ? 1 : -1) * (4 + Wing.Index)) : UnityEngine.Random.insideUnitCircle.normalized * 4.5f);
                if (!scan) vel[i] = new Vector3(vel[i].x, 0, vel[i].y);
            }
            float dur = 40;
            left = dur;
            bool busted = false;
            while (left > 0)
            {
                float dt = Time.deltaTime;
                left -= dt;
                Move(dt);
                var pl = Player.I.transform.position;
                bool inPit = Pile.InBounds(pl.x, pl.z) && pl.z > -VaultLayout.Half;
                if (inPit && Seen(pl))
                {
                    spotted += dt / (1.6f * (1 + g.St.F(Stat.HeatResist)));
                    pulse += dt;
                    if (pulse > .5f)
                    {
                        pulse = 0;
                        Sfx.Play("audit_beep", .6f);
                    }
                }
                else
                    spotted = Mathf.MoveTowards(spotted, 0, dt * .25f);
                if (spotted >= 1)
                {
                    busted = true;
                    break;
                }
                yield return null;
            }
            Clear();
            active = false;
            if (busted)
            {
                // caught: you drop what you're carrying and the frenzy fizzles. Nothing worse.
                long lost = g.hand.count / 2 + g.bag.count / 3;
                g.hand.Take(g.hand.count / 2);
                g.bag.Take(g.bag.count / 3);
                Combo.Value = 0;
                Sfx.Play("audit_alarm");
                Director.Flash(new Color(1, .1f, .05f, .5f), .8f);
                Game.Big("SPOTTED!", lost > 0 ? "You dropped some loot running for it" : "Shake it off");
                Game.Say(scan ? "ANOMALY LOGGED. ANOMALY... ESCAPED. RECALIBRATING." : "Was that a raccoon? ...Nah. Too handsome.", 4, who);
            }
            else
            {
                double cash = Math.Max(1000, g.Pace * 25 * g.St[Stat.HeatPay]);
                g.Bonus(cash);
                double nn = g.S.GainNotes(1 + Wing.Index);
                g.S.Inc("heatwin");
                Sfx.Play("cash_rain");
                Game.Big("SWEEP SURVIVED!", $"+{Num.Money(cash)}  +{nn} Clean Note" + (nn > 1 ? "s" : ""));
                for (int i = 0; i < 6; i++)
                    Vfx.Confetti(Player.I.transform.position + UnityEngine.Random.insideUnitSphere * 5 + Vector3.up * 6, 40, Vector3.down, 3, .1f, 4);
            }
            spotted = 0;
            nextT = UnityEngine.Random.Range(330f, 480f) / Mathf.Max(.5f, g.St.F(Stat.EventRate));
        }

        // ---------------- AUDIT ----------------
        IEnumerator Boss()
        {
            var g = Game.I;
            active = boss = true;
            scan = true;
            Director.I.Busy = true;
            Sfx.Music = "boss";
            Red();
            core = MakeCore();
            yield return Ui.I.Dialogue(("audit_angry", "ENOUGH. I HAVE RECALCULATED. THE RESERVE WILL BE REPRINTED FASTER THAN YOU CAN SHRED IT."),
                                       ("penny_talk", "It's going to print money back into the pile! We have to out-shred a printer!"),
                                       ("smile", "Everybody. Everything. Hands, Dozer, Claw, crew. Feed Gus like he's never been fed."),
                                       ("gus_happy", "Gus has been waiting his whole life for this sentence."));
            Director.I.Busy = false;
            // HP is about two and a half minutes of everything you've got
            double start = g.S.shredded;
            yield return new WaitForSeconds(5);
            double rate = Math.Max(1, (g.S.shredded - start) / 5);
            bossMax = bossHp = Math.Max(rate * 150, Pile.I.Remaining * .04);
            lastShred = g.S.shredded;
            phase = 0;
            float printT = 0;
            for (int i = 0; i < 2; i++)
            {
                lights.Add(Beam(true));
                lights[i].position = new Vector3(0, 0, i == 0 ? -25 : 25);
                vel.Add(new Vector3(0, 0, i == 0 ? 6 : -6));
            }
            Game.Big("A.U.D.I.T.", "Out-shred the reprinting. Stay out of the scan beams");
            while (bossHp > 0)
            {
                float dt = Time.deltaTime;
                double now = g.S.shredded;
                bossHp -= now - lastShred;
                lastShred = now;
                Move(dt);
                var pl = Player.I.transform.position;
                if (Pile.InBounds(pl.x, pl.z) && Seen(pl))
                {
                    spotted += dt / (1.2f * (1 + g.St.F(Stat.HeatResist)));
                    if (spotted >= 1)
                    {
                        spotted = 0;
                        Combo.Value = 0;
                        bossHp = Math.Min(bossMax, bossHp + bossMax * .06);
                        Sfx.Play("audit_alarm");
                        Director.Flash(new Color(1, .1f, .05f, .5f), .6f);
                        Game.Say("ANOMALY CAUGHT. RECOUNTING. HA. HA. HA.", 3, "audit");
                    }
                }
                else
                    spotted = Mathf.MoveTowards(spotted, 0, dt * .3f);
                // AUDIT reprints into the pile, faster as it gets desperate
                printT += dt;
                int ph = bossHp < bossMax * .33 ? 2 : bossHp < bossMax * .66 ? 1 : 0;
                if (ph > phase)
                {
                    phase = ph;
                    lights.Add(Beam(true));
                    lights[^1].position = new Vector3(0, 0, 0);
                    vel.Add(new Vector3(0, 0, 8 + ph * 2));
                    Game.Say(ph == 1 ? "PRINTING SPEED INCREASED. EFFICIENCY IS MY LOVE LANGUAGE." : "MAXIMUM OUTPUT. I AM SWEATING INK.", 4, "audit");
                    Sfx.Play("audit_scan");
                }
                if (printT > 6)
                {
                    printT = 0;
                    long add = (long)(bossMax * (.012 + phase * .006));
                    var at = new Vector3(UnityEngine.Random.Range(-20f, 20f), 0, UnityEngine.Random.Range(-20f, 20f));
                    Pile.I.Add(at, 4, add);
                    if (core) Fly.Send(core.position, 2, null, new Vector3(at.x, Pile.I.HeightAt(at.x, at.z), at.z), 30, 4, true, 1, .4f, 1.4f, 1.2f);
                    Sfx.Play("press_thump");
                }
                if (core && eye)
                    AuditPose(dt);
                else if (core)
                {
                    core.Rotate(0, dt * (40 + phase * 40), 0);
                    core.localScale = Vector3.one * (3 + Mathf.Sin(Time.time * (3 + phase * 2)) * .2f) * (float)(.5 + .5 * bossHp / bossMax);
                }
                yield return null;
            }
            // record the win first and stay "active" through the aftermath, so Update can't start a second AUDIT
            g.S.Inc("auditdown");
            Clear();
            boss = false;
            Sfx.Play("audit_alarm");
            var dead = core;
            core = null;
            eye = lid = null;
            var boom = dead ? dead.position : new Vector3(0, VaultLayout.CeilingY - 4.6f, 0);
            for (int i = 0; i < 10; i++)
            {
                Vfx.Jackpot(boom + UnityEngine.Random.insideUnitSphere * 3);
                Player.I.Shake(.4f);
                yield return new WaitForSeconds(.2f);
            }
            if (dead) Destroy(dead.gameObject);
            active = false;
            double nn = g.S.GainNotes(60);
            Sfx.Music = "game";
            Director.I.Busy = true;
            yield return Ui.I.Dialogue(Story.AuditDown);
            Director.I.Busy = false;
            Game.Big("AUDIT DOWN", "+" + nn + " Clean Notes. Now finish the job");
        }
        /// AUDIT hangs from the ceiling on its cables: its eye follows you, its dials race, and it turns red when it's angry.
        void AuditPose(float dt)
        {
            float hurt = (float)(1 - bossHp / Math.Max(1, bossMax));
            core.position = new Vector3(Mathf.Sin(Time.time * .7f) * .6f, VaultLayout.CeilingY - 4.6f + Mathf.Sin(Time.time * 1.3f) * .25f,
                                        Mathf.Cos(Time.time * .5f) * .4f) + UnityEngine.Random.insideUnitSphere * hurt * .05f;
            var to = Player.I.cam.transform.position - eye.position;
            // turn the eye from where the model faces toward the player, no further than it could really roll
            var front = eye.parent.InverseTransformDirection(core.forward);
            var delta = Quaternion.FromToRotation(front, eye.parent.InverseTransformDirection(to));
            delta = Quaternion.RotateTowards(Quaternion.identity, delta, 50);
            eye.localRotation = Quaternion.Slerp(eye.localRotation, delta * eyeRest, 1 - Mathf.Exp(-5 * dt));
            if (lid) lid.localRotation = eye.localRotation;
            for (int i = 0; i < dials.Count; i++) dials[i].Rotate(0, 0, dt * (90 + phase * 160) * (i % 2 == 0 ? 1 : -1.3f), Space.Self);
            if (iris)
            {
                var c = Color.Lerp(new Color(.22f, .9f, .85f), new Color(1, .23f, .19f), phase > 0 ? 1 : hurt * 2);
                if (iris.HasProperty("_BaseColor")) iris.SetColor("_BaseColor", c);
                if (iris.HasProperty("_Color")) iris.SetColor("_Color", c);
                if (iris.HasProperty("_Emission")) iris.SetColor("_Emission", c * 6);
                if (iris.HasProperty("_EmissionColor")) iris.SetColor("_EmissionColor", c * 6);
            }
        }
        Transform MakeCore()
        {
            if (auditPrefab)
            {
                var a = Instantiate(auditPrefab, transform).transform;
                a.name = "AUDIT";
                a.position = new Vector3(0, VaultLayout.CeilingY - 4.6f, 0);
                a.rotation = Quaternion.Euler(0, 180, 0);
                dials.Clear();
                Transform iT = null, pT = null;
                foreach (var t in a.GetComponentsInChildren<Transform>(true))
                {
                    if (t.name == "Eye") eye = t;
                    if (t.name == "Lid") lid = t;
                    if (t.name == "Iris") iT = t;
                    if (t.name == "Pupil") pT = t;
                    if (t.name.StartsWith("Dial")) dials.Add(t);
                }
                if (eye)
                {
                    if (iT) iT.SetParent(eye, true);
                    if (pT) pT.SetParent(eye, true);
                    eyeRest = eye.localRotation;
                }
                if (iT && iT.TryGetComponent<Renderer>(out var r)) iris = r.material;
                Vfx.Ring(a.position, Vfx.Gold, 8);
                return a;
            }
            var g = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            Destroy(g.GetComponent<Collider>());
            g.name = "AuditCore";
            g.transform.SetParent(transform, false);
            g.transform.position = new Vector3(0, VaultLayout.CeilingY - 3, 0);
            var m = Mats.Glow(new Color(.1f, .1f, .12f), new Color(3, .3f, .1f));
            g.GetComponent<Renderer>().sharedMaterial = m;
            var ball = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            Destroy(ball.GetComponent<Collider>());
            ball.transform.SetParent(g.transform, false);
            ball.transform.localPosition = new Vector3(0, -.3f, .35f);
            ball.transform.localScale = Vector3.one * .4f;
            var em = Mats.Unlit(new Color(1, .2f, .1f));
            ball.GetComponent<Renderer>().sharedMaterial = em;
            return g.transform;
        }
    }
}
