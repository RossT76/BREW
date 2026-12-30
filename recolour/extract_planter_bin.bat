@echo off
cd /d "%~dp0"
"%~dp0..\..\..\Tools\WolvenKit.CLI\WolvenKit.CLI.exe" unbundle "C:\Program Files (x86)\Steam\steamapps\common\Cyberpunk 2077\archive\pc\content" -o "extracted" -r "int_ent_mall_planter|coast_view\\mall\\textures|industrial_trash_can"
echo.
if exist "extracted\base\environment\decoration\garbage\bins\industrial_trash_can" (echo EXTRACT OK) else (echo EXTRACT FAILED - send Claude the text in this window)
pause
