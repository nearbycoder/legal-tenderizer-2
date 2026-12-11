using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Keeps the game smooth. On a computer it aims for as many frames as the screen shows, up to 120 a second, and never
    /// settles below 60 while a step down can help. It walks a ladder: each rung is a graphics level (Gfx) and a size to draw
    /// the room at, and STP rebuilds the picture at full size. When frames take too long it steps down a rung; when the
    /// graphics chip is clearly idling it steps back up. A step down that does not help (the processor was the slow part)
    /// is undone. A level the player picks is left alone. Browsers and phones have one level, so only the size changes,
    /// and they aim for 50.
    public class AutoQuality : MonoBehaviour
    {
        /// Sizes within one level, as a share of the level's own size.
        static readonly float[] Sizes = { 1, .88f, .77f, .67f, .58f }, Detail = { 1, .85f, .72f, .6f, .5f };
        /// The most pixels a phone should draw for the room. Menus and text are always drawn at full size on top.
        static float PhonePixels => Application.platform == RuntimePlatform.WebGLPlayer ? 1.45e6f : 1.8e6f;

        struct Rung
        {
            public int level;
            public float size, detail;
        }
        static Rung[] ladder;
        /// The rung where a computer on Auto starts; it chases the screen's full rate only this far down, and below it
        /// only asks for 60.
        static int home;
        public static int Step { get; private set; }
        static UniversalRenderPipelineAsset Rp => GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;

        PileRenderer pile;
        float time, wait = 5, gpu, cpu;
        int frames, width, height, timed;
        static AutoQuality live;
        readonly FrameTiming[] ft = new FrameTiming[1];

        void Start()
        {
            live = this;
            pile = FindFirstObjectByType<PileRenderer>();
            if (Lite.On) wait = 2;
            if (ladder == null) Build();
            Apply();
        }
        void OnDestroy()
        {
            if (live == this) live = null;
        }

        /// Makes the ladder for the current choice of level.
        static void Build()
        {
            var l = new System.Collections.Generic.List<Rung>();
            if (Gfx.Desktop && Gfx.Auto)
            {
                // one rung per level (each leaves out enough to be clearly cheaper, and draws no more pixels than the one
                // above it), then Low drawn smaller and smaller
                for (int lv = 0; lv < Gfx.Levels.Length; lv++) l.Add(new Rung { level = lv, size = 1, detail = 1 });
                l.Add(new Rung { level = 3, size = .88f, detail = 1 });
                l.Add(new Rung { level = 3, size = .77f, detail = .85f });
                l.Add(new Rung { level = 3, size = .67f, detail = .72f });
                home = Gfx.Level + 2;
                Step = Gfx.Level;
            }
            else
            {
                // a level the player picked stays as picked; browsers and phones change only the size of theirs
                for (int i = 0; i < (Gfx.Desktop ? 1 : Sizes.Length); i++)
                    l.Add(new Rung { level = Gfx.Level, size = Sizes[i], detail = Detail[i] });
                home = 1;
                Step = 0;
            }
            ladder = l.ToArray();
        }

        void Update()
        {
            if (Screen.width != width || Screen.height != height) Apply(); // turned, unfolded, or a new window size
            float dt = Time.unscaledDeltaTime;
            if (In.Bot || In.Menu || Album.On || Perf.Running || !Application.isFocused || dt > .25f) // judged on play, not on menus
            {
                time = frames = timed = 0;
                gpu = cpu = 0;
                return;
            }
            if ((wait -= dt) > 0) return;
            time += dt;
            frames++;
            FrameTimingManager.CaptureFrameTimings();
            if (FrameTimingManager.GetLatestTimings(1, ft) > 0 && ft[0].gpuFrameTime > 0)
            {
                timed++;
                gpu += (float)ft[0].gpuFrameTime;
                cpu += (float)ft[0].cpuMainThreadFrameTime;
            }
            if (time < 2) return;
            float g = timed > frames / 2 ? gpu / timed / 1000 : 0, c = timed > frames / 2 ? cpu / timed / 1000 : 0;
            if (Judge(time / frames, g, c))
            {
                wait = .5f;
                Apply();
            }
            time = frames = timed = 0;
            gpu = cpu = 0;
        }

        /// How many frames a second to aim for.
        public static float Goal
        {
            get
            {
                if (!Gfx.Desktop) return 50;
                double hz = Screen.currentResolution.refreshRateRatio.value;
                if (hz < 50 || double.IsNaN(hz)) hz = 60;
                if (QualitySettings.vSyncCount == 0 && Application.targetFrameRate > 0) hz = Application.targetFrameRate;
                return Mathf.Clamp((float)hz, 60, 120);
            }
        }
        /// The longest a frame may take on a rung before stepping down.
        static float Slow(int step) => 1 / ((step < home ? Goal : Mathf.Min(Goal, 60)) * .93f);

        static float before;
        static int rest, good, patience = 20;
        static bool tried;
        /// Takes the average frame time over two seconds (and, where the system reports them, how long the graphics chip
        /// and the main thread worked on each frame) and says whether the rung changed.
        public static bool Judge(float frame, float gpu = 0, float cpu = 0)
        {
            if (ladder == null) Build();
            if (before > 0)
            {
                bool helped = frame <= before * .95f;
                before = 0;
                if (!helped)
                {
                    Step--;
                    rest = 45; // a minute and a half: a phone that has warmed up by then may need it after all
                    return true;
                }
            }
            if (rest > 0)
            {
                rest--;
                return false;
            }
            if (frame < Slow(Step))
            {
                if (Step == 0) return false;
                // The graphics chip says how busy it was, so a rung up is taken as soon as it clearly fits.
                float up = Slow(Step - 1);
                bool roomy = gpu > 0 && gpu < up * .62f && cpu < up * .8f;
                if (tried && good > 3) tried = false;
                if (!roomy && (++good < patience || gpu > 0)) return false;
                good = 0;
                tried = !roomy;
                Step--;
                return true;
            }
            good = 0;
            if (Step >= ladder.Length - 1) return false;
            // A slow processor is not helped by drawing less.
            if (gpu > 0 && cpu > gpu * 1.15f && cpu > frame * .85f) return false;
            if (tried)
            {
                // It only just coped before, so leave it longer next time.
                tried = false;
                patience = Mathf.Min(patience * 2, 300);
            }
            else
                before = frame;
            Step++;
            return true;
        }
        public static void Forget()
        {
            ladder = null;
            rest = good = 0;
            patience = 20;
            before = 0;
            tried = false;
            Build();
        }
        /// The graphics level changed from outside: start again from it.
        public static void Refresh()
        {
            if (live) live.Apply();
        }
        /// For tests: the share of the pixels still drawn.
        public static float Pixels
        {
            get
            {
                if (ladder == null) return 1;
                float s = ladder[Step].size * (Gfx.Desktop ? Gfx.SizeOf(ladder[Step].level) / Gfx.SizeOf(ladder[0].level) : 1);
                return s * s;
            }
        }
        /// For tests: roughly how much of the full work is still done, counting what each level leaves out besides pixels.
        public static float Load => Pixels * (ladder != null && Gfx.Desktop ? LevelCost[Mathf.Clamp(ladder[Step].level, 0, 3)] / LevelCost[Mathf.Clamp(ladder[0].level, 0, 3)] : 1);
        static readonly float[] LevelCost = { 1, .8f, .58f, .45f };
        public static string Describe() => ladder == null ? "-" : $"rung {Step}/{ladder.Length - 1} level {ladder[Step].level} size {ladder[Step].size:0.##}";

        void Apply()
        {
            width = Screen.width;
            height = Screen.height;
            if (ladder == null) Build();
            Step = Mathf.Clamp(Step, 0, ladder.Length - 1);
            var r = ladder[Step];
            if (Gfx.Desktop && r.level != Gfx.Level)
            {
                Gfx.SetLevel(r.level);
                Gfx.Look();
            }
            if (Rp) Rp.renderScale = Gfx.BaseScale * r.size * Fit(width, height);
            if (pile) pile.quality = r.detail * (Gfx.Desktop ? Gfx.PileDetail(r.level) : 1);
        }
        /// Modern phone screens have far more pixels than their chips can fill with a busy room, and a browser window on a
        /// sharp screen can have more than High draws (Gfx.Budget).
        public static float Fit(float w, float h) => Lite.On ? Mathf.Clamp(Mathf.Sqrt(PhonePixels / (w * h)), .35f, 1)
            : Application.platform == RuntimePlatform.WebGLPlayer ? Mathf.Clamp(Mathf.Sqrt(3e6f / (w * h)), .5f, 1) : 1;
    }
}
