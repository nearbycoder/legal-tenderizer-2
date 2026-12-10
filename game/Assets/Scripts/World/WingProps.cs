using UnityEngine;

namespace LT
{
    /// Rollers, fans and wheels in a wing's dressing that keep turning.
    public class Spinner : MonoBehaviour
    {
        public Vector3 axis = Vector3.right;
        public float rpm = 10;
        void Update() => transform.Rotate(axis, rpm * 6 * Time.deltaTime, Space.Self);
    }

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
            float s = Mathf.Sin((Time.time + phase) * rate * Mathf.PI);
            l.intensity = peak * Mathf.Clamp01(s * 1.6f);
        }
    }
}
