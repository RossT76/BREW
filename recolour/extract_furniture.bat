@echo off
cd /d "%~dp0"
"%~dp0..\..\..\Tools\WolvenKit.CLI\WolvenKit.CLI.exe" unbundle "C:\Program Files (x86)\Steam\steamapps\common\Cyberpunk 2077\archive\pc\content" -o "extracted" -r "furniture\\restaurant\\(bar_lounge_chair|bar_table)"
echo.
if exist "extracted\base\environment\decoration\furniture\restaurant" (echo EXTRACT OK) else (echo EXTRACT FAILED - send Claude a screenshot of this window)
pause
