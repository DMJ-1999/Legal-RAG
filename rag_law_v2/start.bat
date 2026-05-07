@echo off
REM 法律RAG系统 v2.0 一键启动脚本

echo ============================================================
echo 法律RAG系统 v2.0 - 一键启动
echo ============================================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 设置HuggingFace镜像
set HF_ENDPOINT=https://hf-mirror.com

REM 步骤1: 迁移文档（如果需要）
if not exist "data\raw\*.docx" (
    echo [步骤1] 迁移法律文档...
    python migrate.py
    if errorlevel 1 (
        echo ❌ 文档迁移失败
        pause
        exit /b 1
    )
    echo.
) else (
    echo [步骤1] 文档已存在，跳过迁移
    echo.
)

REM 步骤2: 检查是否需要导入数据
if not exist "chroma_db" (
    echo [步骤2] 导入数据到向量数据库...
    python ingest.py
    if errorlevel 1 (
        echo ❌ 数据导入失败
        pause
        exit /b 1
    )
    echo.
) else (
    echo [步骤2] 数据库已存在，跳过导入
    echo.

    REM 询问是否重新导入
    set /p REIMPORT="是否重新导入数据? (y/n): "
    if /i "%REIMPORT%"=="y" (
        echo 重新导入数据...
        python ingest.py --clear
        if errorlevel 1 (
            echo ❌ 数据导入失败
            pause
            exit /b 1
        )
        echo.
    )
)

REM 步骤3: 启动RAG系统
echo [步骤3] 启动RAG系统...
echo.
python main.py

pause
