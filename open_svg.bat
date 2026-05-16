@echo off
echo 闪光奇侠 · 角色SVG文件
echo ========================
echo 1. flash_hero.svg - 闪光奇侠
echo 2. dark_knight.svg - 暗黑骑士
echo 3. phantom_witch.svg - 幻影女巫
echo 4. ice_sweetheart.svg - 冰心甜心
echo 5. hell_hound.svg - 地狱猎犬
echo 6. iron_general.svg - 铁将军
echo 7. bay_doctor.svg - 海湾医生
echo.
set /p n=输入序号打开 SVG：
if "%n%"=="1" start "" "%~dp0flash_hero.svg"
if "%n%"=="2" start "" "%~dp0dark_knight.svg"
if "%n%"=="3" start "" "%~dp0phantom_witch.svg"
if "%n%"=="4" start "" "%~dp0ice_sweetheart.svg"
if "%n%"=="5" start "" "%~dp0hell_hound.svg"
if "%n%"=="6" start "" "%~dp0iron_general.svg"
if "%n%"=="7" start "" "%~dp0bay_doctor.svg"
pause
