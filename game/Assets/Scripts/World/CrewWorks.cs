using System;
using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// The fourth way to get paid: hired critters dig on their own, conveyor belts gnaw at the pile,
    /// and while the game is closed the whole operation keeps going on the night shift.
    [DefaultExecutionOrder(-11)]
    public class CrewWorks : MonoBehaviour
    {
        public static CrewWorks I;
        public GameObject[] matePrefabs = new GameObject[0];
        public GameObject beltPrefab;
        public Material beltMat;

        class Digger
        {
            public Mate m;
            public Transform t, model;
            public Vector3 spot, pos;
            public float dig, send, bark, hop, face, look;
            public Load load;
            public bool walking;
        }
        class Belt
        {
            public Transform root, strip, head;
            public Vector3 anchor, intake;
            public float acc, vis, seek;
            public Load load;
            public Material mat;
        }
        readonly List<Digger> diggers = new List<Digger>();
        readonly List<Belt> belts = new List<Belt>();
        bool[] hired;
        AudioHandle beltHum;
        float lastBark;

        void Awake()
        {
            I = this;
            hired = new bool[Content.Mates.Length];
        }

        /// Bundles per second the whole crew moves right now, for the stats page and the away payout.
        public double Rate
        {
            get {
                var g = Game.I;
                double r = 0;
                if (g.St.Has(Stat.UCrew))
                    foreach (var m in Content.Mates)
                    {
                        int l = g.S.crew[m.index];
                        if (l > 0) r += DigRate(l);
                    }
                if (g.St.Has(Stat.UBelts)) r += g.St[Stat.BeltRate] * Math.Floor(g.St[Stat.BeltCount]) * Tube;
                return r;
            }
        }
        static double Tube => Game.I.St.Has(Stat.UTubes) ? Game.I.St[Stat.TubeRate] : 1;
        static double DigRate(int lvl) => Game.I.St[Stat.CrewRate] * (1 + .45 * (lvl - 1)) * Tube;
        static float Overtime => Tools.I && Tools.I.overtime > 0 ? 3 : 1;

        void Update()
        {
            var g = Game.I;
            if (!g || !Pile.I) return;
            float dt = Mathf.Min(Time.deltaTime, .05f);
            if (dt <= 0) return;
            Sync(g);
            foreach (var d in diggers) Dig(d, g, dt);
            for (int i = 0; i < belts.Count; i++) Run(belts[i], g, dt);
            beltHum ??= Sfx.Loop("conveyor_loop");
            float near = 99;
            foreach (var b in belts) near = Mathf.Min(near, Vector3.Distance(Player.I.transform.position, b.anchor));
            beltHum.Set(belts.Count > 0 ? Mathf.Clamp01(1 - near / 18) * .35f : 0, Overtime > 1 ? 1.3f : 1);
        }

        void Sync(Game g)
        {
            if (g.St.Has(Stat.UCrew))
                foreach (var m in Content.Mates)
                    if (g.S.crew[m.index] > 0 && !hired[m.index])
                        diggers.Add(Spawn(m));
            int nb = g.St.Has(Stat.UBelts) ? Mathf.Clamp((int)g.St[Stat.BeltCount], 1, 8) : 0;
            while (belts.Count < nb) belts.Add(MakeBelt(belts.Count));
        }

        // ---------------- diggers ----------------
        Digger Spawn(Mate m)
        {
            var d = new Digger { m = m };
            hired[m.index] = true;
            d.t = new GameObject("Crew_" + m.id).transform;
            d.t.SetParent(transform, false);
            // Old Dime is already in the lobby, in his cage, and that's where he stays: a second Dime digging in the vault
            // would be one too many (see Fence)
            if (m.id == "dime")
            {
                d.pos = d.spot = Cast.DimeAt;
                d.bark = UnityEngine.Random.Range(20, 60);
                Vfx.Confetti(d.pos + Vector3.up, 30, Vector3.up * 3, 2);
                return d;
            }
            GameObject pf = null;
            foreach (var p in matePrefabs)
                if (p && p.name == m.model)
                    pf = p;
            d.model = pf ? Instantiate(pf, d.t).transform : Critter(m, d.t);
            if (pf)
            {
                // rigged crew turn their heads to you and move their mouths when they bark
                var rc = d.t.gameObject.AddComponent<Raccoon>();
                rc.speaker = m.id;
                rc.turns = false;
            }
            float a = m.index * 2.4f;
            d.pos = new Vector3(Mathf.Cos(a) * 14, 0, Mathf.Sin(a) * 14);
            d.pos.y = Pile.I.HeightAt(d.pos.x, d.pos.z);
            d.spot = d.pos;
            d.t.position = d.pos;
            d.bark = UnityEngine.Random.Range(20, 60);
            Vfx.Confetti(d.pos + Vector3.up, 30, Vector3.up * 3, 2);
            return d;
        }
        void Dig(Digger d, Game g, float dt)
        {
            float a = d.m.index * 2.4f;
            var home = new Vector3(Mathf.Cos(a) * 14, 0, Mathf.Sin(a) * 14);
            float spd = 3.2f * Overtime;
            var flat = new Vector3(d.spot.x - d.pos.x, 0, d.spot.z - d.pos.z);
            if (!d.model)
                Fence(d, g, dt);
            else if (flat.magnitude > .3f)
            {
                d.walking = true;
                d.pos += flat.normalized * Mathf.Min(flat.magnitude, spd * dt);
                d.face = Mathf.Atan2(flat.x, flat.z) * Mathf.Rad2Deg;
            }
            else
            {
                d.walking = false;
                // money underfoot or at the spot (the dig reaches it from here); otherwise look again, a few times a second
                // at most: a search of an emptied pile reads every cell
                if (Pile.I.CountAt(d.pos.x, d.pos.z) == 0 && Pile.I.CountAt(d.spot.x, d.spot.z) == 0)
                {
                    d.look -= dt;
                    if (d.look <= 0 && Pile.I.Remaining > 0)
                    {
                        d.look = .25f;
                        if (Pile.I.FindMoney(home, out var at, 6, (uint)(d.m.index + Time.frameCount))) d.spot = at;
                    }
                }
                else
                {
                    d.dig += dt;
                    if (d.dig >= .45f)
                    {
                        double want = DigRate(g.S.crew[d.m.index]) * d.dig * Overtime * g.Mult("speed");
                        d.dig = 0;
                        var h = Pile.I.Take(d.pos, .9f, Math.Max(1, (long)want), true);
                        if (h.count > 0)
                        {
                            d.load.Add(h);
                            d.hop = 1;
                            if (Vector3.Distance(Player.I.transform.position, d.pos) < 14)
                            {
                                Sfx.Play("crew_dig", .35f, .2f);
                                Vfx.Confetti(d.pos + Vector3.up * .3f, 3, Vector3.up * 2, 1, .06f, 1.2f, true);
                            }
                        }
                    }
                }
            }
            d.pos.y = Mathf.Lerp(d.pos.y, Pile.I.HeightAt(d.pos.x, d.pos.z), 1 - Mathf.Exp(-10 * dt));
            d.hop = Mathf.MoveTowards(d.hop, 0, dt * 4);
            d.t.position = d.pos + Vector3.up * (Mathf.Sin(d.hop * Mathf.PI) * .25f +
                                                 (d.walking ? Mathf.Abs(Mathf.Sin(Time.time * 12 + d.m.index)) * .12f : 0));
            d.t.rotation = Quaternion.Slerp(d.t.rotation, Quaternion.Euler(d.walking ? 0 : 25 * d.hop, d.face, 0), 1 - Mathf.Exp(-10 * dt));
            // the load goes up the tube to Gus every few seconds
            d.send += dt;
            if (d.send > (g.St.Has(Stat.UTubes) ? 2.5f : 4.5f) && d.load.count > 0)
            {
                d.send = 0;
                var l = d.load;
                d.load = new Load();
                Deliver(l, d.pos + Vector3.up * .8f, 6);
            }
            d.bark -= dt;
            if (d.bark < 0 && Time.time - lastBark > 25 && Vector3.Distance(Player.I.transform.position, d.pos) < 12 &&
                !Director.I.Busy)
            {
                d.bark = UnityEngine.Random.Range(60, 150);
                lastBark = Time.time;
                Game.Say(Game.Turn(d.m.id, d.m.barks), 3.5f, d.m.id);
            }
        }
        /// Old Dime works from his cage, as the fence: his share is skimmed thinly off the pile wherever the money is (like the
        /// night shift, so no hole opens with nobody in it) and goes to Gus through the bars. Same rate as digging, so the crew
        /// pays what it always did.
        void Fence(Digger d, Game g, float dt)
        {
            d.dig += dt;
            if (d.dig < .45f) return;
            double want = DigRate(g.S.crew[d.m.index]) * d.dig * Overtime * g.Mult("speed");
            d.dig = 0;
            var near = new Vector3(UnityEngine.Random.Range(-28f, 28f), 0, UnityEngine.Random.Range(-28f, 28f));
            if (Pile.I.Remaining > 0 && Pile.I.FindMoney(near, out var at, 6, (uint)UnityEngine.Random.Range(1, 1 << 20)))
                d.load.Add(Pile.I.Take(at, 3.5f, Math.Max(1, (long)want), false));
        }

        /// Arc a load into Gus and pay for it on arrival.
        void Deliver(Load l, Vector3 from, int n, float dur = 1.1f)
        {
            var gus = Shredder.I;
            if (!gus) return;
            Fly.Send(from, .3f, gus.mouth, Vector3.zero, n, l.denom, l.gold, dur, 5, .9f, .9f);
            StartCoroutine(Later(l, dur));
        }
        System.Collections.IEnumerator Later(Load l, float t)
        {
            yield return new WaitForSeconds(t);
            Game.I.Shred(l, Shredder.I.mouth.position, true, 3);
            Shredder.I.Chew(l.count, l.gold);
        }

        // ---------------- belts ----------------
        static readonly float[] BeltX = { -6, 6, -12, 12, -2, 2, -9, 9 };
        Belt MakeBelt(int i)
        {
            var b = new Belt();
            b.anchor = new Vector3(BeltX[i], .2f, -VaultLayout.Half + .4f);
            b.intake = b.anchor + Vector3.forward * 3;
            b.root = new GameObject("Belt" + i).transform;
            b.root.SetParent(transform, false);
            b.root.position = b.anchor;
            if (beltPrefab) Instantiate(beltPrefab, b.root);
            var s = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Destroy(s.GetComponent<Collider>());
            s.name = "Strip";
            b.strip = s.transform;
            b.strip.SetParent(b.root, true);
            var r = s.GetComponent<Renderer>();
            b.mat = beltMat ? new Material(beltMat) : Mats.Lit(new Color(.18f, .17f, .2f));
            r.sharedMaterial = b.mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var h = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Destroy(h.GetComponent<Collider>());
            h.name = "Intake";
            h.transform.localScale = new Vector3(1.6f, .3f, 1.6f);
            h.GetComponent<Renderer>().sharedMaterial =
                Mats.Lit(new Color(.95f, .7f, .15f));
            b.head = h.transform;
            b.head.SetParent(b.root, true);
            Sfx.Play("crew_cheer");
            return b;
        }
        void Run(Belt b, Game g, float dt)
        {
            // the intake crawls toward the nearest money and gnaws there
            b.seek -= dt;
            // an emptied intake looks again after half a second, not every frame
            if (b.seek <= 0 || Pile.I.CountAt(b.intake.x, b.intake.z) == 0 && b.seek < 2.5f)
            {
                b.seek = 3;
                if (Pile.I.CountAt(b.intake.x, b.intake.z) == 0 && Pile.I.Remaining > 0 &&
                    Pile.I.FindMoney(b.anchor + Vector3.forward * 4, out var at, 6, (uint)(b.anchor.x * 31 + Time.frameCount)))
                    b.intake = at;
            }
            var head = b.head.position;
            var tgt = new Vector3(b.intake.x, Pile.InBounds(b.intake.x, b.intake.z) ? Pile.I.HeightAt(b.intake.x, b.intake.z) : 0,
                                  b.intake.z);
            head = Vector3.MoveTowards(head, tgt, dt * 2.5f * Overtime);
            b.head.position = head;
            var mid = (b.anchor + head) * .5f;
            var dir = head - b.anchor;
            b.strip.position = mid + Vector3.up * .15f;
            b.strip.rotation = dir.sqrMagnitude > .01f ? Quaternion.LookRotation(dir) : Quaternion.identity;
            b.strip.localScale = new Vector3(1.1f, .12f, dir.magnitude);
            b.vis = Mathf.Repeat(b.vis + dt * Overtime, 1);
            if (b.mat.HasProperty("_MainTex")) b.mat.mainTextureOffset = new Vector2(0, -b.vis);   // LT/Prop has no texture to scroll
            if ((head - tgt).sqrMagnitude > .5f) return;
            b.acc += dt;
            if (b.acc < .5f) return;
            double want = g.St[Stat.BeltRate] * Tube * b.acc * Overtime * g.Mult("speed");
            b.acc = 0;
            var h = Pile.I.Take(head, 1.1f, Math.Max(1, (long)want), true);
            if (h.count == 0) return;
            b.load.Add(h);
            // bundles ride the belt up and over the lip into Gus
            Fly.Send(head, .5f, null, b.anchor + Vector3.up * .4f, 2, h.denom, h.gold, Mathf.Max(.4f, dir.magnitude / 6), .2f, .8f, .8f);
            if (b.load.count > 0)
            {
                var l = b.load;
                b.load = new Load();
                Deliver(l, b.anchor + Vector3.up * .6f, 3, 1.4f);
            }
        }

        // ---------------- away ----------------
        /// How long the game was closed, and what the crew dug in that time. Paid out on load.
        public (double secs, double bundles, double money) Away(double secs)
        {
            var g = Game.I;
            double cap = g.St[Stat.OfflineHours] * 3600;
            secs = Math.Min(secs, cap);
            double rate = Rate;
            if (g.St.Has(Stat.UDrones)) rate += g.St[Stat.DroneLoad] * g.St[Stat.DroneCount] * .15;
            double n = rate * secs * g.St[Stat.OfflineRate];
            return (secs, n, 0);
        }
        public double PayAway(double secs)
        {
            var g = Game.I;
            var a = Away(secs);
            if (a.bundles < 1 || a.secs < 60) return 0;
            double got = 0;
            long left = (long)Math.Min(a.bundles, Pile.I.Remaining * .2);
            for (int tries = 0; tries < 12 && left > 0; tries++)
            {
                var near = new Vector3(UnityEngine.Random.Range(-28f, 28f), 0, UnityEngine.Random.Range(-28f, 28f));
                if (!Pile.I.FindMoney(near, out var at, 7, (uint)tries + 5)) break;
                var h = Pile.I.Take(at, 3.5f, left, false);
                if (h.count == 0) continue;
                left -= h.count;
                var l = new Load();
                l.Add(h);
                got += g.Shred(l, Shredder.I.mouth.position, true, 3);
            }
            g.S.Inc("offline");
            return got;
        }

        /// Until the real crew models land: a round, readable critter.
        static Transform Critter(Mate m, Transform parent)
        {
            var root = new GameObject("Model").transform;
            root.SetParent(parent, false);
            var c = m.id switch {
                "tater" => new Color(.45f, .42f, .4f), "mops" => new Color(.92f, .9f, .88f), "velvet" => new Color(.2f, .18f, .24f),
                "quill" => new Color(.55f, .38f, .25f), "bolt" => new Color(.85f, .45f, .2f), "pip" => new Color(.7f, .7f, .72f),
                _ => new Color(.8f, .78f, .82f)
            };
            var mat = Mats.Lit(c);
            void P(PrimitiveType t, Vector3 p, Vector3 s)
            {
                var g = GameObject.CreatePrimitive(t);
                Destroy(g.GetComponent<Collider>());
                g.transform.SetParent(root, false);
                g.transform.localPosition = p;
                g.transform.localScale = s;
                g.GetComponent<Renderer>().sharedMaterial = mat;
            }
            P(PrimitiveType.Sphere, new Vector3(0, .35f, 0), new Vector3(.55f, .6f, .55f));
            P(PrimitiveType.Sphere, new Vector3(0, .78f, .05f), new Vector3(.42f, .4f, .42f));
            P(PrimitiveType.Sphere, new Vector3(-.15f, 1, 0), new Vector3(.12f, .18f, .08f));
            P(PrimitiveType.Sphere, new Vector3(.15f, 1, 0), new Vector3(.12f, .18f, .08f));
            return root;
        }
    }
}
