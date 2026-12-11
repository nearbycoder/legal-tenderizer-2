using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Shows what each part of the picture costs, by drawing the same frame with that part switched off.
    public static class Bench
    {
        public static int W = 2560, H = 1440;
        public static void Run(string file, string title)
        {
            var cam = Camera.main;
            var data = cam.GetUniversalAdditionalCameraData();
            var rp = (UniversalRenderPipelineAsset)GraphicsSettings.currentRenderPipeline;
            var lights = Object.FindObjectsByType<Light>(FindObjectsSortMode.None);
            // Rooms switches off the renderers it joins into bigger meshes
            var props = System.Array.FindAll(Object.FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None), x => x.enabled);
            var s = new StringBuilder($"--- {title}\n");
            float T() => Shot.Cost(W, H, 60);
            void Line(string n, float ms) => s.AppendLine($"{ms,7:0.00}  {n}");

            var aa = data.antialiasing;
            float full = rp.renderScale;
            T(); // the first measure runs slow while the chip speeds up, so every saving is taken against the second
            Line($"everything, {W}x{H} at {full:0.##}, {aa}", T());
            data.renderPostProcessing = false;
            Line("no post effects", T());
            data.renderPostProcessing = true;
            // STP smooths edges over several frames whatever the camera asks for, so the upscaler goes too
            var up = rp.upscalingFilter;
            rp.upscalingFilter = UpscalingFilterSelection.Linear;
            data.antialiasing = AntialiasingMode.None;
            Line($"no anti-aliasing or {up} upscaling", T());
            data.antialiasing = aa;
            rp.upscalingFilter = up;
            var heap = Object.FindFirstObjectByType<PileRenderer>();
            void Money(string pass, bool on)
            {
                heap.bundleMat.SetShaderPassEnabled(pass, on);
                heap.underMat.SetShaderPassEnabled(pass, on);
            }
            Money("DepthOnly", false);
            Money("DepthNormals", false);
            Line("no money in the depth and normals passes", T());
            Money("DepthOnly", true);
            Money("DepthNormals", true);
            Money("ShadowCaster", false);
            Line("no shadows from money", T());
            Money("UniversalForward", false);
            Money("DepthOnly", false);
            Money("DepthNormals", false);
            Line("no money", T());
            Money("ShadowCaster", true);
            Money("UniversalForward", true);
            Money("DepthOnly", true);
            Money("DepthNormals", true);
            foreach (var f in rp.rendererDataList[0].rendererFeatures)
            {
                if (!f.isActive) continue;
                f.SetActive(false);
                Line("no " + f.name, T());
                f.SetActive(true);
            }
            data.renderShadows = false;
            Line("no shadows", T());
            data.renderShadows = true;
            var lit = System.Array.FindAll(lights, l => l.enabled && l.type != LightType.Directional);
            foreach (var l in lit) l.enabled = false;
            Line("no lamps", T());
            foreach (var l in lit) l.enabled = true;
            foreach (var r in props) r.forceRenderingOff = true;
            Line("no props or rooms", T());
            foreach (var r in props) r.forceRenderingOff = false;
            rp.renderScale = full * .5f;
            Line("half resolution", T());
            rp.renderScale = full;
            long tris = 0;
            int n = 0;
            foreach (var r in props)
                if (r.isVisible && r.TryGetComponent<MeshFilter>(out var m) && m.sharedMesh)
                {
                    n++;
                    for (int i = 0; i < m.sharedMesh.subMeshCount; i++) tris += m.sharedMesh.GetIndexCount(i) / 3;
                }
            s.AppendLine(heap.Report());
            s.AppendLine($"{n} of {props.Length} renderers visible, {tris / 1000}k triangles, {lights.Length} lights");
            File.AppendAllText(file, s.ToString());
        }

        /// What each part of the scene costs: every group of renderers under the scene's roots (two levels down), and every
        /// group of lights, switched off in turn. The costliest come first.
        public static string Groups(int w, int h, int top = 25)
        {
            float T() => Shot.Cost(w, h, 30);
            T();
            T();
            float all = Mathf.Min(T(), T(), T());
            var rows = new System.Collections.Generic.List<(float ms, string name)>();
            var roots = UnityEngine.SceneManagement.SceneManager.GetActiveScene().GetRootGameObjects();
            foreach (var r in roots)
            {
                var kids = r.transform.childCount > 0 && r.transform.childCount < 80
                               ? System.Linq.Enumerable.ToArray(System.Linq.Enumerable.Cast<Transform>(r.transform))
                               : new[] { r.transform };
                foreach (var k in kids)
                {
                    var rs = k.GetComponentsInChildren<Renderer>();
                    var ls = k.GetComponentsInChildren<Light>();
                    if (rs.Length > 0)
                    {
                        foreach (var x in rs) x.forceRenderingOff = true;
                        rows.Add((all - T(), $"{r.name}/{k.name}: {rs.Length} renderers"));
                        foreach (var x in rs) x.forceRenderingOff = false;
                    }
                    var on = System.Linq.Enumerable.ToArray(System.Linq.Enumerable.Where(ls, l => l.enabled && l.type != LightType.Directional));
                    if (on.Length > 0)
                    {
                        foreach (var x in on) x.enabled = false;
                        rows.Add((all - T(), $"{r.name}/{k.name}: {on.Length} lights"));
                        foreach (var x in on) x.enabled = true;
                    }
                }
            }
            rows.Sort((a, b) => b.ms.CompareTo(a.ms));
            var sb = new StringBuilder($"all {all:0.00} ms at {w}x{h}, after {Mathf.Min(T(), T(), T()):0.00}\n");
            for (int i = 0; i < Mathf.Min(top, rows.Count); i++) sb.AppendLine($"{rows[i].ms,6:0.00}  {rows[i].name}");
            return sb.ToString();
        }
    }
}
