# New PC checklist

RESULT: 18 pass, 12 fail, 0 skipped -> NOT READY

## Apps installed with winget
- [x] Git.Git
- [x] Python.Python.3.12
- [x] OpenJS.NodeJS.LTS
- [x] Microsoft.VisualStudioCode
- [x] 7zip.7zip
- [x] VideoLAN.VLC
- [ ] Notepad++.Notepad++  
  fix: `winget install --id Notepad++.Notepad++ -e`
- [x] Mozilla.Firefox
- [x] GIMP.GIMP
- [x] OBSProject.OBSStudio
- [x] Docker.DockerDesktop
- [ ] Microsoft.PowerToys  
  fix: `winget install --id Microsoft.PowerToys -e`

## Python versions
- [x] Python 3.12
- [ ] Python 3.11  
  fix: `winget install --id Python.Python.3.11 -e`

## Node.js
- [x] Node.js 22.x (found 22)

## Python virtual environments
- [ ] %USERPROFILE%\projects\app00\.venv (no virtual environment here)  
  fix: `py -3.11 -m venv "%USERPROFILE%\projects\app00\.venv"`
- [ ] %USERPROFILE%\projects\app01\.venv (no virtual environment here)  
  fix: `py -3.11 -m venv "%USERPROFILE%\projects\app01\.venv"`
- [x] %USERPROFILE%\projects\app02\.venv (Python 3.12, 5 packages)

## PATH folders
- [x] %LOCALAPPDATA%\Programs\Tool00\bin (not on PATH, or the folder does not exist)
- [ ] %LOCALAPPDATA%\Programs\Tool01\bin (not on PATH, or the folder does not exist)  
  fix: `add this folder to PATH (Win+R, sysdm.cpl, Advanced, Environment Variables, Path, New)`
- [ ] %LOCALAPPDATA%\Programs\Tool02\bin (not on PATH, or the folder does not exist)  
  fix: `add this folder to PATH (Win+R, sysdm.cpl, Advanced, Environment Variables, Path, New)`
- [ ] %LOCALAPPDATA%\Programs\Tool03\bin (not on PATH, or the folder does not exist)  
  fix: `add this folder to PATH (Win+R, sysdm.cpl, Advanced, Environment Variables, Path, New)`
- [x] %LOCALAPPDATA%\Programs\Tool04\bin (not on PATH, or the folder does not exist)

## Scheduled tasks
- [x] \Nightly00
- [ ] \Nightly01  
  fix: `Recreate it in Task Scheduler (taskschd.msc)`
- [x] \Nightly02

## Folder junctions
- [ ] %USERPROFILE%\Documents\Link00 (points to %USERPROFILE%\somewhere\else)  
  fix: `rmdir "%USERPROFILE%\Documents\Link00" & mklink /J "%USERPROFILE%\Documents\Link00" "%USERPROFILE%\storage\Folder00"`
- [ ] %USERPROFILE%\Documents\Link01 (points to %USERPROFILE%\somewhere\else)  
  fix: `rmdir "%USERPROFILE%\Documents\Link01" & mklink /J "%USERPROFILE%\Documents\Link01" "%USERPROFILE%\storage\Folder01"`

## Environment variable names
- [ ] MY_SETTING_0 (variable not set)  
  fix: `setx MY_SETTING_0 <your value>   (the kit never stores values, so you type it yourself)`
- [x] MY_SETTING_1 (variable not set)
