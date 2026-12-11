using UnityEngine;

namespace LT
{
    /// Brings a raccoon to life: breathing, blinking, looking at you, and talking with its paws.
    public class Raccoon : MonoBehaviour
    {
        public string speaker = "nickel";
        public bool turns = true; // may shuffle round to face you. Off in cutscenes
        public float cheer;       // 1 when something good happens, then fades

        static readonly string[] Face = { "Jaw", "EyeL", "EyeR", "LidL", "LidR", "BrowL", "BrowR" };
        Puppet[] rigs;
        Blink[] blinks;
        Transform model;
        Vector3 size, home;
        Quaternion facing;
        float talk, mouth, seed, life, yaw, pitch, glance, glanceT, gesture, gestureT, turning;

        void Awake()
        {
            model = transform.GetChild(0);
            size = model.localScale;
            home = model.localPosition;
            seed = Random.value * 50;
            facing = transform.rotation;
            var rig = new Puppet(transform, "Head", Face);
            // Pip and Squeak are two mice in one model, with every part named twice (Head_A, Head_B): a rig for each
            rigs = rig.Has("Head") || !rig.Has("Head_A")
                       ? new[] { rig }
                       : new[] { new Puppet("_A", transform, "Head", Face), new Puppet("_B", transform, "Head", Face) };
            blinks = new Blink[rigs.Length];
            for (int i = 0; i < rigs.Length; i++) blinks[i] = new Blink();
            // eyes, lids and brows sit inside the head's shadow: drawing them into the shadow maps adds nothing
            foreach (var r in GetComponentsInChildren<Renderer>(true))
                if (r.name.StartsWith("Eye") || r.name.StartsWith("Lid") || r.name.StartsWith("Brow"))
                    r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        public void Cheer() => cheer = 1;

        void Update()
        {
            float dt = Mathf.Min(Time.deltaTime, .05f);
            if (dt <= 0) return;
            var eye = Player.I ? Player.I.cam : null;
            var cam = eye ? eye.transform : null;

            // ---- what is it saying, and how hard
            bool mine = Voice.Talking && Voice.Who == speaker;
            talk = Mathf.MoveTowards(talk, mine ? 1 : 0, dt * 4);
            mouth = Mathf.Lerp(mouth, mine ? Voice.Mouth() : 0, 1 - Mathf.Exp(-24 * dt));
            cheer = Mathf.MoveTowards(cheer, 0, dt * .8f);
            // far off, out of view and with nothing to say: hold still. Its own clock stops too, so when it is seen again it
            // carries on from the very pose it stopped in, without a jump
            if (cam && life > 0 && talk <= 0 && cheer <= 0 && (cam.position - transform.position).sqrMagnitude > 625)
            {
                var v = eye.WorldToViewportPoint(transform.position + Vector3.up * .6f);
                if (v.z < 0 || v.x < -.3f || v.x > 1.3f || v.y < -.3f || v.y > 1.3f) return;
            }
            life += dt;
            float now = life + seed;
            gestureT -= dt;
            if (gestureT < 0)
            {
                gestureT = Random.Range(.5f, 1.3f);
                gesture = Random.value;
            }

            // ---- look at the player, or glance away now and then
            float wantYaw = 0, wantPitch = 0;
            if (cam)
            {
                var d = transform.InverseTransformPoint(cam.position) - new Vector3(0, 1.05f, 0);
                float a = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, far = new Vector2(d.x, d.z).magnitude;
                if (far < 18)
                {
                    wantYaw = Mathf.Clamp(a, -62, 62);
                    wantPitch = Mathf.Clamp(-Mathf.Atan2(d.y, far) * Mathf.Rad2Deg, -24, 20);
                    if (turns) turning = Mathf.Abs(a) > 46 ? 1 : Mathf.Abs(a) < 6 ? 0 : turning;
                    if (turning > 0)
                        facing = Quaternion.LookRotation(Vector3.ProjectOnPlane(cam.position - transform.position, Vector3.up));
                }
            }
            if (turns) transform.rotation = Quaternion.Slerp(transform.rotation, facing, 1 - Mathf.Exp(-4 * dt));
            glanceT -= dt;
            if (glanceT < 0)
            {
                glanceT = Random.Range(2f, 6f);
                glance = Random.value < .4f && talk < .1f ? Random.Range(-26f, 26f) : 0;
            }
            yaw = Mathf.Lerp(yaw, wantYaw + glance, 1 - Mathf.Exp(-6 * dt));
            pitch = Mathf.Lerp(pitch, wantPitch, 1 - Mathf.Exp(-6 * dt));

            // ---- act
            float party = Mathf.Sin(Mathf.Clamp01(cheer) * Mathf.PI), hop = Mathf.Abs(Mathf.Sin(cheer * 9.4f)) * cheer;
            for (int i = 0; i < rigs.Length; i++)
            {
                var rig = rigs[i];
                float t = now + i * 2.7f, beat = Mathf.Sin(t * 5.1f) * talk; // twins move a little out of step
                rig.Turn("Head", pitch * .8f + beat * 3.2f - party * 14, yaw * .78f,
                         Mathf.Sin(t * .83f) * 2.2f + Mathf.Sin(t * 2.3f) * 3 * talk);
                float ex = (wantYaw + glance - yaw * .78f) * .42f, ey = (wantPitch - pitch * .8f) * .4f;
                ex = Mathf.Clamp(ex, -16, 16) + Mathf.Sin(Mathf.Floor(t * 1.6f) * 12.9f) * 1.2f; // tiny darting movements
                rig.Turn("EyeL", ey, ex);
                rig.Turn("EyeR", ey, ex);
                float lid = Mathf.Max(blinks[i].Tick(dt) * 62, party * 30);
                rig.Turn("LidL", lid);
                rig.Turn("LidR", lid);
                float brow = (gesture - .3f) * .016f * talk + party * .022f;
                rig.Shift("BrowL", 0, brow + beat * .002f);
                rig.Shift("BrowR", 0, brow * .6f);
                rig.Turn("Jaw", mouth * 25 + party * 18);
                float wave = talk * (.35f + .65f * gesture);
                rig.Turn("ArmL", -wave * (26 + 12 * Mathf.Sin(t * 3.3f)) - party * 118 + Mathf.Sin(t * 1.1f) * 1.5f, 0,
                         -wave * 12);
                rig.Turn("ArmR", -wave * 8 - party * 26 + Mathf.Sin(t * 1.1f + 1) * 1.5f, 0, party * 8);
                rig.Turn("Tail", Mathf.Sin(t * 1.9f) * 4, Mathf.Sin(t * 1.25f) * 13 + Mathf.Sin(t * 6) * 9 * cheer, 0);
            }

            float breath = Mathf.Sin(now * 2.2f) * .009f;
            model.localScale =
                new Vector3(size.x * (1 - breath - hop * .04f), size.y * (1 + breath + hop * .06f), size.z * (1 - breath));
            model.localPosition = home + new Vector3(0, hop * .22f, 0);
        }
    }
}
