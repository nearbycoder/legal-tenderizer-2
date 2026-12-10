using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace LT.EditorTools
{
    /// Each wing of the heist is its own scene, built from that wing's kit in Art/Models/Env/W<n>.
    /// Missing pieces fall back to the shared bank kit in Art/Models/Env.
    public static partial class SceneBuilder
    {
        /// The wing being built right now (0-based).
        static int W;

        [System.Serializable]
        class Lamp1
        {
            public string color;
            public float intensity, range;
        }
        [System.Serializable]
        class Lamps
        {
            public Lamp1 bay, hall, lobby, key;
        }
        [System.Serializable]
        class Layout
        {
            public int levels, floorTile = 2;
            public float[] half;
            public float drop;
            public Lamps lamps;
        }
        [System.Serializable]
        class Spin
        {
            public string axis;
            public float rpm;
        }
        [System.Serializable]
        class DressProp
        {
            public string name, parent;
            public float[] pos, box, boxCenter;
            public float yaw;
            public bool shadows = true;
            public Spin spin;
        }
        [System.Serializable]
        class DressLight
        {
            public float[] pos;
            public string color, type;
            public float intensity, range;
            public bool strobe;
        }
        [System.Serializable]
        class Dressing
        {
            public DressProp[] props;
            public DressLight[] lights;
        }

        public static string ScenePath(int w) => w == 0 ? "Assets/Scenes/Game.unity" : $"Assets/Scenes/Game_W{w + 1}.unity";
        static string Kit => $"Assets/Art/Models/Env/W{W + 1}/";

        /// The wing's own version of an environment piece, or the shared one.
        static string Env(string piece, string shared = null)
        {
            string p = $"Env/W{W + 1}/{piece}";
            if (Opt(p)) return p;
            return "Env/" + (shared ?? piece);
        }
        static Layout WingLayout()
        {
            var f = Kit + "layout.json";
            return File.Exists(f) ? JsonUtility.FromJson<Layout>(File.ReadAllText(f)) : null;
        }
        static Dressing WingDressing()
        {
            var f = Kit + "dressing.json";
            return File.Exists(f) && Opt($"Env/W{W + 1}/Dressing") ? JsonUtility.FromJson<Dressing>(File.ReadAllText(f)) : null;
        }
        static Color Hex(string h, Color fallback)
        {
            if (h != null && ColorUtility.TryParseHtmlString(h, out var c)) return c;
            return fallback;
        }
        static Vector3 V3(float[] a) => a == null || a.Length < 3 ? Vector3.zero : new Vector3(a[0], a[1], a[2]);

        /// Props and lights that make each wing its own place: evidence cages, armored trucks, slot banks, presses, bullion.
        static void DressWing(Transform vault, Transform cols)
        {
            var d = WingDressing();
            if (d == null) return;
            string m = $"Env/W{W + 1}/Dressing";
            var root = new GameObject("WingDressing").transform;
            root.SetParent(vault, false);
            foreach (var p in d.props ?? new DressProp[0])
            {
                if (Blocked(p)) continue;
                // a few names collide with things the game looks up by name
                var t = Child(m, p.name, root, V3(p.pos), p.yaw);
                if (p.name == "VaultDoor") t.name = "HeroDoor";
                if (!p.shadows)
                    foreach (var r in t.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = ShadowCastingMode.Off;
                if (p.spin != null && p.spin.rpm != 0)
                {
                    var s = t.gameObject.AddComponent<Spinner>();
                    s.axis = p.spin.axis == "y" ? Vector3.up : p.spin.axis == "z" ? Vector3.forward : Vector3.right;
                    s.rpm = p.spin.rpm;
                }
                else
                    foreach (var x in t.GetComponentsInChildren<Transform>()) x.gameObject.isStatic = true;
                if (p.box != null && p.box.Length == 3)
                {
                    var c = p.boxCenter != null && p.boxCenter.Length == 3 ? V3(p.boxCenter) : new Vector3(0, p.box[1] / 2, 0);
                    var w = Wall(cols, t.position + Quaternion.Euler(0, p.yaw, 0) * c, V3(p.box), p.name);
                    w.transform.rotation = Quaternion.Euler(0, p.yaw, 0);
                }
            }
            foreach (var l in d.lights ?? new DressLight[0])
            {
                var lamp = Lamp(root, V3(l.pos), Hex(l.color, Color.white), l.intensity, Mathf.Max(1, l.range),
                                l.type == "Spot" ? LightType.Spot : LightType.Point);
                if (l.strobe) lamp.gameObject.AddComponent<Strobe>();
            }
        }

        /// Lobby floor the cast, the machines and the working props need: (min x, min z, max x, max z).
        static readonly Vector4[] Reserved =
        {
            new(11.0f, -48f, 16f, -43.0f),   // freight lift
            new(-16f, -48f, -10.4f, -44.2f), // Old Dime and his stall
            new(14.4f, -37.0f, 16f, -34.2f), // job board
            new(9.0f, -41.9f, 10.6f, -40.1f), // Penny
            new(6.0f, -40.3f, 9.0f, -36.7f),  // the Dozer's parking spot
            new(-16f, -42.6f, -14.0f, -40.4f), // the teller
        };
        /// A lobby prop that would land on the cast is left out (the wing's hero pieces are placed clear of them).
        static bool Blocked(DressProp p)
        {
            var at = V3(p.pos);
            if (at.z > VaultLayout.LobbyFrontZ + .5f || at.y < -.5f) return false;
            if (p.name == "VaultDoor") return true; // the Reserve's hero door would cover the teller
            float r = p.box != null && p.box.Length == 3 ? Mathf.Min(p.box[0], p.box[2]) * .5f : .3f;
            foreach (var q in Reserved)
                if (at.x + r > q.x && at.x - r < q.z && at.z + r > q.y && at.z - r < q.w)
                    return true;
            return false;
        }

        [MenuItem("Legal Tenderizer/Build All Wing Scenes")]
        public static void BuildAll()
        {
            for (int w = 0; w < Wing.All.Length; w++) BuildGame(w);
            var list = new EditorBuildSettingsScene[Wing.All.Length];
            for (int w = 0; w < list.Length; w++) list[w] = new EditorBuildSettingsScene(ScenePath(w), true);
            EditorBuildSettings.scenes = list;
            EditorSceneManager.OpenScene(ScenePath(0));
        }
    
        /// The wing's own bundle (evidence bag, strapped brick, casino band, uncut sheet, gold brick) as one instanced mesh:
        /// every part in a single submesh, the part id in uv2.x and its linear colour in the vertex colour.
        static (Mesh, Mesh) WingBundle(int w)
        {
            var src = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Art/Models/Bundles/Bundle_W{w + 1}.fbx");
            if (!src) return (null, null);
            Directory.CreateDirectory("Assets/Art/Generated");
            Mesh Merge(string lod)
            {
                MeshFilter mf = null;
                foreach (var f in src.GetComponentsInChildren<MeshFilter>(true))
                    if (f.name.EndsWith(lod)) mf = f;
                if (!mf) return null;
                var m = mf.sharedMesh;
                var mats = mf.GetComponent<MeshRenderer>().sharedMaterials;
                var tris = new System.Collections.Generic.List<int>();
                for (int k = 0; k < m.subMeshCount; k++)
                {
                    // the evidence bag is a clear film: leave it out so the cash inside shows
                    if (k < mats.Length && mats[k] && mats[k].name.Contains("Bag")) continue;
                    tris.AddRange(m.GetTriangles(k));
                }
                var o = new Mesh { name = $"Bundle_W{w + 1}{lod}" };
                o.vertices = m.vertices;
                o.normals = m.normals;
                o.uv = m.uv;
                var uv2 = new System.Collections.Generic.List<Vector2>();
                m.GetUVs(1, uv2);
                if (uv2.Count == m.vertexCount) o.SetUVs(1, uv2);
                var cols = m.colors;
                if (cols.Length == m.vertexCount)
                {
                    for (int i = 0; i < cols.Length; i++) cols[i] = cols[i].linear;
                    o.colors = cols;
                }
                o.SetTriangles(tris, 0);
                o.RecalculateBounds();
                string path = $"Assets/Art/Generated/{o.name}.asset";
                AssetDatabase.DeleteAsset(path);
                AssetDatabase.CreateAsset(o, path);
                return o;
            }
            return (Merge("_LOD0"), Merge("_LOD1"));
        }
    
        /// Thousands of tiles become a few dozen meshes: one per material per 16 m chunk, so culling still works.
        [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
        struct Packed
        {
            public ushort px, py, pz, pw;
            public sbyte nx, ny, nz, nw;
            public Color32 c;
        }
        /// Rewrites a merged chunk as 16 bytes a vertex instead of 28: half-float positions around the chunk's centre (under
        /// 8 mm off anywhere in a 32 m chunk, and the same rounding for the same point), byte normals, byte colours.
        /// Returns the centre, where the chunk's object goes.
        static Vector3 Pack(Mesh m)
        {
            var centre = m.bounds.center;
            var size = m.bounds.size;
            var pos = m.vertices;
            var nor = m.normals;
            var col = m.colors32;
            var tris = m.triangles;
            var data = new Packed[pos.Length];
            sbyte B(float x) => (sbyte)Mathf.Clamp(Mathf.RoundToInt(x * 127), -127, 127);
            for (int i = 0; i < pos.Length; i++)
            {
                var p = pos[i] - centre;
                var q = i < nor.Length ? nor[i] : Vector3.up;
                data[i] = new Packed { px = Mathf.FloatToHalf(p.x), py = Mathf.FloatToHalf(p.y), pz = Mathf.FloatToHalf(p.z), pw = Mathf.FloatToHalf(1),
                                       nx = B(q.x), ny = B(q.y), nz = B(q.z), c = i < col.Length ? col[i] : new Color32(255, 255, 255, 255) };
            }
            m.Clear();
            m.SetVertexBufferParams(pos.Length, new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float16, 4),
                                    new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4),
                                    new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4));
            m.SetVertexBufferData(data, 0, 0, data.Length);
            m.indexFormat = pos.Length < 65536 ? IndexFormat.UInt16 : IndexFormat.UInt32;
            m.SetIndexBufferParams(tris.Length, m.indexFormat);
            if (m.indexFormat == IndexFormat.UInt16) m.SetIndexBufferData(System.Array.ConvertAll(tris, t => (ushort)t), 0, 0, tris.Length);
            else m.SetIndexBufferData(tris, 0, 0, tris.Length);
            var b = new Bounds(Vector3.zero, size);
            m.subMeshCount = 1;
            m.SetSubMesh(0, new SubMeshDescriptor(0, tris.Length) { bounds = b, vertexCount = pos.Length }, MeshUpdateFlags.DontRecalculateBounds);
            m.bounds = b;
            return centre;
        }
        static void Merge(Transform group, float chunk = 16)
        {
            if (!group) return;
            var bins = new System.Collections.Generic.Dictionary<(Material, int, int, ShadowCastingMode), System.Collections.Generic.List<CombineInstance>>();
            var dead = new System.Collections.Generic.List<GameObject>();
            foreach (var mf in group.GetComponentsInChildren<MeshFilter>())
            {
                var r = mf.GetComponent<MeshRenderer>();
                if (!r || !mf.sharedMesh || r.GetComponent<LODGroup>()) continue;
                var c = r.bounds.center;
                int cx = Mathf.FloorToInt(c.x / chunk), cz = Mathf.FloorToInt(c.z / chunk);
                var mats = r.sharedMaterials;
                for (int k = 0; k < mf.sharedMesh.subMeshCount && k < mats.Length; k++)
                {
                    var key = (mats[k], cx, cz, r.shadowCastingMode);
                    if (!bins.TryGetValue(key, out var list)) bins[key] = list = new();
                    list.Add(new CombineInstance { mesh = mf.sharedMesh, subMeshIndex = k, transform = mf.transform.localToWorldMatrix });
                }
                dead.Add(mf.gameObject);
            }
            string dir = $"Assets/Art/Generated/W{W + 1}";
            Directory.CreateDirectory(dir);
            int n = 0;
            foreach (var kv in bins)
            {
                var m = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32, name = $"{group.name}_{n}" };
                m.CombineMeshes(kv.Value.ToArray(), true, true);
                m.RecalculateBounds();
                m.Optimize();
                var centre = Pack(m);
                string path = $"{dir}/{group.name}_{n++}.asset";
                AssetDatabase.DeleteAsset(path);
                AssetDatabase.CreateAsset(m, path);
                var so = new SerializedObject(m); // the game never reads them back, so no second copy in memory
                so.FindProperty("m_IsReadable").boolValue = false;
                so.ApplyModifiedPropertiesWithoutUndo();
                var g = new GameObject(m.name);
                g.transform.SetParent(group, false);
                g.transform.localPosition = centre;
                g.AddComponent<MeshFilter>().sharedMesh = m;
                var mr = g.AddComponent<MeshRenderer>();
                mr.sharedMaterial = kv.Key.Item1;
                mr.shadowCastingMode = kv.Key.Item4;
                // already merged: static batching would only make another copy
                GameObjectUtility.SetStaticEditorFlags(g, (StaticEditorFlags)~0 & ~StaticEditorFlags.BatchingStatic);
            }
            // remove the tiles, keeping anything that still carries a collider or a light
            foreach (var d in dead)
            {
                if (!d) continue;
                if (d.GetComponentInChildren<Collider>() || d.GetComponentInChildren<Light>())
                {
                    foreach (var r in d.GetComponentsInChildren<MeshRenderer>()) Object.DestroyImmediate(r);
                    foreach (var f in d.GetComponentsInChildren<MeshFilter>()) Object.DestroyImmediate(f);
                    continue;
                }
                Object.DestroyImmediate(d);
            }
        }
    }
}
