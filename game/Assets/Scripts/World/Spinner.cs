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
}
