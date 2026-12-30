@echo off
cd /d "%~dp0"
"%~dp0..\..\..\Tools\WolvenKit.CLI\WolvenKit.CLI.exe" unbundle "C:\Program Files (x86)\Steam\steamapps\common\Cyberpunk 2077\archive\pc\content" -o "extracted" -r "vending_?machine"
echo.
dir /s /b "extracted\*vending*.ent" >nul 2>&1 && (echo EXTRACT OK) || (echo EXTRACT FAILED - send Claude the text in this window)
pause
