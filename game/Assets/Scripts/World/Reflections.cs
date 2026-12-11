using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Photographs the room for shiny things to reflect, and again whenever an eighth of the money has gone.
    /// Unity can do this by itself, but not in every browser and not without a window.
    [DefaultExecutionOrder(300)] // after the pile has been handed to the graphics card
    public class Reflections : MonoBehaviour
    {
        const int Size = 128;
        public ReflectionProbe[] probes;
        static readonly(Vector3 ahead, Vector3 up)[] Faces = { (Vector3.right, Vector3.up),   (Vector3.left, Vector3.up),
                                                               (Vector3.up, Vector3.back),    (Vector3.down, Vector3.forward),
                                                               (Vector3.forward, Vector3.up), (Vector3.back, Vector3.up) };

        Camera cam;
        RenderTexture shot, flip;
        RenderTexture[] cubes;
        PileRenderer pile;
        int wait = 3, face, probe;
        float eighth = -1, calm;
        bool busy;

        void Start()
        {
            cam = new GameObject("Reflection camera").AddComponent<Camera>();
            cam.transform.SetParent(transform);
            cam.enabled = false;
            cam.fieldOfView = 90;
            cam.aspect = 1;
            cam.nearClipPlane = .1f;
            cam.farClipPlane = 90;
            cam.allowHDR = true;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(.1f, .07f, .1f);
            // the player's own lists of the money hold only what the player sees: the whole pile comes from DrawFor
            cam.cullingMask = ~(1 << PileRenderer.ViewLayer);
            pile = FindFirstObjectByType<PileRenderer>();
            var d = cam.GetUniversalAdditionalCameraData();
            d.renderPostProcessing = false;
            d.antialiasing = AntialiasingMode.None;
            d.requiresDepthTexture = false;
            d.requiresColorTexture = false;
            d.renderShadows = false; // blurred down from 128 pixels they would not show, and every face would draw them all
            var f = new RenderTextureDescriptor(Size, Size, RenderTextureFormat.ARGBHalf, 24) { sRGB = false };
            shot = new RenderTexture(f);
            f.depthBufferBits = 0;
            flip = new RenderTexture(f);
            cubes = new RenderTexture[probes.Length];
            for (int i = 0; i < probes.Length; i++)
                probes[i].customBakedTexture = cubes[i] = new RenderTexture(
                    Size, Size, 0, RenderTextureFormat.ARGBHalf) { dimension = TextureDimension.Cube, useMipMap = true,
                                                                   autoGenerateMips = false, filterMode = FilterMode.Trilinear };
            cam.targetTexture = shot;
        }

        void OnDestroy()
        {
            if (!shot) return;
            foreach (var t in cubes) Destroy(t);
            Destroy(shot);
            Destroy(flip);
        }

        void LateUpdate()
        {
            if (wait-- > 0) return;
            wait = 0;
            // A photo taken during a delivery or under the alarm would keep the pour or the red light until the next eighth.
            bool loud = World.I && World.I.delivering || Heat.I && Heat.I.active;
            calm = loud ? 0 : calm + Time.deltaTime;
            float now = Mathf.Ceil(8f * Pile.I.Remaining / VaultLayout.TotalBundles);
            if (!busy && now == eighth) return;
            bool first = eighth < 0;
            if (!busy && !first && calm < 3) return;
            if (!busy)
            {
                busy = true;
                eighth = now;
                face = probe = 0;
            }
            // Everything at once behind the loading screen, then one face a frame so nobody notices.
            do Face();
            while (first && busy);
        }

        /// The level's shading in corners, which would draw the room's depth and normals first for every face.
        static ScriptableRendererFeature Ao()
        {
            if (!(GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset rp) || rp.rendererDataList.Length == 0 ||
                !rp.rendererDataList[0])
                return null;
            foreach (var f in rp.rendererDataList[0].rendererFeatures)
                if (f is ScreenSpaceAmbientOcclusion && f.isActive) return f;
            return null;
        }

        void Face()
        {
            var p = probes[probe];
            var cube = cubes[probe];
            cam.transform.SetPositionAndRotation(p.transform.position,
                                                 Quaternion.LookRotation(Faces[face].ahead, Faces[face].up));
            if (pile) pile.DrawFor(cam);
            var ao = Ao();
            if (ao) ao.SetActive(false);
            cam.Render();
            if (ao) ao.SetActive(true);
            Graphics.Blit(shot, flip, new Vector2(1, -1), new Vector2(0, 1));
            Graphics.CopyTexture(flip, 0, 0, cube, face, 0);
            RenderTexture.active = null; // the blit leaves flip active, and letting go of it later would complain
            if (++face < 6) return;
            face = 0;
            cube.GenerateMips();
            cube.IncrementUpdateCount();
            if (++probe == probes.Length) busy = false;
        }
    }
}
