@echo off
echo === AI 状态灯 快捷设置 ===
echo.
echo 选择要设置的工具:
echo   1. MiMo Code
echo   2. Codex
echo   3. Hermes
echo   4. Claude
echo   5. 全部完成
echo   6. 全部重置
echo.
set /p choice="输入编号 (1-6): "

if "%choice%"=="1" (
    echo 设置 MiMo Code 为完成状态
    py -3.14 "%~dp0cli.py" set mimo done
) else if "%choice%"=="2" (
    echo 设置 Codex 为完成状态
    py -3.14 "%~dp0cli.py" set codex done
) else if "%choice%"=="3" (
    echo 设置 Hermes 为完成状态
    py -3.14 "%~dp0cli.py" set hermes done
) else if "%choice%"=="4" (
    echo 设置 Claude 为完成状态
    py -3.14 "%~dp0cli.py" set claude done
) else if "%choice%"=="5" (
    echo 全部设置为完成状态
    py -3.14 "%~dp0cli.py" set mimo done
    py -3.14 "%~dp0cli.py" set codex done
    py -3.14 "%~dp0cli.py" set hermes done
    py -3.14 "%~dp0cli.py" set claude done
) else if "%choice%"=="6" (
    echo 全部重置为运行中
    py -3.14 "%~dp0cli.py" reset
) else (
    echo 无效选择
)
echo.
pause
