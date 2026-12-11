using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace LT
{
    /// A sound that keeps going while a tool is used. Set its volume and pitch every frame and it follows smoothly.
    public class AudioHandle
    {
        public static readonly List<AudioHandle> All = new List<AudioHandle>();
        public AudioSource s;
        public float volume, pitch = 1;

        public void Set(float toVolume, float toPitch)
        {
            if (!s) return;
            float dt = Time.unscaledDeltaTime;
            volume = Mathf.Lerp(volume, toVolume, 1 - Mathf.Exp(-12 * dt));
            pitch = Mathf.Lerp(pitch, toPitch, 1 - Mathf.Exp(-8 * dt));
            s.volume = volume * Settings.Sfx;
            s.pitch = pitch;
            if (volume > .003f && !s.isPlaying)
                s.Play();
            else if (volume < .003f && s.isPlaying)
                s.Pause();
        }
    }

    /// Sound effects, music and the hum of the vault. Clips live in Resources/Audio, and name_1, name_2… are variations picked at
    /// random.
    public class Sfx : MonoBehaviour
    {
        static Sfx I;
        static readonly Dictionary<string, AudioClip[]> clips = new Dictionary<string, AudioClip[]>();
        static readonly Dictionary<string, float> last = new Dictionary<string, float>();

        readonly AudioSource[] pool = new AudioSource[24];
        int next;

        void Awake()
        {
            I = this;
            AudioHandle.All.Clear();
            Music = "";
            for (int i = 0; i < pool.Length; i++) pool[i] = Source(false);
            now = Source(true);
            before = Source(true);
            room = Loop(Wing.Cur.amb);
            // the music and the room tone outrank the one-shots when the mixer runs out of voices
            now.priority = before.priority = 16;
            if (room.s) room.s.priority = 64;
            // Browsers unpack sounds in the background and skip any that are not ready, so they are all fetched up front.
            if (Application.platform == RuntimePlatform.WebGLPlayer) Resources.LoadAll<AudioClip>("Audio");
        }
        AudioSource Source(bool loop)
        {
            var s = gameObject.AddComponent<AudioSource>();
            s.playOnAwake = false;
            s.loop = loop;
            s.volume = 0;
            return s;
        }

        // ---------------- effects ----------------
        /// Filming listens in, so the sound can be put back together in time with the picture.
        public static System.Action<string, float, float> Heard;
        static AudioClip[] Get(string name)
        {
            if (clips.TryGetValue(name, out var found)) return found;
            var l = new List<AudioClip>();
            var one = Resources.Load<AudioClip>("Audio/" + name);
            if (one) l.Add(one);
            for (int i = 1; i < 7; i++)
            {
                var c = Resources.Load<AudioClip>($"Audio/{name}_{i}");
                if (!c) break;
                l.Add(c);
            }
            return clips[name] = l.ToArray();
        }
        public static void Play(string name, float volume = 1, float vary = .04f, float pitch = 1)
        {
            if (!I) return;
            var c = Get(name);
            if (c.Length == 0) return;
            float t = Time.unscaledTime;
            if (last.TryGetValue(name, out var before) && t - before < .035f) return;
            last[name] = t;
            // the first idle source, so a long sting plays to its end; if all are busy, the one started longest ago
            int n = I.pool.Length, k = 0;
            while (k < n && I.pool[(I.next + k) % n].isPlaying) k++;
            if (k < n) I.next += k;
            var s = I.pool[I.next++ % n];
            s.clip = c[Random.Range(0, c.Length)];
            s.volume = volume * Settings.Sfx;
            s.pitch = pitch * Random.Range(1 - vary, 1 + vary);
            s.Play();
            Heard?.Invoke(s.clip.name, volume, s.pitch);
        }
        public static AudioHandle Loop(string name)
        {
            var h = new AudioHandle();
            if (!I) return h;
            var c = Get(name);
            if (c.Length == 0) return h;
            AudioHandle.All.Add(h);
            h.s = I.Source(true);
            h.s.clip = c[0];
            return h;
        }
        /// Plays a clip that may still be loading, as soon as it can.
        public static void WhenReady(AudioSource s, float patience = 3)
        {
            if (I) I.StartCoroutine(Wait(s, s.clip, patience));
        }
        static IEnumerator Wait(AudioSource s, AudioClip c, float patience)
        {
            if (c.loadState == AudioDataLoadState.Unloaded) c.LoadAudioData();
            for (float t = 0; t < patience && s && s.clip == c; t += Time.unscaledDeltaTime)
            {
                if (c.loadState == AudioDataLoadState.Loaded)
                {
                    s.Play();
                    yield break;
                }
                yield return null;
            }
        }

        // ---------------- music ----------------
        /// What should be playing: "menu", "game" (the wing's theme), "boss", "finale" or nothing.
        public static string Music = "";
        /// Set while a security event is on: the tense loop plays over the wing.
        public static bool Heat;
        AudioSource now, before;
        AudioHandle room;
        string playing = "";

        static AudioClip Track(string name)
        {
            var c = Resources.Load<AudioClip>("Score/" + name);
            return c ? c : Resources.Load<AudioClip>("Audio/music_" + name);
        }
        static string Wanted()
        {
            if (Music != "game") return Music;
            if (Heat) return "heat";
            if (Ui.I && (Ui.I.screen == "market" || Ui.I.screen == "crew")) return "shop";
            return Wing.Cur.music;
        }
        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            // tools stop thinking while the game is paused, so their loops are hushed here
            if (Time.timeScale == 0)
                foreach (var h in AudioHandle.All)
                    if (h != room) h.Set(0, 1);
            room.Set(Music == "game" ? 1 : 0, 1);

            string want = Wanted();
            if (want != playing)
            {
                playing = want;
                var c = want == "" ? null : Track(want);
                (now, before) = (before, now);
                // back within the fade (a peek into the market): the track still playing fades back up where it was
                if (!c || now.clip != c || !now.isPlaying)
                {
                    now.clip = c;
                    now.volume = 0;
                    if (c)
                        WhenReady(now, 60);
                    else
                        now.Stop();
                }
            }
            float loud = Settings.Music * (Voice.Audible ? .45f : 1);
            now.volume = Mathf.MoveTowards(now.volume, loud, dt * .5f);
            before.volume = Mathf.MoveTowards(before.volume, 0, dt * .5f);
            if (before.volume > 0 || !before.clip) return;
            before.Stop();
            // a browser unpacks the whole track into memory, so only the one that is playing stays loaded
            if (Application.platform == RuntimePlatform.WebGLPlayer && before.clip != now.clip) before.clip.UnloadAudioData();
            before.clip = null;
        }
    }
}
