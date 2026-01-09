@echo off
chcp 65001 >nul
echo ========================================
echo 智能简历筛选系统启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.7+
    pause
    exit /b 1
)

echo [1/5] 检查虚拟环境...
if not exist "venv" (
    echo [提示] 虚拟环境不存在，正在创建...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 创建虚拟环境失败
        pause
        exit /b 1
    )
    echo [成功] 虚拟环境创建完成
) else (
    echo [成功] 虚拟环境已存在
)

echo.
echo [2/5] 激活虚拟环境...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo [错误] 激活虚拟环境失败
    pause
    exit /b 1
)

echo.
echo [3/5] 安装依赖包...
pip install -r backend\requirements.txt
if errorlevel 1 (
    echo [警告] 部分依赖包安装失败，但继续启动...
)

echo.
echo [4/5] 检查必要目录...
if not exist "uploads" mkdir uploads
if not exist "backups" mkdir backups
echo [成功] 目录检查完成

echo.
echo [5/5] 启动Flask应用...
echo ========================================
echo 后端服务地址: http://localhost:5000
echo 前端页面: 请在浏览器中打开 frontend/index.html
echo 按 Ctrl+C 停止服务
echo ========================================
echo.

python backend\app.py

pause
