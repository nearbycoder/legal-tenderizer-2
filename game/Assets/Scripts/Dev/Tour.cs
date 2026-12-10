using System.Collections;
using System.IO;
using UnityEngine;

namespace LT
{
    /// Developer look-around for one wing, run from the editor while playing: the same handful of views in every wing,
    /// so the five can be laid side by side.
    [DefaultExecutionOrder(10001)]
    public class Tour : MonoBehaviour
    {
        public static bool Busy;
        static string pending;
        static int pw, ph;
        void LateUpdate()
        {
            if (pending == null) return;
            Shot.Take(pending, pw, ph);
            pending = null;
        }
        public static string Run(string dir, int w = 1600, int h = 900)
        {
            Busy = true;
            new GameObject("Tour").AddComponent<Tour>().StartCoroutine(Go(dir, w, h));
            return "started";
        }
        static IEnumerator Go(string dir, int w, int h)
        {
            Directory.CreateDirectory(dir);
            var pl = Player.I;
            var cam = pl.cam;
            bool was = pl.enabled;
            pl.enabled = false;
            ViewModel.I.gameObject.SetActive(false);
            string pre = Path.Combine(dir, "w" + (Wing.Index + 1) + "_");
            float fov = cam.fieldOfView;
            var lp = cam.transform.localPosition;
            var lr = cam.transform.localRotation;
            IEnumerator At(string n, Vector3 p, Vector3 look, float f = 66)
            {
                pl.transform.position = p;
                cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(look - p));
                cam.fieldOfView = f;
                for (int i = 0; i < 20; i++) yield return null;
                cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(look - p));
                pw = w;
                ph = h;
                pending = pre + n + ".png";
                while (pending != null) yield return null;
            }
            yield return At("lobby", new Vector3(0, 1.7f, -35), new Vector3(0, 1.8f, -46));
            yield return At("lobby_left", new Vector3(4, 1.7f, -34), new Vector3(-14, 1.6f, -44));
            yield return At("hall", new Vector3(0, 3.2f, -30), new Vector3(0, 3.5f, 10));
            yield return At("hall_back", new Vector3(0, 6, 24), new Vector3(0, 2, -34));
            yield return At("hall_up", new Vector3(-10, 4, -10), new Vector3(8, 12, 12));
            yield return At("pit", new Vector3(0, 5, -33), new Vector3(0, -12, 4));
            float half = VaultLayout.LevelHalf[0], y = VaultLayout.LevelY(0);
            yield return At("floor", new Vector3(-half + 1.5f, y + 1.8f, -half + 2), new Vector3(half * .5f, y + 1.2f, -half + 5));
            ViewModel.I.gameObject.SetActive(true);
            cam.fieldOfView = fov;
            cam.transform.localPosition = lp;
            cam.transform.localRotation = lr;
            pl.enabled = was;
            Busy = false;
        }
    }
}
