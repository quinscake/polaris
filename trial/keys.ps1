param([string]$Letter)
Add-Type -Name K -Namespace N -MemberDefinition '[DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);'
$vk = [byte][char]$Letter
foreach ($k in 0x11, 0x12, $vk) { [N.K]::keybd_event($k, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 60 }
foreach ($k in $vk, 0x12, 0x11) { [N.K]::keybd_event($k, 0, 2, [UIntPtr]::Zero); Start-Sleep -Milliseconds 60 }
"sent Ctrl+Alt+$Letter"
