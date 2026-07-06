@echo off
chcp 65001 >nul
title 数据分析师学习监督系统

echo ============================================
echo   数据分析师学习监督系统 - 启动中...
echo ============================================

:: 1. 检查 MySQL 是否已运行
echo [1/3] 检查 MySQL...
netstat -ano 2>nul | findstr ":3307.*LISTENING" >nul
if %errorlevel% neq 0 (
    echo   MySQL未运行或端口不是3307，正在检查服务...
    sc query MySQL80 2>nul | findstr "RUNNING" >nul
    if %errorlevel% neq 0 (
        echo   正在启动MySQL服务...
        net start MySQL80
        timeout /t 6 /nobreak >nul
    ) else (
        echo   MySQL服务已在运行但端口不符，请检查my.ini中的port配置
    )
) else (
    echo   MySQL 已在运行 (端口3307)
)

:: 2. 设置环境变量并启动 Flask 后端
echo [2/3] 启动 API 服务器...
cd /d "E:\learning-tracker"
:: 设置MySQL连接参数
set MYSQL_PORT=3307
set MYSQL_PASSWORD=111111
start "FlaskAPI" /MIN python server.py
timeout /t 3 /nobreak >nul
echo   API 服务器已启动

:: 3. 打开前端页面
echo [3/3] 打开学习监督系统...
start "" "E:\learning-tracker\index.html"

echo ============================================
echo   启动完成！
echo   MySQL  : localhost:3307
echo   API    : http://127.0.0.1:5000
echo   前端   : 浏览器中已打开
echo ============================================
echo.
echo   关闭本窗口不会影响系统运行。
echo   如需完全停止，请关闭 mysqld 和 python 进程。
pause
