@echo off
cd /d "%~dp0"
"%~dp0..\..\..\Tools\WolvenKit.CLI\WolvenKit.CLI.exe" unbundle "C:\Program Files (x86)\Steam\steamapps\common\Cyberpunk 2077\archive\pc\content" -o "extracted" -r "furniture\\outdoor\\umbrella"
echo.
if exist "extracted\base\environment\decoration\furniture\outdoor\umbrella" (echo EXTRACT OK) else (echo EXTRACT FAILED - send Claude the text in this window)
pause
