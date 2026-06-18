@echo off
title AI 状态灯 - 快捷操作
color 0A
echo.
echo  ╔══════════════════════════════════════╗
echo  ║       AI 状态灯 快捷面板            ║
echo  ╠══════════════════════════════════════╣
echo  ║  [1] MiMo Code 完成                 ║
echo  ║  [2] Codex 完成                     ║
echo  ║  [3] Hermes 完成                    ║
echo  ║  [4] Claude 完成                    ║
echo  ║  [5] 全部完成                       ║
echo  ║  [6] 全部重置                       ║
echo  ║  [0] 退出                           ║
echo  ╚══════════════════════════════════════╝
echo.
set /p choice="请选择: "

if "%choice%"=="1" (
    echo [√] MiMo Code 已标记完成
    py -3.14 "%~dp0cli.py" set mimo done
) else if "%choice%"=="2" (
    echo [√] Codex 已标记完成
    py -3.14 "%~dp0cli.py" set codex done
) else if "%choice%"=="3" (
    echo [√] Hermes 已标记完成
    py -3.14 "%~dp0cli.py" set hermes done
) else if "%choice%"=="4" (
    echo [√] Claude 已标记完成
    py -3.14 "%~dp0cli.py" set claude done
) else if "%choice%"=="5" (
    echo [√] 全部标记完成
    py -3.14 "%~dp0cli.py" set mimo done
    py -3.14 "%~dp0cli.py" set codex done
    py -3.14 "%~dp0cli.py" set hermes done
    py -3.14 "%~dp0cli.py" set claude done
) else if "%choice%"=="6" (
    echo [●] 全部重置
    py -3.14 "%~dp0cli.py" reset
) else if "%choice%"=="0" (
    exit
) else (
    echo [X] 无效选择
)
echo.
timeout /t 2 >nul
goto :eof
