R='E:/PogoCat/StreamerParty_Unity_Dahoom/Assets/PogoCat/'
def rd(f): return open(R+f,encoding='utf-8-sig',newline='').read()
def wr(f,s): open(R+f,'w',encoding='utf-8',newline='').write(s)
def r(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:90]); return s.replace(a,b)
# ---------------------------------------------------------------- islands of any outline (the round ones stay exactly as they were)
m=rd('Scripts/World/MeshKit.cs'); nl='\r\n' if '\r\n' in m else '\n'; m=m.replace('\r\n','\n')
m=r(m,"        public static Mesh Island(float r, int seed, Color grass, Color grassLight, Color lip, Color rock, Color rockDark)\n        {\n            var b = new B(); int seg = Mathf.Clamp(Mathf.RoundToInt(r * 18), 28, 64);",
"""        public static Mesh Island(float r, int seed, Color grass, Color grassLight, Color lip, Color rock, Color rockDark) => Island(a => r, r, seed, grass, grassLight, lip, rock, rockDark);
        /// <summary>The same with any outline: edge(angle) = distance from the middle, r = its usual size (for the number of corners and the depth of the rock).</summary>
        public static Mesh Island(System.Func<float, float> edge, float r, int seed, Color grass, Color grassLight, Color lip, Color rock, Color rockDark)
        {
            var b = new B(); int seg = Mathf.Clamp(Mathf.RoundToInt(r * 18), 28, 64);""")
m=r(m,"            float[] rr = { 0.001f, r * 0.35f, r * 0.68f, r - 0.16f, r - 0.05f, r };\n","            float RR(int k, float o) => k == 0 ? 0.001f : k == 1 ? o * 0.35f : k == 2 ? o * 0.68f : k == 3 ? o - 0.16f : k == 4 ? o - 0.05f : o;\n")
i=m.index("            float[] yy = { 0, 0, 0, 0, -0.025f, -0.09f };"); j=m.index('return b.Done("Island");',i); q=m[i:j]
q=r(q,"return new Vector3(Mathf.Sin(a) * rr[k], yy[k], Mathf.Cos(a) * rr[k]); }","float o = RR(k, edge(a)); return new Vector3(Mathf.Sin(a) * o, yy[k], Mathf.Cos(a) * o); }")
q=r(q,"float e = Mathf.InverseLerp(r - 0.5f, r, new Vector2(p.x, p.z).magnitude);","float w = edge(Mathf.Atan2(p.x, p.z)), e = Mathf.InverseLerp(w - 0.5f, w, new Vector2(p.x, p.z).magnitude);")
q=r(q,"float q = k == 0 ? r : k == 1 ? r + 0.02f : r - 0.10f;","float w = edge(a), q = k == 0 ? w : k == 1 ? w + 0.02f : w - 0.10f;")
q=r(q,"float q = (r - 0.05f) * tr[k]","float q = (edge(a) - 0.05f) * tr[k]")
m=m[:i]+q+m[j:]
m=r(m,"        /// <summary>Biscuit with chocolate chips and a crimped rim.</summary>","""        /// <summary>Solid ground of an island with a rounded outline (no dents): goes with Island(edge, ...).</summary>
        public static Mesh OutlineCollider(System.Func<float, float> edge, float h)
        {
            const int n = 40; var v = new Vector3[n * 2 + 2]; var t = new List<int>();
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2 / n, r = edge(a); var p = new Vector3(Mathf.Sin(a) * r, 0, Mathf.Cos(a) * r); v[i] = p; v[n + i] = p + Vector3.down * h; int j = (i + 1) % n;
                t.AddRange(new[] { i, j, n * 2, n + j, n + i, n * 2 + 1, i, n + i, j, j, n + i, n + j });
            }
            v[n * 2] = Vector3.zero; v[n * 2 + 1] = Vector3.down * h; var m = new Mesh { name = "Island ground", vertices = v, triangles = t.ToArray() }; m.RecalculateNormals(); m.RecalculateBounds(); return m;
        }

        /// <summary>A small patch of flat stones to park on: long along z, lies on y=0, loose at the edges.</summary>
        public static Mesh Paving(float width, float length, int seed, Color stone, Color stoneLight, Color sand)
        {
            var b = new B(); Vector3 up = Vector3.up; const int seg = 48; float Edge(float a) { float x = Mathf.Abs(Mathf.Sin(a)) / (width * 0.5f), z = Mathf.Abs(Mathf.Cos(a)) / (length * 0.5f); return Mathf.Pow(Mathf.Pow(x, 5) + Mathf.Pow(z, 5), -0.2f) * (1 + 0.035f * Mathf.Sin(a * 9 + seed) + 0.025f * Mathf.Sin(a * 17 + seed * 2)); }
            Vector3 S(int j, float k, float y) { float a = j * Mathf.PI * 2 / seg, r = Edge(a) * k; return new Vector3(Mathf.Sin(a) * r, y, Mathf.Cos(a) * r); }
            for (int j = 0; j < seg; j++) { b.Quad(Vector3.up * 0.006f, Vector3.up * 0.006f, S(j, 0.93f, 0.006f), S(j + 1, 0.93f, 0.006f), up, up, up, up, sand, sand, sand, sand); b.Quad(S(j, 0.93f, 0.006f), S(j + 1, 0.93f, 0.006f), S(j + 1, 1.02f, -0.012f), S(j, 1.02f, -0.012f), up, up, up, up, sand, sand, sand * 0.93f, sand * 0.93f); }
            int rows = Mathf.RoundToInt(length / 0.52f); float dz = length / rows; var rnd = new System.Random(seed); float R() => (float)rnd.NextDouble();
            for (int i = 0; i < rows; i++)
            {
                int cols = Mathf.RoundToInt(width / 0.62f); float dx = width / cols, shift = (i % 2) * 0.5f;
                for (int c = -1; c <= cols; c++)
                {
                    float x0 = -width * 0.5f + (c + shift) * dx, z0 = -length * 0.5f + i * dz; var mid = new Vector2(x0 + dx * 0.5f, z0 + dz * 0.5f); if (mid.magnitude > Edge(Mathf.Atan2(mid.x, mid.y)) - 0.20f) continue;
                    float g = 0.022f, k = 0.045f; Color col = Color.Lerp(stone, stoneLight, R()); col.a = 1; float X0 = x0 + g + R() * 0.02f, X1 = x0 + dx - g - R() * 0.02f, Z0 = z0 + g + R() * 0.02f, Z1 = z0 + dz - g - R() * 0.02f; const float y = 0.014f;
                    var o = new[] { new Vector3(X0 + k, y, Z0), new Vector3(X1 - k, y, Z0), new Vector3(X1, y, Z0 + k), new Vector3(X1, y, Z1 - k), new Vector3(X1 - k, y, Z1), new Vector3(X0 + k, y, Z1), new Vector3(X0, y, Z1 - k), new Vector3(X0, y, Z0 + k) }; var m0 = new Vector3((X0 + X1) * 0.5f, y, (Z0 + Z1) * 0.5f);
                    for (int e = 0; e < 8; e++) b.Quad(m0, m0, o[e], o[(e + 1) % 8], up, up, up, up, col, col, col, col);
                }
            }
            return b.Done("Paving");
        }

        /// <summary>Biscuit with chocolate chips and a crimped rim.</summary>""")
wr('Scripts/World/MeshKit.cs',m.replace('\n',nl))
g=rd('Scripts/Core/GameAssets.cs'); g=r(g,"dhariPrefab, dahoomPrefab;","dhariPrefab, dahoomPrefab, dahoomCarPrefab;"); wr('Scripts/Core/GameAssets.cs',g)
# the camera rule can also be asked for something wider than a person
d=rd('Scripts/Npc/DhariSpots.cs'); d=r(d,"public static float InCamera(Level level, Vector3 p, int i)","public static float InCamera(Level level, Vector3 p, int i, float keep = 2.1f)"); d=r(d,"return Mathf.Max(0, 2.1f - worst) * 1.6f;","return Mathf.Max(0, keep - worst) * 1.6f;"); wr('Scripts/Npc/DhariSpots.cs',d)
# ---------------------------------------------------------------- the prefab
p=rd('Editor/ProjectSetup.cs'); nl='\r\n' if '\r\n' in p else '\n'; p=p.replace('\r\n','\n')
p=r(p,"g.dahoomPrefab = DahoomPrefab(ts);","g.dahoomPrefab = DahoomPrefab(ts); g.dahoomCarPrefab = DahoomCarPrefab(ts);")
p=r(p,"        static void Scene()\n","""        /// <summary>PROP_DAHOOM_CAR: Dahoom's matte black car as parked scenery. Body and glass are painted, everything else carries its colours in the mesh. No collider, no script; a light copy takes over in the distance.</summary>
        static GameObject DahoomCarPrefab(Shader toon)
        {
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(R + "Models/DahoomCar.fbx"); if (model == null) { Debug.LogError("[PC] DahoomCar.fbx is missing"); return null; }
            Material M(string n, string tex, float c, float rim, float gloss, float emission, bool two = false) { var m = Mat(toon, "DahoomCar_" + n, tex, rim, gloss, emission); m.SetColor("_Color", new Color(c, c, c)); m.SetFloat("_Cull", two ? 0 : 2); if (tex == "none") { m.SetFloat("_VertexColor", 1); m.DisableKeyword("_ALBEDO_MAP"); m.SetTexture("_MainTex", null); } m.DisableKeyword("_CAR_PAINT"); EditorUtility.SetDirty(m); return m; }
            var paint = M("Paint", "DahoomCar_Paint", 0.80f, 0.16f, 0.03f, 0.62f); var glass = M("Glass", "DahoomCar_Paint", 0.78f, 0.35f, 0.75f, 0.55f); var trim = M("Trim", "none", 0.80f, 0.12f, 0.05f, 0.62f); var light = M("Light", "none", 0.80f, 0.05f, 0.30f, 0.95f); var dark = M("Dark", "none", 0.60f, 0.0f, 0.0f, 0.30f, true);
            Material Of(string n) => n == "Body" || n == "Mirrors" ? paint : n.StartsWith("Glass") || n == "Mirror_Glass" ? glass : n == "Head_Lights" || n == "Tail_Lamp" || n == "Tail_Light" || n == "Reflectors" ? light : n == "Inside" ? dark : trim;
            var root = new GameObject("PROP_DAHOOM_CAR"); var body = (GameObject)PrefabUtility.InstantiatePrefab(model, root.transform); body.name = "Car"; body.transform.localPosition = Vector3.zero; var near = new List<Renderer>(); Renderer far = null;
            foreach (var r in root.GetComponentsInChildren<MeshRenderer>(true))
            {
                r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; if (r.name == "Car_Far") { r.sharedMaterials = new[] { paint, glass, dark, trim, light }; far = r; continue; }
                r.sharedMaterial = Of(r.name); near.Add(r); if (r.name == "Grille" || r.name == "Details" || r.name == "Centre_Details" || r.name == "Inside" || r.name.StartsWith("Lamp") || r.name.EndsWith("Lights") || r.name == "Reflectors" || r.name.StartsWith("Tail")) r.shadowCastingMode = ShadowCastingMode.Off;
            }
            var lod = root.AddComponent<LODGroup>(); lod.SetLODs(new[] { new LOD(0.085f, near.ToArray()), new LOD(0.004f, new[] { far }) }); lod.RecalculateBounds(); var bounds = near[0].bounds; foreach (var r in near) bounds.Encapsulate(r.bounds);
            var prefab = PrefabUtility.SaveAsPrefabAsset(root, R + "Prefabs/PROP_DAHOOM_CAR.prefab"); Debug.Log($"[PC] dahoom car parts={near.Count} vertices={near.Sum(r => r.GetComponent<MeshFilter>().sharedMesh.vertexCount)} far={(far != null ? far.GetComponent<MeshFilter>().sharedMesh.vertexCount + "v" + far.GetComponent<MeshFilter>().sharedMesh.subMeshCount + "s" : "-")} size={bounds.min:F2}..{bounds.max:F2} tex={paint.mainTexture != null}"); UnityEngine.Object.DestroyImmediate(root); return prefab;
        }

        static void Scene()
""")
wr('Editor/ProjectSetup.cs',p.replace('\n',nl))
print('ok')
