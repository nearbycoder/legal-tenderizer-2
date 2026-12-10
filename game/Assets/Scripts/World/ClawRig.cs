using System;
using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// The ceiling gantry. Each claw rides its own bridge across the hall, drops on a target, grabs a huge bite,
    /// and hauls it to the chute over the lobby edge, where it slides down into Gus.
    [DefaultExecutionOrder(-12)]
    public class ClawRig : MonoBehaviour
    {
        public static ClawRig I;
        public GameObject clawPrefab;
        public const float Travel = 11.2f, BridgeY = 12.4f;
        enum St { Idle, Move, Lower, Grab, Raise, Home, Drop }
        class Claw
        {
            public Transform bridge, trolley, head;
            public Transform[] fingers;
            public Quaternion[] rest;
            public bool kit;
            public LineRenderer cable;
            public St st;
            public Vector3 pos, target;
            public float t, open = 1, sway, swayV;
            public bool jackpot, player;
            public Load load;
            public AudioHandle hum;
        }
        readonly List<Claw> claws = new List<Claw>();
        readonly Queue<(Vector3 at, bool player)> orders = new Queue<(Vector3, bool)>();
        float autoT;
        public int Busy { get; private set; }
        public Vector3 Chute => new Vector3(Mathf.Clamp(Shredder.I ? Shredder.I.mouth.position.x : 0, -10, 10), Travel, -VaultLayout.Half + 1.2f);

        void Awake() => I = this;

        /// Queue a dig. A player order jumps the queue and goes to the nearest idle claw.
        public void Order(Vector3 at, bool player)
        {
            var g = Game.I;
            if (!g.St.Has(Stat.UClaw)) return;
            if (!Pile.InBounds(at.x, at.z))
            {
                if (player) Game.Say("The claw only reaches over the pit.", 2.5f, "penny");
                return;
            }
            Claw best = null;
            float bd = 1e9f;
            foreach (var c in claws)
                if (c.st == St.Idle || c.st == St.Home && c.load.count == 0)
                {
                    float d = Vector2.Distance(new Vector2(c.pos.x, c.pos.z), new Vector2(at.x, at.z));
                    if (d < bd)
                    {
                        bd = d;
                        best = c;
                    }
                }
            if (best != null)
                Send(best, at, player);
            else if (orders.Count < 6)
                orders.Enqueue((at, player));
            if (player)
            {
                Sfx.Play("ui_tab", .6f);
                Vfx.Ring(new Vector3(at.x, Pile.I.HeightAt(at.x, at.z) + .05f, at.z), Vfx.Gold, g.St.F(Stat.ClawRadius));
            }
        }
        void Send(Claw c, Vector3 at, bool player)
        {
            c.target = at;
            c.player = player;
            c.st = St.Move;
            c.jackpot = Tools.I && Tools.I.jackpotArmed;
            if (c.jackpot) Tools.I.jackpotArmed = false;
            Sfx.Play("claw_motor_stop", .3f);
        }

        void Update()
        {
            var g = Game.I;
            if (!g) return;
            int want = g.St.Has(Stat.UClaw) ? Mathf.Clamp((int)g.St[Stat.ClawCount], 1, 4) : 0;
            while (claws.Count < want) claws.Add(Build(claws.Count));
            float dt = Mathf.Min(Time.deltaTime, .05f);
            if (dt <= 0 || want == 0) return;
            Busy = 0;
            foreach (var c in claws) Step(c, dt, g);
            // free claws take queued orders, then (with the brain) find their own work
            foreach (var c in claws)
                if (c.st == St.Idle)
                {
                    if (orders.Count > 0)
                    {
                        var o = orders.Dequeue();
                        Send(c, o.at, o.player);
                    }
                    else if (g.St[Stat.AutoClaw] > 0)
                    {
                        autoT += dt;
                        if (autoT < 1.2f / (float)g.St[Stat.AutoClaw]) continue;
                        autoT = 0;
                        var near = new Vector3(UnityEngine.Random.Range(-28f, 28f), 0, UnityEngine.Random.Range(-28f, 28f));
                        if (Pile.I.FindMoney(near, out var at, 7, (uint)UnityEngine.Random.Range(1, 1 << 20))) Send(c, at, false);
                    }
                }
        }

        void Step(Claw c, float dt, Game g)
        {
            float spd = g.St.F(Stat.ClawSpeed) * (Tools.I && Tools.I.overtime > 0 ? 1.6f : 1);
            float hs = 7.5f * spd, vs = 6.5f * spd;
            var home = Chute + new Vector3((claws.IndexOf(c) - (claws.Count - 1) * .5f) * 3.2f, 0, 0);
            float floor = Pile.InBounds(c.pos.x, c.pos.z) ? Pile.I.HeightAt(c.pos.x, c.pos.z) : 0;
            bool moving = false;
            switch (c.st)
            {
                case St.Idle:
                    c.pos = Vector3.MoveTowards(c.pos, home, hs * dt);
                    moving = (c.pos - home).sqrMagnitude > .01f;
                    c.open = Mathf.MoveTowards(c.open, 1, dt * 2);
                    break;
                case St.Move:
                {
                    var to = new Vector3(c.target.x, Travel, c.target.z);
                    c.pos.y = Mathf.MoveTowards(c.pos.y, Travel, vs * dt);
                    c.pos = Vector3.MoveTowards(c.pos, to, hs * dt);
                    moving = true;
                    if ((c.pos - to).sqrMagnitude < .02f)
                    {
                        c.st = St.Lower;
                        Sfx.Play("claw_drop", .7f);
                    }
                    break;
                }
                case St.Lower:
                    c.pos.y = Mathf.MoveTowards(c.pos.y, floor + .35f, vs * 1.4f * dt);
                    c.open = Mathf.MoveTowards(c.open, 1, dt * 4);
                    if (c.pos.y <= floor + .4f)
                    {
                        c.st = St.Grab;
                        c.t = 0;
                    }
                    break;
                case St.Grab:
                    c.t += dt;
                    c.open = Mathf.MoveTowards(c.open, 0, dt * 3.5f * spd);
                    if (c.t > .35f / spd && c.load.count == 0) Bite(c, g);
                    if (c.t > .55f / spd) c.st = St.Raise;
                    break;
                case St.Raise:
                    c.pos.y = Mathf.MoveTowards(c.pos.y, Travel, vs * dt);
                    if (c.pos.y >= Travel - .02f) c.st = c.load.count > 0 ? St.Home : St.Idle;
                    break;
                case St.Home:
                    c.pos = Vector3.MoveTowards(c.pos, home, hs * dt);
                    moving = true;
                    if ((c.pos - home).sqrMagnitude < .02f)
                    {
                        c.st = St.Drop;
                        c.t = 0;
                    }
                    break;
                case St.Drop:
                    c.t += dt;
                    c.open = Mathf.MoveTowards(c.open, 1, dt * 4);
                    if (c.t > .2f && c.load.count > 0) Release(c, g);
                    if (c.t > .5f) c.st = St.Idle;
                    break;
            }
            if (c.st != St.Idle) Busy++;
            // pendulum sway from acceleration, purely visual
            c.swayV += (-c.sway * 30 - c.swayV * 4) * dt + (moving ? (c.st == St.Home ? -1 : 1) * dt * 6 : 0);
            c.sway += c.swayV * dt;
            c.hum ??= Sfx.Loop("claw_move");
            c.hum.Set(moving ? .22f : 0, .9f + spd * .1f);
            Pose(c);
        }

        void Bite(Claw c, Game g)
        {
            double amt = g.St[Stat.ClawSize] * (c.jackpot ? g.St[Stat.JackpotSize] : 1) * g.Mult("speed") *
                         g.Mult("frenzy", false) * (Tools.I && Tools.I.overtime > 0 ? 1.5 : 1);
            float r = g.St.F(Stat.ClawRadius) * (c.jackpot ? 1.6f : 1);
            var at = new Vector3(c.pos.x, 0, c.pos.z);
            var h = Pile.I.Take(at, r, Math.Max(1, (long)amt), true);
            // the magnet pulls in loose bundles around the bite
            if (g.St.Has(Stat.UMagnet) && h.count < (long)amt)
            {
                var h2 = Pile.I.Take(at, r * (1 + .6f * g.St.F(Stat.MagnetPower)), (long)((amt - h.count) * .6), true);
                h.count += h2.count;
                h.value += h2.value;
                if (h2.count > 0)
                {
                    Vfx.Ring(c.pos, Vfx.Mint, r * 2);
                    Sfx.Play("magnet_hum", .45f, .1f);
                }
            }
            if (h.count == 0)
            {
                if (c.player) Game.Say("Nothing there to grab.", 2, "penny");
                Sfx.Play("claw_release", .4f);
                return;
            }
            c.load = new Load();
            c.load.Add(h);
            g.S.Inc("claw");
            g.S.Inc("pillar2");
            Combo.Fed(.4f);
            Sfx.Play("claw_grab");
            if (c.jackpot)
            {
                Vfx.Jackpot(c.pos);
                Sfx.Play("slot_jackpot");
                Player.I.Shake(.2f);
            }
            Vfx.Confetti(c.pos, 14, Vector3.up * 3, 2, .08f, 2, true);
            Fly.Send(c.pos, r, c.head, Vector3.down * .5f, Mathf.Clamp((int)Mathf.Log(h.count + 1, 2), 3, 30), h.denom, h.gold, .4f,
                     .4f, 1, .6f);
        }

        void Release(Claw c, Game g)
        {
            var l = c.load;
            c.load = new Load();
            Sfx.Play("claw_release");
            var gus = Shredder.I;
            Fly.Send(c.head.position, .6f, gus.mouth, Vector3.zero, Mathf.Clamp((int)Mathf.Log(l.count + 1, 2), 4, 40), l.denom,
                     l.gold, 1.0f, 1.5f, .7f, 1);
            StartCoroutine(Later(l, 1.0f));
        }
        System.Collections.IEnumerator Later(Load l, float t)
        {
            yield return new WaitForSeconds(t);
            Game.I.Shred(l, Shredder.I.mouth.position, false, 2);
            Shredder.I.Chew(l.count, l.gold, l.count > Game.I.St[Stat.ClawSize] * 2);
        }

        void Pose(Claw c)
        {
            c.bridge.position = new Vector3(0, BridgeY, c.pos.z);
            c.trolley.position = new Vector3(c.pos.x, BridgeY - .35f, c.pos.z);
            c.head.position = c.pos + new Vector3(Mathf.Sin(c.sway) * .3f, 0, 0);
            c.head.rotation = Quaternion.Euler(0, 0, c.sway * 8);
            for (int i = 0; i < c.fingers.Length; i++)
                if (c.kit)
                {
                    var out2 = c.fingers[i].localPosition;
                    out2.y = 0;
                    var axis = Vector3.Cross(Vector3.down, out2.normalized);
                    c.fingers[i].localRotation = Quaternion.AngleAxis(c.open * 32 - 6, axis) * c.rest[i];
                }
                else
                    c.fingers[i].localRotation = Quaternion.Euler(0, i * 360f / c.fingers.Length, 0) *
                                                 Quaternion.Euler(-12 - c.open * 28, 0, 0);
            c.cable.SetPosition(0, c.trolley.position);
            c.cable.SetPosition(1, c.head.position + Vector3.up * .45f);
        }

        Claw Build(int i)
        {
            var c = new Claw { pos = Chute + Vector3.right * i * 3 };
            var root = new GameObject("Claw" + i).transform;
            root.SetParent(transform, false);
            Material Mat(Color col, float metal)
            {
                var m = new Material(Shader.Find("Universal Render Pipeline/Lit"));
                m.color = col;
                m.SetFloat("_Metallic", metal);
                m.SetFloat("_Smoothness", .55f);
                return m;
            }
            var steel = Mat(new Color(.55f, .56f, .6f), .8f);
            var red = Mat(new Color(.85f, .2f, .18f), .3f);
            var gold = Mat(new Color(1, .75f, .25f), .9f);
            Transform Box(string n, Transform parent, Vector3 p, Vector3 s, Material m, PrimitiveType t = PrimitiveType.Cube)
            {
                var go = GameObject.CreatePrimitive(t);
                Destroy(go.GetComponent<Collider>());
                go.name = n;
                go.transform.SetParent(parent, false);
                go.transform.localPosition = p;
                go.transform.localScale = s;
                go.GetComponent<Renderer>().sharedMaterial = m;
                return go.transform;
            }
            c.bridge = new GameObject("Bridge").transform;
            c.bridge.SetParent(root, false);
            Box("Beam", c.bridge, Vector3.zero, new Vector3(VaultLayout.Half * 2, .35f, .5f), red);
            Box("Rail", c.bridge, new Vector3(0, -.22f, 0), new Vector3(VaultLayout.Half * 2, .08f, .22f), steel);
            c.trolley = new GameObject("Trolley").transform;
            c.trolley.SetParent(root, false);
            Box("Cart", c.trolley, Vector3.zero, new Vector3(.9f, .45f, .9f), steel);
            Box("Light", c.trolley, new Vector3(0, -.25f, 0), new Vector3(.2f, .1f, .2f), gold);
            if (clawPrefab)
            {
                // the casino claw comes as one kit: split it into bridge, trolley, cable and head
                var kit = Instantiate(clawPrefab, root).transform;
                Transform Part(string n)
                {
                    foreach (var t in kit.GetComponentsInChildren<Transform>(true))
                        if (t.name == n)
                            return t;
                    return null;
                }
                foreach (Transform t in c.bridge) Destroy(t.gameObject);
                foreach (Transform t in c.trolley) Destroy(t.gameObject);
                var sec = Part("GantrySection");
                if (sec)
                {
                    for (int k = 0; k < Mathf.RoundToInt(VaultLayout.Half * 2); k++)
                    {
                        var s2 = Instantiate(sec.gameObject, c.bridge).transform;
                        s2.localPosition = new Vector3(-VaultLayout.Half + .5f + k, .4f, 0);
                        s2.localRotation = sec.localRotation;
                    }
                    sec.gameObject.SetActive(false);
                }
                var end = Part("GantryEnd");
                if (end)
                {
                    end.SetParent(c.bridge, false);
                    end.localPosition = new Vector3(VaultLayout.Half - .5f, .4f, 0);
                    var e2 = Instantiate(end.gameObject, c.bridge).transform;
                    e2.localPosition = new Vector3(-VaultLayout.Half + .5f, .4f, 0);
                    e2.localRotation = Quaternion.Euler(0, 180, 0) * end.localRotation;
                }
                var rail = Part("GantryRail");
                if (rail) rail.gameObject.SetActive(false);
                var tr = Part("Trolley");
                if (tr)
                {
                    tr.SetParent(c.trolley, false);
                    tr.localPosition = new Vector3(0, .35f, 0);
                }
                var cable = Part("Cable");
                if (cable) cable.gameObject.SetActive(false);
                c.head = new GameObject("Head").transform;
                c.head.SetParent(root, false);
                var f = new List<Transform>();
                var rests = new List<Quaternion>();
                foreach (var n in new[] { "Head", "Lamp", "Finger0", "Finger1", "Finger2", "Finger3" })
                {
                    var t = Part(n);
                    if (!t) continue;
                    var lp = t.localPosition + new Vector3(0, 1.86f, 0);
                    t.SetParent(c.head, false);
                    t.localPosition = lp;
                    if (n.StartsWith("Finger"))
                    {
                        f.Add(t);
                        rests.Add(t.localRotation);
                    }
                }
                c.fingers = f.ToArray();
                c.rest = rests.ToArray();
                kit.gameObject.SetActive(false);
                c.kit = true;
            }
            else
            {
                c.head = new GameObject("Head").transform;
                c.head.SetParent(root, false);
                Box("Hub", c.head, new Vector3(0, .35f, 0), new Vector3(.75f, .35f, .75f), red, PrimitiveType.Cylinder);
                Box("Cap", c.head, new Vector3(0, .6f, 0), new Vector3(.35f, .12f, .35f), gold, PrimitiveType.Sphere);
                c.fingers = new Transform[3];
                for (int k = 0; k < 3; k++)
                {
                    var piv = new GameObject("Finger" + k).transform;
                    piv.SetParent(c.head, false);
                    piv.localPosition = new Vector3(0, .2f, 0);
                    var arm = Box("Arm", piv, new Vector3(0, -.35f, .25f), new Vector3(.12f, .7f, .1f), steel);
                    Box("Tip", arm, new Vector3(0, -.5f, -.8f), new Vector3(1, .3f, 2.2f), gold);
                    c.fingers[k] = piv;
                }
            }
            c.cable = new GameObject("Cable").AddComponent<LineRenderer>();
            c.cable.transform.SetParent(root, false);
            c.cable.positionCount = 2;
            c.cable.widthMultiplier = .05f;
            c.cable.sharedMaterial = steel;
            c.cable.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            Pose(c);
            return c;
        }
    }
}
