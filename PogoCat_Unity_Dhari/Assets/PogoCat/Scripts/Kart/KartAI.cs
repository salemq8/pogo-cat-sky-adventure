using UnityEngine;

namespace PogoCat
{
    /// <summary>Drives with the same controls as the player: looks ahead along the racing line, drifts through corners, uses items.</summary>
    public class KartAI
    {
        readonly Kart k; readonly System.Random rnd; float wander, wanderTo, wanderFor, wait, dodge, kept; bool hold; public float skill = 1;
        public KartAI(Kart kart, int seed, float skill) { k = kart; rnd = new System.Random(seed * 131 + kart.id * 17 + 5); this.skill = skill; }
        float R(float a, float b) => a + (b - a) * (float)rnd.NextDouble();

        public KartInput Think(float dt)
        {
            var T = k.world.track; var o = new KartInput { gas = 1 }; if (k.stuck > 1.4f && k.back <= 0) { k.Rescue(); return o; }
            wanderFor -= dt; if (wanderFor <= 0) { wanderFor = R(1.5f, 4); wanderTo = R(-1.3f, 1.3f) * (1.35f - skill); } wander = Mathf.MoveTowards(wander, wanderTo, dt * 0.8f);
            bool ramp = false; foreach (var r in T.def.ramps) { float d = T.Delta(k.s, r.s); if (d < 22 && d > -r.length - 13) ramp = true; }
            // somebody slower right in front: go round
            float side = 0; foreach (var q in k.world.karts) { if (q == k) continue; float d = T.Delta(k.s, q.s); if (d > 0.3f && d < 6 && Mathf.Abs(q.lat - k.lat) < 1.6f && q.speed < k.speed + 1) side = q.lat > k.lat ? -1.9f : 1.9f; } dodge = Mathf.MoveTowards(dodge, side, dt * 4);
            float look = 4.5f + Mathf.Max(0, k.speed) * 0.40f, w = T.At(T.W, k.s + look) - (T.Walled(k.s + look) ? 1.0f : 1.5f); float lat = Mathf.Clamp(T.At(T.Line, k.s + look) + wander + dodge, -w, w); if (ramp) lat = Mathf.Clamp(lat, -2.2f, 2.2f);
            Vector3 to = T.Point(k.s + look, lat) - k.pos; to.y = 0; float ang = KartTrack.Turn(k.dir, Mathf.Atan2(to.x, to.z)), need = Mathf.Max(3, k.speed) * 2 * Mathf.Sin(Mathf.Clamp(ang, -1.5f, 1.5f)) / Mathf.Max(3, to.magnitude), can = k.TurnRate(Mathf.Max(5, k.speed));
            // a long enough corner ahead: drift
            float bend = 0; for (int i = 4; i < 26; i += 2) bend += T.LineK[T.I(k.near + i)]; bend /= 11;
            if (k.driftSide != 0)
            {
                float d = k.driftSide, x = (need * d / k.DriftRate - Kart.DriftMin) / (Kart.DriftMax - Kart.DriftMin); o.steer = Mathf.Clamp(d * (2 * x - 1), -1, 1); hold = need * d > 0.32f && !ramp; if (k.driftLevel > 0 && bend * d < 0.018f) hold = false; o.drift = hold;
            }
            else
            {
                o.steer = Mathf.Clamp(need / can, -1, 1); bool want = Mathf.Abs(bend) > 0.038f && k.speed > 11 && Mathf.Abs(need) > 0.42f && need * bend > 0 && !ramp && skill > 0.5f; if (want) hold = true; else if (k.grounded) hold = false; o.drift = hold; if (hold) o.steer = Mathf.Sign(bend) * Mathf.Max(0.4f, Mathf.Abs(o.steer));
                float over = Mathf.Abs(need) / can; bool edge = !T.Walled(k.s + 5); if (over > (edge ? 1.35f : 1.75f) && k.speed > 9) o.gas = -1; else if (over > (edge ? 1.08f : 1.3f) && k.speed > 8) o.gas = 0;
            }
            if (!k.grounded) o.drift = hold || (k.ramped && k.airTime > 0.1f && k.airTime < 0.3f && skill > 0.9f);
            // items
            if (k.item != KartItem.None && !k.Finished)
            {
                if (wait <= 0) wait = R(0.8f, 3.2f); wait -= dt; kept += dt; if (wait <= 0)
                {
                    bool good = true; if (k.item == KartItem.Tuna) good = Mathf.Abs(bend) < 0.03f; else if (k.item == KartItem.Yarn) { var a = k.world.Ahead(k); good = a != null && T.Delta(k.s, a.s) < 38 && T.Delta(k.s, a.s) > 2; if (k.place == 1) good = true; }
                    if (good || kept > 11) { o.item = true; wait = kept = 0; } else wait = 0.25f;
                }
            }
            return o;
        }
    }
}
