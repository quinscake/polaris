# every window that shows up while the trial runs: windows.ps1 SECONDS OUTFILE
param([double]$Seconds, [string]$Out)
Add-Type @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public class W { delegate bool P(IntPtr h, IntPtr l); [DllImport("user32.dll")] static extern bool EnumWindows(P p, IntPtr l); [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h); [DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n); [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n); [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint p); [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow(); public struct R { public int l, t, r, b; } [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out R r);
 public static List<string> All() { var r = new List<string>(); var f = GetForegroundWindow(); EnumWindows((h, l) => { if (IsWindowVisible(h)) { var t = new StringBuilder(200); var c = new StringBuilder(200); uint p; GetWindowText(h, t, 200); GetClassName(h, c, 200); GetWindowThreadProcessId(h, out p); R q; GetWindowRect(h, out q); r.Add(h + "|" + c + "|" + p + "|" + (IsIconic(h) ? "min" : "") + (h == f ? "front" : "") + "|" + (q.r - q.l) + "x" + (q.b - q.t) + "@" + q.l + "," + q.t + "|" + t); } return true; }, IntPtr.Zero); return r; } }
"@
$seen = @{}; $t0 = Get-Date
while (((Get-Date) - $t0).TotalSeconds -lt $Seconds) {
  foreach ($x in [W]::All()) { if (-not $seen[$x]) { $seen[$x] = 1; $id = $x.Split('|')[2]; $n = (Get-Process -Id $id -ErrorAction SilentlyContinue).ProcessName; Add-Content -Encoding UTF8 $Out ("{0:HH:mm:ss.fff} {1} {2}" -f (Get-Date), $n, $x) } }
  Start-Sleep -Milliseconds 15
}
