using UnityEngine;

namespace LT
{
    /// Police beacons and casino marquees: a light that flashes on its own rhythm.
    public class Strobe : MonoBehaviour
    {
        Light l;
        float peak, phase, rate;
        void Awake()
        {
            l = GetComponent<Light>();
            peak = l ? l.intensity : 0;
            phase = Random.value * 10;
            rate = Random.Range(2.2f, 3.4f);
        }
        void Update()
        {
            if (!l) return;
            float v = Mathf.Clamp01(Mathf.Sin((Time.time + phase) * rate * Mathf.PI) * 1.6f);
            l.enabled = v > 0; // dark half the time, and a dark lamp still takes a place in the light list
            l.intensity = peak * v * Gfx.LampDim;
        }
    }
}
