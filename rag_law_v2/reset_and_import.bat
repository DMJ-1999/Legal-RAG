@echo off
REM 一键清空并重新导入数据

echo ============================================================
echo 一键清空并重新导入数据
echo ============================================================
echo.

REM 切换到项目目录
cd /d D:\Project\VSCode\langchain-master\rag_law_v2

REM 设置Python环境
set PYTHON_EXE=D:\Software\Anaconda3\envs\rag_law_env\python.exe

echo 步骤1: 清空旧数据并重新导入...
echo.
%PYTHON_EXE% ingest.py --clear

if errorlevel 1 (
    echo.
    echo ❌ 导入失败
    pause
    exit /b 1
)

echo.
echo ============================================================
echo 步骤2: 验证数据完整性...
echo ============================================================
echo.
%PYTHON_EXE% test_data_integrity.py

if errorlevel 1 (
    echo.
    echo ❌ 验证失败
    pause
    exit /b 1
)

echo.
echo ============================================================
echo ✅ 全部完成！
echo ============================================================
echo.
echo 下一步: 运行 python main.py 启动RAG系统
echo.
pause
