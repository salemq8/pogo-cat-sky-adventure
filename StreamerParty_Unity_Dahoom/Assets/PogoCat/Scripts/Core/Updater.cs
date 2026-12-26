using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Networking;

namespace PogoCat
{
    /// <summary>
    /// Updates from the Releases page. A small file there (update.json) says which version is the newest. When the player presses
    /// "Update", the new version is downloaded, checked against its SHA-256, unpacked to a folder of its own inside the game's folder and started from there
    /// without a window. That copy waits until this game has closed, puts its own files in the game's folder (the old ones are kept
    /// until everything is in place, and come back if anything fails) and opens the game again. Progress is stored elsewhere and is not touched.
    /// </summary>
    public class Updater : MonoBehaviour
    {
        public const string Home = "https://github.com/salemq8/streamer-party/", Page = Home + "releases/latest", Feed = Page + "/download/update.json", Exe = "StreamerParty.exe", Trusted = "https://github.com/salemq8/";
        public enum Step { Idle, Checking, Latest, Available, Downloading, Unpacking, Ready, Installing, Failed }
        public enum Trouble { None, Offline, Server, Download, Damaged, Folder, Space, Install }
        [Serializable] public class Info { public string version = "", url = "", sha256 = ""; public long size; public string[] notes_ar = new string[0], notes_en = new string[0]; }

        public static Updater I { get; private set; }
        public Step step { get; private set; } public Trouble trouble { get; private set; } public Info info { get; private set; } public float progress { get; private set; } public int Revision { get; private set; }
        /// <summary>The page answered that no update has been put there yet. That is no fault of the player's internet.</summary>
        public bool Nothing { get; private set; }
        public static string Version { get; private set; } = ""; public bool HasUpdate => info != null && Newer(info.version, Version); public bool Busy => step == Step.Checking || step == Step.Downloading || step == Step.Unpacking || step == Step.Ready || step == Step.Installing;
        /// <summary>Set after a restart: true when the update went in, false when the old version was put back.</summary>
        public static bool? JustUpdated { get; private set; }
        string feed = Feed; bool local; static string Room => Path.Combine(GameFolder, "_update"); static string GameFolder => Directory.GetParent(Application.dataPath).FullName;

        public static Updater Create(bool quiet)
        {
            var u = new GameObject("Updater").AddComponent<Updater>(); I = u; DontDestroyOnLoad(u.gameObject); string f = Arg("-feed"); if (f != null) { u.feed = f; u.local = true; } Version = Arg("-asversion") ?? Application.version;
            if (Has("-updated")) JustUpdated = true; else if (Has("-updatefailed")) JustUpdated = false; u.StartCoroutine(u.CleanUp()); if (!quiet) u.Check(); return u;
        }
        void Set(Step s, Trouble t = Trouble.None) { step = s; trouble = t; Revision++; if (s != Step.Failed) return; Debug.LogWarning("[update] " + t); if (t != Trouble.Offline && t != Trouble.Server) StartCoroutine(CleanUp()); }
        /// <summary>Room for the archive, the unpacked files and both versions side by side.</summary>
        public int NeedMB => info == null ? 0 : Mathf.CeilToInt(info.size * 7f / 1048576f);
        public static bool Newer(string a, string b) => System.Version.TryParse(a, out var x) && System.Version.TryParse(b, out var y) && x > y;

        // ------------------------------------------------------------------------------------------------ is there a new one?
        public void Check() { if (!Busy) StartCoroutine(CheckNow()); }
        IEnumerator CheckNow()
        {
            Set(Step.Checking); float t0 = Time.realtimeSinceStartup; using (var r = UnityWebRequest.Get(feed))
            {
                r.timeout = 15; r.SetRequestHeader("Cache-Control", "no-cache"); yield return r.SendWebRequest(); while (Time.realtimeSinceStartup - t0 < 0.5f) yield return null; Info n = null; if (r.result == UnityWebRequest.Result.Success) try { n = JsonUtility.FromJson<Info>(r.downloadHandler.text); } catch (Exception e) { Debug.LogWarning("[update] " + e.Message); }
                if (r.responseCode == 404) { Nothing = true; info = null; Set(Step.Latest); yield break; } if (n == null || !System.Version.TryParse(n.version, out _) || (!local && !n.url.StartsWith(Trusted, StringComparison.OrdinalIgnoreCase)) || n.sha256.Length != 64) { Set(Step.Failed, r.responseCode == 0 ? Trouble.Offline : Trouble.Server); yield break; }
                info = n; Nothing = false; Set(HasUpdate ? Step.Available : Step.Latest);
            }
        }

        // ------------------------------------------------------------------------------------------------ get it
        public void Install() { if (!Busy && HasUpdate) StartCoroutine(Fetch()); }
        IEnumerator Fetch()
        {
            progress = 0; Set(Step.Downloading); if (!CanWrite(GameFolder)) { Set(Step.Failed, Trouble.Folder); yield break; } if (GetDiskFreeSpaceExW(GameFolder, out ulong free, IntPtr.Zero, IntPtr.Zero) && free < (ulong)NeedMB * 1048576) { Set(Step.Failed, Trouble.Space); yield break; }
            string zip = Path.Combine(Room, "new.zip"), dir = Path.Combine(Room, "new"); bool ok = true; try { if (Directory.Exists(Room)) Directory.Delete(Room, true); Directory.CreateDirectory(dir); } catch (Exception e) { Debug.LogWarning("[update] " + e.Message); ok = false; } if (!ok) { Set(Step.Failed, Trouble.Folder); yield break; }
            using (var r = new UnityWebRequest(info.url, UnityWebRequest.kHttpVerbGET, new DownloadHandlerFile(zip) { removeFileOnAbort = true }, null))
            {
                var op = r.SendWebRequest(); ulong seen = 0; float quietFor = 0; while (!op.isDone)
                {
                    progress = info.size > 0 ? Mathf.Clamp01(r.downloadedBytes / (float)info.size) : r.downloadProgress; quietFor = r.downloadedBytes == seen ? quietFor + Time.unscaledDeltaTime : 0; seen = r.downloadedBytes; if (quietFor > 40) { r.Abort(); break; } yield return null;
                }
                if (r.result != UnityWebRequest.Result.Success) { Debug.LogWarning("[update] " + r.error); Set(Step.Failed, Trouble.Download); yield break; }
            }
            progress = 1; Set(Step.Unpacking); string want = info.sha256; var job = Task.Run(() => Unpack(zip, dir, want)); while (!job.IsCompleted) yield return null; if (job.IsFaulted || job.Result == null) { if (job.IsFaulted) Debug.LogWarning("[update] " + job.Exception.InnerException.Message); Set(Step.Failed, Trouble.Damaged); yield break; }
            Set(Step.Ready); yield return new WaitForSecondsRealtime(1.2f); Set(Step.Installing); string root = job.Result; try { File.WriteAllText(Path.Combine(Room, "job.txt"), GameFolder + "\n" + GetCurrentProcessId() + "\n" + (GameRoot.I.testing ? "quiet" : "open"), Encoding.UTF8); } catch (Exception e) { Debug.LogWarning("[update] " + e.Message); Set(Step.Failed, Trouble.Install); yield break; }
            if (!Start(Path.Combine(root, Exe), $"-batchmode -nographics -applyupdate -logFile \"{Path.Combine(Room, "apply.log")}\"", root)) { Set(Step.Failed, Trouble.Install); yield break; }
            SaveData.I.Save(); Application.Quit();
        }

        /// <summary>Checks and unpacks the archive. Returns the folder with the game in it, null when the file is damaged.</summary>
        static string Unpack(string zip, string dir, string want)
        {
            using (var f = File.OpenRead(zip)) using (var h = SHA256.Create()) { var sb = new StringBuilder(); foreach (byte b in h.ComputeHash(f)) sb.Append(b.ToString("x2")); if (!string.Equals(sb.ToString(), want, StringComparison.OrdinalIgnoreCase)) return null; }
            string top = Path.GetFullPath(dir) + Path.DirectorySeparatorChar, root = null; using (var f = File.OpenRead(zip)) using (var z = new ZipArchive(f, ZipArchiveMode.Read)) foreach (var e in z.Entries)
            {
                string p = Path.GetFullPath(Path.Combine(dir, e.FullName.Replace('\\', '/'))); if (!p.StartsWith(top, StringComparison.OrdinalIgnoreCase)) return null; if (e.FullName.EndsWith("/") || e.FullName.EndsWith("\\")) { Directory.CreateDirectory(p); continue; }
                Directory.CreateDirectory(Path.GetDirectoryName(p)); using (var i = e.Open()) using (var o = File.Create(p)) i.CopyTo(o, 1 << 18); if (Path.GetFileName(p) == Exe) root = Path.GetDirectoryName(p);
            }
            File.Delete(zip); return root;
        }
        static bool CanWrite(string dir) { try { string p = Path.Combine(dir, "write_test.tmp"); File.WriteAllText(p, "x"); File.Delete(p); return true; } catch { return false; } }
        IEnumerator CleanUp() { for (int i = 0; i < 12; i++) { if (Busy && step != Step.Checking) yield break; if (!Directory.Exists(Room)) yield break; try { Directory.Delete(Room, true); yield break; } catch { } yield return new WaitForSecondsRealtime(1.5f); } }

        // ------------------------------------------------------------------------------------------------ the new version puts itself in place
        /// <summary>True in the windowless copy that only exists to install itself; the game must not start there.</summary>
        public static bool Applying { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Apply()
        {
            if (!Has("-applyupdate")) return; Applying = true; string room = null, dest = null, mode = "open"; bool ok = false; try
            {
                room = GameFolder; while (room != null && !File.Exists(Path.Combine(room, "job.txt"))) room = Path.GetDirectoryName(room); var job = File.ReadAllText(Path.Combine(room, "job.txt")).Split('\n'); dest = job[0].Trim(); mode = job[2].Trim(); WaitFor(uint.Parse(job[1])); ok = Replace(GameFolder, dest, m => Debug.Log("[update] " + m));
            }
            catch (Exception e) { Debug.LogError("[update] " + e); }
            Debug.Log($"[update] {(ok ? "installed" : "NOT installed")} {Application.version} in {dest}"); if (dest != null) Start(Path.Combine(dest, Exe), (ok ? "-updated" : "-updatefailed") + (mode == "quiet" ? " -batchmode -nographics -updateprobe" : ""), dest); Application.Quit();
        }

        /// <summary>Copies every file next to its old version first, then swaps them one after the other. Any error puts all the old ones back.</summary>
        public static bool Replace(string from, string to, Action<string> log)
        {
            const string fresh = ".upd~", old = ".old~"; var rel = new List<string>(); foreach (var f in Directory.GetFiles(from, "*", SearchOption.AllDirectories)) { string r = f.Substring(from.Length).TrimStart('\\', '/'); if (!r.EndsWith(fresh) && !r.EndsWith(old)) rel.Add(r); } var swapped = new List<string>(); var added = new HashSet<string>();
            try
            {
                foreach (var r in rel) { string p = Path.Combine(to, r); Directory.CreateDirectory(Path.GetDirectoryName(p)); File.Copy(Path.Combine(from, r), p + fresh, true); if (new FileInfo(p + fresh).Length != new FileInfo(Path.Combine(from, r)).Length) throw new IOException("short copy " + r); }
                foreach (var r in rel) { string p = Path.Combine(to, r); if (File.Exists(p + old)) File.Delete(p + old); if (File.Exists(p)) Retry(() => File.Move(p, p + old)); else added.Add(r); swapped.Add(r); Retry(() => File.Move(p + fresh, p)); }
            }
            catch (Exception e)
            {
                log("failed: " + e.Message); foreach (var r in swapped) { string p = Path.Combine(to, r); try { if (File.Exists(p + old)) { if (File.Exists(p)) File.Delete(p); File.Move(p + old, p); } else if (added.Contains(r) && File.Exists(p)) File.Delete(p); } catch (Exception x) { log("could not put back " + r + ": " + x.Message); } } foreach (var r in rel) try { File.Delete(Path.Combine(to, r) + fresh); } catch { } return false;
            }
            foreach (var r in rel) try { File.Delete(Path.Combine(to, r) + old); } catch { } log(rel.Count + " files"); return true;
        }
        static void Retry(Action a) { for (int i = 0; ; i++) try { a(); return; } catch (IOException) when (i < 20) { System.Threading.Thread.Sleep(250); } catch (UnauthorizedAccessException) when (i < 20) { System.Threading.Thread.Sleep(250); } }

        // ------------------------------------------------------------------------------------------------ Windows
        static bool Has(string n) => Array.IndexOf(Environment.GetCommandLineArgs(), n) >= 0; static string Arg(string n) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : null; }
#if UNITY_STANDALONE_WIN || UNITY_EDITOR_WIN
        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)] struct StartInfo { public int cb; public IntPtr r1, desktop, title; public int x, y, w, h, cx, cy, fill, flags; public short show, r2; public IntPtr r3, i, o, e; }
        [StructLayout(LayoutKind.Sequential)] struct ProcInfo { public IntPtr process, thread; public uint pid, tid; }
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern bool CreateProcessW(string app, StringBuilder cmd, IntPtr pa, IntPtr ta, bool inherit, uint flags, IntPtr env, string dir, ref StartInfo si, out ProcInfo pi);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern bool GetDiskFreeSpaceExW(string dir, out ulong free, IntPtr total, IntPtr all); [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h); [DllImport("kernel32.dll")] static extern uint GetCurrentProcessId(); [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(uint access, bool inherit, uint pid); [DllImport("kernel32.dll")] static extern uint WaitForSingleObject(IntPtr h, uint ms);
        static bool Start(string exe, string args, string dir)
        {
            var si = new StartInfo { cb = Marshal.SizeOf<StartInfo>() }; if (!CreateProcessW(exe, new StringBuilder($"\"{exe}\" {args}"), IntPtr.Zero, IntPtr.Zero, false, 0, IntPtr.Zero, dir, ref si, out var pi)) { Debug.LogError("[update] could not start " + exe + ", error " + Marshal.GetLastWin32Error()); return false; } CloseHandle(pi.process); CloseHandle(pi.thread); return true;
        }
        static void WaitFor(uint pid) { var h = OpenProcess(0x00100000, false, pid); if (h == IntPtr.Zero) return; uint r = WaitForSingleObject(h, 60000); CloseHandle(h); if (r != 0) throw new TimeoutException("the game is still open"); }
#else
        static bool GetDiskFreeSpaceExW(string dir, out ulong free, IntPtr total, IntPtr all) { free = 0; return false; } static uint GetCurrentProcessId() => 0; static bool Start(string exe, string args, string dir) => false; static void WaitFor(uint pid) { }
#endif
    }
}
