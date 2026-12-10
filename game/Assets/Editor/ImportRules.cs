using UnityEditor;
using UnityEngine;

namespace LT.EditorTools
{
    public class ImportRules : AssetPostprocessor
    {
        /// Raise this when a rule changes, or Unity keeps what it already imported.
        public override uint GetVersion() => 11;
        void OnPreprocessTexture()
        {
            var t = (TextureImporter)assetImporter;
            if (assetPath.Contains("Resources/Icons") || assetPath.Contains("Resources/UI") ||
                assetPath.Contains("Resources/Portraits") || assetPath.Contains("Resources/Pics"))
            {
                // GUI textures are always kept uncompressed, so only the logo and glows stay that type
                t.textureType = assetPath.Contains("Resources/UI") ? TextureImporterType.GUI : TextureImporterType.Default;
                t.sRGBTexture = true;
                t.alphaIsTransparency = true;
                // a portrait is drawn near its own size, and without mip levels its 720 px compress (with them they cannot)
                t.mipmapEnabled = !assetPath.Contains("Portraits");
                t.wrapMode = TextureWrapMode.Clamp;
                // Portraits and pictures look the same in high quality compression at a quarter of the size; the logo
                // and the soft glows stay exact.
                t.textureCompression = assetPath.Contains("Resources/UI") ? TextureImporterCompression.Uncompressed
                                                                          : TextureImporterCompression.CompressedHQ;
                t.maxTextureSize = 2048;
                t.npotScale = TextureImporterNPOTScale.None;
            }

            // The browser version is downloaded every time, so its pictures are packed tighter.
            string f = System.IO.Path.GetFileNameWithoutExtension(assetPath);
            bool soft = f is "rays" or "rosette" or "glow", packed = assetPath.Contains("Portraits") ||
                                                                           assetPath.Contains("Resources/Pics") ||
                                                                           assetPath.Contains("Art/Textures");
            if (!soft && !packed) return;
            var w = t.GetPlatformTextureSettings("WebGL");
            w.overridden = true;
            if (packed && context.selectedBuildTarget == BuildTarget.WebGL) t.npotScale = TextureImporterNPOTScale.ToLarger;
            w.maxTextureSize = soft ? 512 : 2048;
            if (packed)
            {
                w.format = t.DoesSourceTextureHaveAlpha() || t.textureType == TextureImporterType.NormalMap
                               ? TextureImporterFormat.DXT5Crunched
                               : TextureImporterFormat.DXT1Crunched;
                w.compressionQuality = 85;
            }
            t.SetPlatformTextureSettings(w);
        }
        void OnPreprocessAudio()
        {
            var a = (AudioImporter)assetImporter;
            bool music = assetPath.Contains("/Score/") || assetPath.Contains("/music"), voice = assetPath.Contains("/Voice/");
            var s = a.defaultSampleSettings;
            s.loadType = music   ? AudioClipLoadType.Streaming
                         : voice ? AudioClipLoadType.CompressedInMemory
                                 : AudioClipLoadType.DecompressOnLoad;
            s.compressionFormat = music || voice ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM;
            s.quality = music ? .6f : .7f;
            // the browser version is a download every time, and browsers cannot stream
            if (context.selectedBuildTarget == BuildTarget.WebGL)
            {
                s.loadType = music || voice ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad;
                s.compressionFormat = AudioCompressionFormat.AAC;
                s.preloadAudioData = !music && !voice;
                s.quality = music ? .25f : .1f;
            }
            a.defaultSampleSettings = s;
            // Every voice line is already mixed to its character's loudness. Peak-normalizing them again on import
            // spread them over 12 dB, so some lines shouted and others whispered.
            var so = new SerializedObject(a);
            var norm = so.FindProperty("m_Normalize");
            if (norm != null && norm.boolValue == voice)
            {
                norm.boolValue = !voice;
                so.ApplyModifiedPropertiesWithoutUndo();
            }
        }
    }
}
