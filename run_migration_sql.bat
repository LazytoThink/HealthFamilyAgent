@echo off
chcp 65001 >nul
echo ========================================
echo 数据库扩展迁移 - SQL 脚本执行
echo ========================================
echo.

REM 检查 MySQL 是否可用
where mysql >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo 错误: 未找到 MySQL 命令行工具！
    echo.
    echo 请先确保：
    echo 1. MySQL 已安装
    echo 2. MySQL 的 bin 目录已添加到 PATH 环境变量
    echo    例如: C:\Program Files\MySQL\MySQL Server 8.0\bin
    echo.
    pause
    exit /b 1
)

echo 将使用 SQL 脚本执行迁移...
echo.

REM 提示输入数据库密码
set /p MYSQL_PASSWORD="请输入 MySQL root 密码: "

echo.
echo 正在执行迁移，请稍候...
echo.

REM 执行 SQL 脚本
mysql -u root -p%MYSQL_PASSWORD% healthoney < database_extension.sql

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo ✅ 迁移成功完成！
    echo ========================================
    echo.
    echo 你可以运行验证命令：
    echo   mysql -u root -p%MYSQL_PASSWORD% healthoney
    echo   SHOW TABLES LIKE 'menstrual_cycles';
    echo   DESCRIBE health_data_daily;
    echo   DESCRIBE user_profile;
) else (
    echo.
    echo ========================================
    echo ❌ 迁移失败！
    echo ========================================
    echo.
    echo 可能的原因：
    echo 1. 密码错误
    echo 2. MySQL 服务未启动
    echo 3. 数据库 healthoney 不存在
    echo.
    echo 请检查错误信息并重试。
)

pause
