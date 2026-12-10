using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace LT
{
    /// A wing's floors, walls and ceilings are a few dozen pieces repeated hundreds of times. Drawn one at a time they
    /// are slow on any machine, and stored already joined they made the download hundreds of megabytes of copies. So the
    /// game ships each piece once, with a list of where its copies go, and joins them into one mesh per material per
    /// chunk as the wing loads. Runs before Rooms, which would otherwise join them a second time.
    [DefaultExecutionOrder(-400)]
    public class Scenery : MonoBehaviour
    {
        [System.Serializable]
        public class Bin
        {
            public string name;
            public Material material;
            public ShadowCastingMode shadows;
            public Mesh[] meshes;
            public int[] subs;
            public Matrix4x4[] places; // in this object's space
        }
        public List<Bin> bins = new();

        void Awake()
        {
            var clock = System.Diagnostics.Stopwatch.StartNew();
            foreach (var b in bins) Build(b);
            Debug.Log($"Scenery {name}: {bins.Count} meshes joined in {clock.ElapsedMilliseconds} ms");
        }

        void Build(Bin b)
        {
            var ci = new CombineInstance[b.meshes.Length];
            for (int i = 0; i < ci.Length; i++)
                ci[i] = new CombineInstance { mesh = b.meshes[i], subMeshIndex = b.subs[i], transform = b.places[i] };
            var m = new Mesh { name = b.name, indexFormat = IndexFormat.UInt32 };
            m.CombineMeshes(ci, true, true, false);
            var centre = Pack(m);
            m.UploadMeshData(true); // the game never reads it back, so no second copy in memory
            var g = new GameObject(b.name);
            g.transform.SetParent(transform, false);
            g.transform.localPosition = centre;
            g.AddComponent<MeshFilter>().sharedMesh = m;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterial = b.material;
            r.shadowCastingMode = b.shadows;
            r.motionVectorGenerationMode = MotionVectorGenerationMode.Camera;
            r.lightProbeUsage = LightProbeUsage.Off;
        }

        [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
        struct Packed
        {
            public ushort px, py, pz, pw;
            public sbyte nx, ny, nz, nw;
            public Color32 c;
        }
        /// Rewrites a joined chunk as 16 bytes a vertex instead of 28: half-float positions around the chunk's centre (under
        /// 8 mm off anywhere in a 32 m chunk, and the same rounding for the same point), byte normals, byte colours.
        /// Returns the centre, where the chunk's object goes.
        static Vector3 Pack(Mesh m)
        {
            var bounds = m.bounds;
            var centre = bounds.center;
            var pos = m.vertices;
            var nor = m.normals;
            var col = m.colors32;
            var tris = m.triangles;
            var data = new Packed[pos.Length];
            static sbyte B(float x) => (sbyte)Mathf.Clamp(Mathf.RoundToInt(x * 127), -127, 127);
            ushort one = Mathf.FloatToHalf(1);
            var white = new Color32(255, 255, 255, 255);
            for (int i = 0; i < pos.Length; i++)
            {
                var p = pos[i] - centre;
                var q = i < nor.Length ? nor[i] : Vector3.up;
                data[i] = new Packed { px = Mathf.FloatToHalf(p.x), py = Mathf.FloatToHalf(p.y), pz = Mathf.FloatToHalf(p.z), pw = one,
                                       nx = B(q.x), ny = B(q.y), nz = B(q.z), c = i < col.Length ? col[i] : white };
            }
            m.Clear();
            m.SetVertexBufferParams(pos.Length, new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float16, 4),
                                    new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4),
                                    new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4));
            m.SetVertexBufferData(data, 0, 0, data.Length);
            if (pos.Length < 65536)
            {
                var small = new ushort[tris.Length];
                for (int i = 0; i < tris.Length; i++) small[i] = (ushort)tris[i];
                m.SetIndexBufferParams(tris.Length, IndexFormat.UInt16);
                m.SetIndexBufferData(small, 0, 0, tris.Length);
            }
            else
            {
                m.SetIndexBufferParams(tris.Length, IndexFormat.UInt32);
                m.SetIndexBufferData(tris, 0, 0, tris.Length);
            }
            var b = new Bounds(Vector3.zero, bounds.size);
            m.subMeshCount = 1;
            m.SetSubMesh(0, new SubMeshDescriptor(0, tris.Length) { bounds = b, vertexCount = pos.Length }, MeshUpdateFlags.DontRecalculateBounds);
            m.bounds = b;
            return centre;
        }
    }
}
