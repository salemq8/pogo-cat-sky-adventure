using System;
using System.Runtime.InteropServices;
using System.Threading;
using UnityEngine;

namespace PogoCat
{
    /// <summary>
    /// Shakes and lights a PS4 or PS5 controller that is connected by Bluetooth. The input package only manages that over the cable, because over the
    /// air every message needs another number, a counter and a checksum. All of it runs on a thread of its own; when anything fails the controller just does not shake.
    /// </summary>
    public static class SonyLink
    {
        static byte[] next; static readonly AutoResetEvent go = new AutoResetEvent(false); static readonly object gate = new object(); static Thread thread; static volatile bool look, stop; static volatile int kind; static int count; static bool first;
        /// <summary>A controller appeared: see whether it is one that needs this.</summary>
        public static void Look()
        {
#if UNITY_STANDALONE_WIN || UNITY_EDITOR_WIN
            look = true; if (thread == null) { thread = new Thread(Run) { IsBackground = true, Name = "Sony controller" }; thread.Start(); } go.Set();
#endif
        }
        public static bool Linked => kind != 0;
        public static bool Send(float low, float high, Color c) { int k = kind; if (k == 0) return false; var m = k == 5 ? Ps5(low, high, c, count++, first) : Ps4(low, high, c); first = false; lock (gate) next = m; go.Set(); return true; }
        public static void Close() { stop = true; go.Set(); thread?.Join(200); }

        static byte B(float v) => (byte)Mathf.RoundToInt(Mathf.Clamp01(v) * 255);
        /// <summary>Message 0x31, 78 bytes: counter, tag, what to change, both motors, light.</summary>
        public static byte[] Ps5(float low, float high, Color c, int counter, bool begin)
        {
            var m = new byte[78]; m[0] = 0x31; m[1] = (byte)((counter & 15) << 4); m[2] = 0x10; m[3] = 0x03; m[4] = 0x04; m[5] = B(high); m[6] = B(low); if (begin) { m[3 + 38] = 0x02; m[3 + 41] = 0x02; } m[3 + 44] = B(c.r); m[3 + 45] = B(c.g); m[3 + 46] = B(c.b); return Seal(m);
        }
        /// <summary>Message 0x11, 78 bytes.</summary>
        public static byte[] Ps4(float low, float high, Color c) { var m = new byte[78]; m[0] = 0x11; m[1] = 0xC0; m[3] = 0x03; m[6] = B(high); m[7] = B(low); m[8] = B(c.r); m[9] = B(c.g); m[10] = B(c.b); return Seal(m); }
        static byte[] Seal(byte[] m) { uint k = Crc(m, 74); m[74] = (byte)k; m[75] = (byte)(k >> 8); m[76] = (byte)(k >> 16); m[77] = (byte)(k >> 24); return m; }
        /// <summary>The usual CRC-32, over the byte 0xA2 that goes before every message on the air and the message itself.</summary>
        public static uint Crc(byte[] d, int n) { uint k = 0xFFFFFFFF; void Add(byte b) { k ^= b; for (int i = 0; i < 8; i++) k = (k & 1) != 0 ? (k >> 1) ^ 0xEDB88320u : k >> 1; } Add(0xA2); for (int i = 0; i < n; i++) Add(d[i]); return ~k; }

#if UNITY_STANDALONE_WIN || UNITY_EDITOR_WIN
        [StructLayout(LayoutKind.Sequential)] struct Face { public int size; public Guid cls; public int flags; public IntPtr r; }
        [StructLayout(LayoutKind.Sequential)] struct Attr { public int size; public ushort vid, pid, ver; }
        [StructLayout(LayoutKind.Sequential)] struct Caps { public ushort usage, page, input, output, feature; [MarshalAs(UnmanagedType.ByValArray, SizeConst = 27)] public ushort[] rest; }
        [DllImport("hid.dll")] static extern void HidD_GetHidGuid(out Guid g); [DllImport("hid.dll")] static extern bool HidD_GetAttributes(IntPtr h, ref Attr a); [DllImport("hid.dll")] static extern bool HidD_GetPreparsedData(IntPtr h, out IntPtr p); [DllImport("hid.dll")] static extern bool HidD_FreePreparsedData(IntPtr p); [DllImport("hid.dll")] static extern int HidP_GetCaps(IntPtr p, out Caps c);
        [DllImport("setupapi.dll", CharSet = CharSet.Unicode)] static extern IntPtr SetupDiGetClassDevsW(ref Guid g, IntPtr e, IntPtr w, int flags); [DllImport("setupapi.dll")] static extern bool SetupDiEnumDeviceInterfaces(IntPtr s, IntPtr d, ref Guid g, int i, ref Face f); [DllImport("setupapi.dll", CharSet = CharSet.Unicode)] static extern bool SetupDiGetDeviceInterfaceDetailW(IntPtr s, ref Face f, IntPtr detail, int size, out int need, IntPtr info); [DllImport("setupapi.dll")] static extern bool SetupDiDestroyDeviceInfoList(IntPtr s);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern IntPtr CreateFileW(string n, uint access, uint share, IntPtr sec, uint mode, uint flags, IntPtr t); [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h); [DllImport("kernel32.dll")] static extern bool WriteFile(IntPtr h, byte[] b, int n, out int done, IntPtr o);
        static readonly IntPtr Bad = new IntPtr(-1);

        static void Run()
        {
            IntPtr h = Bad; int len = 78; while (!stop)
            {
                go.WaitOne(); if (stop) break; try
                {
                    if (look) { look = false; Thread.Sleep(150); if (h != Bad) CloseHandle(h); h = Find(out int k, out len); first = true; kind = h == Bad ? 0 : k; }
                    byte[] m; lock (gate) { m = next; next = null; } if (m == null || h == Bad) continue; var b = m; if (len > m.Length) { b = new byte[len]; Array.Copy(m, b, m.Length); }
                    if (!WriteFile(h, b, b.Length, out _, IntPtr.Zero) && !WriteFile(h, m, m.Length, out _, IntPtr.Zero)) { CloseHandle(h); h = Bad; kind = 0; }
                }
                catch (Exception) { kind = 0; }
            }
            if (h != Bad) CloseHandle(h);
        }

        /// <summary>First PS4 or PS5 controller whose address says Bluetooth.</summary>
        static IntPtr Find(out int k, out int len)
        {
            k = 0; len = 78; HidD_GetHidGuid(out var g); var set = SetupDiGetClassDevsW(ref g, IntPtr.Zero, IntPtr.Zero, 0x12); if (set == Bad) return Bad; try
            {
                var f = new Face { size = Marshal.SizeOf<Face>() }; for (int i = 0; SetupDiEnumDeviceInterfaces(set, IntPtr.Zero, ref g, i, ref f); i++)
                {
                    SetupDiGetDeviceInterfaceDetailW(set, ref f, IntPtr.Zero, 0, out int need, IntPtr.Zero); if (need <= 0) continue; var mem = Marshal.AllocHGlobal(need); string path = null; try { Marshal.WriteInt32(mem, IntPtr.Size == 8 ? 8 : 6); if (SetupDiGetDeviceInterfaceDetailW(set, ref f, mem, need, out _, IntPtr.Zero)) path = Marshal.PtrToStringUni(mem + 4); } finally { Marshal.FreeHGlobal(mem); }
                    if (path == null || path.IndexOf("00001124-0000-1000-8000-00805f9b34fb", StringComparison.OrdinalIgnoreCase) < 0) continue; var h = CreateFileW(path, 0xC0000000, 3, IntPtr.Zero, 3, 0, IntPtr.Zero); if (h == Bad) continue; var a = new Attr { size = Marshal.SizeOf<Attr>() };
                    if (HidD_GetAttributes(h, ref a) && a.vid == 0x054C && HidD_GetPreparsedData(h, out var pre)) { int got = HidP_GetCaps(pre, out var c); HidD_FreePreparsedData(pre); bool pad = c.page == 1 && c.usage == 5; k = a.pid == 0x0CE6 || a.pid == 0x0DF2 ? 5 : a.pid == 0x05C4 || a.pid == 0x09CC ? 4 : 0; if (pad && k != 0) { len = Mathf.Clamp(c.output, 78, 1024); return h; } }
                    CloseHandle(h);
                }
            }
            finally { SetupDiDestroyDeviceInfoList(set); } return Bad;
        }
#else
        static void Run() { }
#endif
    }
}
