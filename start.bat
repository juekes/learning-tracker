@echo off
chcp 65001 >nul
title 数据分析师学习监督系统

echo ============================================
echo   数据分析师学习监督系统 - 启动中...
echo ============================================

:: 1. 检查 MySQL 是否已运行
echo [1/3] 检查 MySQL...
netstat -ano 2>nul | findstr ":3306.*LISTENING" >nul
if %errorlevel% neq 0 (
    echo   MySQL 未运行，正在启动...
    start "MySQL" /MIN mysqld --console
    :: 等待 MySQL 启动
    timeout /t 6 /nobreak >nul
    echo   MySQL 已启动
) else (
    echo   MySQL 已在运行
)

:: 2. 启动 Flask 后端
echo [2/3] 启动 API 服务器...
cd /d "E:\learning-tracker"
start "FlaskAPI" /MIN python server.py
timeout /t 3 /nobreak >nul
echo   API 服务器已启动

:: 3. 打开前端页面
echo [3/3] 打开学习监督系统...
start "" "E:\learning-tracker\index.html"

echo ============================================
echo   启动完成！
echo   MySQL  : localhost:3306
echo   API    : http://127.0.0.1:5000
echo   前端   : 浏览器中已打开
echo ============================================
echo.
echo   关闭本窗口不会影响系统运行。
echo   如需完全停止，请关闭 mysqld 和 python 进程。
pause
