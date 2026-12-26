@echo off
cd /d "%~dp0"
set "WK=%~dp0..\..\..\Tools\WolvenKit.CLI\WolvenKit.CLI.exe"
"%WK%" convert deserialize "BREW_JapantownCafe_Items\brew\items\en-us.json.json"
if not exist "BREW_JapantownCafe_Items\brew\items\en-us.json" goto fail
"%WK%" pack "BREW_JapantownCafe_Items" -o "build"
if not exist "build\BREW_JapantownCafe_Items.archive" goto fail
echo.
echo BUILD OK
pause
exit /b
:fail
echo.
echo BUILD FAILED - send Claude a screenshot of this window
pause
