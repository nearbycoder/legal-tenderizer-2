using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace LT
{
    /// Measures how fast the game really runs: `-lt-perf <folder> [-wings 1,3,5] [-graphics Ultra] [-secs 3]`.
    /// Every wing is opened with everything a player owns by its end, crew and machines included, and the same five views are
    /// held for a few seconds each with v-sync off. perf.txt gets the average frame rate, the slowest 1% of frames and how long
    /// the CPU and GPU took; a screenshot of every view goes next to it.
    [DefaultExecutionOrder(10001)]
    public class Perf : MonoBehaviour
    {
        public static bool Running;
        static string dir, tier;
        static int[] wings = { 0, 1, 2, 3, 4 };
        static float secs = 3;
        static bool breakdown;
        /// -ab "Ultra,Ultra@0.7,High/FSR": every view is measured under each of these in turn, back and forth, so anything
        /// else running on the machine weighs on all of them alike. A choice is a level, then @size, then /filter.
        static string[] ab;
        /// -passes: after each view, the render passes that took the graphics chip longest, from the profiler's GPU timers.
        static bool passes;
        List<(string name, UnityEngine.Profiling.Recorder rec)> recs;
        Dictionary<string, double> gpuMs;
        int gpuFrames;
        void Record()
        {
            if (recs == null)
            {
                var names = new List<string>();
                UnityEngine.Profiling.Sampler.GetNames(names);
                recs = new List<(string, UnityEngine.Profiling.Recorder)>();
                foreach (var n in names)
                {
                    var r = UnityEngine.Profiling.Recorder.Get(n);
                    if (r == null || !r.isValid) continue;
                    r.enabled = true;
                    recs.Add((n, r));
                }
            }
            gpuMs ??= new Dictionary<string, double>();
            foreach (var (n, r) in recs)
            {
                long ns = r.gpuElapsedNanoseconds;
                if (ns <= 0) continue;
                gpuMs.TryGetValue(n, out double v);
                gpuMs[n] = v + ns / 1e6;
            }
            gpuFrames++;
        }
        string Passes()
        {
            if (gpuMs == null || gpuFrames == 0) return "  (no GPU timers on this system)";
            var top = gpuMs.OrderByDescending(kv => kv.Value).Take(28).Select(kv => $"  {kv.Value / gpuFrames,6:0.00} ms  {kv.Key}");
            string s = string.Join("\n", top);
            gpuMs.Clear();
            gpuFrames = 0;
            return s;
        }
        static readonly float[] Minutes = { 40, 95, 150, 205, 330 };

        static string Arg(string n)
        {
            var a = Cli.Args;
            int i = Array.IndexOf(a, n);
            return i >= 0 && i + 1 < a.Length ? a[i + 1] : null;
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            dir = Arg("-lt-perf");
            if (dir == null) return;
            Running = true;
            if (Arg("-wings") is string w) wings = w.Split(',').Select(x => int.Parse(x) - 1).ToArray();
            if (Arg("-secs") is string s) secs = float.Parse(s, System.Globalization.CultureInfo.InvariantCulture);
            tier = Arg("-graphics");
            breakdown = Array.IndexOf(Cli.Args, "-breakdown") >= 0;
            if (Arg("-ab") is string abs) ab = abs.Split(',');
            passes = Array.IndexOf(Cli.Args, "-passes") >= 0;
            Directory.CreateDirectory(dir);
            Application.runInBackground = true;
            Game.NoSave = true;
            var g = new GameObject("Perf");
            DontDestroyOnLoad(g);
            g.AddComponent<Perf>();
        }

        void Log(string s)
        {
            File.AppendAllText(Path.Combine(dir, "perf.txt"), s + "\n");
            Debug.Log("PERF " + s);
        }

        IEnumerator Start()
        {
            if (manual || dir == null) yield break;
            AudioListener.volume = 0;
            yield return new WaitForSecondsRealtime(2);
            string was = Gfx.Choice;
            if (tier != null) Gfx.Pick(tier);
            // experiments: -scale 0.7 draws the current level at that size, -upscale FSR|STP|Linear swaps the filter
            if (Arg("-scale") is string sc && Gfx.Level >= 0)
                Gfx.Sizes[Gfx.Level] = float.Parse(sc, System.Globalization.CultureInfo.InvariantCulture);
            if (Arg("-upscale") is string up && UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline is
                    UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset ua)
                ua.upscalingFilter = (UnityEngine.Rendering.Universal.UpscalingFilterSelection)Enum.Parse(
                    typeof(UnityEngine.Rendering.Universal.UpscalingFilterSelection), up);
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = -1;
            Log($"--- {SystemInfo.graphicsDeviceName}, {Screen.width}x{Screen.height}, graphics {Gfx.Describe()}");
            var all = new List<float>();
            if (ab != null)
            {
                yield return Compare();
                PlayerPrefs.SetString("gfx", was);
                PlayerPrefs.Save();
                Application.Quit();
                yield break;
            }
            foreach (int w in wings)
            {
                yield return Enter(w);
                foreach (var v in Views(w))
                {
                    var r = new Result();
                    yield return Hold(v.name, v.set, r);
                    all.Add(r.fps);
                    Log($"W{w + 1} {v.name,-6} {r.fps,6:0} fps  1% low {r.low,5:0}  cpu {r.cpu,5:0.00} ms  gpu {r.gpu,5:0.00} ms  " +
                        $"main {r.main,5:0.00}  render {r.render,5:0.00}  scale {r.scale:0.00}");
                    if (passes) Log(Passes());
                    ScreenCapture.CaptureScreenshot(Path.Combine(dir, $"w{w + 1}_{v.name}.png"));
                    yield return null;
                    yield return null;
                    if (breakdown)
                    {
                        pendingBench = $"W{w + 1} {v.name}";
                        var keep = StartCoroutine(v.set());
                        while (pendingBench != null) yield return null;
                        StopCoroutine(keep);
                        In.bFire = false;
                    }
                }
            }
            if (all.Count > 0) Log($"slowest view {all.Min():0} fps, average {all.Average():0} fps");
            PlayerPrefs.SetString("gfx", was);
            PlayerPrefs.Save();
            Application.Quit();
        }

        string pendingBench;
        static System.Func<string> job;
        public static string Answer;
        /// From the editor while playing: opens a wing with everything bought and holds one of the views (gus, hall, wide,
        /// crew or dig) until told otherwise.
        public static string Stage(int wing, string view)
        {
            Running = true;
            var me = FindFirstObjectByType<Perf>();
            if (!me)
            {
                me = new GameObject("Perf").AddComponent<Perf>();
                DontDestroyOnLoad(me.gameObject);
            }
            me.manual = true;
            me.StopAllCoroutines();
            me.StartCoroutine(me.Show(wing - 1, view));
            return "staging";
        }
        /// Runs something just after the pile has submitted its drawing, and keeps what it returns in Result.
        public static void Do(System.Func<string> what)
        {
            Answer = null;
            job = what;
        }
        bool manual;
        IEnumerator Show(int w, string view)
        {
            if (Wing.Index != w || !Pile.I) yield return Enter(w);
            else Ui.HudHidden = false;
            foreach (var v in Views(w))
                if (v.name == view)
                {
                    Answer = "ready";
                    yield return v.set();
                }
        }

        /// The pile submits its draw calls in LateUpdate, so the breakdown is drawn after it.
        void LateUpdate()
        {
            if (job != null && Time.frameCount % 2 == 1)
            {
                var j = job;
                job = null;
                Answer = j();
            }
            if (pendingBench == null || Time.frameCount % 2 == 0) return;
            Bench.W = Screen.width;
            Bench.H = Screen.height;
            Bench.Run(Path.Combine(dir, "bench.txt"), pendingBench);
            pendingBench = null;
        }

        static readonly System.Globalization.CultureInfo Inv = System.Globalization.CultureInfo.InvariantCulture;
        float[] sizes0;
        readonly Dictionary<UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset, UnityEngine.Rendering.Universal.UpscalingFilterSelection> filters0 =
            new Dictionary<UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset, UnityEngine.Rendering.Universal.UpscalingFilterSelection>();
        UnityEngine.Rendering.Universal.AntialiasingMode? aa0;
        void Use(string c)
        {
            string lv = c, f = null, aa = null;
            float sc = -1;
            var cd = Player.I ? Player.I.cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>() : null;
            if (cd && aa0 == null) aa0 = cd.antialiasing;
            int plus = lv.IndexOf('+');
            if (plus >= 0) { aa = lv.Substring(plus + 1); lv = lv.Substring(0, plus); }
            if (cd && aa0 != null) cd.antialiasing = aa == null ? aa0.Value :
                (UnityEngine.Rendering.Universal.AntialiasingMode)Enum.Parse(typeof(UnityEngine.Rendering.Universal.AntialiasingMode), aa);
            int slash = lv.IndexOf('/');
            if (slash >= 0) { f = lv.Substring(slash + 1); lv = lv.Substring(0, slash); }
            int at = lv.IndexOf('@');
            if (at >= 0) { sc = float.Parse(lv.Substring(at + 1), Inv); lv = lv.Substring(0, at); }
            Array.Copy(sizes0, Gfx.Sizes, sizes0.Length);
            foreach (var kv in filters0) kv.Key.upscalingFilter = kv.Value;
            int i = Array.IndexOf(Gfx.Levels, lv);
            if (sc > 0 && i >= 0) Gfx.Sizes[i] = sc;
            Gfx.Pick(lv);
            QualitySettings.vSyncCount = 0; // each level carries its own v-sync setting
            if (f != null && UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline is UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset ua)
                ua.upscalingFilter = (UnityEngine.Rendering.Universal.UpscalingFilterSelection)Enum.Parse(
                    typeof(UnityEngine.Rendering.Universal.UpscalingFilterSelection), f);
        }
        IEnumerator Compare()
        {
            sizes0 = (float[])Gfx.Sizes.Clone();
            for (int q = 0; q < QualitySettings.count; q++)
                if (QualitySettings.GetRenderPipelineAssetAt(q) is UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset a) filters0[a] = a.upscalingFilter;
            Log("view    " + string.Join("", ab.Select(c => $"{c,-22}")) + "   (fps / 1% low / gpu ms, average of two passes)");
            var sum = new double[ab.Length];
            int views = 0;
            foreach (int w in wings)
            {
                yield return Enter(w);
                foreach (var v in Views(w))
                {
                    var go = StartCoroutine(v.set());
                    yield return new WaitForSecondsRealtime(1.2f);
                    var acc = new Result[ab.Length];
                    for (int k = 0; k < ab.Length; k++) acc[k] = new Result();
                    for (int pass = 0; pass < 2; pass++)
                        for (int j = 0; j < ab.Length; j++)
                        {
                            int k = pass == 0 ? j : ab.Length - 1 - j;
                            Use(ab[k]);
                            yield return new WaitForSecondsRealtime(.7f);
                            var r = new Result();
                            yield return Sample(r);
                            acc[k].fps += r.fps / 2; acc[k].low += r.low / 2; acc[k].gpu += r.gpu / 2;
                        }
                    StopCoroutine(go);
                    In.bFire = In.bAlt = false;
                    views++;
                    for (int k = 0; k < ab.Length; k++) sum[k] += acc[k].fps;
                    Log($"W{w + 1} {v.name,-5}" + string.Join("", acc.Select(r => $"{r.fps,5:0} /{r.low,4:0} /{r.gpu,5:0.0}      ")));
                    Use(ab[0]);
                    ScreenCapture.CaptureScreenshot(Path.Combine(dir, $"w{w + 1}_{v.name}.png"));
                    yield return null;
                }
            }
            Log("mean     " + string.Join("", sum.Select(x => $"{x / Mathf.Max(1, views),5:0}                 ")));
            Array.Copy(sizes0, Gfx.Sizes, sizes0.Length);
            foreach (var kv in filters0) kv.Key.upscalingFilter = kv.Value;
        }

        class Result
        {
            public float fps, low, cpu, gpu, main, render, scale;
        }
        IEnumerator Hold(string name, Func<IEnumerator> set, Result r)
        {
            var go = StartCoroutine(set());
            yield return new WaitForSecondsRealtime(1.2f);
            yield return Sample(r);
            StopCoroutine(go);
            In.bFire = In.bAlt = false;
        }
        IEnumerator Sample(Result r)
        {
            var dts = new List<float>();
            double cpu = 0, gpu = 0, main = 0, render = 0;
            int timed = 0, gpuTimed = 0;
            var ft = new FrameTiming[1];
            float t = 0;
            while (t < secs)
            {
                yield return null;
                if (In.Scene) { Ui.I.StopAllCoroutines(); Ui.I.EndDialogue(); Director.I.Busy = false; }
                float dt = Time.unscaledDeltaTime;
                t += dt;
                dts.Add(dt);
                if (passes) Record();
                FrameTimingManager.CaptureFrameTimings();
                if (FrameTimingManager.GetLatestTimings(1, ft) > 0)
                {
                    timed++;
                    cpu += ft[0].cpuFrameTime;
                    main += ft[0].cpuMainThreadFrameTime;
                    render += ft[0].cpuRenderThreadFrameTime;
                    if (ft[0].gpuFrameTime > 0)
                    {
                        gpuTimed++;
                        gpu += ft[0].gpuFrameTime;
                    }
                }
            }
            dts.Sort();
            r.fps = dts.Count / dts.Sum();
            r.low = 1 / dts[Mathf.Min(dts.Count - 1, (int)(dts.Count * .99f))];
            if (timed > 0)
            {
                r.cpu = (float)(cpu / timed);
                r.main = (float)(main / timed);
                r.render = (float)(render / timed);
            }
            if (gpuTimed > 0) r.gpu = (float)(gpu / gpuTimed);
            r.scale = Gfx.Scale;
        }

        /// Opens a wing as a fresh heist with everything bought, then gets out of the way.
        IEnumerator Enter(int w)
        {
            Game.WipeSave();
            Director.DevWing = true;
            Wing.Index = w;
            Wing.Chosen = true;
            Director.AutoBegin = true;
            SceneManager.LoadScene(Wing.SceneOf(w));
            yield return null;
            yield return new WaitForSecondsRealtime(3);
            while (!Player.I || !World.I || !Pile.I || !Director.I) yield return null;
            In.Bot = true;
            Director.I.StopAllCoroutines();
            Ui.I.StopAllCoroutines();
            Ui.I.EndDialogue();
            Director.I.Busy = false;
            In.Scene = false;
            Director.I.task = 15;
            Ui.HudHidden = false;
            if (Heat.I)
            {
                Heat.I.StopAllCoroutines();
                Heat.I.active = Heat.I.boss = false;
            }
            var g = Game.I;
            foreach (var u in Content.Upgrades)
                for (int i = 0; i < u.max && u.TimeAt(i) < Minutes[w]; i++) g.S.up[u.index]++;
            foreach (var m in Content.Mates)
                if (m.wing <= w) g.S.crew[m.index] = Math.Max(g.S.crew[m.index], 4);
            g.S.Recalc();
            Game.Dirty();
            yield return new WaitForSecondsRealtime(4); // crew walk out, drones take off, belts start
        }

        static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
        static Vector3 On(float x, float z, float up) => V(x, Pile.I.HeightAt(x, z) + up, z);

        IEnumerable<(string name, Func<IEnumerator> set)> Views(int w)
        {
            var pl = Player.I;
            IEnumerator Look(Vector3 p, Vector3 at)
            {
                pl.enabled = false;
                pl.transform.position = p;
                var d = at - p;
                pl.yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
                pl.pitch = -Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg;
                for (;;)
                {
                    pl.cam.transform.SetPositionAndRotation(p, Quaternion.LookRotation(d));
                    yield return null;
                }
            }
            // facing Gus across the lobby, everything he eats flying past
            yield return ("gus", () => Look(V(0, 1.7f, -36), V(0, 2.2f, -46)));
            // the whole hall from the lobby rail: the most money on screen
            yield return ("hall", () => Look(V(0, 3.2f, -30), V(0, 2.5f, 10)));
            // high and wide, across the room and the machines
            yield return ("wide", () => Look(V(-12, 9, -12), V(10, 1, 14)));
            // the crew, belts and tubes along the lobby edge
            yield return ("crew", () => Look(V(4, 3, -18), V(-2, 0, -31)));
            // standing in the money, digging with the best tool there is
            IEnumerator Dig()
            {
                pl.enabled = true;
                pl.Teleport(On(3, -4, .6f));
                pl.yaw = 15;
                pl.pitch = 30;
                yield return null;
                In.bSlot = w >= 2 ? 4 : 3;
                yield return new WaitForSecondsRealtime(.4f);
                for (;;)
                {
                    In.bFire = true;
                    pl.yaw += Time.unscaledDeltaTime * 12;
                    yield return null;
                }
            }
            yield return ("dig", Dig);
        }
    }
}
