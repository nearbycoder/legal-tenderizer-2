using System;
using UnityEngine;

namespace LT
{
    /// Penny's ride-on Dozer, and later the Harvester. Drive into the pile, the blade fills the hopper, dump it at Gus.
    [DefaultExecutionOrder(-15)]
    public class Dozer : MonoBehaviour
    {
        public static Dozer I;
        public static bool Driving => I && I.driving;
        public Transform dozerModel, harvesterModel;
        public Load hopper;
        public bool driving;
        public float speed, yaw;
        public Vector3 Seat => transform.TransformPoint(Harvester ? new Vector3(0, 1.4f, .3f) : new Vector3(0, .72f, -.3f));
        public Vector3 BladePoint => transform.TransformPoint(new Vector3(0, 0, Harvester ? 2f : 1.4f));
        public double Cap => Game.I.St[Stat.HopperCap];
        public bool Full => hopper.count >= (long)Cap;
        public bool Harvester => Game.I.St.Has(Stat.UHarvester);
        Transform blade, bin, reel, beacon;
        Transform[] wheels = new Transform[0];
        Vector3 park = new Vector3(7.5f, 0, -38.5f);
        float parkYaw = 200, take, vis, dumpT, autoT, tilt, roll, dumpTip, beaconT, spin, lastTip, flyAcc;
        double dumpAcc;
        AudioHandle engine;
        // starts true so the first Update hides a Dozer that isn't bought yet
        bool shown = true, fed;
        /// The frame USE got you out, so the same press doesn't also use whatever is in front of you.
        public static int OutFrame = -1;

        void Awake() => I = this;
        void Start()
        {
            if (!dozerModel) dozerModel = Placeholder();
            transform.position = park;
            yaw = parkYaw;
            transform.rotation = Quaternion.Euler(0, yaw, 0);
            Rig();
            World.I.usables.Add(new Usable { t = transform, off = new Vector3(0, 1, 0), range = 3.4f,
                                             prompt = () => driving || !shown ? null
                                                            : Harvester       ? "Drive the Harvester"
                                                                              : "Drive the Dozer",
                                             use = Mount });
        }
        void Rig()
        {
            var m = Harvester && harvesterModel ? harvesterModel : dozerModel;
            if (dozerModel) dozerModel.gameObject.SetActive(m == dozerModel);
            if (harvesterModel) harvesterModel.gameObject.SetActive(m == harvesterModel);
            blade = bin = reel = beacon = chute = steer = null;
            var w = new System.Collections.Generic.List<Transform>();
            var tr = new System.Collections.Generic.List<Material>();
            foreach (var t in m.GetComponentsInChildren<Transform>(true))
            {
                if (t.name == "Blade") blade = t;
                if (t.name == "Hopper") bin = t;
                if (t.name == "Reel") reel = t;
                if (t.name == "Beacon") beacon = t;
                if (t.name == "Chute") chute = t;
                if (t.name == "Wheel") steer = t;
                if (t.name.StartsWith("Wheel") && t.name != "Wheel") w.Add(t);
                if (t.name.StartsWith("Track") && t.TryGetComponent<Renderer>(out var r) && r.sharedMaterial.HasProperty("_MainTex"))
                    tr.Add(r.material); // only a textured tread can scroll; the modelled ones are plain metal
            }
            wheels = w.ToArray();
            tracks = tr.ToArray();
            bladeRest = blade ? blade.localRotation : Quaternion.identity;
            binRest = bin ? bin.localRotation : Quaternion.identity;
            chuteRest = chute ? chute.localRotation : Quaternion.identity;
            steerRest = steer ? steer.localRotation : Quaternion.identity;
            CabCut(m);
        }
        /// The Harvester's canopy wraps the driver's head. While driving, draw the body without it (keeping its shadow).
        MeshRenderer body, cab;
        readonly System.Collections.Generic.List<Renderer> overhead = new System.Collections.Generic.List<Renderer>();
        void CabCut(Transform m)
        {
            if (cab) Destroy(cab.gameObject);
            body = cab = null;
            if (cabOn)
                foreach (var r in overhead)
                    if (r) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            cabOn = false;
            overhead.Clear();
            // the hopper sits square in the driver's eyeline (and tips right up in front of it when dumping); the HUD shows
            // its fill and the money visibly flies into Gus
            if (bin)
                foreach (var r in bin.GetComponentsInChildren<Renderer>(true)) overhead.Add(r);
            if (m != harvesterModel) return;
            // anything perched on the canopy (the beacon) would float in front of the driver's eyes
            foreach (var r in m.GetComponentsInChildren<Renderer>(true))
                if (r.name != "Body" && r.bounds.min.y - transform.position.y > 2.2f && !overhead.Contains(r)) overhead.Add(r);
            foreach (var r in m.GetComponentsInChildren<MeshRenderer>(true))
            {
                var mats = r.sharedMaterials;
                var mf = r.GetComponent<MeshFilter>();
                if (!mf || !mf.sharedMesh || mf.sharedMesh.subMeshCount != mats.Length) continue;
                var cut = new System.Collections.Generic.List<int>();
                for (int i = 0; i < mats.Length; i++)
                    if (mats[i] && (mats[i].name.StartsWith("Enamel_Cream") || mats[i].name.StartsWith("Enamel_Coral"))) cut.Add(i);
                if (cut.Count == 0) continue;
                var mesh = Instantiate(mf.sharedMesh);
                foreach (int i in cut) mesh.SetTriangles(new int[0], i, false);
                var g = new GameObject("CabView");
                g.transform.SetParent(r.transform, false);
                g.AddComponent<MeshFilter>().sharedMesh = mesh;
                cab = g.AddComponent<MeshRenderer>();
                cab.sharedMaterials = mats;
                cab.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                cab.enabled = false;
                body = r;
                return;
            }
        }
        bool cabOn;
        void CabView(bool on)
        {
            if (cabOn == on) return;
            cabOn = on;
            var mode = on ? UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly : UnityEngine.Rendering.ShadowCastingMode.On;
            foreach (var r in overhead)
                if (r) r.shadowCastingMode = mode;
            if (!cab) return;
            cab.enabled = on;
            body.shadowCastingMode = mode;
        }
        bool wasHarvester;
        Transform chute, steer;
        Material[] tracks = new Material[0];
        Quaternion bladeRest, binRest, chuteRest, steerRest;
        float trackV, steerAng;
        public float SteerAngle => steerAng;
        /// Dumped money leaves from the nose, ahead of the driver, so it flies away from the camera instead of through it.
        Vector3 DumpFrom => transform.TransformPoint(new Vector3(0, 1.1f, 1.5f));

        public void Mount()
        {
            if (!Game.I.St.Has(Stat.UDozer)) return;
            Player.I.riding = null; // can't hang off a drone and drive at once
            driving = true;
            Player.I.yaw = yaw;
            Player.I.pitch = 12;
            Sfx.Play("dozer_start");
            Game.Dirty();
            if (Game.I.S.Get("drove") == 0)
            {
                Game.I.S.Inc("drove");
                Game.Say(Harvester ? "Reel's spinning. Go get 'em." : "Push into the pile, the hopper fills itself. Bring it back to Gus to dump it.", 6, "penny");
            }
        }
        public void Dismount()
        {
            if (!driving) return;
            driving = false;
            OutFrame = Time.frameCount;
            // out on the left, unless that's a wall: then the right, then behind
            var p = transform.TransformPoint(new Vector3(-1.4f, 0, 0));
            if (Out(p.x, p.z) > 0) p = transform.TransformPoint(new Vector3(1.4f, 0, 0));
            if (Out(p.x, p.z) > 0) p = transform.TransformPoint(new Vector3(0, 0, -2.2f));
            p.y = Player.Ground(p.x, p.z) + .1f;
            Player.I.Teleport(p);
            Player.I.yaw = yaw;
            Game.Dirty();
        }
        static bool Inside(float x, float z) => Out(x, z) <= 0;
        /// How far past the drivable area a point is (0 inside): the vault, plus the lobby strip by Gus.
        static float Out(float x, float z)
        {
            float v = Mathf.Max(Mathf.Abs(x) - (VaultLayout.Half - 1.3f), Mathf.Abs(z) - (VaultLayout.Half - 1.3f));
            float l = Mathf.Max(Mathf.Abs(x) - (VaultLayout.LobbyHalfX - 1.5f),
                                Mathf.Max(z - (-VaultLayout.Half + 2), VaultLayout.LobbyBackZ + 2.5f - z));
            return Mathf.Max(0, Mathf.Min(v, l));
        }
        /// May the dozer move from p to n? Anything that doesn't take it further out of bounds is fine, so it can never get
        /// wedged once it's past the line.
        static bool CanGo(Vector3 p, Vector3 n)
        {
            float o = Out(n.x, n.z);
            return o <= 0 || o < Out(p.x, p.z) - .0001f;
        }

        void Update()
        {
            var g = Game.I;
            if (!g) return;
            bool own = g.St.Has(Stat.UDozer);
            if (own != shown)
            {
                shown = own;
                foreach (Transform c in transform) c.gameObject.SetActive(own);
                if (own) Rig();
            }
            if (!own) return;
            if (Harvester != wasHarvester)
            {
                wasHarvester = Harvester;
                Rig();
                // the engine loop belongs to the old machine: make a new one below
                if (engine != null)
                {
                    if (engine.s) Destroy(engine.s);
                    AudioHandle.All.Remove(engine);
                    engine = null;
                }
            }
            float dt = Mathf.Min(Time.deltaTime, .05f);
            if (dt <= 0) return;
            engine ??= Sfx.Loop(Harvester ? "harvester_loop" : "dozer_loop");
            engine.Set(driving ? .35f + Mathf.Abs(speed) / 9 : 0, .8f + Mathf.Abs(speed) * .06f + (Tools.I.nitro > 0 ? .25f : 0));
            if (driving && (!g.playing || Director.I.Busy)) Dismount();
            if (driving)
                Drive(dt, g);
            else
            {
                speed = Mathf.MoveTowards(speed, 0, dt * 12);
                // a climb you got out of halfway still finishes
                if (hopT > 0) Hop(dt);
                else Settle(dt);
            }
            Animate(dt);
            Dump(dt, g);
        }

        void Drive(float dt, Game g)
        {
            if (In.Interact || In.JumpDown)
            {
                Dismount();
                return;
            }
            var m = In.Move;
            float top = g.St.F(Stat.DozerSpeed) * (Tools.I.nitro > 0 ? 1.7f : 1) * Mathf.Lerp(1, g.SpeedMult, .5f);
            float want = m.y * top * (m.y < 0 ? .55f : 1);
            float pushing = speed > .5f && !Full && Pile.I.CountAt(BladePoint.x, BladePoint.z) > 0 ? 1 : 0;
            speed = Mathf.MoveTowards(speed, want * (1 - pushing * .25f), dt * (Mathf.Abs(want) > Mathf.Abs(speed) ? 9 : 14));
            float turn = m.x * (70 + Mathf.Abs(speed) * 6) * dt * (speed < -.1f ? -1 : 1);
            if (Mathf.Abs(speed) < .2f) turn = m.x * 80 * dt;
            yaw = Mathf.Repeat(yaw + turn, 360);
            Player.I.yaw += turn;
            var p = transform.position;
            var fwd = Quaternion.Euler(0, yaw, 0) * Vector3.forward;
            var next = p + fwd * speed * dt;
            float here = Ground(p.x, p.z), there = Ground(next.x, next.z);
            if (hopT > 0)
            {
                Hop(dt);
                return;
            }
            if (!CanGo(p, next) && there - here <= 1.1f)
            {
                // grazing a wall: slide along it instead of stopping dead
                var sx = new Vector3(next.x, p.y, p.z);
                var sz = new Vector3(p.x, p.y, next.z);
                bool ax = Mathf.Abs(next.x - p.x) > Mathf.Abs(next.z - p.z);
                var a = ax ? sx : sz;
                var b = ax ? sz : sx;
                if (CanGo(p, a) && Ground(a.x, a.z) - here <= 1.1f && (a - p).sqrMagnitude > (next - p).sqrMagnitude * .12f) next = a;
                else if (CanGo(p, b) && Ground(b.x, b.z) - here <= 1.1f && (b - p).sqrMagnitude > (next - p).sqrMagnitude * .12f) next = b;
                if (next != p + fwd * speed * dt) speed *= 1 - dt * 2;
                there = Ground(next.x, next.z);
            }
            if (!CanGo(p, next) || there - here > 1.1f)
            {
                // a ledge no taller than a terrace: keep pushing and the dozer winches itself up onto it
                var up = p + fwd * 2.2f;
                float ledge = Ground(up.x, up.z);
                if (Inside(up.x, up.z) && want > 0 && ledge - here <= VaultLayout.Drop + .6f && ledge - here > 1.1f)
                {
                    winch += dt;
                    speed = 0;
                    if (winch > .45f)
                    {
                        winch = 0;
                        hopFrom = p;
                        hopTo = new Vector3(up.x, ledge, up.z);
                        hopT = .001f;
                        Sfx.Play("claw_grab", .6f, .1f);
                        Sfx.Play("dozer_start", .5f);
                        Vfx.Dust(p + fwd * 1.2f, 8, new Color(.7f, .65f, .55f, .4f), 4, 1.6f, 1.2f);
                        g.S.Inc("winch");
                    }
                    transform.position = p;
                    return;
                }
                winch = 0;
                speed *= -.25f;
                Player.I.Shake(.15f);
                Sfx.Play("dozer_hit", .6f);
                next = p;
            }
            else
                winch = 0;
            float gy = Ground(next.x, next.z);
            next.y = Mathf.Lerp(p.y, gy, 1 - Mathf.Exp(-14 * dt));
            if (next.y < gy - .3f) next.y = gy;
            float moved = Vector3.Distance(new Vector3(p.x, 0, p.z), new Vector3(next.x, 0, next.z));
            g.S.Inc("drive", moved);
            transform.position = next;
            // tilt with the ground under the tracks
            float front = Ground(next.x + fwd.x * 1.1f, next.z + fwd.z * 1.1f), back = Ground(next.x - fwd.x * 1.1f, next.z - fwd.z * 1.1f);
            var right = Quaternion.Euler(0, yaw, 0) * Vector3.right;
            float l = Ground(next.x - right.x * .8f, next.z - right.z * .8f), r = Ground(next.x + right.x * .8f, next.z + right.z * .8f);
            tilt = Mathf.Lerp(tilt, Mathf.Clamp(Mathf.Atan2(back - front, 2.2f) * Mathf.Rad2Deg, -25, 25), 1 - Mathf.Exp(-8 * dt));
            roll = Mathf.Lerp(roll, Mathf.Clamp(Mathf.Atan2(l - r, 1.6f) * Mathf.Rad2Deg, -18, 18), 1 - Mathf.Exp(-8 * dt));
            transform.rotation = Quaternion.Euler(tilt, yaw, roll);
            if (pushing > 0) Push(dt, g);
            if (Full && Time.time - lastTip > (g.S.Get("hoppertips") < 6 ? 12 + 6 * (float)g.S.Get("hoppertips") : 300) && !g.St.Has(Stat.UAutoDump))
            {
                lastTip = Time.time;
                g.S.Inc("hoppertips");
                Game.Say("Hopper's full! Back to Gus with it.", 3, "penny");
            }
        }
        float winch, hopT;
        Vector3 hopFrom, hopTo;
        /// The ledge climb: nose up, haul over the lip, thump down on the terrace above.
        void Hop(float dt)
        {
            hopT += dt / .75f;
            float k = Mathf.Clamp01(hopT);
            float lift = Mathf.SmoothStep(0, 1, Mathf.Clamp01(k * 1.6f));
            float across = Mathf.SmoothStep(0, 1, Mathf.Clamp01((k - .35f) / .65f));
            var pos = Vector3.Lerp(hopFrom, hopTo, across);
            pos.y = Mathf.Lerp(hopFrom.y, hopTo.y, lift) + Mathf.Sin(k * Mathf.PI) * .35f;
            transform.position = pos;
            tilt = Mathf.Lerp(tilt, k < .6f ? -28 : 0, 1 - Mathf.Exp(-10 * dt));
            transform.rotation = Quaternion.Euler(tilt, yaw, roll);
            if (hopT >= 1)
            {
                hopT = 0;
                transform.position = hopTo;
                Player.I.Shake(.25f);
                Sfx.Play("dozer_hit", .8f);
                Vfx.Dust(hopTo, 10, new Color(.7f, .65f, .55f, .4f), 5, 2, 1.4f);
            }
        }
        /// A parked dozer rides the pile: a delivery poured on top of it used to bury it until the crew dug it out.
        void Settle(float dt)
        {
            var p = transform.position;
            if (hopT > 0 || !Pile.InBounds(p.x, p.z)) return;
            float gy = Ground(p.x, p.z);
            if (Mathf.Abs(gy - p.y) < .3f) return;
            p.y = Mathf.MoveTowards(p.y, gy, dt * Mathf.Max(3, Mathf.Abs(gy - p.y) * 4));
            transform.position = p;
        }
        static float Ground(float x, float z) => Pile.InBounds(x, z) ? Pile.I.HeightAt(x, z) : 0;

        void Push(float dt, Game g)
        {
            g.FlowTick(); // every pushing frame, like the tools, so FLOW builds at the same rate at any frame rate
            take += dt;
            if (take < .07f) return;
            float t = take;
            take = 0;
            double rate = g.St[Stat.DozerRate] * (Harvester ? 1.6 * g.St[Stat.ReelRate] : 1) *
                          (Tools.I.nitro > 0 ? g.St[Stat.NitroPower] : 1) * Mathf.Clamp01(Mathf.Abs(speed) / 2.5f) *
                          (1 + g.flow) * g.Mult("speed") * g.Mult("frenzy", false);
            long amt = Math.Min((long)Cap - hopper.count, Math.Max(1, (long)(rate * t)));
            if (amt <= 0) return;
            var h = Pile.I.Take(BladePoint, g.St.F(Stat.DozerWidth), amt, true);
            if (h.count == 0) return;
            hopper.Add(h);
            In.Rumble(.12f, .18f, .08f);
            vis += t * 40;
            int n = (int)vis;
            vis -= n;
            Fly.Send(BladePoint, g.St.F(Stat.DozerWidth) * .6f, bin ? bin : transform, new Vector3(0, .4f, 0), n, h.denom,
                     h.gold, .45f, .9f, 1, .7f);
            if (UnityEngine.Random.value < .4f) Vfx.Confetti(BladePoint, 3, Vector3.up * 2 + transform.forward, 1.5f, .06f, 1.2f, true);
            if (h.gold) Vfx.Spark(BladePoint, 3, Vfx.Gold, 2.5f);
            if (UnityEngine.Random.value < .3f) Sfx.Play("scoop", .4f, .15f);
        }

        /// Near Gus the hopper tips itself into his mouth. With the chute it fires itself across the vault when full.
        void Dump(float dt, Game g)
        {
            var gus = Shredder.I;
            if (!gus || hopper.count <= 0)
            {
                dumpTip = Mathf.MoveTowards(dumpTip, 0, dt * 2);
                Unfeed(gus);
                return;
            }
            var mouth = gus.mouth.position;
            float d = Vector2.Distance(new Vector2(transform.position.x, transform.position.z), new Vector2(mouth.x, mouth.z));
            bool near = d < 7.5f;
            if (near)
            {
                dumpTip = Mathf.MoveTowards(dumpTip, 1, dt * 3);
                gus.Feeding(true);
                fed = true;
                double rate = Cap / 2.2 * g.St[Stat.DumpSpeed] * g.Mult("shred");
                dumpAcc += rate * dt;
                dumpT += dt;
                // Gus chews every frame, weighted by the frame's share of a 60 fps frame, so his jaw keeps one rhythm at any
                // frame rate. The money is paid in .07 s ticks like a hand deposit, so crit rolls and the flying money don't
                // scale with frame rate either; w is how many 60 fps frames a tick stands for
                gus.Chew((long)Math.Min(rate / 60, hopper.count), hopper.gold, false, dt * 60);
                if (dumpAcc < 1 || dumpT < .07f) return;
                float t = dumpT, w = t * 60;
                dumpT = 0;
                long n = (long)Math.Min(dumpAcc, hopper.count);
                dumpAcc -= n;
                var l = hopper.Take(Math.Max(1, n));
                g.Shred(l, mouth, false, 1);
                Combo.Fed(t * 2.5f);
                flyAcc += w * Mathf.Clamp((int)Mathf.Log(l.count / w + 1, 3), 1, 10);
                int f = (int)flyAcc;
                flyAcc -= f;
                Fly.Send(DumpFrom, .4f, gus.mouth, Vector3.zero, f, l.denom, l.gold, .5f, 1.2f, 1, 1);
                if (hopper.count <= 0)
                {
                    g.S.Inc("dump");
                    Sfx.Play("dozer_dump");
                    dumpAcc = 0;
                    dumpT = 0;
                    Unfeed(gus);
                }
                return;
            }
            Unfeed(gus);
            dumpTip = Mathf.MoveTowards(dumpTip, 0, dt * 2);
            if (Full && g.St.Has(Stat.UAutoDump))
            {
                autoT += dt;
                if (autoT < .6f) return;
                autoT = 0;
                var l = hopper.Take(hopper.count);
                Sfx.Play("tube_whoosh");
                Fly.Send(DumpFrom, .3f, gus.mouth, Vector3.zero, 40, l.denom, l.gold,
                         1.1f, 6, 1, 1);
                StartCoroutine(Later(l, 1.1f));
                g.S.Inc("dump");
            }
        }
        /// Only stop Gus eating if the Dozer was the one feeding him: the player may be feeding him by hand.
        void Unfeed(Shredder gus)
        {
            if (!fed) return;
            fed = false;
            if (gus) gus.Feeding(false);
        }
        System.Collections.IEnumerator Later(Load l, float t)
        {
            yield return new WaitForSeconds(t);
            Game.I.Shred(l, Shredder.I.mouth.position, false, 1);
            Shredder.I.Chew(l.count, l.gold, true);
        }

        void Animate(float dt)
        {
            float s = Mathf.Abs(speed);
            foreach (var w in wheels) w.Rotate(Vector3.right, speed * dt * 160, Space.Self);
            if (reel) reel.Rotate(Vector3.right, (driving ? 220 + s * 60 : 30) * dt, Space.Self);
            if (blade) blade.localRotation = Quaternion.Euler(driving ? -4 : 6, 0, 0) * bladeRest;
            if (bin) bin.localRotation = Quaternion.Euler(-dumpTip * 48, 0, 0) * binRest;
            trackV = Mathf.Repeat(trackV + speed * dt * .35f, 1);
            foreach (var mt in tracks) mt.mainTextureOffset = new Vector2(0, trackV);
            CabView(driving);
            steerAng = Mathf.Lerp(steerAng, driving ? In.Move.x * -90 : 0, dt * 6);
            if (steer) steer.localRotation = Quaternion.AngleAxis(steerAng, new Vector3(0, .89f, -.46f)) * steerRest;
            // the Harvester's chute swings toward Gus while it's dumping
            if (chute) chute.localRotation = Quaternion.Euler(0, Mathf.Sin(beaconT * .7f) * 8 + dumpTip * -55, 0) * chuteRest;
            beaconT += dt;
            spin = Mathf.Repeat(spin + dt * 360, 360);
            if (beacon) beacon.localRotation = Quaternion.Euler(0, spin, 0);
            if (driving)
            {
                Player.I.ExtraShake = winch > 0 ? .006f : s > .5f ? .004f + s * .0015f : 0;
            }
            else if (Player.I) Player.I.ExtraShake = 0;
        }

        /// Until the real model arrives: a readable little dozer out of boxes.
        Transform Placeholder()
        {
            var root = new GameObject("DozerModel").transform;
            root.SetParent(transform, false);
            GameObject Box(string n, Vector3 p, Vector3 s, Color c, Transform parent = null)
            {
                var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(g.GetComponent<Collider>());
                g.name = n;
                g.transform.SetParent(parent ? parent : root, false);
                g.transform.localPosition = p;
                g.transform.localScale = s;
                g.GetComponent<Renderer>().material.color = c;
                return g;
            }
            var yel = new Color(.95f, .68f, .15f);
            Box("Body", new Vector3(0, .65f, 0), new Vector3(1.4f, .7f, 1.8f), yel);
            Box("Seat", new Vector3(0, 1.05f, -.2f), new Vector3(.6f, .2f, .5f), new Color(.15f, .12f, .15f));
            var b = new GameObject("Blade").transform;
            b.SetParent(root, false);
            b.localPosition = new Vector3(0, .25f, 1.1f);
            Box("BladePlate", new Vector3(0, .25f, .2f), new Vector3(1.9f, .6f, .12f), new Color(.6f, .6f, .65f), b);
            var h = new GameObject("Hopper").transform;
            h.SetParent(root, false);
            h.localPosition = new Vector3(0, 1.0f, -.9f);
            Box("Bin", new Vector3(0, .25f, -.35f), new Vector3(1.3f, .6f, .8f), new Color(.85f, .3f, .25f), h);
            for (int i = 0; i < 2; i++) Box("Track" + i, new Vector3(i == 0 ? -.75f : .75f, .28f, 0), new Vector3(.3f, .5f, 2f), new Color(.1f, .1f, .12f));
            return root;
        }
    }
}
