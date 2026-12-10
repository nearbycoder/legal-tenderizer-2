using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace LT.EditorTools
{
    public static partial class SceneBuilder
    {
        static GameObject Model(string path)
        {
            var g = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Models/" + path + ".fbx");
            if (!g) Debug.LogError("missing model " + path);
            return g;
        }
        /// A model that may not have been made yet; the game falls back to a placeholder.
        static GameObject Opt(string path) => AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Art/Models/" + path + ".fbx");
        static GameObject Put(string model, Transform parent, Vector3 p, float yaw = 0, Vector3? scale = null,
                              bool shadows = true)
        {
            var src = Model(model);
            if (!src) return null;
            var g = (GameObject)PrefabUtility.InstantiatePrefab(src);
            g.transform.SetParent(parent, false);
            g.transform.position = p;
            g.transform.rotation = Quaternion.Euler(0, yaw, 0) * g.transform.rotation;
            if (scale.HasValue) g.transform.localScale = Vector3.Scale(g.transform.localScale, scale.Value);
            if (!shadows)
                foreach (var r in g.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = ShadowCastingMode.Off;
            return g;
        }
        static BoxCollider Wall(Transform t, Vector3 c, Vector3 s, string n = "Wall")
        {
            var g = new GameObject(n);
            g.transform.SetParent(t, false);
            g.transform.position = c;
            var b = g.AddComponent<BoxCollider>();
            b.size = s;
            return b;
        }
        static Light Lamp(Transform t, Vector3 p, Color c, float intensity, float range, LightType ty = LightType.Point,
                          Quaternion? rot = null, float angle = 90, bool sh = false)
        {
            var l = new GameObject("Lamp").AddComponent<Light>();
            l.transform.SetParent(t, false);
            l.transform.position = p;
            l.type = ty;
            l.color = c;
            l.intensity = intensity;
            l.range = range;
            if (rot.HasValue) l.transform.rotation = rot.Value;
            l.spotAngle = angle;
            l.innerSpotAngle = angle * .45f;
            l.shadows = sh ? LightShadows.Soft : LightShadows.None;
            l.shadowStrength = .8f;
            return l;
        }

        static Transform BuildEnvironment()
        {
            var root = new GameObject("Vault").transform;
            Transform G(string n)
            {
                var t = new GameObject(n).transform;
                t.SetParent(root);
                return t;
            }
            var walls = G("Walls");
            var risers = G("Risers");
            var floors = G("Floors");
            var ceil = G("Ceiling");
            var lobby = G("Lobby");
            var lights = G("Lights");
            var cols = G("Colliders");
            float H = VaultLayout.Half;
            var lay = WingLayout();
            var warm = Hex(lay?.lamps?.bay?.color, new Color(1f, .78f, .52f));
            float bayI = lay?.lamps?.bay != null && lay.lamps.bay.intensity > 0 ? lay.lamps.bay.intensity : 5.5f;
            float bayR = lay?.lamps?.bay != null && lay.lamps.bay.range > 0 ? lay.lamps.bay.range : 5.5f;
            var bayAt = W == 4 ? new Vector3(2.6f, 6.8f, .3f) : new Vector3(1.8f, 7.8f, .75f);
            int tile = lay != null && lay.floorTile > 0 ? lay.floorTile : 2;
            for (int i = 0; i < 8; i++)
            {
                float c = -28 + i * 8;
                void Bay(Vector3 p, float yaw)
                {
                    Put(Env("WallBay"), walls, p, yaw, null, false);
                    var f = Quaternion.Euler(0, yaw, 0);
                    foreach (float s in new[] { -1, 1 })
                        Lamp(lights, p + f * new Vector3(s * bayAt.x, bayAt.y, bayAt.z), warm, bayI, bayR);
                }
                Bay(new Vector3(c, 0, H), 180);
                Bay(new Vector3(H, 0, c), -90);
                Bay(new Vector3(-H, 0, c), 90);
                if (Mathf.Abs(c) > 16) Bay(new Vector3(c, 0, -H), 0);
            }
            for (int i = 0; i < 8; i++) Put(Env("Header"), walls, new Vector3(-14 + i * 4, 0, -H), 0, null, false);
            for (int l = 0; l < VaultLayout.Levels; l++)
            {
                float h = VaultLayout.LevelHalf[l], y = VaultLayout.LevelY(l);
                int n = Mathf.RoundToInt(h);
                for (int i = 0; i < n; i++)
                {
                    float c = -h + 1 + i * 2;
                    string r = Env("Riser" + l);
                    if (!(l == VaultLayout.Levels - 1 && Mathf.Abs(c) < 3))
                        Put(r, risers, new Vector3(c, y, h), 180, null, false);
                    Put(r, risers, new Vector3(c, y, -h), 0, null, false);
                    Put(r, risers, new Vector3(h, y, c), -90, null, false);
                    Put(r, risers, new Vector3(-h, y, c), 90, null, false);
                }
                float inner = l + 1 < VaultLayout.Levels ? VaultLayout.LevelHalf[l + 1] : 0;
                int nt = Mathf.RoundToInt(h * 2 / tile);
                string fl = Env("Floor" + l, "Floor" + Mathf.Min(l, 4));
                for (int x = 0; x < nt; x++)
                    for (int z = 0; z < nt; z++)
                    {
                        float px = -h + tile / 2f + x * tile, pz = -h + tile / 2f + z * tile;
                        if (Mathf.Max(Mathf.Abs(px), Mathf.Abs(pz)) < inner) continue;
                        Put(fl, floors, new Vector3(px, y, pz), 0, null, false);
                    }
                int k = l % 4;
                float s0 = l == 0 ? 15 : h - 1;
                float dy = VaultLayout.Drop;
                Vector3 sp = k == 0   ? new Vector3(-s0, y + dy, -h)
                             : k == 1 ? new Vector3(h, y + dy, -(h - 1))
                             : k == 2 ? new Vector3(h - 1, y + dy, h)
                                      : new Vector3(-h, y + dy, h - 1);
                Put(Env("Stair" + l, "Stair"), floors, sp, k == 0 ? 0 : k == 1 ? -90 : k == 2 ? 180 : 90, null, false);
            }
            for (int x = 0; x < 16; x++)
                for (int z = 0; z < 16; z++)
                    if (!(W == 4 && Mathf.Abs(-30 + x * 4) < 8 && Mathf.Abs(-30 + z * 4) < 8))
                    Put(Env("Ceiling"), ceil, new Vector3(-30 + x * 4, VaultLayout.CeilingY - .3f, -30 + z * 4), (x + z) % 2 * 90,
                        null, false);
            // lobby
            float bz = VaultLayout.LobbyBackZ, fz = VaultLayout.LobbyFrontZ, lx = VaultLayout.LobbyHalfX;
            for (int i = 0; i < 8; i++) Put(Env("LobbyWall"), lobby, new Vector3(-14 + i * 4, 0, bz), 0, null, false);
            for (int i = 0; i < 4; i++)
            {
                Put(Env("LobbyWall"), lobby, new Vector3(-lx, 0, bz + 2 + i * 4), 90, null, false);
                Put(Env("LobbyWall"), lobby, new Vector3(lx, 0, bz + 2 + i * 4), -90, null, false);
            }
            for (int x = 0; x < 16; x++)
                for (int z = 0; z < 8; z++)
                    Put(Env("FloorLobby"), lobby, new Vector3(-15 + x * 2, 0, bz + 1 + z * 2), 0, null, false);
            for (int x = 0; x < 8; x++)
                for (int z = 0; z < 4; z++)
                    Put(Env("LobbyCeil"), lobby, new Vector3(-14 + x * 4, VaultLayout.LobbyCeil, bz + 2 + z * 4), 0, null, false);
            for (int i = 0; i < 4; i++) Put(Env("Rail"), lobby, new Vector3(9 + i * 2, 0, fz - .25f));
            for (int i = 0; i < 2; i++) Put(Env("Rail"), lobby, new Vector3(-7 + i * 2, 0, fz - .25f));
            for (int x = 0; x < 4; x++)
                for (int z = 0; z < 2; z++)
                    Lamp(lights, new Vector3(-12 + x * 8, VaultLayout.LobbyCeil - .5f, bz + 4 + z * 8), Hex(lay?.lamps?.lobby?.color, new Color(1, .84f, .62f)),
                         120, 12, LightType.Spot, Quaternion.Euler(90, 0, 0), 125, (x == 1 || x == 2) && z == 0);
            bool dressed = WingDressing() != null;
            Extras(lobby, cols, dressed);
            DressWing(root, cols);
            // colliders
            float ch = 60;
            Wall(cols, new Vector3(0, 0, H + .5f), new Vector3(70, ch, 1));
            Wall(cols, new Vector3(H + .5f, 0, 0), new Vector3(1, ch, 70));
            Wall(cols, new Vector3(-H - .5f, 0, 0), new Vector3(1, ch, 70));
            Wall(cols, new Vector3(-24.2f, 0, -H - 8), new Vector3(16, ch, 16));
            Wall(cols, new Vector3(24.2f, 0, -H - 8), new Vector3(16, ch, 16));
            Wall(cols, new Vector3(0, 0, bz - .5f), new Vector3(40, ch, 1));
            // pillars, and above them the lamps and cornice, stick out from the walls: keep faces out of them
            void Keep(float from, float to, float depth)
            {
                float y = (from + to) / 2, h = to - from;
                Wall(cols, new Vector3(0, y, H), new Vector3(64, h, depth * 2));
                Wall(cols, new Vector3(H, y, 0), new Vector3(depth * 2, h, 64));
                Wall(cols, new Vector3(-H, y, 0), new Vector3(depth * 2, h, 64));
                foreach (float x in new[] { -24.1f, 24.1f }) Wall(cols, new Vector3(x, y, -H), new Vector3(15.8f, h, depth * 2));
            }
            Keep(.4f, 6.5f, .45f);
            Keep(6.5f, 13, 1.1f);
            Wall(cols, new Vector3(0, 9.75f, -H), new Vector3(34, 6.5f, 1.2f));
            // a little below the beams, so a head under a jetpack never goes into them
            Wall(cols, new Vector3(0, VaultLayout.CeilingY + .2f, 0), new Vector3(70, 2, 70));
            Wall(cols, new Vector3(0, VaultLayout.LobbyCeil + 4.8f, (bz + fz) / 2), new Vector3(40, 10, fz - bz));
            Wall(cols, new Vector3(12, .5f, fz - .25f), new Vector3(8, 1.1f, .12f), "Rail");
            Wall(cols, new Vector3(-6, .5f, fz - .25f), new Vector3(4, 1.1f, .12f), "Rail");
            foreach (var t in root.GetComponentsInChildren<Transform>()) t.gameObject.isStatic = true;
            Merge(floors);
            Merge(risers);
            Merge(ceil);
            Merge(walls, 24);
            root.gameObject.AddComponent<Rooms>();
            return root;
        }
        /// The one-off pieces that make the bank feel lived in. Collider sizes are measured before turning.
        static void Extras(Transform root, Transform cols, bool dressed)
        {
            void Add(string n, Vector3 p, float yaw = 0, Vector3? size = null, float depth = 0, bool shadows = true)
            {
                Put("Props/Extra_" + n, root, p, yaw, null, shadows);
                if (size is Vector3 s)
                    Wall(cols, p + Quaternion.Euler(0, yaw, 0) * new Vector3(0, s.y / 2, depth), s, n).transform.rotation =
                        Quaternion.Euler(0, yaw, 0);
            }
            const float top = 12.64f;
            var glow = new Color(1, .80f, .55f);
            // the bank's chandeliers only hang where the wing doesn't bring its own lighting
            if (!dressed)
            {
                Lamp(root, new Vector3(0, 8, 0), glow, 90, 24);
                foreach (int x in new[] { -16, 16 })
                    foreach (int z in new[] { -16, 16 }) Lamp(root, new Vector3(x, 8, z), glow, 90, 24);
                Add("Chandelier", new Vector3(0, top, 0), 0, null, 0, false);
                foreach (int x in new[] { -16, 16 })
                    foreach (int z in new[] { -16, 16 }) Add("Chandelier", new Vector3(x, top, z), 0, null, 0, false);
            }
            Add("Clock", new Vector3(0, 10.75f, -32), 0, null, 0, false);
            if (W != 4) foreach (int x in new[] { -8, 8 }) Add("Column", new Vector3(x, 0, -32.6f), 0, new Vector3(1.2f, 6.5f, 1.2f));
            Add("Camera", new Vector3(16, 4.4f, -45.4f), -90);
            Add("Camera", new Vector3(-16, 4.4f, -45.4f), 90);
            // the bank's own furniture only where the wing doesn't bring its own
            if (dressed) return;
            Add("Trolley", new Vector3(-5.6f, 0, -34), 200, new Vector3(1.5f, 1.1f, .8f));
            Add("GuardDesk", new Vector3(13.4f, 0, -37.4f), -90, new Vector3(2.9f, 1.1f, 1.3f), -.2f);
            Add("Founder", new Vector3(11.4f, 0, -33.3f), 180, new Vector3(1, 2.4f, 1));
            Add("DepositWall", new Vector3(-16, 0, -38.1f), 90, new Vector3(2.9f, 3.5f, .4f), .2f);
        }
        static Volume BuildPost()
        {
            const string p = "Assets/Settings/Post.asset";
            AssetDatabase.DeleteAsset(p);
            var prof = ScriptableObject.CreateInstance<VolumeProfile>();
            AssetDatabase.CreateAsset(prof, p);
            T Add<T>()
                where T : VolumeComponent
            {
                var c = prof.Add<T>(true);
                AssetDatabase.AddObjectToAsset(c, prof);
                return c;
            }
            var tm = Add<Tonemapping>();
            tm.mode.value = TonemappingMode.Neutral;
            var b = Add<Bloom>();
            b.threshold.value = 1.05f;
            b.intensity.value = .55f;
            b.scatter.value = .68f;
            b.highQualityFiltering.value = true;
            b.tint.value = new Color(1, .93f, .85f);
            var ca = Add<ColorAdjustments>();
            ca.postExposure.value = .32f;
            ca.contrast.value = 6;
            ca.saturation.value = 6;
            ca.colorFilter.value = Color.white;
            ca.hueShift.value = 0;
            var dof = Add<DepthOfField>();
            dof.mode.value = DepthOfFieldMode.Off; // menus turn this on
            var v = Add<Vignette>();
            v.intensity.value = .22f;
            v.smoothness.value = .5f;
            v.color.value = new Color(.08f, .02f, .10f);
            EditorUtility.SetDirty(prof);
            AssetDatabase.SaveAssets();
            var g = new GameObject("Post").AddComponent<Volume>();
            g.isGlobal = true;
            g.sharedProfile = prof;
            return g;
        }
        static Camera BuildCamera()
        {
            var c = new GameObject("Camera") { tag = "MainCamera" };
            var cam = c.AddComponent<Camera>();
            cam.fieldOfView = 72;
            cam.nearClipPlane = .03f;
            cam.farClipPlane = 160;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(.06f, .04f, .07f);
            cam.allowHDR = true;
            var cd = cam.GetUniversalAdditionalCameraData();
            cd.renderPostProcessing = true;
            cd.antialiasing = AntialiasingMode.TemporalAntiAliasing;
            cd.taaSettings.quality = TemporalAAQuality.High;
            cd.taaSettings.contrastAdaptiveSharpening = .35f;
            cd.dithering = true;
            return cam;
        }
        static void BuildPile()
        {
            var bm =
                Mat("Assets/Art/Bundle.mat", "LT/Bundle",
                    m => m.SetTexture("_Atlas", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Textures/BillAtlas.png")));
            var um = Mat("Assets/Art/PileUnder.mat", "LT/PileUnder");
            var g = new GameObject("Pile");
            g.AddComponent<Pile>();
            var r = g.AddComponent<PileRenderer>();
            r.bundleMat = bm;
            r.underMat = um;
            r.lod0 = FindMesh("Assets/Art/Models/Bundle.fbx", "Bundle_LOD0");
            r.lod1 = FindMesh("Assets/Art/Models/Bundle.fbx", "Bundle_LOD1");
        }
        static void BuildLighting()
        {
            var l = new GameObject("Key").AddComponent<Light>();
            l.type = LightType.Directional;
            l.transform.rotation = Quaternion.Euler(46, 38, 0);
            l.intensity = 2.1f;
            l.color = new Color(1, .90f, .74f);
            l.shadows = LightShadows.Soft;
            l.shadowStrength = .88f;
            l.shadowBias = .6f;
            l.shadowNormalBias = .4f;
            var lg = new GameObject("Look").AddComponent<LookGlobals>();
            lg.grunge = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/Textures/Grunge.png");
            // each wing has its own air: cool fluorescent evidence room, sodium-orange depot, neon casino, mint-green press, gold reserve
            var wd = Wing.All[W];
            lg.sky = wd.sky;
            lg.equator = wd.equator;
            lg.ground = wd.ground;
            lg.fog = new Color(wd.fog.r, wd.fog.g, wd.fog.b, .36f);
            lg.fogDensity = wd.fogDensity;
            var key = WingLayout()?.lamps?.key;
            if (key != null) l.color = Hex(key.color, l.color);
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = Color.black;
            RenderSettings.fog = false;
            RenderSettings.skybox = null;
            RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
            var shine = new GameObject("Reflections").AddComponent<Reflections>();
            ReflectionProbe Probe(Vector3 c, Vector3 size, Vector3 at, int importance)
            {
                var p = new GameObject("ReflectionProbe").AddComponent<ReflectionProbe>();
                p.transform.SetParent(shine.transform);
                p.transform.position = at;
                p.mode = ReflectionProbeMode.Custom;
                p.boxProjection = true;
                p.hdr = true;
                p.center = c - at;
                p.size = size;
                p.importance = importance;
                p.blendDistance = 2;
                return p;
            }
            shine.probes = new[] { Probe(Vector3.zero, new Vector3(64, 42, 64), new Vector3(8, 5, 8), 1),
                                   Probe(new Vector3(0, 3.2f, -40), new Vector3(32, 6.6f, 16), new Vector3(0, 2.4f, -39), 2) };
        }
    }
}
