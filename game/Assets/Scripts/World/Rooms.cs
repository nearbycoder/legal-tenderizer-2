using System.Collections.Generic;
using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;

namespace LT
{
    /// The bank is built from over a thousand small repeated pieces. Drawing them one at a time is slow on any machine,
    /// so when the game loads, pieces that share a material and sit near each other are merged into one mesh.
    /// Nothing hides the pit from the graphics card while the money buries it, so its floors, walls and lamps are
    /// switched off until a hole comes near them.
    [DefaultExecutionOrder(-300)]
    public class Rooms : MonoBehaviour
    {
        const float Cell = 32;
        const int Sq = 16, Row = VaultLayout.N / Sq; // the pile in 4 m squares

        struct Key
        {
            public Material material;
            public Vector3Int cell;
            public ShadowCastingMode shadows;
        }

        Renderer[] pit;
        Light[] lamps;
        float[] top; // each pit piece's top plus a bite, then each lamp's height
        bool[] lit;
        NativeArray<int4> rect; // the squares over each, pieces then lamps
        NativeArray<float> sq, low;
        int seen;

        void Awake()
        {
            var groups = new Dictionary<Key, List<CombineInstance>>();
            foreach (var r in GetComponentsInChildren<MeshRenderer>())
            {
                var mesh = r.TryGetComponent<MeshFilter>(out var f) ? f.sharedMesh : null;
                if (!r.enabled || !mesh || !mesh.isReadable || r.sharedMaterials.Length != mesh.subMeshCount || r.GetComponentInParent<Spinner>()) continue;
                if (System.Array.Exists(r.sharedMaterials, m => !m || m.renderQueue >= (int)RenderQueue.Transparent)) continue;

                var c = r.bounds.center;
                // split by height too, so looking across the hall does not draw the pit
                var cell = new Vector3Int(Mathf.FloorToInt(c.x / Cell),
                                          c.y < -.2f ? 0
                                          : c.y < 9  ? 1
                                                     : 2,
                                          Mathf.FloorToInt(c.z / Cell));
                for (int i = 0; i < mesh.subMeshCount; i++)
                {
                    var key = new Key { material = r.sharedMaterials[i], cell = cell, shadows = r.shadowCastingMode };
                    if (!groups.TryGetValue(key, out var list)) groups[key] = list = new List<CombineInstance>();
                    list.Add(new CombineInstance { mesh = mesh, subMeshIndex = i, transform = r.localToWorldMatrix });
                }
                r.enabled = false;
            }
            foreach (var g in groups)
            {
                var mesh = new Mesh { name = g.Key.material.name, indexFormat = IndexFormat.UInt32 };
                mesh.CombineMeshes(g.Value.ToArray(), true, true, false);
                mesh.uv = null;
                mesh.UploadMeshData(true);
                var o = new GameObject(mesh.name);
                o.transform.SetParent(transform, false);
                o.AddComponent<MeshFilter>().sharedMesh = mesh;
                var r = o.AddComponent<MeshRenderer>();
                r.sharedMaterial = g.Key.material;
                r.shadowCastingMode = g.Key.shadows;
                r.motionVectorGenerationMode = MotionVectorGenerationMode.Camera;
            }
            Pit();
        }

        /// What the money can bury: the pieces of the pit and the lamps hung in it, each with the squares of pile over it.
        /// Left alone with the web build's lt-nomerged, which switches joined pieces off itself.
        void Pit()
        {
            if (Application.platform == RuntimePlatform.WebGLPlayer && Application.absoluteURL.Contains("lt-nomerged")) return;
            static int S(float v) => math.clamp((int)math.floor((v + VaultLayout.Half) / (Sq * VaultLayout.Cell)), 0, Row - 1);
            var rs = new List<Renderer>();
            var ls = new List<Light>();
            var at = new List<int4>();
            var ys = new List<float>();
            foreach (var r in GetComponentsInChildren<MeshRenderer>())
            {
                var b = r.bounds;
                if (!r.enabled || b.max.y > -.5f) continue;
                rs.Add(r);
                at.Add(new int4(S(b.min.x), S(b.min.z), S(b.max.x), S(b.max.z)));
                ys.Add(b.max.y + 1.5f); // well under: the money is drawn as bundles, and a gap between them must not show the void
            }
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
            {
                var p = l.transform.position;
                if (!l.enabled || l.type == LightType.Directional || p.y > -1 || l.TryGetComponent(out Strobe _)) continue;
                float reach = Mathf.Min(l.range, VaultLayout.Half);
                ls.Add(l);
                at.Add(new int4(S(p.x - reach), S(p.z - reach), S(p.x + reach), S(p.z + reach)));
                ys.Add(p.y);
            }
            if (at.Count == 0) return;
            pit = rs.ToArray();
            lamps = ls.ToArray();
            top = ys.ToArray();
            lit = new bool[lamps.Length];
            System.Array.Fill(lit, true);
            rect = new NativeArray<int4>(at.ToArray(), Allocator.Persistent);
            sq = new NativeArray<float>(Row * Row, Allocator.Persistent);
            low = new NativeArray<float>(at.Count, Allocator.Persistent);
            RenderPipelineManager.beginContextRendering += Bury;
        }

        /// Just before anything is drawn, so after the pile has settled for the frame (Pile.LateUpdate) and a hole never
        /// opens onto a piece still switched off.
        void Bury(ScriptableRenderContext _, List<Camera> __)
        {
            var p = Pile.I;
            if (p && p.surf.IsCreated && p.Version != seen)
            {
                bool first = seen == 0; // every lamp starts lit, and the first look must not give it the extra metre
                seen = p.Version;
                new Cover { surf = p.surf, rect = rect, sq = sq, low = low }.Run();
                for (int i = 0; i < pit.Length; i++)
                    if (pit[i]) pit[i].enabled = low[i] < top[i];
                for (int i = 0, k = pit.Length; i < lamps.Length; i++, k++)
                {
                    // on once anything in its reach is dug to within a level of it, and a metre more before it goes back off
                    bool on = low[k] < top[k] + VaultLayout.Drop + (lit[i] && !first ? 1 : 0);
                    if (on != lit[i] && lamps[i]) lamps[i].enabled = on;
                    lit[i] = on;
                }
            }
            for (int i = 0; i < lamps.Length; i++)
                if (!lit[i] && lamps[i] && lamps[i].enabled) lamps[i].enabled = false; // Bench turns every lamp back on
        }

        void OnDestroy()
        {
            if (!rect.IsCreated) return;
            RenderPipelineManager.beginContextRendering -= Bury;
            rect.Dispose();
            sq.Dispose();
            low.Dispose();
        }

        /// The lowest point of the pile in each square, then under each piece and lamp. Empty cells hold the floor, so a
        /// dug-out cell counts as open.
        [BurstCompile]
        struct Cover : IJob
        {
            [ReadOnly] public NativeArray<float> surf;
            [ReadOnly] public NativeArray<int4> rect;
            public NativeArray<float> sq, low;
            public void Execute()
            {
                const int N = VaultLayout.N;
                for (int i = 0; i < sq.Length; i++) sq[i] = float.MaxValue;
                for (int y = 0; y < N; y++)
                    for (int s = 0; s < Row; s++)
                    {
                        float m = float.MaxValue;
                        for (int x = s * Sq, e = x + Sq; x < e; x++) m = math.min(m, surf[y * N + x]);
                        int k = y / Sq * Row + s;
                        sq[k] = math.min(sq[k], m);
                    }
                for (int i = 0; i < rect.Length; i++)
                {
                    var r = rect[i];
                    float m = float.MaxValue;
                    for (int y = r.y; y <= r.w; y++)
                        for (int x = r.x; x <= r.z; x++) m = math.min(m, sq[y * Row + x]);
                    low[i] = m;
                }
            }
        }
    }
}
