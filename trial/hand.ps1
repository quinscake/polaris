# a hand on the mouse and keyboard: hand.ps1 click TITLE | keys LETTER | type TEXT | front
param([string]$Do, [string]$What)
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class H { public delegate bool P(IntPtr h, IntPtr l); public struct R { public int l, t, r, b; }
 [DllImport("user32.dll")] public static extern bool EnumWindows(P p, IntPtr l); [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h); [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r); [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
 [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y); [DllImport("user32.dll")] public static extern void mouse_event(uint f, int x, int y, uint d, UIntPtr e); [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
 public static string Text(IntPtr h) { var s = new StringBuilder(300); GetWindowText(h, s, 300); return s.ToString(); }
 public static int Count(string t) { int n = 0; EnumWindows((h, l) => { if (IsWindowVisible(h) && Text(h) == t) n++; return true; }, IntPtr.Zero); return n; }
 public static IntPtr Find(string t) { IntPtr f = IntPtr.Zero; EnumWindows((h, l) => { if (f == IntPtr.Zero && IsWindowVisible(h) && Text(h).Contains(t)) f = h; return true; }, IntPtr.Zero); return f; } }
"@
if ($Do -eq 'click') { $h = [H]::Find($What); $r = New-Object H+R; [void][H]::GetWindowRect($h, [ref]$r); [void][H]::SetCursorPos($r.r - 60, [int](($r.t + $r.b) / 2)); Start-Sleep -Milliseconds 80; [H]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 60; [H]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 500 }
if ($Do -eq 'keys') { $vk = [byte][char]$What; foreach ($k in 0x11, 0x12, $vk) { [H]::keybd_event($k, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 40 }; foreach ($k in $vk, 0x12, 0x11) { [H]::keybd_event($k, 0, 2, [UIntPtr]::Zero); Start-Sleep -Milliseconds 40 } }
if ($Do -eq 'type') { Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.SendKeys]::SendWait($What); Start-Sleep -Milliseconds 300 }
if ($Do -eq 'count') { [H]::Count($What); exit }
$f = [H]::GetForegroundWindow(); [uint32]$p = 0; [void][H]::GetWindowThreadProcessId($f, [ref]$p); "in front: " + (Get-Process -Id $p -ErrorAction SilentlyContinue).ProcessName + ' "' + [H]::Text($f) + '"'
