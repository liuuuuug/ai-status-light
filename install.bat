@echo off
echo ========================================
echo    AI 状态灯 安装脚本
echo ========================================
echo.

echo [1/3] 检查 Python...
py -3.14 --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python 3.14，请先安装
    pause
    exit /b 1
)
echo Python 3.14 已安装

echo.
echo [2/3] 安装依赖...
py -3.14 -m pip install PyQt5 keyboard
if errorlevel 1 (
    echo 警告: 部分依赖安装失败
)

echo.
echo ========================================
echo 安装完成！
echo.
echo 启动方式:
echo   1. 双击 run.bat
echo   2. 或运行: py -3.14 status_light.py
echo.
echo 快捷键:
echo   Ctrl+Alt+1: MiMo Code 状态切换
echo   Ctrl+Alt+2: Codex 状态切换
echo   Ctrl+Alt+3: Hermes 状态切换
echo   Ctrl+Alt+4: Claude 状态切换
echo ========================================
echo.
pause
