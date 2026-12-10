using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// For the web version, which takes no command line: open the page with `?lt-debug` and every few seconds the browser's
    /// console gets what the game is drawing with.
    public class WebDebug : MonoBehaviour
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (Application.platform != RuntimePlatform.WebGLPlayer || !Application.absoluteURL.Contains("lt-debug")) return;
            var g = new GameObject("WebDebug");
            DontDestroyOnLoad(g);
            g.AddComponent<WebDebug>();
        }
        float next;
        void Update()
        {
            var url = Application.absoluteURL;
            if (url.Contains("lt-nopp"))
                foreach (var c in Camera.allCameras) c.GetUniversalAdditionalCameraData().renderPostProcessing = false;
            if (url.Contains("lt-nohdr") && GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset u) u.supportsHDR = false;
            if (url.Contains("lt-nopile") && FindFirstObjectByType<PileRenderer>() is PileRenderer pr) pr.enabled = false;
            if (url.Contains("lt-noui") && Ui.I) Ui.I.doc.rootVisualElement.style.display = UnityEngine.UIElements.DisplayStyle.None;
            if (url.Contains("lt-nomerged"))
                foreach (var mf in FindObjectsByType<MeshFilter>(FindObjectsSortMode.None))
                    if (mf.sharedMesh && mf.sharedMesh.GetVertexAttributeFormat(VertexAttribute.Position) == VertexAttributeFormat.Float16)
                        mf.GetComponent<MeshRenderer>().enabled = false;
            if (Time.unscaledTime < next) return;
            next = Time.unscaledTime + 3;
            var urp = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            var s = $"LTDEBUG t={Time.unscaledTime:0} q={QualitySettings.names[QualitySettings.GetQualityLevel()]} " +
                    $"rs={(urp ? urp.renderScale : -1):0.00} hdr={(urp ? urp.supportsHDR : false)} msaa={(urp ? urp.msaaSampleCount : -1)} " +
                    $"screen={Screen.width}x{Screen.height} dpi={Screen.dpi:0} fps={1 / Mathf.Max(1e-4f, Time.unscaledDeltaTime):0} " +
                    $"step={AutoQuality.Step} ui={(Ui.I ? Ui.I.screen : "-")}";
            foreach (var c in Camera.allCameras)
                s += $" | cam {c.name} on={c.enabled} tex={(c.targetTexture ? c.targetTexture.name : "-")} rect={c.pixelRect} mask={c.cullingMask} " +
                     $"clear={c.clearFlags} bg={c.backgroundColor} depth={c.depth} pp={c.GetUniversalAdditionalCameraData()?.renderPostProcessing} " +
                     $"pos={c.transform.position} rot={c.transform.eulerAngles} fov={c.fieldOfView} near={c.nearClipPlane} far={c.farClipPlane} " +
                     $"lights={FindObjectsByType<Light>(FindObjectsSortMode.None).Length} amb={RenderSettings.ambientLight} sun={RenderSettings.sun?.intensity}";
            Debug.Log(s);
        }
    }
}
