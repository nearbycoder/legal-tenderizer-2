using UnityEngine;

namespace LT
{
    /// The people (and machines) you talk to in the lobby: Old Dime's stall, Penny, the job board and the freight lift.
    public class Cast : MonoBehaviour
    {
        public static Cast I;
        public GameObject pennyPrefab, dimePrefab, boardPrefab, liftPrefab, stallPrefab;
        public Transform penny, dime, board, lift;
        float dimeDead, pennyLook, dimeLook;
        bool dimeRig, pennyRig;
        string liftSay;
        int liftFor = -1;

        // the lobby plan: Dime deals from the back-left corner, Penny minds her Dozer, the job board hangs by the time clock,
        // and the freight lift fills the back-right storage corner. Scene dressing keeps clear of these (SceneBuilder.Reserved).
        public static readonly Vector3 DimeAt = new Vector3(-11.6f, 0, -45.2f), PennyAt = new Vector3(9.8f, 0, -41.0f),
                                       BoardAt = new Vector3(15.5f, 0, -35.6f), LiftAt = new Vector3(13.6f, 0, -45.4f),
                                       StallAt = new Vector3(-13.7f, 0, -46.6f);

        Transform gate;
        float gateY, gateOpen;
        void Awake() => I = this;
        void Start()
        {
            dime = Make(dimePrefab, "OldDime", DimeAt, 60, new Color(.75f, .72f, .78f), .9f);
            if (stallPrefab) Instantiate(stallPrefab, StallAt, Quaternion.Euler(0, 45, 0), transform);
            penny = Make(pennyPrefab, "Penny", PennyAt, -120, new Color(.55f, .5f, .55f), .85f);
            board = Make(boardPrefab, "JobBoard", BoardAt, -90, new Color(.4f, .28f, .18f), 1, true);
            lift = Make(liftPrefab, "FreightLift", LiftAt, -90, new Color(.35f, .36f, .4f), 1, true);
            dimeRig = dime.GetComponent<Raccoon>();
            pennyRig = penny.GetComponent<Raccoon>();
            var u = World.I.usables;
            u.Add(new Usable { t = dime, off = Vector3.up, range = 3.2f, prompt = () => "Talk to Old Dime", use = Dime });
            u.Add(new Usable { t = penny, off = Vector3.up, range = 3.2f,
                               prompt = () => penny.gameObject.activeSelf ? "Talk to Penny" : null, use = Penny });
            u.Add(new Usable { t = board, off = Vector3.up * 1.4f, range = 3.4f,
                               prompt = () => board.gameObject.activeSelf && Contracts.Open ? "Check the job board" : null,
                               use = () => Ui.I.Open("jobs") });
            u.Add(new Usable { t = lift, off = Vector3.up * 1.2f, range = 4.2f,
                               prompt = () => Director.I.LiftReady ? LiftSay() : null,
                               use = () => Director.I.TakeLift() });
        }
        /// Built once per wing, not every frame you look at the lift.
        string LiftSay()
        {
            if (liftFor != Wing.Index)
            {
                liftFor = Wing.Index;
                liftSay = "Ride the lift to " + Wing.All[liftFor + 1].The;
            }
            return liftSay;
        }

        Transform Make(GameObject prefab, string n, Vector3 at, float yaw, Color c, float h, bool box = false)
        {
            var root = new GameObject(n).transform;
            root.SetParent(transform, false);
            root.position = at;
            root.rotation = Quaternion.Euler(0, yaw, 0);
            if (prefab)
            {
                var g = Instantiate(prefab, root);
                g.transform.localPosition = Vector3.zero;
                // the real cast are rigged like Nickel: they look at you, blink, and talk with their jaws
                if (n == "OldDime" || n == "Penny")
                {
                    var rc = root.gameObject.AddComponent<Raccoon>();
                    rc.speaker = n == "Penny" ? "penny" : "dime";
                }
                // the freight lift kit is built for a taller room than the lobby: shrink it to fit under the 6.5 m ceiling
                if (n == "FreightLift")
                {
                    g.transform.localScale = Vector3.one * .62f;
                    foreach (var t in g.GetComponentsInChildren<Transform>())
                        if (t.name == "Gate") { gate = t; gateY = t.localPosition.y; }
                }
                return root;
            }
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
            if (box)
                P(PrimitiveType.Cube, new Vector3(0, 1.3f, 0), new Vector3(2.2f, 2.6f, .3f));
            else
            {
                P(PrimitiveType.Capsule, new Vector3(0, .55f * h, 0), new Vector3(.6f, .55f * h, .6f));
                P(PrimitiveType.Sphere, new Vector3(0, 1.25f * h, .05f), new Vector3(.5f, .45f, .5f));
            }
            return root;
        }

        void Update()
        {
            var g = Game.I;
            if (!g || !g.playing) return;
            penny.gameObject.SetActive(Wing.Index >= 1);
            board.gameObject.SetActive(Contracts.Open);
            float dt = Time.deltaTime;
            var pl = Player.I.transform.position;
            if (gate)
            {
                gateOpen = Mathf.MoveTowards(gateOpen, Director.I.LiftReady ? 1 : 0, dt * .6f);
                var lp = gate.localPosition;
                lp.y = gateY + Mathf.SmoothStep(0, 2.6f, gateOpen);
                gate.localPosition = lp;
            }
            if (!dimeRig) Face(dime, pl, ref dimeLook, dt);
            if (!pennyRig) Face(penny, pl, ref pennyLook, dt);
            // Old Dime plays dead when the alarms go
            dimeDead = Mathf.MoveTowards(dimeDead, Heat.On ? 1 : 0, dt * 3);
            if (dime.childCount > 0) dime.GetChild(0).localRotation = Quaternion.Euler(0, 0, dimeDead * 88);
        }
        static void Face(Transform t, Vector3 at, ref float yaw, float dt)
        {
            var d = at - t.position;
            d.y = 0;
            if (d.sqrMagnitude < .01f || d.magnitude > 9) return;
            var want = Quaternion.LookRotation(d);
            t.rotation = Quaternion.Slerp(t.rotation, want, 1 - Mathf.Exp(-3 * dt));
        }

        void Dime()
        {
            var g = Game.I;
            if (dimeDead > .5f) g.S.Inc("startle"); // poked while he plays dead: Playing Possum
            if (g.S.Get("metdime") == 0)
            {
                g.S.Inc("metdime");
                StartCoroutine(Talk(Ui.I.Dialogue(
                    ("dime_sad", "..."),
                    ("wow", "Is he... dead? Partner, poke him. No, you poke him."),
                    ("dime_talk", "Not dead! Just practisin'. Old Dime. Been in this cage since nineteen-sixty-somethin'. Evidence, they said."),
                    ("dime_sly", "You two are shreddin' the evidence? Kid. That's beautiful. That's the most beautiful thing I ever saw."),
                    ("dime_talk", "Bring me Clean Notes and I'll sell you things that'd make a bank manager weep into his tie."),
                    ("talk", "Where do we get Clean Notes?"),
                    ("dime_sly", "Clear a vault. Finish a job off the board. Or launder your cash through me. I take a modest cut. Modest for me.")),
                    "market"));
                return;
            }
            Ui.I.Open("market");
        }
        void Penny()
        {
            var g = Game.I;
            if (!g.St.Has(Stat.UCrew))
            {
                string[] l = { "Need anything built? I can build anything. Except a sandwich. I always overengineer the sandwich.",
                               "The Dozer's got a cup holder. You're welcome.",
                               "Buy Hire Help and I'll introduce you to my friends. They work for Clean Notes and snacks." };
                Game.Say(Game.Turn("penny idle", l), 4, "penny");
                return;
            }
            Ui.I.Open("crew");
        }
        System.Collections.IEnumerator Talk(System.Collections.IEnumerator d, string then)
        {
            Director.I.Busy = true;
            yield return d;
            Director.I.Busy = false;
            Ui.I.Open(then);
        }
    }
}
