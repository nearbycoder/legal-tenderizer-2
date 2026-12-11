using System.Collections.Generic;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace LT
{
    /// Money in the air. Every grab, scoop, vortex and deposit is drawn from this one list.
    public class Fly : MonoBehaviour
    {
        struct Bundle
        {
            public Vector3 from, offset, curve, axis, to, lastP;
            public Quaternion lastQ;
            public Transform target;
            public float t, time, spin, size0, size1, swirl;
            public uint style;
            public bool drawn;
        }

        const int Cap = 3072, W = 64, H = Cap / W;
        const float Shrink = .62f; // a flying bundle is smaller than one in the pile, so the mesh is scaled once here

        public static Fly I;
        public static int Alive => I ? I.all.Count : 0;
        public Material mat;
        public Mesh mesh;

        readonly List<Bundle> all = new List<Bundle>(Cap);
        NativeArray<Vector4> pos, rot, pos0, rot0;   // this frame's poses, and the same bundles' poses the frame before
        Texture2D posTex, rotTex, posTex0, rotTex0;
        MaterialPropertyBlock props;
        MotionPass motion;
        int count, sent = -1;
        bool wanted;

        void Awake() => I = this;
        void OnEnable() => RenderPipelineManager.beginCameraRendering += Enqueue;
        void OnDisable() => RenderPipelineManager.beginCameraRendering -= Enqueue;

        void Start()
        {
            var v = mesh.vertices;
            for (int i = 0; i < v.Length; i++) v[i] *= Shrink;
            mesh = Instantiate(mesh);
            mesh.vertices = v;
            mesh.RecalculateBounds();

            pos = new NativeArray<Vector4>(Cap, Allocator.Persistent);
            rot = new NativeArray<Vector4>(Cap, Allocator.Persistent);
            pos0 = new NativeArray<Vector4>(Cap, Allocator.Persistent);
            rot0 = new NativeArray<Vector4>(Cap, Allocator.Persistent);
            posTex = Tex();
            rotTex = Tex();
            posTex0 = Tex();
            rotTex0 = Tex();
            props = new MaterialPropertyBlock();
            props.SetTexture("_PosePos", posTex);
            props.SetTexture("_PoseRot", rotTex);
            props.SetTexture("_PrevPosePos", posTex0);
            props.SetTexture("_PrevPoseRot", rotTex0);
            props.SetTexture("_Patches", Texture2D.blackTexture);
            props.SetVector("_Band", new Vector4(0, 0, 1, 0));
        }

        static Texture2D Tex() => new Texture2D(W, H, TextureFormat.RGBAFloat, false, true) { filterMode = FilterMode.Point };

        void OnDestroy()
        {
            if (pos.IsCreated)
            {
                pos.Dispose();
                rot.Dispose();
                pos0.Dispose();
                rot0.Dispose();
            }
        }

        /// Sends n bundles from a spot along a lobbed arc to a moving target, or to a fixed point if there is no target.
        public static void Send(Vector3 from, float spread, Transform to, Vector3 off, int n, int denom, bool gold, float dur,
                                float arc = .5f, float s0 = 1, float s1 = .55f, float swirl = 0)
        {
            if (!I) return;
            n = Mathf.Min(n, Cap - I.all.Count);
            uint kind = (uint)Mathf.Clamp(denom, 0, 4) | (gold ? 8u : 0u);
            for (int i = 0; i < n; i++)
            {
                var r = Random.insideUnitSphere * spread;
                r.y = Mathf.Abs(r.y) * .4f;
                var a = from + r;
                var b = to ? to.TransformPoint(off) : off;
                I.all.Add(new Bundle { from = a, to = b, target = to, offset = off,
                                       curve = Vector3.up * (arc * Random.Range(.6f, 1.3f)) + Random.insideUnitSphere * arc * .5f,
                                       axis = Random.onUnitSphere, spin = Random.Range(4f, 13f),
                                       time = dur * Random.Range(.8f, 1.25f), t = -Random.value * dur * .35f,
                                       size0 = s0 * Random.Range(.85f, 1.1f), size1 = s1, swirl = swirl * Random.Range(.6f, 1.4f),
                                       style = kind | ((uint)Random.Range(0, 0xfff) << 10) });
            }
        }

        void LateUpdate()
        {
            int n = 0;
            float dt = Time.deltaTime;
            bool mv = wanted;   // a camera with TAA or STP drew the money's motion last frame, so keep the poses it needs
            wanted = false;
            Vector3 lo = Vector3.positiveInfinity, hi = Vector3.negativeInfinity;
            for (int i = all.Count - 1; i >= 0; i--)
            {
                var b = all[i];
                b.t += dt;
                float u = b.t / b.time;
                if (u >= 1)
                {
                    all[i] = all[^1];
                    all.RemoveAt(all.Count - 1);
                    continue;
                }
                if (u < 0)
                {
                    all[i] = b;
                    continue;
                }

                var end = b.target ? b.target.TransformPoint(b.offset) : b.to;
                var p = Vector3.Lerp(b.from, end, b.swirl > 0 ? u * u : u * u * (3 - 2 * u)) + b.curve * (2 * u * (1 - u));
                if (b.swirl > 0)
                {
                    var ahead = (end - b.from).normalized;
                    var side = Vector3.Cross(ahead, Vector3.up).normalized;
                    var up = Vector3.Cross(side, ahead);
                    float turn = u * 11 + b.spin * 3;
                    p += (side * Mathf.Cos(turn) + up * Mathf.Sin(turn)) * (b.swirl * (1 - u) * Mathf.Min(1, u * 3));
                }
                var q = Quaternion.AngleAxis(b.t * b.spin * Mathf.Rad2Deg, b.axis);
                float size = Mathf.Lerp(b.size0, b.size1, u) / Shrink;
                uint seed = b.style | ((uint)(Mathf.Clamp01(size - .5f) * 63) << 4);
                pos[n] = new Vector4(p.x, p.y, p.z, seed);
                rot[n] = new Vector4(q.x, q.y, q.z, q.w);
                if (mv)
                {   // a bundle that just took off has no last pose, so it starts without motion
                    var p0 = b.drawn ? b.lastP : p;
                    var q0 = b.drawn ? b.lastQ : q;
                    pos0[n] = new Vector4(p0.x, p0.y, p0.z, seed);
                    rot0[n] = new Vector4(q0.x, q0.y, q0.z, q0.w);
                }
                n++;
                b.lastP = p;
                b.lastQ = q;
                b.drawn = true;
                all[i] = b;
                lo = Vector3.Min(lo, p);
                hi = Vector3.Max(hi, p);
            }
            count = n;
            if (n == 0) return;
            posTex.SetPixelData(pos, 0);
            posTex.Apply(false);
            rotTex.SetPixelData(rot, 0);
            rotTex.Apply(false);
            if (mv)
            {
                posTex0.SetPixelData(pos0, 0);
                posTex0.Apply(false);
                rotTex0.SetPixelData(rot0, 0);
                rotTex0.Apply(false);
                sent = Time.frameCount;
            }
            var bb = new Bounds();
            bb.SetMinMax(lo - Vector3.one, hi + Vector3.one);   // a bundle is well under a metre across
            var rp = new RenderParams(mat) { worldBounds = bb, matProps = props, receiveShadows = true, shadowCastingMode = ShadowCastingMode.On };
            Graphics.RenderMeshPrimitives(rp, mesh, 0, n);
        }

        void Enqueue(ScriptableRenderContext ctx, Camera cam)
        {
            if (count > 0 && cam.cameraType == CameraType.Game && cam.TryGetComponent(out UniversalAdditionalCameraData d))
                d.scriptableRenderer?.EnqueuePass(motion ??= new MotionPass(this));
        }

        /// URP's motion pass only draws renderers, so TAA and STP saw the flying money move with the camera alone and left
        /// a trail behind it. This draws each bundle's own motion over the camera's, from the poses LateUpdate kept.
        class MotionPass : ScriptableRenderPass
        {
            class Data { public Fly f; public int pass; }
            readonly Fly f;
            readonly int pass;

            public MotionPass(Fly f)
            {
                this.f = f;
                pass = f.mat.FindPass("MotionVectors");
                renderPassEvent = RenderPassEvent.BeforeRenderingPostProcessing;
            }

            public override void RecordRenderGraph(RenderGraph rg, ContextContainer frame)
            {
                var cd = frame.Get<UniversalCameraData>();
                if (pass < 0 || cd.antialiasing != AntialiasingMode.TemporalAntiAliasing || !cd.postProcessEnabled) return;
                f.wanted = true;
                if (f.sent != Time.frameCount) return;   // no last poses this frame (TAA just came on)
                var res = frame.Get<UniversalResourceData>();
                using var b = rg.AddRasterRenderPass<Data>("Flying money motion", out var d);
                d.f = f;
                d.pass = pass;
                b.SetRenderAttachment(res.motionVectorColor, 0, AccessFlags.ReadWrite);
                b.SetRenderAttachmentDepth(res.motionVectorDepth, AccessFlags.ReadWrite);
                b.SetRenderFunc(static (Data x, RasterGraphContext c) => c.cmd.DrawMeshInstancedProcedural(x.f.mesh, 0, x.f.mat, x.pass, x.f.count, x.f.props));
            }
        }
    }
}
