@echo off
chcp 65001 >nul
title 闪光奇侠 · Krita 启动器
set KRITA_PATH=%~dp0Krita (x64)\bin\krita.exe

:menu
cls
echo.
echo   ^[35m⚡ 闪光奇侠 · Krita 启动器 ⚡[0m
echo   ================================
echo.
echo   1.  flash_hero.svg     - 闪光奇侠
echo   2.  dark_knight.svg    - 暗黑骑士
echo   3.  phantom_witch.svg  - 幻影女巫
echo   4.  ice_sweetheart.svg - 冰心甜心
echo   5.  hell_hound.svg     - 地狱猎犬
echo   6.  iron_general.svg   - 铁将军
echo   7.  bay_doctor.svg     - 海湾医生
echo   8.  shadow_beast.svg   - 暗影雷兽
echo   9.  gallery.html       - 打开画廊
echo   10. layer_preview.html - 图层预览 ^[33mV2 NEW[0m
echo.
echo   P.  启动 Krita + 导入 v2 图层 (推荐)
echo   V1. 启动 Krita + 导入 v1 图层
echo   A.  全部 SVG 用 Krita 打开
echo   Q.  退出
echo.
set /p n=输入序号：

if "%n%"=="1" start "" "%KRITA_PATH%" "%~dp0flash_hero.svg" & goto menu
if "%n%"=="2" start "" "%KRITA_PATH%" "%~dp0dark_knight.svg" & goto menu
if "%n%"=="3" start "" "%KRITA_PATH%" "%~dp0phantom_witch.svg" & goto menu
if "%n%"=="4" start "" "%KRITA_PATH%" "%~dp0ice_sweetheart.svg" & goto menu
if "%n%"=="5" start "" "%KRITA_PATH%" "%~dp0hell_hound.svg" & goto menu
if "%n%"=="6" start "" "%KRITA_PATH%" "%~dp0iron_general.svg" & goto menu
if "%n%"=="7" start "" "%KRITA_PATH%" "%~dp0bay_doctor.svg" & goto menu
if "%n%"=="8" start "" "%KRITA_PATH%" "%~dp0shadow_beast.svg" & goto menu
if "%n%"=="9" start "" "%~dp0gallery.html" & goto menu
if "%n%"=="10" start "" "%~dp0layer_preview.html" & goto menu

if /i "%n%"=="P" (
  start "" "%KRITA_PATH%"
  echo.
  echo  Krita 已启动！
  echo.
  echo  接下来在 Krita 中操作：
  echo   工具 ^> 脚本 ^> 从文件导入脚本
  echo   选择: krita_scripts\import_v2_layers.py
  echo   点击"运行"
  echo.
  pause
  goto menu
)
if /i "%n%"=="V1" (
  start "" "%KRITA_PATH%"
  echo.
  echo  Krita 已启动！
  echo.
  echo  接下来在 Krita 中操作：
  echo   工具 ^> 脚本 ^> 从文件导入脚本
  echo   选择: krita_scripts\import_paint_layers.py
  echo   点击"运行"
  echo.
  pause
  goto menu
)
if /i "%n%"=="A" (
  start "" "%KRITA_PATH%" "%~dp0flash_hero.svg"
  start "" "%KRITA_PATH%" "%~dp0dark_knight.svg"
  start "" "%KRITA_PATH%" "%~dp0phantom_witch.svg"
  start "" "%KRITA_PATH%" "%~dp0ice_sweetheart.svg"
  start "" "%KRITA_PATH%" "%~dp0hell_hound.svg"
  start "" "%KRITA_PATH%" "%~dp0iron_general.svg"
  start "" "%KRITA_PATH%" "%~dp0bay_doctor.svg"
  start "" "%KRITA_PATH%" "%~dp0shadow_beast.svg"
  goto menu
)
if /i "%n%"=="Q" exit

goto menu
