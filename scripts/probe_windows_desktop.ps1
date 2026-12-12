$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class DesktopApi {
  [DllImport("user32.dll", SetLastError=true)] public static extern IntPtr OpenInputDesktop(uint dwFlags, bool inherit, uint access);
  [DllImport("user32.dll", SetLastError=true)] public static extern bool CloseDesktop(IntPtr hDesktop);
  [DllImport("user32.dll", SetLastError=true)] public static extern IntPtr GetDesktopWindow();
}
'@
$session = [System.Diagnostics.Process]::GetCurrentProcess().SessionId
$desktop = [DesktopApi]::OpenInputDesktop(0, $false, 0x0100)
$inputDesktop = $desktop -ne [IntPtr]::Zero
if ($inputDesktop) { [void][DesktopApi]::CloseDesktop($desktop) }
$explorer = @(Get-Process explorer -ErrorAction SilentlyContinue | Select-Object -ExpandProperty SessionId)
$screen = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$info = [ordered]@{
  timestamp = (Get-Date).ToString("o")
  runnerSession = $session
  userInteractive = [Environment]::UserInteractive
  openInputDesktop = $inputDesktop
  explorerSessions = $explorer
  primaryScreen = "$($screen.Width)x$($screen.Height)"
  currentUser = $env:USERNAME
}
New-Item -ItemType Directory -Force reports | Out-Null
$info | ConvertTo-Json -Depth 4 | Set-Content reports/windows_desktop_probe.json
Write-Host ($info | ConvertTo-Json -Compress)
try {
  $bmp = New-Object System.Drawing.Bitmap([Math]::Max(1,$screen.Width),[Math]::Max(1,$screen.Height))
  $gfx = [System.Drawing.Graphics]::FromImage($bmp)
  $gfx.CopyFromScreen($screen.Location, [System.Drawing.Point]::Empty, $screen.Size)
  $bmp.Save((Join-Path $PWD "reports\windows_runner_screen.png"))
  Write-Host "Screenshot captured"
} catch {
  Write-Warning ("Desktop screenshot failed: " + $_.Exception.Message)
}
if ($session -eq 0 -or !$inputDesktop) {
  Write-Warning "No interactive desktop detected; Power BI Desktop GUI save cannot be automated here."
}
