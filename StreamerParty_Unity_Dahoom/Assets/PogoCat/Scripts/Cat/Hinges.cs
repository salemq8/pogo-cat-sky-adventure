using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Half-way bones in the elbows and knees of the cat (elbow.L, knee.L ...): each one turns half as far as the forearm or shin next to it, which keeps the joint round.
    /// Call Follow after everything else has moved the limbs.
    /// </summary>
    public class Hinges
    {
        readonly List<(Transform half, Transform low, Quaternion rest)> all = new List<(Transform, Transform, Quaternion)>();

        public Hinges(Transform model)
        {
            var skins = model.GetComponentsInChildren<SkinnedMeshRenderer>(true); Quaternion Rest(string n, out Transform t) { foreach (var s in skins) for (int i = 0; i < s.bones.Length; i++) if (s.bones[i] != null && s.bones[i].name == n) { var m = s.sharedMesh.bindposes[i].inverse; t = s.bones[i]; return Quaternion.LookRotation(m.GetColumn(2), m.GetColumn(1)); } t = null; return Quaternion.identity; }
            foreach (string S in new[] { ".L", ".R" }) foreach (var (h, up, low) in new[] { ("elbow", "upperarm", "lowerarm"), ("knee", "upperleg", "lowerleg") })
            {
                Rest(h + S, out var th); Quaternion ru = Rest(up + S, out var tu), rl = Rest(low + S, out var tl); if (th == null || tl == null) continue; if (tu == null || th.parent != tl.parent) continue; all.Add((th, tl, Quaternion.Inverse(ru) * rl));
            }
        }
        public int Count => all.Count;
        public void Follow() { foreach (var (h, l, r) in all) { h.localPosition = l.localPosition; h.localRotation = Quaternion.Slerp(r, l.localRotation, 0.5f); } }
    }
}
