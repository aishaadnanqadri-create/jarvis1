 = New-Object -ComObject WScript.Shell
 = [Environment]::GetFolderPath('Desktop')
 = Join-Path  'JARVIS.lnk'
 = .CreateShortcut()
.TargetPath = 'C:\Users\DELTA\Desktop\jarvis\dist\JARVIS\JARVIS.exe'
.WorkingDirectory = 'C:\Users\DELTA\Desktop\jarvis\dist\JARVIS'
.IconLocation = 'C:\Users\DELTA\Desktop\jarvis\assets\jarvis_icon.ico'
.Description = 'Launch JARVIS Desktop Assistant'
.Save()
