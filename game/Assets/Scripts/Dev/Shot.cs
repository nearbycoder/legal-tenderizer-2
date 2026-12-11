using System.IO;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Developer capture helper: renders the main camera to a PNG from any context (works in batch mode).
    public static class Shot
    {
        static RenderTexture ui;
        static UnityEngine.UIElements.PanelSettings real, mine;
        static Material over;
        static Material Over => over ? over : over = new Material(Shader.Find("Hidden/LT/Over"));
        /// Redirects the UI panel into a texture so batch-mode captures include it. Works on a copy of the panel settings:
        /// in the editor a change to the asset itself outlives play mode, and a panel that clears the screen hides the game.
        public static void UiOn(int w = 1600, int h = 900)
        {
            var doc = Ui.I.doc;
            if (!real) real = doc.panelSettings;
            var ps = Object.Instantiate(real);
            ui = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            ui.Create();
            ps.targetTexture = ui;
            ps.clearColor = true;
            ps.colorClearValue = Color.clear;
            doc.panelSettings = mine = ps;
        }
        /// A new scene brings a new UI that draws to the screen again: point it back at the texture.
        public static void Keep()
        {
            if (!ui || !Ui.I || Ui.I.doc.panelSettings == mine) return;
            int w = ui.width, h = ui.height;
            real = Ui.I.doc.panelSettings;
            ui.Release();
            UiOn(w, h);
        }
        public static void UiOff()
        {
            if (real && Ui.I) Ui.I.doc.panelSettings = real;
            real = null;
            ui = null;
        }
        public static void Overlay(RenderTexture onto)
        {
            if (ui) Graphics.Blit(ui, onto, Over);
        }
        public static string Take(string path, int w = 1600, int h = 900, int warm = 10)
        {
            var cam = Camera.main ? Camera.main : Player.I ? Player.I.cam : null; // a test run switches the main camera off
            if (!cam) return "no camera";
            int ow = w, oh = h;
            w *= 2;
            h *= 2;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            rt.Create();
            var old = cam.targetTexture;
            cam.targetTexture = rt;
            cam.aspect = w / (float)h; // kept: the pile culls with the camera's shape before the next capture is drawn
            Player.Cut(cam);
            for (int i = 0; i < warm; i++) cam.Render(); // let TAA converge
            var sm = RenderTexture.GetTemporary(ow, oh, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            rt.filterMode = FilterMode.Bilinear;
            var prev = RenderTexture.active; // before the blits, which leave sm active
            Graphics.Blit(rt, sm);
            if (ui) Graphics.Blit(ui, sm, Over);
            w = ow;
            h = oh;
            RenderTexture.active = sm;
            var t = new Texture2D(w, h, TextureFormat.RGB24, false);
            t.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            t.Apply();
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(sm);
            cam.targetTexture = old;
            File.WriteAllBytes(path, t.EncodeToPNG());
            Object.DestroyImmediate(t);
            Object.DestroyImmediate(rt);
            return path;
        }

        /// Average milliseconds for the graphics card to draw one full frame at this size.
        public static float Cost(int w, int h, int frames = 60)
        {
            var cam = Camera.main;
            var old = cam.targetTexture;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var dot = new Texture2D(1, 1, TextureFormat.RGB24, false);
            cam.targetTexture = rt;
            void Wait()
            {
                RenderTexture.active = rt;
                dot.ReadPixels(new Rect(0, 0, 1, 1), 0, 0);
                RenderTexture.active = null;
            }
            for (int i = 0; i < 10; i++) cam.Render();
            Wait();
            float t = Time.realtimeSinceStartup;
            for (int i = 0; i < frames; i++) cam.Render();
            Wait();
            t = (Time.realtimeSinceStartup - t) * 1000 / frames;
            cam.targetTexture = old;
            Object.DestroyImmediate(rt);
            Object.DestroyImmediate(dot);
            return t;
        }
    }
}
