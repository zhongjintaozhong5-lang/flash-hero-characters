@echo off
chcp 65001 >/dev/null
echo 正在打开所有效果...
start "" "%~dp0canvas_renderer.html"
start "" "%~dp0flash_hero_realistic.svg"
start "" "%~dp0gallery.html"
echo 已打开：
echo   - Canvas 写实渲染引擎
echo   - SVG 写实版
echo   - 角色画廊
pause
