R='E:/PogoCat/StreamerParty_Unity_Dahoom/Assets/PogoCat/'
def rd(f): return open(R+f,encoding='utf-8-sig',newline='').read()
def wr(f,s): open(R+f,'w',encoding='utf-8',newline='').write(s)
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
s=rd('Scripts/Npc/DahoomSpots.cs'); nl='\r\n' if '\r\n' in s else '\n'; s=s.replace('\r\n','\n')
s=r(s,"""    /// <summary>Where Dahoom stands: his own little island beside one quiet, safe landing of the level.</summary>
    public class DahoomSpot { public Platform platform; public int index; public Vector3 position; public float radius, yaw, clearance; public Transform island; }
""","""    /// <summary>Where Dahoom stands with his car: their own island beside one quiet, safe landing of the level. position and yaw are his, car and carYaw those of the car (its nose looks along carYaw).</summary>
    public class DahoomSpot { public Platform platform; public int index; public Vector3 position, car, middle; public float radius, yaw, clearance, carYaw, carClearance; public bool mirrored; public Transform island, vehicle; public Vector2[] outline; }
""")
s=r(s,"""    /// The island never counts as road, and Dahoom himself has no collider.
    /// </summary>""","""    /// His car is parked just behind him, turned so that the coming cat sees its front and one side. The island never counts as road; Dahoom and the car have no collider.
    /// </summary>""")
s=r(s,"        public const float Radius = 1.05f, Gap = 0.45f, Clearance = 0.9f;\n","""        public const float Radius = 1.05f, Gap = 0.45f, Clearance = 0.9f, CarClearance = 0.6f;
        /// <summary>Half size of the car with mirrors, how far it stands to his side and behind him, and how much its nose turns towards him.</summary>
        public const float CarHalfWidth = 1.12f, CarHalfLength = 2.24f, CarSide = 2.55f, CarBehind = 2.35f, CarTurn = 34f;
""")
s=r(s,"if (!Place(level, i, out Vector3 at, out float free, out float cost)) {","if (!Place(level, i, out Vector3 at, out float free, out float cost, out bool mirrored, out float carFree)) {")
s=r(s,"""                best = new DahoomSpot { platform = level.path[i], index = i, position = at, radius = Radius, clearance = free, yaw = Yaw(Vector3.Lerp(level.path[i].transform.position, level.path[i - 1].transform.position, 0.45f) - at) };
""","""                float yaw = Facing(level, i, at); Vector3 car = Parked(at, yaw, mirrored, out float carYaw); best = new DahoomSpot { platform = level.path[i], index = i, position = at, radius = Radius, clearance = free, yaw = yaw, car = car, carYaw = carYaw, mirrored = mirrored, carClearance = carFree };
""")
s=r(s,"""            best.island = OmarSpots.Island(level, "Dahoom island " + best.index, best.position); level.dahoomSpots.Add(best);
        }
""","""            Ground(level, best); level.dahoomSpots.Add(best);
        }

        static float Facing(Level level, int i, Vector3 at) => Yaw(Vector3.Lerp(level.path[i].transform.position, level.path[i - 1].transform.position, 0.45f) - at);

        /// <summary>Where the car stands when Dahoom is at 'at' and looks along yaw: behind him, on his left (mirrored: on his right), nose towards the coming cat and a little towards him.</summary>
        public static Vector3 Parked(Vector3 at, float yaw, bool mirrored, out float carYaw)
        {
            Vector3 f = Quaternion.Euler(0, yaw, 0) * Vector3.forward, left = Quaternion.Euler(0, yaw - 90, 0) * Vector3.forward; float m = mirrored ? -1 : 1; carYaw = yaw + m * CarTurn; return at + left * (CarSide * m) - f * CarBehind;
        }

        /// <summary>Room round the parked car: three circles along it, measured like the islands of the friends.</summary>
        static float CarFree(Level level, int i, Vector3 car, float carYaw, float enough)
        {
            Vector3 n = Quaternion.Euler(0, carYaw, 0) * Vector3.forward; float free = 9; foreach (var (z, w) in new[] { (0f, 1.62f), (-1.35f, 1.78f), (1.35f, 1.78f) }) { free = Mathf.Min(free, DhariSpots.Free(level, car + n * z, i) + DhariSpots.Radius - w); if (free < enough) break; } return free;
        }

        /// <summary>The island under both: a rounded outline round Dahoom and the car, flat and solid.</summary>
        static void Ground(Level level, DahoomSpot s)
        {
            var pts = new List<Vector2>(); Vector2 V(Vector3 v) => new Vector2(v.x, v.z); Quaternion q = Quaternion.Euler(0, s.carYaw, 0);
            foreach (float x in new[] { -1f, 1f }) foreach (float z in new[] { -1f, 1f }) { Vector2 c = V(s.car + q * new Vector3(x * (CarHalfWidth - 0.05f), 0, z * (CarHalfLength - 0.05f))); for (int k = 0; k < 16; k++) pts.Add(c + new Vector2(Mathf.Sin(k * Mathf.PI / 8), Mathf.Cos(k * Mathf.PI / 8)) * 0.50f); }
            for (int k = 0; k < 32; k++) pts.Add(V(s.position) + new Vector2(Mathf.Sin(k * Mathf.PI / 16), Mathf.Cos(k * Mathf.PI / 16)) * 0.92f);
            var hull = Hull(pts); Vector2 mid = Vector2.zero; float area = 0; for (int k = 0; k < hull.Count; k++) { Vector2 a = hull[k], b = hull[(k + 1) % hull.Count]; float w = a.x * b.y - b.x * a.y; area += w; mid += (a + b) * w; } mid /= 3 * area; s.outline = hull.Select(p => p - mid).ToArray(); s.middle = new Vector3(mid.x, s.position.y, mid.y);
            var go = new GameObject("Dahoom island " + s.index) { layer = LevelBuilder.PlatformLayer }; go.transform.SetParent(level.transform, false); go.transform.position = s.middle; var m = go.AddComponent<MeshCollider>(); m.sharedMesh = MeshKit.OutlineCollider(a => Edge(s, a), 0.8f); m.convex = true; m.sharedMaterial = level.PlatformMaterial; go.AddComponent<Surface>().kind = SurfaceKind.Grass; s.island = go.transform;
        }
        /// <summary>From the middle of the island to its rim in the direction a (radians from +z towards +x).</summary>
        public static float Edge(DahoomSpot s, float a)
        {
            Vector2 d = new Vector2(Mathf.Sin(a), Mathf.Cos(a)); var h = s.outline; for (int k = 0; k < h.Length; k++) { Vector2 p = h[k], e = h[(k + 1) % h.Length] - p; float c = d.x * e.y - d.y * e.x; if (Mathf.Abs(c) < 1e-7f) continue; float t = (p.x * e.y - p.y * e.x) / c, u = (p.x * d.y - p.y * d.x) / c; if (t > 0 && u >= -1e-4f && u <= 1.0001f) return t; } return 1;
        }
        static List<Vector2> Hull(List<Vector2> p)
        {
            p = p.OrderBy(v => v.x).ThenBy(v => v.y).ToList(); var h = new List<Vector2>(); float X(Vector2 o, Vector2 a, Vector2 b) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
            for (int pass = 0; pass < 2; pass++) { int low = h.Count; foreach (var v in p) { while (h.Count >= low + 2 && X(h[h.Count - 2], h[h.Count - 1], v) <= 0) h.RemoveAt(h.Count - 1); h.Add(v); } h.RemoveAt(h.Count - 1); p.Reverse(); } return h;
        }
""")
s=r(s,"static bool Place(Level level, int i, out Vector3 at, out float clear, out float cost)\n        {\n            var path = level.path;","static bool Place(Level level, int i, out Vector3 at, out float clear, out float cost, out bool mirrored, out float carFree)\n        {\n            mirrored = false; carFree = -9; var path = level.path;")
i=s.index("            for (int e = 0; e < 10; e++) for (int k = 0; k < 72; k++)\n"); j=s.index("            return clear >= Clearance;",i)
s=s[:i]+"""            for (int e = 0; e < 14; e++) for (int k = 0; k < 72; k++)
            {
                float yaw = k * 5, extra = e * 0.25f; Vector3 dir = Quaternion.Euler(0, yaw, 0) * Vector3.forward, p = c + dir * ((home.Round ? reach : Edge(home, dir)) + Gap + extra + Radius);
                float a = Mathf.Abs(Mathf.DeltaAngle(yaw, inYaw)), o = Mathf.Abs(Mathf.DeltaAngle(yaw, outYaw)), v = Mathf.Abs(a - 52) / 34 + 0.45f * Mathf.Abs(o - 62) / 40 + (a > 95 ? 1.2f : 0) + extra * 0.4f + 0.35f * (1 - Mathf.Cos((Yaw(from - p) - sun) * Mathf.Deg2Rad));     // rather with the sun in his face than behind his head
                if (v >= cost) continue; float free = DhariSpots.Free(level, p, i); if (free < Clearance) { if (cost == float.MaxValue) clear = Mathf.Max(clear, free); continue; } v += DhariSpots.InCamera(level, p, i); if (v >= cost) continue;
                float face = Facing(level, i, p); foreach (bool m in new[] { false, true })
                {
                    float w = v + (m ? 0.6f : 0); if (w >= cost) continue; Vector3 car = Parked(p, face, m, out float carYaw), nose = Quaternion.Euler(0, carYaw, 0) * Vector3.forward; float room = CarFree(level, i, car, carYaw, CarClearance); if (room < CarClearance) { carFree = cost == float.MaxValue ? Mathf.Max(carFree, room) : carFree; continue; }
                    w += 0.5f * (DhariSpots.InCamera(level, car, i, 3.0f) + DhariSpots.InCamera(level, car + nose * 1.5f, i, 3.0f) + DhariSpots.InCamera(level, car - nose * 1.5f, i, 3.0f)); if (w < cost) { cost = w; at = p; clear = free; mirrored = m; carFree = room; }
                }
            }
            if (cost == float.MaxValue) { clear = Mathf.Min(clear, Clearance - 0.01f); return false; }
"""+s[j:]
s=r(s,'Why += $" {i}:no room {free:F2}"; continue;','Why += $" {i}:no room {free:F2}/{carFree:F2}"; continue;')
i=s.index("        /// <summary>Grass, flowers and Dahoom himself. Visual only.</summary>"); j=s.index("                DahoomNpc.Create(level, s);",i)
s=s[:i]+"""        /// <summary>Grass, a paved patch, flowers, the parked car and Dahoom himself. Visual only.</summary>
        public static void Decorate(Level level, Theme th)
        {
            var A = GameAssets.I; var std = A.Toon(); var grass = A.Toon("grass", 0.3f, 0, 0.35f, null, 0.8f); var ice = A.Toon("ice", 1.1f, 0.85f, 0.08f);
            foreach (var s in level.dahoomSpots)
            {
                int seed = level.def.number * 100 + s.index; LevelArt.Mesh(s.island, MeshKit.Island(a => Edge(s, a), 2.55f, 900 + seed, th.grass, th.grassLight, th.lip, th.rock, th.rockDark), std, Vector3.zero, Quaternion.identity, Vector3.one, "Island"); var r = new System.Random(seed + 13);
                Vector3 car = s.car - s.middle, him = s.position - s.middle; Quaternion turn = Quaternion.Euler(0, s.carYaw, 0); Color warm = new Color(0.90f, 0.76f, 0.55f), stone = Color.Lerp(warm, th.rock, 0.22f); LevelArt.Mesh(s.island, MeshKit.Paving(2.62f, 4.95f, seed, stone, Color.Lerp(stone, Color.white, 0.20f), Color.Lerp(stone, th.rockDark, 0.30f)), std, car, turn, Vector3.one, "Paving", false);
                if (A.dahoomCarPrefab != null) { var v = Object.Instantiate(A.dahoomCarPrefab, s.island); v.name = "PROP_DAHOOM_CAR"; v.transform.localPosition = car + Vector3.up * 0.014f; v.transform.localRotation = turn; s.vehicle = v.transform; }
                int put = 0; for (int i = 0; i < 40 && put < 11; i++)          // along the rim, never on the stones, at his feet or in front of him
                {
                    float a = (i * 137.5f + s.yaw + 40) * Mathf.Deg2Rad, k = 1 - (0.20f + 0.22f * (float)r.NextDouble()) / Edge(s, a); Vector3 p = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)) * (Edge(s, a) * k); Vector3 l = Quaternion.Inverse(turn) * (p - car), h = Quaternion.Euler(0, -s.yaw, 0) * (p - him); if (Mathf.Abs(l.x) < 1.42f && Mathf.Abs(l.z) < 2.55f || h.magnitude < 0.62f || h.z > 0 && Mathf.Abs(h.x) < 0.75f) continue;
                    string f = th.flowers[(put + 2) % 3]; bool cr = f == "Crystal", rock = f.StartsWith("Rock"); LevelArt.Mesh(s.island, A.Prop(f), cr ? ice : rock ? std : grass, p + Vector3.down * 0.01f, Quaternion.Euler(0, a * 170, 0), Vector3.one * (cr ? 0.34f : rock ? 0.5f : 0.95f + (float)r.NextDouble() * 0.35f), f, false); put++;
                }
"""+s[j:]
wr('Scripts/Npc/DahoomSpots.cs',s.replace('\n',nl)); print('ok')
