using System;
using System.Collections.Generic;
using UnityEngine;

namespace PogoCat
{
    /// <summary>Runtime state of one level: progress, checkpoints, falls, fish, clock.</summary>
    public class Level : MonoBehaviour, ISimStep
    {
        public LevelDef def;
        public readonly List<Platform> path = new List<Platform>();
        public readonly List<Platform> platforms = new List<Platform>();
        public readonly List<FishPickup> fish = new List<FishPickup>();
        public readonly List<WindZoneVolume> winds = new List<WindZoneVolume>();
        public readonly List<Obstacle> obstacles = new List<Obstacle>();
        public readonly List<SalemSpot> salemSpots = new List<SalemSpot>();
        public readonly List<OmarSpot> omarSpots = new List<OmarSpot>();
        public readonly List<DhariSpot> dhariSpots = new List<DhariSpot>();
        public readonly List<DahoomSpot> dahoomSpots = new List<DahoomSpot>();
        public readonly List<ResettableBody> resettable = new List<ResettableBody>();

        public PogoPhysics pogo;
        public int CheckpointIndex { get; private set; }
        public int Progress { get; private set; }
        public float RunTime { get; private set; }
        public int Falls { get; private set; }
        public int FishTaken { get; private set; }
        public bool Finished { get; private set; }
        public bool Falling { get; private set; }
        public bool clockRunning = true;

        public event Action<Platform> CheckpointReached;
        public event Action<Platform> GoalReached;
        /// <summary>The cat landed further along the road than before: old and new place in the path.</summary>
        public event Action<int, int> Advanced;
        public event Action<FishPickup> FishCollected;
        public event Action Fell;
        /// <summary>The cat was put back at the active checkpoint.</summary>
        public event Action Respawned;

        PhysicsMaterial platformMaterial;
        public PhysicsMaterial PlatformMaterial => platformMaterial != null ? platformMaterial :
            platformMaterial = new PhysicsMaterial("Platform") { bounciness = 0.1f, dynamicFriction = 0.5f, staticFriction = 0.6f };

        public int SimOrder => 200;
        void OnDestroy() => Sim.Remove(this);

        public static Level Build(LevelDef def)
        {
            LevelClock.Time = 0;
            var l = new GameObject($"Level {def.number} - {def.nameEn}").AddComponent<Level>();
            l.def = def;
            def.build(new LevelBuilder(l));
            SalemSpots.Build(l);
            OmarSpots.Build(l);
            DhariSpots.Build(l);
            DahoomSpots.Build(l);
            Physics.SyncTransforms();
            Sim.Add(l);
            // Edit-mode tools do not get OnEnable.
            foreach (var m in l.GetComponentsInChildren<PlatformMotion>()) { Sim.Add(m); m.Snap(); }
            foreach (var c in l.GetComponentsInChildren<Crumble>()) Sim.Add(c);
            foreach (var w in l.winds) if (!WindZoneVolume.Active.Contains(w)) WindZoneVolume.Active.Add(w);
            Physics.SyncTransforms();
            return l;
        }

        public void Attach(PogoPhysics p)
        {
            pogo = p;
            p.Touchdown += OnTouch;
            Respawn();
        }

        public void Detach() { if (pogo != null) pogo.Touchdown -= OnTouch; pogo = null; }

        public void Respawn()
        {
            Falling = false;
            foreach (var r in resettable) r.ResetState();
            foreach (var p in platforms) if (p.crumble != null) p.crumble.ResetState();
            var cp = path[CheckpointIndex];
            Progress = CheckpointIndex;
            float yaw = cp.headingYaw;
            if (CheckpointIndex + 1 < path.Count)
            {
                Vector3 d = path[CheckpointIndex + 1].transform.position - cp.transform.position;
                yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            }
            Vector3 off = cp.start ? Quaternion.Euler(0, yaw, 0) * new Vector3(0, 0, -cp.Radius * 0.25f) : Vector3.zero;
            pogo.Teleport(cp.transform.position + off + Vector3.up * 0.75f, yaw);
            pogo.SetTumbling(false);
            Respawned?.Invoke();
        }

        void OnTouch(TouchInfo t)
        {
            var s = t.surface;
            if (s == null || s.pathIndex < 0 || Finished) return;
            var p = path[s.pathIndex];
            int before = Progress; Progress = s.pathIndex; if (Progress > before) Advanced?.Invoke(before, Progress);
            if (p.checkpoint && s.pathIndex > CheckpointIndex) { CheckpointIndex = s.pathIndex; CheckpointReached?.Invoke(p); }
            if (p.goal) { Finished = true; GoalReached?.Invoke(p); }
        }

        public float KillHeight
        {
            get
            {
                float y = path[CheckpointIndex].transform.position.y;
                int next = path.Count - 1;
                for (int i = CheckpointIndex; i <= next; i++) { y = Mathf.Min(y, path[i].transform.position.y); if (i > CheckpointIndex && path[i].checkpoint) break; }
                return y - 6.5f;
            }
        }

        public void SimStep(float dt)
        {
            if (pogo == null) return;
            if (!Finished && !Falling && clockRunning) RunTime += dt;
            Vector3 c = pogo.CenterOfMass;
            if (!Falling && !Finished && c.y < KillHeight) { Falling = true; Falls++; Fell?.Invoke(); }
            if (Falling) return;
            for (int i = 0; i < fish.Count; i++)
            {
                var f = fish[i];
                if (f.taken) continue;
                Vector3 d = f.home - c; d.y *= 0.75f;
                if (d.sqrMagnitude < 0.95f * 0.95f) { f.taken = true; FishTaken++; FishCollected?.Invoke(f); }
            }
        }
    }
}
