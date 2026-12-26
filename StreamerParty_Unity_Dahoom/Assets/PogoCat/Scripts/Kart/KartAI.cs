using UnityEngine;

namespace PogoCat
{
    /// <summary>Drives with the same controls as the player: looks ahead along the racing line, drifts through corners, uses items.</summary>
    public class KartAI
    {
        readonly Kart k; readonly System.Random rnd; float wander, wanderTo, wanderFor, wait, dodge, kept; bool hold; float lost; public float skill = 1;
        public KartAI(Kart kart, int seed, float skill) { k = kart; rnd = new System.Random(seed * 131 + kart.id * 17 + 5); this.skill = skill; }
        float R(float a, float b) => a + (b - a) * (float)rnd.NextDouble();

        public KartInput Think(float dt)
        {
            var T = k.world.track; var o = new KartInput { gas = 1 }; lost = k.spin <= 0 && Mathf.Abs(KartTrack.Turn(T.Heading(k.s), k.dir)) > 1.3f ? lost + dt : 0; if ((k.stuck > 1.4f || lost > 1.6f) && k.back <= 0) { lost = 0; k.Rescue(); return o; }
            wanderFor -= dt; if (wanderFor <= 0) { wanderFor = R(1.5f, 4); wanderTo = R(-1.3f, 1.3f) * (1.35f - skill); } wander = Mathf.MoveTowards(wander, wanderTo, dt * 0.8f);
            bool ramp = false; foreach (var r in T.def.ramps) { float d = T.Delta(k.s, r.s); if (d < 22 && d > -r.length - 13) ramp = true; }
            // somebody slower right in front: go round
            float side = 0; foreach (var q in k.world.karts) { if (q == k || q.gone) continue; float d = T.Delta(k.s, q.s); if (d > 0.3f && d < 6 && Mathf.Abs(q.lat - k.lat) < 1.6f && q.speed < k.speed + 1) side = q.lat > k.lat ? -1.9f : 1.9f; } 
            // a puddle in the way: whoever is good enough sees it
            if (skill > 0.8f) foreach (var p in k.world.spills) { float d = T.Delta(k.s, p.s); if (p.age > 0.2f && d > 0.5f && d < 15 && Mathf.Abs(p.lat - k.lat) < 1.9f) side = p.lat > 0 ? -2.6f : 2.6f; }
            // side by side in front of a ramp or a gap nobody swerves: that is how cars fell off
            if (ramp) side = 0; dodge = Mathf.MoveTowards(dodge, side, dt * 4);
            float look = 4.5f + Mathf.Max(0, k.speed) * 0.42f, w = T.At(T.W, k.s + look) - (T.Walled(k.s + look) ? k.driftSide != 0 ? 1.45f : 1.0f : 1.5f); float lat = Mathf.Clamp(T.At(T.Line, k.s + look) + wander + dodge, -w, w); if (ramp) lat = Mathf.Clamp(lat, -2.2f, 2.2f);
            // the fish hunt: go where the fish are
            if (k.world.rules.mode == KartMode.Fish && !ramp) { float bd = 20; KartWorld.FishItem goal = null; foreach (var f in k.world.fish) { float d = T.Delta(k.s, f.s); if (f.away > 0 || d < 1.5f || d > bd) continue; bd = d; goal = f; } if (goal != null) { Vector3 c = T.Point(goal.s, 0), rr = T.Right(goal.s); lat = Mathf.Lerp(lat, Mathf.Clamp(Vector3.Dot(goal.home - c, rr), -w, w), skill); look = Mathf.Max(3.5f, bd); } }
            Vector3 to = T.Point(k.s + look, lat) - k.pos; to.y = 0; float go = k.dir + (k.driftSide != 0 ? k.turnRate * 0.12f : k.slip * 0.75f), ang = KartTrack.Turn(go, Mathf.Atan2(to.x, to.z));
            // halfway there the road is still in the way: do not cut across the inner fence of a corner
            { float m = k.s + look * 0.5f, wm = T.At(T.W, m) - (T.Walled(m) ? k.driftSide != 0 ? 1.45f : 1.15f : 0.9f); float At(float l) { Vector3 q = T.Point(m, l) - k.pos; return KartTrack.Turn(go, Mathf.Atan2(q.x, q.z)); } float a0 = At(-wm), a1 = At(wm); if (a0 < a1 && a1 - a0 < 2.5f) ang = Mathf.Clamp(ang, a0, a1); }
            float need = Mathf.Max(3, k.speed) * 2 * Mathf.Sin(Mathf.Clamp(ang, -1.5f, 1.5f)) / Mathf.Max(3, to.magnitude), can = k.TurnRate(Mathf.Max(5, k.speed));
            // a long enough corner ahead: drift
            float bend = 0; for (int i = 4; i < 26; i += 2) bend += T.LineK[T.I(k.near + i)]; bend /= 11;
            if (k.driftSide != 0)
            {
                float d = k.driftSide, x = k.DriftSteer(need * d); o.steer = d * x; hold = (need * d > 0.20f || k.driftFor < 0.25f) && !ramp; if (k.driftLevel > 0 && bend * d < 0.016f) hold = false; o.drift = hold;
            }
            else
            {
                o.steer = Mathf.Clamp(need / can, -1, 1); bool want = Mathf.Abs(bend) > 0.030f && k.speed > 10 && Mathf.Abs(need) > 0.36f && need * bend > 0 && !ramp && skill > 0.5f && T.LineK[T.I(k.near + 6)] * Mathf.Sign(bend) > 0.018f && (!T.Walled(k.s) || T.At(T.W, k.s) + T.At(T.G, k.s) - k.lat * Mathf.Sign(bend) > 1.35f); if (want) hold = true; else if (k.grounded) hold = false; o.drift = hold; if (hold) o.steer = Mathf.Sign(bend) * Mathf.Max(0.4f, Mathf.Abs(o.steer));
                float over = Mathf.Abs(need) / can; bool edge = !T.Walled(k.s + 5); if (over > (edge ? 1.35f : 1.75f) && k.speed > 9) o.gas = -1; else if (over > (edge ? 1.08f : 1.3f) && k.speed > 8) o.gas = 0;
            }
            if (!k.grounded) o.drift = hold || (k.ramped && k.airTime > 0.1f && k.airTime < 0.3f && skill > 0.9f);
            // items
            if (k.item != KartItem.None && !k.Finished && k.spin <= 0)
            {
                if (wait <= 0) wait = R(0.8f, 3.2f); wait -= dt; kept += dt; bool now = false; var W = k.world;
                if (k.item == KartItem.Horn || k.item == KartItem.Pogo || k.item == KartItem.Bubble) { var danger = W.Threat(k, out float far); now = danger != KartItem.None && far < (k.item == KartItem.Bubble ? 24 : 9) && skill > 0.75f && (k.item != KartItem.Pogo || Clear(T)); }
                if (wait <= 0 && !now)
                {
                    switch (k.item)
                    {
                        case KartItem.Tuna: case KartItem.Dates: now = Mathf.Abs(bend) < 0.03f && k.boost <= 0.1f; break;
                        case KartItem.Yarn: { var a = W.Ahead(k); now = a == null || (T.Delta(k.s, a.s) < 38 && T.Delta(k.s, a.s) > 2); break; }
                        case KartItem.Karak: foreach (var q in W.karts) { float d = T.Delta(q.s, k.s); if (q != k && !q.gone && d > 3.5f && d < 16) now = true; } break;
                        case KartItem.Horn: foreach (var q in W.karts) if (q != k && !q.gone && (q.pos - k.pos).sqrMagnitude < 30) now = true; break;
                        case KartItem.Magnet: foreach (var f in W.fish) { float d = T.Delta(k.s, f.s); if (f.away <= 0 && d > 2 && d < 16) now = true; } break;
                        case KartItem.Pogo: foreach (var p in W.spills) { float d = T.Delta(k.s, p.s); if (d > 3 && d < 9 && Mathf.Abs(p.lat - k.lat) < 2) now = true; } now &= Clear(T); break;
                        default: now = true; break;
                    }
                    if (!now && kept > 11) now = k.item != KartItem.Pogo || Clear(T); if (!now) wait = 0.25f;
                }
                if (now) { o.item = true; wait = kept = 0; }
            }
            return o;
        }
        /// <summary>Straight, fenced road without ramps or holes for the next jump.</summary>
        bool Clear(KartTrack T) { if (!k.grounded) return false; for (float d = 0; d < 26; d += 2) if (T.Missing(k.s + d) || !T.Walled(k.s + d) || T.RampAt(k.s + d) > 0 || Mathf.Abs(T.At(T.K, k.s + d)) > 0.02f) return false; return true; }
    }
}
