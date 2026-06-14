$WshShell = New-Object -ComObject WScript.Shell
$Desktop = [Environment]::GetFolderPath('Desktop')
$Shortcut = $WshShell.CreateShortcut((Join-Path $Desktop 'JARVIS.lnk'))
$Shortcut.TargetPath = 'C:\Users\DELTA\Desktop\jarvis\dist\JARVIS.exe'
$Shortcut.WorkingDirectory = 'C:\Users\DELTA\Desktop\jarvis\dist'
$Shortcut.IconLocation = 'C:\Users\DELTA\Desktop\jarvis\assets\jarvis_icon.ico'
$Shortcut.Description = 'Launch JARVIS Desktop Assistant'
$Shortcut.Save()
