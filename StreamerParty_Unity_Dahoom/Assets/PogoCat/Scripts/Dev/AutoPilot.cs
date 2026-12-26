using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Plays a level with exactly the inputs a player has (direction, jump, brake). Used to prove that every level can
    /// be finished and to demonstrate it. It never touches the physics state.
    /// </summary>
    public class AutoPilot
    {
        readonly PogoPhysics p; readonly Level level;
        int current, target; PogoInput cmd; bool planJump, planBrake, advance; float waited;
        System.Random rnd = new System.Random(3);
        public float sloppiness;             // 0 = precise, 0.15 = noisy human-like stick
        Vector2 noise; float noiseTimer;
        public string Debug => $"on {current}->{target} adv={advance} jump={planJump}";

        public AutoPilot(PogoPhysics pogo, Level lvl) { p = pogo; level = lvl; p.Touchdown += OnTouch; Restart(); }
        public void Seed(int s) => rnd = new System.Random(s);
        public void Restart()
        {
            // Learn from a fall the way a player does: take more time and expect less from the same leap.
            if (current == fellAt) caution = Mathf.Min(caution + 1, 4); else { fellAt = current; caution = 0; }
            current = target = level.CheckpointIndex; advance = false; waited = 0;
        }
        int fellAt = -1, caution;

        void OnTouch(TouchInfo t)
        {
            if (t.surface != null && t.surface.pathIndex >= 0) { if (t.surface.pathIndex != current) waited = 0; current = t.surface.pathIndex; }
            target = advance ? Mathf.Min(current + 1, level.path.Count - 1) : current;
            // "advance" was planned for this very bounce
            launchedJump = planJump; launchedBrake = planBrake;
        }
        bool launchedJump, launchedBrake;

        const float G = 9.81f, Stance = 0.17f;

        static float Margin(Platform q) => q.Round ? Mathf.Min(0.75f, q.Radius * 0.45f) : Mathf.Min(0.7f, Mathf.Min(q.size.x, q.size.z) * 0.42f);

        Vector3 WindDrift(Vector3 from, Vector3 v, float start, float time)
        {
            // Integrate the wind along the intended flight.
            Vector3 dv = Vector3.zero, dx = Vector3.zero; float h = 0.06f; Vector3 pos = from + Vector3.up * p.tuning.comHeight; float keep = LevelClock.Time;
            for (float t = 0; t < time; t += h)
            {
                LevelClock.Time = keep + start + t;
                foreach (var w in level.winds) if (w.Contains(pos + dx)) dv += w.AccelerationOn(v + dv) * h;
                v.y -= G * h; pos += v * h; dx += dv * h;
            }
            LevelClock.Time = keep; return dx;
        }

        public PogoInput Think(float dt)
        {
            waited += dt;
            if (p.InStance) { cmd.jump = planJump; cmd.brake = planBrake; return cmd; }
            Vector3 foot = p.CenterOfMass - Vector3.up * p.tuning.comHeight; Vector3 v = p.Body.linearVelocity;
            Vector3 up = p.StickUp; Vector3 footLead = new Vector3(up.x, 0, up.z) * p.tuning.comHeight;   // foot is offset from the body by the lean
            var tgt = level.path[Mathf.Clamp(target, 0, level.path.Count - 1)];
            float top = tgt.transform.position.y; float disc = v.y * v.y + 2 * G * (foot.y - top);
            float T = disc > 0 ? Mathf.Max(0.02f, (v.y + Mathf.Sqrt(disc)) / G) : 0.5f;
            if (p.HasLanding && T > p.TimeToLand + 0.1f && v.y < 0) T = Mathf.Max(0.02f, p.TimeToLand);
            Vector3 vh = new Vector3(v.x, 0, v.z);

            Vector3 want;
            if (T > 0.40f)
            {
                Vector3 aim = tgt.NearestTop(foot + vh * T, Margin(tgt), T);
                Vector3 drift = level.winds.Count > 0 ? WindDrift(foot, v, 0, T) : Vector3.zero; drift.y = 0;
                want = (aim - foot - drift) / T; want.y = 0;
                planJump = launchedJump; planBrake = false;
            }
            else want = PlanNextBounce(tgt, foot + vh * T - footLead * 0.6f, v, vh, T);

            Vector3 rel = (want - p.RefVelocity) / p.tuning.maxSpeed;
            cmd.move = Vector2.ClampMagnitude(new Vector2(rel.x, rel.z), 1f);
            cmd.jump = planJump && T < 0.40f || launchedJump && T >= 0.40f && false; cmd.brake = planBrake && T < 0.4f;
            if (sloppiness > 0)
            {
                noiseTimer -= dt; if (noiseTimer <= 0) { noiseTimer = 0.25f; noise = new Vector2((float)rnd.NextDouble() * 2 - 1, (float)rnd.NextDouble() * 2 - 1) * sloppiness; }
                cmd.move = Vector2.ClampMagnitude(cmd.move + noise, 1f);
            }
            return cmd;
        }

        Vector3 PlanNextBounce(Platform on, Vector3 land, Vector3 v, Vector3 vh, float T)
        {
            float vTouch = Mathf.Abs(v.y - G * T); advance = false; planBrake = false;
            bool soft = on.body != null && !on.body.isKinematic; float relax = 1f + Mathf.Clamp01((waited - 9f) / 12f) * 0.35f;
            int i = on.index; float launch = on.surface.launchHeight;
            float trust = i == fellAt ? 1f - caution * 0.05f : 1f; bool ready = i != fellAt || waited > caution * 1.3f;
            if (ready && i + 1 < level.path.Count && level.path.Contains(on))
            {
                var next = level.path[i + 1];
                for (int opt = 0; opt < 2; opt++)
                {
                    bool jump = opt == 1; float h = launch > 0 ? launch : p.PredictHeight(vTouch, jump) * (soft ? 0.72f : 1f) * trust; float vUp = Mathf.Sqrt(2 * G * h);
                    if (launch > 0 && opt == 1) break;
                    next.PoseAt(T + 1.2f, out var np, out _); float dy = np.y - land.y;
                    if (UpdraftBetween(land, np)) h += 1.9f;
                    if (h < dy + 0.30f) continue;
                    vUp = Mathf.Sqrt(2 * G * h);
                    float air = (vUp + Mathf.Sqrt(Mathf.Max(0, vUp * vUp - 2 * G * dy))) / G; float total = T + Stance + air;
                    Vector3 aim = next.NearestTop(land, Margin(next), total); Vector3 d = aim - land; d.y = 0;
                    float eff = air + Stance * 0.5f; Vector3 req = d / eff;
                    if (level.winds.Count > 0) { Vector3 dr = WindDrift(land, req + Vector3.up * vUp, T + Stance, air); dr.y = 0; req -= dr / eff; }
                    float grip = on.surface.friction < 0.5f ? 0.30f : 1f;
                    float cap = Mathf.Min(4.0f, 0.62f * (vTouch + vUp)) * grip * relax + 0.6f;
                    float speed = (opt == 0 ? 2.6f : soft ? 3.7f : 4.35f) * relax;
                    if (req.magnitude > speed + 0.15f * air || (req - vh).magnitude > cap) continue;
                    if (Blocked(land, aim, T + Stance, air, vUp)) continue;
                    advance = true; planJump = jump; return req;
                }
            }
            // Not yet: hop to the best launch spot and build up height.
            Vector3 toward = i + 1 < level.path.Count ? level.path[i + 1].NearestTop(land, 0.5f, T + 1.5f) : on.transform.position;
            bool wobbly = on.body != null && !on.body.isKinematic;
            float edge = wobbly ? Mathf.Min(on.size.x, on.size.z) * 0.36f : on.Round ? Mathf.Min(0.7f, on.Radius * 0.42f) : Mathf.Min(0.6f, Mathf.Min(on.size.x, on.size.z) * 0.36f);
            float hop = p.PredictHeight(vTouch, false); bool build = i + 1 < level.path.Count;
            float tHop = 2 * Mathf.Sqrt(2 * hop / G) + Stance; Vector3 spot = on.NearestTop(toward, edge, T + tHop);
            Vector3 go = spot - land; go.y = 0;
            planJump = build && go.magnitude < 1.4f;
            if (planJump) { hop = p.PredictHeight(vTouch, true); tHop = 2 * Mathf.Sqrt(2 * hop / G) + Stance; spot = on.NearestTop(toward, edge, T + tHop); go = spot - land; go.y = 0; }
            Vector3 w = go / tHop;
            if (level.winds.Count > 0) { Vector3 dr = WindDrift(land, w + Vector3.up * Mathf.Sqrt(2 * G * hop), T + Stance, tHop); dr.y = 0; w -= dr / tHop; }
            return Vector3.ClampMagnitude(w, 3.0f);
        }

        bool UpdraftBetween(Vector3 a, Vector3 b)
        {
            foreach (var w in level.winds) if (w.wind.y > 3f && (w.Contains(Vector3.Lerp(a, b, 0.4f) + Vector3.up) || w.Contains(a + Vector3.up))) return true;
            return false;
        }

        bool Blocked(Vector3 from, Vector3 to, float start, float air, float vUp)
        {
            foreach (var o in level.obstacles)
            {
                if (o.kind != Obstacle.Kind.Pendulum) continue;
                var m = o.GetComponent<PlatformMotion>();
                for (float t = 0; t < air; t += 0.04f)
                {
                    m.Pose(LevelClock.Time + start + t, out var pos, out var rot); Vector3 ball = pos + rot * new Vector3(0, -o.length, 0);
                    Vector3 c = Vector3.Lerp(from, to, t / air) + Vector3.up * (vUp * t - 0.5f * G * t * t);
                    Vector3 a = c + Vector3.up * 0.1f, b = c + Vector3.up * 1.6f; Vector3 q = a + Vector3.up * Mathf.Clamp(ball.y - a.y, 0, b.y - a.y);
                    if ((q - ball).magnitude < o.radius + 0.5f) return true;
                }
            }
            return false;
        }
    }
}
