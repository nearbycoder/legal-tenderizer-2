using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// Gus: the shredder with feelings.
    public class Shredder : MonoBehaviour
    {
        public static Shredder I;
        public static readonly int Em = Shader.PropertyToID("_Emission");
        public Transform model, mouth, chute;
        /// Gus's later forms. A missing one keeps the previous body, just bigger.
        public Transform[] forms = new Transform[0];
        int form;
        public float heat; // 0 idle, 1 red hot

        Puppet rig;
        readonly Blink blink = new Blink();
        /// A light on Gus's body with its own material, so he stays on the SRP Batcher (a property block takes a renderer off it).
        class Lamp
        {
            public Material m;
            public Color c;
        }
        readonly List<Lamp> meters = new List<Lamp>();
        Lamp bulbs, strips, beacons;
        Light glow;
        Vector3 baseScale, basePos;
        Vector2 look;
        float bounce, bounceV, confetti, confAcc, happy, love, jaw, jawV, hungry, sulk, idle;
        bool feeding;
        static readonly string[] Eyes = { "EyeL", "EyeR" };

        void Awake()
        {
            I = this;
            Rig();
            glow = mouth.GetComponentInChildren<Light>();
        }
        void Start()
        {
            if (Game.I && Game.I.S != null) Evolve((int)Game.I.St[Stat.GusForm]);
        }
        void Rig()
        {
            rig = new Puppet(model);
            bulbs = L(R("Bulbs"));
            strips = L(R("Strips"));
            beacons = L(R("Beacons"));
            var ms = new List<Renderer>();
            foreach (var t in model.GetComponentsInChildren<Transform>())
                if (t.name.StartsWith("Meter") && t.TryGetComponent(out Renderer r)) ms.Add(r);
            ms.Sort((a, b) => string.CompareOrdinal(a.name, b.name));
            meters.Clear();
            foreach (var r in ms) meters.Add(L(r));
            baseScale = model.localScale;
            basePos = model.localPosition;
        }
        static Lamp L(Renderer r) => r && r.sharedMaterial && r.sharedMaterial.HasProperty(Em)
                                         ? new Lamp { m = r.material, c = r.sharedMaterial.GetColor(Em) }
                                         : null;
        /// Swap to a bigger, shinier Gus.
        public void Evolve(int f)
        {
            if (f == form && f > 0) return;
            Transform body = model;
            for (int i = Mathf.Min(f, forms.Length) - 1; i >= 0; i--)
                if (forms[i])
                {
                    body = forms[i];
                    break;
                }
            int have = 0;
            for (int i = 0; i < Mathf.Min(f, forms.Length); i++)
                if (forms[i])
                    have = i + 1;
            if (body != model)
            {
                model.localScale = baseScale;
                model.localPosition = basePos;
                model.gameObject.SetActive(false);
                body.gameObject.SetActive(true);
                model = body;
                Rig();
            }
            // forms without their own model grow instead
            float grow = 1 + .1f * (f - have);
            baseScale = model.localScale = baseScale * (grow / Mathf.Max(.01f, growNow));
            growNow = grow;
            form = f;
            Fit();
        }
        // each form's real size: how wide and how tall it is next to the original
        static readonly float[] FormWide = { 1, 1.08f, 1.16f, 1.16f, 1.82f }, FormTall = { 1, 1.08f, 1.16f, 1.25f, 1.4f };
        float wide = 1, tall = 1;
        Vector3 chuteHome;
        /// The collider you bump into, the box you aim at and the chute all follow Gus as he grows.
        void Fit()
        {
            int k = Mathf.Clamp(form, 0, FormWide.Length - 1);
            wide = FormWide[k] * growNow;
            tall = FormTall[k] * growNow;
            if (!col)
            {
                var g = GameObject.Find("GusCol");
                col = g ? g.GetComponent<BoxCollider>() : null;
            }
            if (col)
            {
                col.size = new Vector3(4.4f * wide, 2.9f * tall, 2.3f * Mathf.Min(tall, 1.3f));
                col.transform.position = new Vector3(transform.position.x, 1.4f * tall, -46.7f - (Mathf.Min(tall, 1.3f) - 1) * 1.1f);
            }
            if (chute)
            {
                if (chuteHome == Vector3.zero) chuteHome = chute.localPosition;
                chute.localPosition = new Vector3(chuteHome.x * Mathf.Max(1, wide * .95f), chuteHome.y * tall, chuteHome.z);
            }
        }
        BoxCollider col;
        float growNow = 1;
        Renderer R(string n) => rig[n] ? rig[n].GetComponent<Renderer>() : null;

        public bool Aimed(Ray r)
        {
            var local = new Ray(transform.InverseTransformPoint(r.origin), transform.InverseTransformDirection(r.direction));
            return new Bounds(new Vector3(0, 1.45f * tall, .2f), new Vector3(4.6f * wide, 3.3f * tall, 2.2f)).IntersectRay(local, out float d) &&
                   d < 5.2f + (wide - 1) * 1.5f;
        }
        public bool Eating => feeding;
        public bool EatingGold { get; private set; }
        public bool Sulking => sulk > .8f;
        public void Feeding(bool f)
        {
            if (f && !feeding) Sfx.Play("gulp", .7f);
            feeding = f;
            if (f) idle = 0;
        }

        float burp;
        /// `w` weighs a small chew: the Dozer feeds him every frame, each frame counting as its share of a 60 fps frame.
        public void Chew(long n, bool gold, bool big = false, float w = 1)
        {
            heat = Mathf.Min(1, heat + (big ? .6f : .06f * w));
            bounceV += big ? 4.5f : .9f * w;
            jawV -= big ? 5 : 1.1f * w;
            happy = 1.4f;
            idle = 0;
            confetti += big ? 70 : (5 + Mathf.Log10(n + 1)) * w;
            EatingGold = gold;
            if (gold) Vfx.Spark(mouth.position, Mathf.RoundToInt(6 * w), Vfx.Gold, 3);
            Sfx.Play(big ? "chomp" : "shred", big ? 1 : .55f, .1f);
            burp += big ? 1 : .004f * w;
            if (burp >= 1 && !big)
            {
                burp = 0;
                Sfx.Play("gus_burp", .7f, .12f);
            }
            if (big)
            {
                Vfx.Spark(mouth.position + transform.forward, 30, Vfx.Mint, 4, .25f);
                Player.I.Shake(.35f);
            }
        }
        public void Pat()
        {
            love = 2.4f;
            bounceV += 2.4f;
            idle = 0;
            Sfx.Play("purr");
            Talk.Pat();
            Vfx.Spark(transform.TransformPoint(new Vector3(0, 3.7f, .9f)), 16, new Color(1, .45f, .55f), 1.6f, .3f, 1.2f);
        }

        /// Only touches the material when the colour moves by more than about 1%.
        static void Glow(Lamp l, Color c)
        {
            if (l == null || Mathf.Abs(c.r - l.c.r) + Mathf.Abs(c.g - l.c.g) + Mathf.Abs(c.b - l.c.b) <= .01f * (l.c.r + l.c.g + l.c.b))
                return;
            l.c = c;
            l.m.SetColor(Em, c);
        }

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, .05f), t = Time.time;
            if (dt <= 0) return;
            heat = Mathf.MoveTowards(heat, 0, dt * (feeding ? .05f : .28f));
            happy -= dt;
            love -= dt;
            idle += dt;

            // ---- rollers, rattle and squash
            float spin = (40 + 900 * heat + (feeding ? 260 : 0)) * dt;
            if (rig["RollerA"])
            {
                rig["RollerA"].Rotate(transform.right, spin, Space.World);
                rig["RollerB"].Rotate(transform.right, -spin, Space.World);
            }
            bounceV += (-bounce * 210 - bounceV * 13) * dt;
            bounce += bounceV * dt;
            float rattle = feeding ? Mathf.Sin(t * 52) * .006f * (1 + heat) : 0;
            float s = Mathf.Clamp(bounce * .10f + Mathf.Sin(t * 1.7f) * .006f + rattle, -.12f, .12f);
            model.localScale = new Vector3(baseScale.x * (1 + s), baseScale.y * (1 - s), baseScale.z * (1 + s * .5f));
            model.localPosition = basePos + new Vector3(rattle, 0, 0);

            // ---- mood: hungry when you carry a lot near him, sulky when ignored
            var g = Game.I;
            var pl = Player.I;
            float near = pl ? Vector3.Distance(pl.transform.position, transform.position) : 99;
            float load = g ? Mathf.Clamp01((float)((g.hand.count + g.bag.count) / System.Math.Max(1.0, g.HandCap))) : 0;
            hungry = Mathf.Lerp(hungry, !feeding && near < 12 ? load : 0, 1 - Mathf.Exp(-3 * dt));
            sulk = Mathf.Lerp(sulk, idle > 45 && near < 14 && !feeding && love < 0 ? 1 : 0, 1 - Mathf.Exp(-1.5f * dt));

            // ---- jaw: chewing, speaking, drooling after your money
            bool speaks = Voice.Talking && Voice.Who == "gus";
            float open = feeding  ? .075f + Mathf.Sin(t * 19) * .065f
                         : speaks ? Voice.Mouth() * .14f
                                  : hungry * (.085f + Mathf.Sin(t * 2.4f) * .03f) - sulk * .03f;
            jawV += ((open - jaw) * 420 - jawV * 26) * dt;
            jaw += jawV * dt;
            rig.Shift("Jaw", 0, -Mathf.Clamp(jaw, -.035f, .12f));

            // ---- eyes follow you, or the food
            if (pl)
            {
                var d = transform.InverseTransformPoint(pl.cam.transform.position) - new Vector3(0, 3.1f, .8f);
                d.Normalize();
                look = Vector2.Lerp(look, new Vector2(d.x, feeding ? -.75f : d.y), 1 - Mathf.Exp(-7 * dt));
            }
            float pupil = 1 + .20f * hungry + .12f * Mathf.Clamp01(happy) - .14f * sulk;
            foreach (var e in Eyes)
            {
                rig.Shift(e, look.x * .07f, look.y * .06f);
                rig.Scale(e, pupil);
            }
            float lid = Mathf.Max(blink.Tick(dt) * .36f, love > 0 ? .30f : happy > 0 ? .05f : sulk * .17f);
            rig.Shift("LidL", 0, -lid);
            rig.Shift("LidR", 0, -lid);
            float lift = love > 0    ? .09f
                         : happy > 0 ? .06f
                                     : hungry * .05f - sulk * .12f,
                  roll = hungry * -15 + sulk * 20 - (love > 0 ? 5 : 0);
            lift += Mathf.Sin(t * 1.3f) * .008f + (feeding ? Mathf.Sin(t * 19 + 1) * .012f : 0);
            rig.Shift("BrowL", 0, lift);
            rig.Shift("BrowR", 0, lift);
            rig.Turn("BrowL", 0, 0, -roll);
            rig.Turn("BrowR", 0, 0, roll);

            // ---- lights
            Glow(bulbs, new Color(1, .72f, .32f) * (1.4f + heat * 2.6f + Mathf.Sin(t * 9) * .4f * heat));
            Glow(strips, Color.Lerp(new Color(.1f, .9f, .45f), new Color(1, .55f, .12f), heat) * (1 + heat * 2));
            Glow(beacons, new Color(1, .12f, .06f) * (heat > .85f ? 3.5f * (Mathf.Sin(t * 14) * .5f + .5f) : .25f));
            for (int i = 0; i < meters.Count; i++)
            {
                float on = Mathf.Clamp01(heat * meters.Count - i + (feeding ? Mathf.Sin(t * 12 + i) * .4f : 0));
                Glow(meters[i],
                     Color.Lerp(new Color(.2f, 1, .45f), new Color(1, .2f, .08f), i / (float)meters.Count) * (.12f + on * 3));
            }
            if (glow) glow.intensity = (1.6f + heat * 14 + (feeding ? 3 + Mathf.Sin(t * 40) * 1.2f : 0)) * Gfx.LampDim;

            // ---- confetti: a steady stream at any frame rate, never more than is owed
            confetti = Mathf.Min(confetti, 240);
            confAcc = Mathf.Min(confAcc + confetti * dt * 4, Mathf.Min(10, confetti));
            int n = (int)confAcc;
            if (n > 0)
            {
                confAcc -= n;
                confetti -= n;
                Vfx.Confetti(chute.position, n, chute.forward * 3.4f, .9f, .06f, 3.5f, Random.value < .75f);
            }
        }
    }
}
