@echo off
chcp 65001 >nul
echo ========================================
echo 数据库扩展迁移脚本
echo ========================================
echo.

REM 检查 Python 是否可用
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo 使用 Python 执行...
    python migrate_database_v2.py
    goto :end
)

REM 检查 python3 是否可用
where python3 >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo 使用 Python3 执行...
    python3 migrate_database_v2.py
    goto :end
)

echo 错误: 未找到 Python！
echo 请确保 Python 已安装并添加到 PATH 环境变量中。
echo.

:end
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo 迁移完成！
    echo ========================================
) else (
    echo.
    echo ========================================
    echo 迁移失败！
    echo ========================================
)

pause
