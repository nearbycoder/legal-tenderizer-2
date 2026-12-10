using Unity.Mathematics;
using UnityEngine;

namespace LT
{
    /// Vault dimensions for the wing being played. The footprint never changes, the pit inside it does. Mirrored by
    /// art/blender/wings.py.
    public static class VaultLayout
    {
        public const int N = 256;        // pile grid resolution
        public const float Cell = 0.25f; // metres per cell
        public const float Half = 32f;   // hall half-extent
        public const float CeilingY = 13f;
        public const float LobbyHalfX = 16f, LobbyBackZ = -48f, LobbyFrontZ = -32f, LobbyCeil = 6.5f;
        public static int Levels = 5;
        public static float Drop = 4f; // height between levels
        public static long TotalBundles = 2_000_000_000L;
        public static float[] LevelHalf = { 32f, 26f, 20f, 14f, 8f };
        public static double[] DenomValue = { 1, 3, 10, 34, 120 };
        public static float DuneAmp = 1, DuneRise = 2.3f;

        public static void Use(Wing w)
        {
            Levels = w.half.Length;
            Drop = w.drop;
            LevelHalf = w.half;
            TotalBundles = w.total;
            DenomValue = w.denom;
            DuneAmp = w.duneAmp;
            DuneRise = w.duneRise;
        }
        public static float LevelY(int i) => -Drop * (i + 1);
        public static float Bottom => LevelY(Levels - 1);

        /// Stairs hug the riser of each terrace: (corner x, z, dir x, dir z, level they descend to)
        public const float StairW = 2.5f, StairRun = 7f;

        public static int LevelAt(float x, float z)
        {
            float m = math.max(math.abs(x), math.abs(z));
            for (int i = Levels - 1; i >= 0; i--)
                if (m <= LevelHalf[i]) return i;
            return -1;
        }

        /// Terrace floor including stair ramps.
        public static float FloorAt(float x, float z)
        {
            int l = LevelAt(x, z);
            if (l < 0) return 0f;
            float y = LevelY(l);
            // Stair into level l starts at its outer edge. Level 0 stair comes down off the lobby lip (z = -32), others alternate
            // sides.
            float h = LevelHalf[l], u, v;
            switch (l % 4)
            {
            case 0:
                v = z + h;
                u = x + (l == 0 ? 15f : h - 1f);
                break; // along -z edge, descending +x
            case 1:
                v = h - x;
                u = z + h - 1f;
                break; // along +x edge, descending +z
            case 2:
                v = h - z;
                u = h - 1f - x;
                break; // along +z edge, descending -x
            default:
                v = x + h;
                u = h - 1f - z;
                break; // along -x edge, descending -z
            }
            if (v >= 0 && v <= StairW && u >= 0 && u <= StairRun) return math.lerp(y + Drop, y, math.saturate(u / StairRun));
            return y;
        }
        public static int Idx(int x, int y) => y * N + x;
        public static float2 CellPos(int x, int y) => new float2((x + .5f) * Cell - Half, (y + .5f) * Cell - Half);
        public static int Denom(float y) => math.clamp((int)math.floor(-y / Drop), 0, Levels - 1);
    }
}
