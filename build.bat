@echo off
echo ========================================
echo    AI 状态灯 打包脚本
echo ========================================
echo.

echo [1/3] 安装 PyInstaller...
py -3.14 -m pip install pyinstaller
if errorlevel 1 (
    echo 安装失败
    pause
    exit /b 1
)

echo.
echo [2/3] 开始打包...
py -3.14 -m PyInstaller --onefile --windowed --name "AI状态灯" --icon=NONE --add-data "cli.py;." status_light.py

echo.
echo [3/3] 完成！
echo.
echo 输出文件: dist\AI状态灯.exe
echo.
echo 你可以把这个 exe 复制到任意位置运行
echo 不需要安装 Python
echo.
pause
