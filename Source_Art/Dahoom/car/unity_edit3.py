R='E:/PogoCat/StreamerParty_Unity_Dahoom/Assets/PogoCat/'
def rd(f): return open(R+f,encoding='utf-8-sig',newline='').read()
def wr(f,s): open(R+f,'w',encoding='utf-8',newline='').write(s)
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
s=rd('Scripts/Npc/DahoomSpots.cs'); s=r(s,"Vector3.one * (cr ? 0.34f : rock ? 0.5f : 0.95f + (float)r.NextDouble() * 0.35f), f, false); put++;","Vector3.one * (cr ? 0.28f : rock ? 0.40f : 0.90f + (float)r.NextDouble() * 0.30f), f, cr || rock); put++;"); wr('Scripts/Npc/DahoomSpots.cs',s)
# ---------------------------------------------------------------- pictures with the cameras of the drawings
h=rd('Editor/DahoomShots.cs'); nl='\r\n' if '\r\n' in h else '\n'; h=h.replace('\r\n','\n')
h=r(h,'            Debug.Log("[PC] dahoom shots done");','''            if (parts.Contains("car") || parts.Contains("carfar")) Car(parts.Contains("car"), parts.Contains("carfar"));
            Debug.Log("[PC] dahoom shots done");''')
h=r(h,"        public static void Run()\n",'''        /// <summary>The parked car through the cameras fitted to its eight drawings (Source_Art/Dahoom/car/cams.py), and with Dahoom like in the scene picture.</summary>
        static void Car(bool near, bool far)
        {
            foreach (var t in twins.Values) t.GetComponent<MeshRenderer>().enabled = false; var car = (GameObject)UnityEngine.Object.Instantiate(GameAssets.I.dahoomCarPrefab); car.transform.position = Vector3.zero; var lod = car.GetComponent<LODGroup>(); var inv = System.Globalization.CultureInfo.InvariantCulture;
            foreach (var (on, level, tag) in new[] { (near, 0, "car_"), (far, 1, "carfar_") })
            {
                if (!on) continue; lod.ForceLOD(level);
                foreach (var line in File.ReadAllLines("../Source_Art/Dahoom/car/build/cams.txt"))
                {
                    var f = line.Split(' '); var v = f.Skip(1).Select(x => float.Parse(x, inv)).ToArray(); if (level == 1 && f[0] != "315" && f[0] != "135") continue; cam.orthographic = v[0] > 0.5f; cam.transform.position = new Vector3(v[1], v[2], v[3]); cam.transform.rotation = Quaternion.LookRotation(new Vector3(v[4], v[5], v[6]), new Vector3(v[7], v[8], v[9]));
                    if (cam.orthographic) cam.orthographicSize = v[10]; else cam.fieldOfView = v[10]; cam.aspect = v[11]; Shoot(tag + f[0], 1536, 1024); cam.ResetAspect();
                }
            }
            lod.ForceLOD(0); if (!near) return; foreach (var t in twins.Values) t.GetComponent<MeshRenderer>().enabled = true; Pose("Hold", 0.4f); Face(("Smile", 1f)); Freeze(Near); Vector3 p = DahoomSpots.Parked(Vector3.zero, 0, false, out float turn); car.transform.SetPositionAndRotation(p, Quaternion.Euler(0, turn, 0));
            var ground = GameObject.CreatePrimitive(PrimitiveType.Quad); ground.transform.rotation = Quaternion.Euler(90, 0, 0); ground.transform.localScale = Vector3.one * 40; ground.transform.position = Vector3.down * 0.003f; var gm = new Material(GameAssets.I.toon); gm.SetColor("_Color", new Color(0.35f, 0.55f, 0.22f)); gm.SetFloat("_VertexColor", 0); ground.GetComponent<Renderer>().sharedMaterial = gm;
            void At(string n, Vector3 at, Vector3 way, float dist, float fov) { cam.orthographic = false; cam.fieldOfView = fov; cam.transform.position = at + way.normalized * dist; cam.transform.rotation = Quaternion.LookRotation(-way); Shoot(n, 1536, 1024); }
            At("car_scene", new Vector3(-1.75f, 0.92f, -1.2f), new Vector3(-0.02f, 0.10f, 1), 9.5f, 27); At("car_scene_low", new Vector3(-1.75f, 0.85f, -1.2f), new Vector3(0.45f, 0.05f, 1), 9.5f, 27); At("car_scene_high", new Vector3(-1.6f, 0.6f, -1.4f), new Vector3(0.15f, 0.75f, 1), 11, 30); At("car_top", p, Vector3.up + Vector3.forward * 0.02f, 9, 34);
        }

        public static void Run()
''')
wr('Editor/DahoomShots.cs',h.replace('\n',nl))
# ---------------------------------------------------------------- checks in the levels
d=rd('Scripts/Dev/DahoomDev.cs'); nl='\r\n' if '\r\n' in d else '\n'; d=d.replace('\r\n','\n')
d=r(d,"                var hand = d.Part(\"hand.R\"); var stem = d.Part(\"flower\");",'''                var car = d.Spot.vehicle; Check($"L{id} one car, parked, only scenery", car != null && lv.GetComponentsInChildren<LODGroup>(true).Count(x => x.name == "PROP_DAHOOM_CAR") == 1 && car.GetComponentsInChildren<Collider>(true).Length == 0 && car.GetComponentsInChildren<Rigidbody>(true).Length == 0 && car.GetComponentsInChildren<MonoBehaviour>(true).Length == 0, $"{(d.Spot.mirrored ? "on his right" : "on his left")}, {Vector3.Distance(car.position, d.transform.position):F1} m from him"); if (car == null) continue;
                Vector3 half = new Vector3(DahoomSpots.CarHalfWidth, 0.80f, DahoomSpots.CarHalfLength); Vector3 In(Vector3 p) => car.InverseTransformPoint(p) - Vector3.up * 0.80f; float ToCar(Vector3 p) { Vector3 q = In(p); return new Vector3(Mathf.Max(0, Mathf.Abs(q.x) - half.x), Mathf.Max(0, Mathf.Abs(q.y) - half.y), Mathf.Max(0, Mathf.Abs(q.z) - half.z)).magnitude; }
                bool Behind(Vector3 eye, Vector3 p) { Vector3 a = In(eye), b = In(p) - a; float t0 = 0, t1 = 1; for (int k = 0; k < 3; k++) { if (Mathf.Abs(b[k]) < 1e-5f) { if (Mathf.Abs(a[k]) > half[k]) return false; continue; } float u0 = (-half[k] - a[k]) / b[k], u1 = (half[k] - a[k]) / b[k]; t0 = Mathf.Max(t0, Mathf.Min(u0, u1)); t1 = Mathf.Min(t1, Mathf.Max(u0, u1)); } return t0 < t1; }
                var wheels = car.GetComponentsInChildren<MeshRenderer>(true).Where(x => x.name.StartsWith("Wheel_")).ToArray(); float off0 = 0; int firm = 0; foreach (var w in wheels) if (Physics.Raycast(w.bounds.center, Vector3.down, out var hit, 2, 1 << LevelBuilder.PlatformLayer) && hit.collider.transform == d.Spot.island) { firm++; off0 = Mathf.Max(off0, Mathf.Abs(hit.point.y - w.bounds.min.y)); } Check($"L{id} all four wheels on the island", wheels.Length == 4 && firm == 4 && off0 < 0.02f, $"{firm} wheels, {off0 * 100:F1} cm off at most");
                float roof = car.GetComponentsInChildren<MeshRenderer>(true).First(x => x.name == "Body").bounds.max.y, crown = d.GetComponentsInChildren<Renderer>(true).Where(x => x.name == "Dahoom_Head").Max(x => x.bounds.max.y); Check($"L{id} car clear of road, jumps, friends", d.Spot.carClearance >= DahoomSpots.CarClearance && others.Min(ToCar) > 1.2f && lv.path.Where(p => p.checkpoint).All(p => ToCar(p.transform.position) > p.Radius + 0.5f), $"{d.Spot.carClearance:F2} m free, nearest friend {others.Min(ToCar):F1} m, roof {roof - d.transform.position.y:F2} m, head {crown - d.transform.position.y:F2} m");
                var hand = d.Part("hand.R"); var stem = d.Part("flower");''')
d=r(d,"minScale = 9, tagSeen = 0; int before = 0;","minScale = 9, tagSeen = 0, carEye = 99, carHides = 0, carHidesMark = 0, carHand = 99, carSeen = 0; int before = 0;")
d=r(d,"                    if (play) { float cd =","""                    { bool con = OnScreen(car.position + Vector3.up * 0.8f); if (con && d.Near < 30) carSeen += Time.deltaTime; if (play) { carEye = Mathf.Min(carEye, ToCar(eye)); if (Behind(eye, cat + Vector3.up * 0.6f)) carHides += Time.deltaTime; if (Behind(eye, g.pogo.landingPoint + Vector3.up * 0.05f)) carHidesMark += Time.deltaTime; } if (d.FlowerShown) carHand = Mathf.Min(carHand, ToCar(d.Part("flower").position)); if (con && d.Near < 15 && !pics.Contains("car_play")) Pic("car_play", true); if (con && d.Near < 20 && d.act <= DahoomNpc.Act.Rock && !pics.Contains("car_views")) { pics += " car_views"; Vector3 m = car.position + Vector3.up * 0.75f; foreach (var (n1, y1) in new[] { ("front", 0f), ("right", 90f), ("rear", 180f), ("left", 270f), ("corner", -38f) }) View(m, Quaternion.Euler(0, y1, 0) * car.forward + Vector3.up * 0.14f, 9, 34, L + "car_" + n1); Vector3 both = Vector3.Lerp(car.position, d.transform.position, 0.42f) + Vector3.up * 0.9f; View(both, d.transform.forward + Vector3.up * 0.12f, 9.5f, 34, L + "car_scene"); } }
                    if (play) { float cd =""")
d=r(d,"""Check($"L{id} name shown", tagSeen > 0);
""","""Check($"L{id} name shown", tagSeen > 0); Check($"L{id} car never in the lens or in front of the cat or the landing mark", carEye > 0.8f && carHides < 0.12f && carHidesMark < 0.25f, $"nearest {carEye:F1} m, hides the cat {carHides:F2} s, the mark {carHidesMark:F2} s"); Check($"L{id} car on the screen, room for the flower", carSeen > 1 && carHand > 0.45f, $"{carSeen:F1} s, flower {carHand:F2} m from it");
""")
wr('Scripts/Dev/DahoomDev.cs',d.replace('\n',nl)); print('ok')
