using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;

namespace LT
{
    /// Draws the top of the pile as hundreds of thousands of separately posed bundles.
    ///
    /// When the pile changes, a small shader pass works out where every bundle lies and writes that into two textures.
    /// Each frame the CPU only decides which 2 m patches are on screen and how much detail they get. There are no compute
    /// shaders, so this is the same code on a desktop, a phone and in a browser.
    [DefaultExecutionOrder(200)]
    public class PileRenderer : MonoBehaviour
    {
        const int N = VaultLayout.N, P = 8, Side = N / P, Patches = Side * Side, ListW = 64, ListH = 48;
        const float Edge = P * VaultLayout.Cell;

        public Mesh lod0, lod1;
        public Material bundleMat, underMat;
        public float quality = 1, shadowDist = 20;

        struct Band
        {
            public int bundles;
            public float grow;
            public Mesh mesh;
            public int start, count;
        }
        // Close up, then four steps of fewer and bigger bundles. The last band only casts shadows, and is drawn in 8 m
        // squares with their own bounds, so each shadow cascade and each lamp only draws the money it can see.
        readonly Band[] bands = new Band[6];
        const int Chunk = 4, Chunks = Side / Chunk;
        readonly int[][] chunkList = new int[Chunks * Chunks][];
        readonly int[] chunkCount = new int[Chunks * Chunks], chunkStart = new int[Chunks * Chunks];
        readonly float2[] chunkY = new float2[Chunks * Chunks];
        readonly MaterialPropertyBlock[] chunkProps = new MaterialPropertyBlock[Chunks * Chunks];
        float[] reach = { 8, 17, 29, 43 };
        readonly int[][] lists = new int [6][];
        readonly MaterialPropertyBlock[] props = new MaterialPropertyBlock[6];
        readonly RenderBuffer[] targets = new RenderBuffer[2];
        readonly Plane[] planes = new Plane[6];

        RenderTexture posePos, poseRot, shade;
        Texture2D list;
        NativeArray<float> listData;
        NativeArray<float3> extent;
        Material poser;
        Mesh quad, grid;
        Pile pile;
        int version = -1;
        float nextShade;
        bool shadeDue, allGold;
        int goldCount;

        static readonly Bounds World = new Bounds(new Vector3(0, -5, 0), new Vector3(70, 40, 70));
        static readonly int Height = Shader.PropertyToID("_Height"), PileHeight = Shader.PropertyToID("_PileHeight"),
                            PileAO = Shader.PropertyToID("_PileAO"), BandId = Shader.PropertyToID("_Band"),
                            PosePos = Shader.PropertyToID("_PosePos"), PoseRot = Shader.PropertyToID("_PoseRot"),
                            PatchesId = Shader.PropertyToID("_Patches"), AllGold = Shader.PropertyToID("_LT_AllGold");

        void Start()
        {
            poser = new Material(Resources.Load<Shader>("Shaders/PilePose"));
            posePos = Target(N * 3, N * 2, RenderTextureFormat.ARGBFloat, FilterMode.Point);
            poseRot = Target(N * 3, N * 2, RenderTextureFormat.ARGBHalf, FilterMode.Point);
            shade = Target(N, N, RenderTextureFormat.ARGBHalf, FilterMode.Bilinear);

            list = new Texture2D(ListW, ListH, TextureFormat.RFloat, false, true) { filterMode = FilterMode.Point };
            listData = new NativeArray<float>(ListW * ListH, Allocator.Persistent);
            extent = new NativeArray<float3>(Patches, Allocator.Persistent);

            if (Lite.On)
            {
                // A bundle ten steps away is a few dots on a phone, so it can be bigger and have fewer neighbours.
                Set(0, 5, 1.06f, lod0);
                Set(1, 5, 1.06f, lod1);
                Set(2, 4, 1.2f, lod1);
                Set(3, 3, 1.42f, lod1);
                Set(4, 1, 2.5f, lod1);
                Set(5, 3, 1.42f, lod1);
                reach = new[] { 1.2f, 8, 15, 26 };
                shadowDist = 8;
            }
            else
            {
                // far away and in the shadow maps a bundle is a plain box that wears its own colours
                var lod2 = Box(lod1);
                Set(0, 6, 1, lod0);
                Set(1, 6, 1, lod1);
                Set(2, 5, 1.06f, lod1);
                Set(3, 3, 1.32f, lod2);
                Set(4, 2, 1.7f, lod2);
                Set(5, 4, 1.12f, lod2);
            }
            for (int c = 0; c < chunkList.Length; c++)
            {
                chunkList[c] = new int[Chunk * Chunk];
                chunkProps[c] = new MaterialPropertyBlock();
                chunkProps[c].SetTexture(PosePos, posePos);
                chunkProps[c].SetTexture(PoseRot, poseRot);
                chunkProps[c].SetTexture(PatchesId, list);
            }
            for (int i = 0; i < bands.Length; i++)
            {
                lists[i] = new int[Patches];
                props[i] = new MaterialPropertyBlock();
                props[i].SetTexture(PosePos, posePos);
                props[i].SetTexture(PoseRot, poseRot);
                props[i].SetTexture(PatchesId, list);
            }

            quad = new Mesh { vertices = new[] { new Vector3(-1, -1), new Vector3(-1, 3), new Vector3(3, -1) },
                              triangles = new[] { 0, 1, 2 } };
            grid = Grid();
        }

        /// The bundle as a box of 24 corners. Each face takes its print, part and colour from the corner of the detailed
        /// mesh nearest to it that faces the same way, so an evidence bag still shows its tag and a gold brick stays gold.
        static Mesh Box(Mesh m)
        {
            if (!m || !m.isReadable || m.vertexCount <= 24) return m;
            var b = m.bounds;
            var src = m.vertices;
            var sn = m.normals;
            var suv = m.uv;
            var suv2 = new System.Collections.Generic.List<Vector2>();
            m.GetUVs(1, suv2);
            var scol = m.colors;
            var v = new Vector3[24];
            var n = new Vector3[24];
            var uv = new Vector2[24];
            var uv2 = new Vector2[24];
            var col = new Color[24];
            var tri = new int[36];
            Vector3[] axes = { Vector3.right, Vector3.left, Vector3.up, Vector3.down, Vector3.forward, Vector3.back };
            for (int f = 0; f < 6; f++)
            {
                var nz = axes[f];
                var u = Mathf.Abs(nz.y) > .5f ? Vector3.right : Vector3.up;
                var w = Vector3.Cross(nz, u);
                for (int k = 0; k < 4; k++)
                {
                    float su = k == 1 || k == 2 ? 1 : -1, sw = k >= 2 ? 1 : -1;
                    var dir = nz + u * su + w * sw;
                    var p = b.center + Vector3.Scale(b.extents, dir);
                    int best = 0;
                    float bd = float.MaxValue;
                    for (int i = 0; i < src.Length; i++)
                    {
                        float d = (src[i] - p).sqrMagnitude * (Vector3.Dot(sn[i], nz) > .6f ? 1 : 50);
                        if (d < bd) { bd = d; best = i; }
                    }
                    int at = f * 4 + k;
                    v[at] = p;
                    n[at] = nz;
                    if (suv.Length == src.Length) uv[at] = suv[best];
                    if (suv2.Count == src.Length) uv2[at] = suv2[best];
                    col[at] = scol.Length == src.Length ? scol[best] : Color.white;
                }
                // wind the face so it points along its normal (Unity's front faces: cross(b - a, c - a) faces out)
                bool outward = Vector3.Dot(Vector3.Cross(v[f * 4 + 1] - v[f * 4], v[f * 4 + 2] - v[f * 4]), nz) > 0;
                int[] q = outward ? new[] { 0, 1, 2, 0, 2, 3 } : new[] { 0, 2, 1, 0, 3, 2 };
                for (int k = 0; k < 6; k++) tri[f * 6 + k] = f * 4 + q[k];
            }
            var o = new Mesh { name = m.name + "_Box", vertices = v, normals = n, uv = uv, colors = col };
            o.SetUVs(1, uv2);
            o.triangles = tri;
            o.RecalculateBounds();
            return o;
        }

        void Set(int i, int bundles, float grow, Mesh m) => bands[i] = new Band { bundles = bundles, grow = grow, mesh = m };

        static RenderTexture Target(int w, int h, RenderTextureFormat f, FilterMode filter)
        {
            var t = new RenderTexture(w, h, 0, f, RenderTextureReadWrite.Linear) { filterMode = filter,
                                                                                   wrapMode = TextureWrapMode.Clamp };
            t.Create();
            return t;
        }

        /// The sheet of "more money underneath" that fills the gaps between bundles.
        static Mesh Grid()
        {
            const int n = N + 1;
            var v = new Vector3[n * n];
            var t = new int[N * N * 6];
            int q = 0;
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                    v[y * n + x] =
                        new Vector3(x * VaultLayout.Cell - VaultLayout.Half, 0, y * VaultLayout.Cell - VaultLayout.Half);
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    int a = y * n + x;
                    t[q++] = a;
                    t[q++] = a + n;
                    t[q++] = a + 1;
                    t[q++] = a + 1;
                    t[q++] = a + n;
                    t[q++] = a + n + 1;
                }
            return new Mesh { indexFormat = IndexFormat.UInt32, vertices = v, triangles = t, bounds = World };
        }

        void OnDestroy()
        {
            if (listData.IsCreated)
            {
                listData.Dispose();
                extent.Dispose();
            }
            foreach (var t in new[] { posePos, poseRot, shade })
                if (t) t.Release();
            if (list) Destroy(list);
            if (poser) Destroy(poser);
        }

        /// For the benchmark.
        public string Report()
        {
            string s = "bundles";
            long v = 0;
            int shadowPatches = 0;
            foreach (int c in chunkCount) shadowPatches += c;
            for (int i = 0; i < bands.Length; i++)
            {
                var b = bands[i];
                int n = (i == 5 ? shadowPatches : b.count) * P * P * b.bundles;
                s += $" {n / 1000}k";
                v += (long)n * b.mesh.GetIndexCount(0) / 3;
            }
            return $"{s}, {v / 1000}k triangles";
        }

        void LateUpdate()
        {
            pile = Pile.I;
            var cam = Player.I ? Player.I.cam : null;
            if (!pile || !cam || !listData.IsCreated) return;
            if (version != pile.Version || allGold != pile.allGold || goldCount != pile.goldCount || !posePos.IsCreated()) Pose();
            if (shadeDue && Time.unscaledTime >= nextShade) Shade();
            Cull(cam);
            Draw();
        }

        void Pose()
        {
            version = pile.Version;
            allGold = pile.allGold;
            goldCount = pile.goldCount;
            shadeDue = true;
            poser.SetTexture(Height, pile.HeightTex);
            poser.SetVectorArray("_Gold", pile.gold);
            poser.SetInt("_GoldCount", goldCount);
            poser.SetFloat("_AllGold", allGold ? 1 : 0);
            targets[0] = posePos.colorBuffer;
            targets[1] = poseRot.colorBuffer;
            var old = RenderTexture.active;
            Graphics.SetRenderTarget(targets, posePos.depthBuffer);
            poser.SetPass(0);
            Graphics.DrawMeshNow(quad, Matrix4x4.identity);
            RenderTexture.active = old;
            Shader.SetGlobalTexture(PileHeight, pile.HeightTex);
            Shader.SetGlobalFloat(AllGold, allGold ? 1 : 0);
            new Extents { tex = pile.tex, extent = extent }.Run();
        }

        /// Dune shading is soft, so on phones and in the browser it follows a little behind the digging.
        void Shade()
        {
            shadeDue = false;
            nextShade = Time.unscaledTime +
                        (Application.isMobilePlatform || Application.platform == RuntimePlatform.WebGLPlayer ? .12f : 0);
            var sun = RenderSettings.sun;
            if (!sun)
                foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
                    if (l.type == LightType.Directional) RenderSettings.sun = sun = l;
            poser.SetVector("_SunDir", sun ? -sun.transform.forward : Vector3.up);
            var old = RenderTexture.active;
            Graphics.SetRenderTarget(shade);
            poser.SetPass(1);
            Graphics.DrawMeshNow(quad, Matrix4x4.identity);
            RenderTexture.active = old;
            Shader.SetGlobalTexture(PileAO, shade);
        }

        void Cull(Camera cam)
        {
            GeometryUtility.CalculateFrustumPlanes(cam, planes);
            var eye = cam.transform.position;
            float detail = quality * Settings.Quality;
            float shadowReach = Lite.On ? shadowDist : Mathf.Min(shadowDist, Gfx.PileShadowReach);
            for (int b = 0; b < bands.Length; b++) bands[b].count = 0;
            for (int c = 0; c < chunkCount.Length; c++)
            {
                chunkCount[c] = 0;
                chunkY[c] = new float2(1e6f, -1e6f);
            }
            for (int i = 0; i < Patches; i++)
            {
                var e = extent[i];
                if (e.z <= 0) continue;
                var c = new Vector3((i % Side + .5f) * Edge - VaultLayout.Half, (e.x + e.y) * .5f,
                                    (i / Side + .5f) * Edge - VaultLayout.Half);
                var h = new Vector3(Edge * .5f + .2f, (e.y - e.x) * .5f + .25f, Edge * .5f + .2f);
                var box = new Bounds(c, h * 2);
                float d = Mathf.Sqrt(box.SqrDistance(eye));
                if (d < shadowReach)
                {
                    int ch = i % Side / Chunk + i / Side / Chunk * Chunks;
                    chunkList[ch][chunkCount[ch]++] = i;
                    chunkY[ch] = new float2(Mathf.Min(chunkY[ch].x, e.x), Mathf.Max(chunkY[ch].y, e.y));
                }
                if (!GeometryUtility.TestPlanesAABB(planes, box)) continue;
                float far = d / detail;
                Put(d < reach[0] ? 0 : far < reach[1] ? 1 : far < reach[2] ? 2 : far < reach[3] ? 3 : 4, i);
            }
            int at = 0;
            for (int b = 0; b < bands.Length; b++)
            {
                bands[b].start = at;
                for (int k = 0; k < bands[b].count; k++) listData[at++] = lists[b][k];
            }
            for (int c = 0; c < chunkCount.Length; c++)
            {
                chunkStart[c] = at;
                for (int k = 0; k < chunkCount[c]; k++) listData[at++] = chunkList[c][k];
            }
            list.SetPixelData(listData, 0);
            list.Apply(false);
        }

        void Put(int band, int patch) => lists[band][bands[band].count++] = patch;

        void Draw()
        {
            var rp = new RenderParams(bundleMat) { worldBounds = World, receiveShadows = true,
                                                   shadowCastingMode = ShadowCastingMode.Off };
            for (int b = 0; b < 5; b++)
            {
                var d = bands[b];
                if (d.count == 0) continue;
                props[b].SetVector(BandId, new Vector4(d.start, d.bundles, d.grow, 0));
                rp.matProps = props[b];
                Graphics.RenderMeshPrimitives(rp, d.mesh, 0, d.count * P * P * d.bundles);
            }
            var sh = bands[5];
            rp.shadowCastingMode = ShadowCastingMode.ShadowsOnly;
            for (int c = 0; c < chunkCount.Length; c++)
            {
                if (chunkCount[c] == 0) continue;
                float x0 = c % Chunks * Chunk * Edge - VaultLayout.Half, z0 = c / Chunks * Chunk * Edge - VaultLayout.Half;
                var lo = new Vector3(x0 - .5f, chunkY[c].x - .5f, z0 - .5f);
                var hi = new Vector3(x0 + Chunk * Edge + .5f, chunkY[c].y + .6f, z0 + Chunk * Edge + .5f);
                rp.worldBounds = new Bounds((lo + hi) * .5f, hi - lo);
                chunkProps[c].SetVector(BandId, new Vector4(chunkStart[c], sh.bundles, sh.grow, 0));
                rp.matProps = chunkProps[c];
                Graphics.RenderMeshPrimitives(rp, sh.mesh, 0, chunkCount[c] * P * P * sh.bundles);
            }
            Graphics.RenderMesh(new RenderParams(underMat) { worldBounds = World, receiveShadows = true }, grid, 0,
                                Matrix4x4.identity);
        }

        /// Lowest and highest money in each patch, and whether it has any.
        [BurstCompile]
        struct Extents : IJob
        {
            [ReadOnly]
            public NativeArray<float4> tex;
            public NativeArray<float3> extent;
            public void Execute()
            {
                for (int p = 0; p < Patches; p++)
                {
                    int px = p % Side * P, py = p / Side * P;
                    float lo = 1e6f, hi = -1e6f, any = 0;
                    for (int y = py; y < py + P; y++)
                        for (int x = px; x < px + P; x++)
                        {
                            var c = tex[y * N + x];
                            if (c.z <= 0) continue;
                            any = 1;
                            lo = math.min(lo, c.x);
                            hi = math.max(hi, c.x);
                        }
                    extent[p] = new float3(lo, hi, any);
                }
            }
        }
    }
}
