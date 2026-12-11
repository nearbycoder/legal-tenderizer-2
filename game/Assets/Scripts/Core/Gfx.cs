using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// The graphics levels on a computer: Ultra, High, Medium and Low (browsers and phones each have one of their own).
    /// Every level has a budget of pixels to draw the room with and STP rebuilds it at full size, so the level sets both
    /// the resolution and how much goes into each pixel: shadows, shading in corners, light from the lamps.
    /// On Auto, the game starts at a guess from the graphics chip and AutoQuality walks a ladder of levels and sizes until
    /// frames come as fast as the screen shows them (up to 120 a second), never settling below 60 while it can help it.
    public static class Gfx
    {
        public static readonly string[] Levels = { "Ultra", "High", "Medium", "Low" };
        /// Whether this copy of the game has the four levels: computers do; browsers and phones have a level of their own.
        public static bool Desktop => level >= 0;
        static int level = -1;

        static UniversalRenderPipelineAsset Rp => GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
        /// How many pixels each level draws the room with before STP rebuilds the picture at the screen's size. A 1080p or
        /// 1440p screen is drawn at its own size on the top levels; a Retina or 4K screen is drawn smaller and rebuilt, which
        /// costs far less than drawing every pixel and looks nearly the same.
        public static readonly float[] Budget = { 4.2e6f, 3.0e6f, 2.2e6f, 1.5e6f };
        /// A fixed share of the screen's width for a level, for tests; 0 = from the budget.
        public static readonly float[] Sizes = { 0, 0, 0, 0 };
        public static float SizeOf(int lv)
        {
            lv = Mathf.Clamp(lv, 0, Levels.Length - 1);
            if (Sizes[lv] > 0) return Sizes[lv];
            float px = Mathf.Max(1, (float)Screen.width * Screen.height);
            return Mathf.Clamp(Mathf.Sqrt(Budget[lv] / px), .3f, 1);
        }
        static readonly Dictionary<RenderPipelineAsset, float> sizes = new Dictionary<RenderPipelineAsset, float>();
        /// The share of the screen's width the current level draws at before AutoQuality's own adjustment.
        public static float BaseScale
        {
            get
            {
                if (level >= 0) return SizeOf(level);
                var rp = Rp;
                if (!rp) return 1;
                Remember(rp);
                return sizes[rp];
            }
        }
        static void Remember(RenderPipelineAsset rp)
        {
            if (!rp || sizes.ContainsKey(rp) || !(rp is UniversalRenderPipelineAsset u)) return;
            sizes[rp] = u.renderScale;
            if (sizes.Count == 1) Application.quitting += () =>
            {
                foreach (var kv in sizes) // the editor keeps changes to the asset after play stops
                    if (kv.Key is UniversalRenderPipelineAsset a) a.renderScale = kv.Value;
            };
        }
        /// How far from the camera the money casts shadows, and how soon the pile is drawn as fewer, bigger bundles.
        static readonly float[] pileShadow = { 20, 16, 10, 6 }, pileDetail = { 1, .92f, .76f, .6f };
        public static float PileShadowReach => level >= 0 ? pileShadow[level] : 20;
        public static float PileDetail(int lv) => lv >= 0 ? pileDetail[Mathf.Min(lv, pileDetail.Length - 1)] : 1;
        public static float Scale => Rp ? Rp.renderScale : 1;
        public static string Current => level >= 0 ? Levels[level] : QualitySettings.names[QualitySettings.GetQualityLevel()];
        public static int Level => level;
        public static string Describe() => Current + (Rp ? $" ({Rp.name}, scale {Rp.renderScale:0.##}, {Rp.upscalingFilter})" : "") + (Auto ? ", auto" : "");

        /// "Auto" or the name of a level the player chose.
        public static string Choice
        {
            get => trial ?? PlayerPrefs.GetString("gfx", "Auto");
            set
            {
                if (trial != null) trial = value;
                else PlayerPrefs.SetString("gfx", value);
                int i = System.Array.IndexOf(Levels, value);
                SetLevel(i >= 0 ? i : Guess());
                AutoQuality.Forget();
                AutoQuality.Refresh();
                Look();
            }
        }
        public static bool Auto => Choice == "Auto";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Boot()
        {
            // STP's compute shaders can only be built for Direct3D by a Windows computer, and these builds are made on a
            // Mac, so on Direct3D every level rebuilds the picture with FSR instead (the camera's TAA smooths the edges).
            var api = SystemInfo.graphicsDeviceType;
            Debug.Log($"LT graphics: {api} on {SystemInfo.graphicsDeviceName}, up to {UniversalRenderPipeline.maxVisibleAdditionalLights} lamps in view");
            if (!Application.isEditor && (api == GraphicsDeviceType.Direct3D11 || api == GraphicsDeviceType.Direct3D12))
                for (int q = 0; q < QualitySettings.count; q++)
                    if (QualitySettings.GetRenderPipelineAssetAt(q) is UniversalRenderPipelineAsset a &&
                        a.upscalingFilter == UpscalingFilterSelection.STP)
                        a.upscalingFilter = UpscalingFilterSelection.FSR;
            if (Lite.On || Application.platform == RuntimePlatform.WebGLPlayer) return;
            if (System.Array.IndexOf(QualitySettings.names, Levels[0]) < 0) return;
            int pick = System.Array.IndexOf(Levels, Choice);
            SetLevel(pick >= 0 ? pick : Guess());
            // the editor keeps changes made to the assets while playing, so their own sizes are put back on the way out
            for (int i = 0; i < Levels.Length; i++)
                Remember(QualitySettings.GetRenderPipelineAssetAt(System.Array.IndexOf(QualitySettings.names, Levels[i])));
            if (Application.isEditor) Application.quitting += () =>
            {
                QualitySettings.SetQualityLevel(0, false);
                Shader.SetGlobalFloat("_LT_NoBump", 0);
            };
        }

        /// Switches to a level by name, for tests. The player's own choice stays saved as it was, however the test ends.
        public static void Pick(string name)
        {
            if (System.Array.IndexOf(Levels, name) < 0 && name != "Auto") return;
            trial = name;
            Choice = name;
        }
        static string trial;

        public static void SetLevel(int i)
        {
            i = Mathf.Clamp(i, 0, Levels.Length - 1);
            int q = System.Array.IndexOf(QualitySettings.names, Levels[i]);
            if (q < 0) return;
            level = i;
            if (QualitySettings.GetQualityLevel() != q) QualitySettings.SetQualityLevel(q, true);
        }

        static readonly Dictionary<Light, float> lamps = new Dictionary<Light, float>();
        static VolumeProfile post;
        static (float intensity, float threshold, bool hq, BloomFilterMode filter, BloomDownscaleMode down, int steps) bloomWas;
        static bool LampShadows => !Rp || Rp.supportsAdditionalLightShadows;
        /// What a lamp without a shadow is turned down to on this level (see Look). Scripts that set a lamp's brightness
        /// every frame multiply by it.
        public static float LampDim => LampShadows ? 1 : .8f;
        static float Dim(Light l) => l.shadows == LightShadows.None ? LampDim : LampShadows ? 1 : .5f;
        /// For a lamp a script makes while playing, once its brightness is set: it is turned down to the level now, and
        /// from that brightness again whenever the level changes.
        public static void Lamp(Light l)
        {
            lamps[l] = l.intensity;
            l.intensity *= Dim(l);
        }
        /// Fits the lamps and the glow to the level. Without lamp shadows the lamps pour through everything, so they are
        /// turned down to match, and so is the glow; lower levels also blur the glow in fewer, cheaper steps.
        public static void Look()
        {
            if (!Application.isPlaying || !(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset rp)) return;
            bool shadows = rp.supportsAdditionalLightShadows;
            var dead = new List<Light>();
            foreach (var k in lamps.Keys)
                if (!k) dead.Add(k);
            foreach (var k in dead) lamps.Remove(k);
            // Browsers, phones and OpenGL light at most 32 lamps in view and a hall has nearly twice that, so lamps would
            // drop out as the camera turns. There each bay keeps one of its two lamps, brighter and reaching further.
            bool few = Lite.On || UniversalRenderPipeline.maxVisibleAdditionalLights <= 32;
            foreach (var l in Object.FindObjectsByType<Light>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            {
                // strobes set their own brightness every frame
                if (l.type == LightType.Directional || l.GetComponentInParent<Camera>() || l.TryGetComponent(out Strobe _)) continue;
                if (!lamps.TryGetValue(l, out float was))
                {
                    lamps[l] = was = l.intensity;
                    var t = l.transform; // the bay lamps hang two to a bay under Lights (SceneBuilder.Env)
                    if (few && l.type == LightType.Point && t.parent && t.parent.name == "Lights")
                    {
                        int i = t.GetSiblingIndex();
                        if (i % 2 == 1)
                            l.enabled = false;
                        else
                        {
                            lamps[l] = was *= 1.8f;
                            l.range *= 1.25f;
                            // and hangs halfway between where the two did, so the bay is lit evenly
                            if (i + 1 < t.parent.childCount && t.parent.GetChild(i + 1).TryGetComponent(out Light pair) &&
                                pair.type == LightType.Point)
                                t.position = (t.position + pair.transform.position) * .5f;
                        }
                    }
                }
                l.intensity = was * Dim(l);
            }
            Shader.SetGlobalFloat("_LT_NoBump", level >= 3 || Lite.On ? 1 : 0); // Low and phones leave out the fine bumps on props
            // Low has no temporal rebuild (FSR instead of STP) and a browser on a computer draws its whole canvas, so both
            // smooth edges with FXAA
            bool web = Application.platform == RuntimePlatform.WebGLPlayer && !Lite.On;
            if ((Desktop || web) && Camera.main && Camera.main.TryGetComponent(out UniversalAdditionalCameraData cd))
                cd.antialiasing = web || level >= 3 ? AntialiasingMode.FastApproximateAntialiasing : AntialiasingMode.TemporalAntiAliasing;
            Volume vol = null;
            foreach (var v in Object.FindObjectsByType<Volume>(FindObjectsSortMode.None))
                if (v.isGlobal && v.sharedProfile && v.sharedProfile.Has<Bloom>() && v.gameObject.name != "Menu blur") vol = v;
            if (!vol) return;
            if (post != vol.profile)
            {
                post = vol.profile; // a copy for this scene, so the asset is left alone
                post.TryGet(out Bloom b);
                bloomWas = (b.intensity.value, b.threshold.value, b.highQualityFiltering.value, b.filter.value, b.downscale.value,
                            b.maxIterations.value);
            }
            if (!post.TryGet(out Bloom bloom)) return;
            int lv = level >= 0 ? level : 2; // a browser on a computer gets Medium's glow
            bloom.intensity.value = bloomWas.intensity * (shadows ? 1 : .55f);
            bloom.threshold.value = shadows ? bloomWas.threshold : 1.25f;
            bloom.highQualityFiltering.value = bloomWas.hq && lv == 0 && !Lite.On;
            bloom.filter.Override(lv >= 3 || Lite.On ? BloomFilterMode.Dual : bloomWas.filter);
            bloom.downscale.Override(lv >= 2 || Lite.On ? BloomDownscaleMode.Quarter : bloomWas.down);
            bloom.maxIterations.Override(Lite.On || lv >= 3 ? 4 : lv == 2 ? 5 : bloomWas.steps);
        }

        /// A first guess from the graphics chip. AutoQuality corrects it within a minute either way.
        public static int Guess()
        {
            string n = SystemInfo.graphicsDeviceName ?? "";
            int mem = SystemInfo.graphicsMemorySize;
            if (n.StartsWith("Apple"))
            {
                // Apple's chips share memory with the processor, so the name says more than the memory does
                if (n.Contains("Ultra") || n.Contains("Max")) return 0;
                if (n.Contains("Pro")) return 1;
                return n.Contains("M1") ? 3 : 2;
            }
            bool integrated = n.Contains("Intel") && !n.Contains("Arc") || n.Contains("Radeon(TM) Graphics") ||
                              n.Contains("Radeon Graphics") || n.Contains("Vega") || n.Contains("UHD") || n.Contains("Iris");
            if (integrated) return 3;
            if (mem >= 10000) return 0;
            if (mem >= 7000) return 1;
            if (mem >= 3500) return 2;
            return 3;
        }
    }
}
