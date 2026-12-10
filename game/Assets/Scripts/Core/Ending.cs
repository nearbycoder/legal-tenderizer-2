using System.Collections;
using UnityEngine;

namespace LT
{
    /// The finale: key, door, light, mugshot, cell, timelapse.
    public class Ending : MonoBehaviour
    {
        public static Ending I;
        public Transform door, mugStage, cellStage;
        public Material glowMat;
        Transform leaf, wheel, key;
        public static string Override;
        bool opened;
        Usable use;
        GameObject beam;
        void Awake()
        {
            I = this;
            foreach (var t in door.GetComponentsInChildren<Transform>())
            {
                if (t.name == "Door") leaf = t;
                if (t.name == "Wheel") wheel = t;
            }
            wheel.SetParent(leaf, true);
            mugStage.gameObject.SetActive(false);
            cellStage.gameObject.SetActive(false);
        }
        static readonly string[] Orders = { "One point eight billion counts of littering.", "Turn to the side.",
                                            "Do not smile. Why are you smiling?" };
        static WaitForSeconds W(float t) => new WaitForSeconds(t);
        public void Play() => StartCoroutine(Run());
        IEnumerator Run()
        {
            var g = Game.I;
            var d = Director.I;
            var pl = Player.I;
            var ui = Ui.I;
            Timelapse.I.Snap();
            d.Busy = true;
            Sfx.Music = "finale";
            Sfx.Play("wing_clear");
            Game.Big("EVERY VAULT EMPTY", Num.Full(Wing.Grand) + " bundles. Gone.");
            for (int i = 0; i < 8; i++)
            {
                Vfx.Confetti(pl.transform.position + Random.insideUnitSphere * 4 + Vector3.up * 3, 70, Vector3.up * 4, 4, .1f, 5);
                Vfx.Jackpot(Shredder.I.mouth.position + Random.insideUnitSphere * 2);
                yield return W(.35f);
            }
            g.S.Inc("ending");
            yield return W(1.5f);
            In.Scene = false;
            yield return ui.Dialogue(("gus_happy", "...Gus ate the receipt."),
                                     ("audit_talk", "..."),
                                     ("audit_talk", "WELL. THAT IS CERTAINLY ONE WAY TO BALANCE THE BOOKS."),
                                     ("smile", "Partner. Penny. Dime. Tater, Mops, Velvet, Quill, Bolt, Pip, Squeak. Gus."),
                                     ("wow", "We shredded ALL the money. There's no more money. Anywhere."),
                                     ("sly", "...So I suppose we'll have to print some."),
                                     ("penny_smile", "I already started the presses, Uncle Nickel! Look! Gus is on the front!"));
            In.Scene = true;
            ui.Title("THE END. (FOR REAL.)");
            yield return W(3.4f);
            ui.Title(null);
            yield return Fade(0, 1, .8f, Color.black);
            // ---- timelapse ----
            World.I.enabled = false;
            foreach (Transform c in World.I.transform) c.gameObject.SetActive(false);
            var cam = pl.cam;
            for (float u = 0; u < 1;)
            {
                u += Time.deltaTime / 24f;
                long n = Timelapse.I.Show(Mathf.Clamp01((u - .03f) / .9f));
                float an = Mathf.Lerp(-.35f, .35f, u);
                cam.transform.position = new Vector3(Mathf.Sin(an) * 30, 12.5f, -30);
                cam.transform.rotation = Quaternion.LookRotation(new Vector3(0, -9, 2) - cam.transform.position);
                ui.Fade(Mathf.Clamp01(1 - u * 14), Color.black);
                ui.Caption(Num.Full(n), Num.Time(g.S.played * Timelapse.I.when), true);
                yield return null;
            }
            ui.Caption(null, null);
            ui.Fade(0, Color.black);
            Record.Crown = true;
            if (Record.Best <= 0 || g.S.played < Record.Best) Record.Best = (float)g.S.played;
            PlayerPrefs.Save();
            ui.Open("credits");
            g.Save();
        }
        IEnumerator Fade(float a, float b, float t, Color c)
        {
            for (float u = 0; u < 1; u += Time.deltaTime / t)
            {
                Ui.I.Fade(Mathf.Lerp(a, b, u), c);
                yield return null;
            }
            Ui.I.Fade(b, c);
        }
        void Cut(Transform s, Vector3 p, Vector3 at, float fov)
        {
            s.gameObject.SetActive(true);
            var c = Player.I.cam;
            c.transform.position = s.TransformPoint(p);
            c.transform.rotation = Quaternion.LookRotation(s.TransformPoint(at) - c.transform.position);
            c.fieldOfView = fov;
            Player.Cut(c);
        }
        void Dress(Transform s)
        {
            var h = System.Array.Find(Content.Hats, x => x.id == Game.I.S.hat);
            if (h?.mesh == null) return;
            foreach (Transform c in s)
                if (c.name == "Mug_Player")
                    foreach (Transform t in World.I.hatsPrefab.GetComponentsInChildren<Transform>(true))
                        if (t.name == h.mesh)
                        {
                            var o = Instantiate(t.gameObject, c);
                            o.transform.localPosition = new Vector3(0, 1.205f, 0);
                            o.transform.localRotation = t.rotation;
                            return;
                        }
        }
    }
}
