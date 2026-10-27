@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 爸爸老师 Family AI Teacher

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 launcher.py
    goto :end
)
where python >nul 2>nul
if %errorlevel%==0 (
    python launcher.py
    goto :end
)

echo.
echo 没有找到 Python。请先安装 Python 3.11 或更高版本：
echo   https://www.python.org/downloads/
echo 安装时请勾选 "Add Python to PATH"，装好后重新双击本文件。
echo.

:end
pause
