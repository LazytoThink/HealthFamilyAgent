# 数据库表创建指南

## 📋 问题描述

访问"我的家庭"时出现错误：
```
Table 'healthoney.families' doesn't exist
```

这是因为家庭管理相关的数据库表还没有创建。

## ✅ 解决方案

### 方案一：使用 Python 脚本执行（推荐）

在您的项目根目录下运行：

```bash
python create_tables_simple.py
```

如果提示缺少依赖，先安装：

```bash
pip install -r requirements.txt
```

### 方案二：使用 MySQL 命令行

如果您有 MySQL 命令行工具，可以直接执行：

```bash
mysql -u root -p healthoney < family_health_migration.sql
```

输入密码后，脚本会自动创建所有需要的表。

### 方案三：使用数据库管理工具

1. 打开 phpMyAdmin 或 MySQL Workbench
2. 选择 `healthoney` 数据库
3. 点击"SQL"标签
4. 将 `family_health_migration.sql` 文件的内容复制粘贴进去
5. 点击"执行"

## 📊 将创建的表

执行 SQL 脚本后，将创建以下 7 个表：

1. **families** - 家庭信息表
2. **family_members** - 家庭成员关系表
3. **health_data_daily** - 每日健康数据表
4. **family_medical_history** - 家族病史表
5. **genetic_risk_records** - 遗传风险记录表
6. **family_health_analysis** - 家庭健康分析报告表
7. **family_care_alerts** - 家庭关怀提醒表

## 🔍 验证表是否创建成功

执行完 SQL 后，可以通过以下方式验证：

### 使用 MySQL 命令行：

```bash
mysql -u root -p healthoney -e "SHOW TABLES LIKE 'family%';"
```

### 使用 Python 脚本：

创建一个验证脚本 `verify_tables.py`：

```python
from app import create_app
from models import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    # 查询所有以 family 开头的表
    result = db.session.execute(text("SHOW TABLES LIKE 'family%'"))
    tables = result.fetchall()

    print("="*60)
    print("家庭管理相关表：")
    print("="*60)
    for table in tables:
        print(f"  ✓ {table[0]}")

    if not tables:
        print("  ✗ 没有找到任何表，请检查 SQL 执行结果")
    print("="*60)
```

运行验证脚本：

```bash
python verify_tables.py
```

## ⚠️ 常见问题

### 问题 1: 表已存在错误

如果看到类似以下的错误：
```
Table 'families' already exists
```

**解决方案**：这是正常的，说明表已经存在。可以忽略此错误，继续使用应用。

### 问题 2: 权限不足

如果看到权限错误：
```
Access denied for user 'root'@'localhost'
```

**解决方案**：检查 `app.py` 中的数据库配置：

```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:你的密码@localhost/healthoney'
```

确保用户名和密码正确。

### 问题 3: 数据库不存在

如果看到错误：
```
Unknown database 'healthoney'
```

**解决方案**：先创建数据库：

```bash
mysql -u root -p -e "CREATE DATABASE healthoney CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

## 🚀 执行完成后

表创建成功后，您可以：

1. 重新启动应用：`python app.py`
2. 访问首页：`http://localhost:5000/`
3. 点击左侧导航栏的"家庭管理"
4. 点击"我的家庭"
5. 点击"创建家庭"开始使用

## 📝 数据库配置检查

确保 `app.py` 中的数据库配置正确：

```python
# mysql+pymysql://(用户名):(密码)@localhost/healthoney
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost/healthoney'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
```

如果您的数据库密码不是 `123456`，请修改为您的实际密码。

## 🎯 快速执行步骤

1. 打开命令行终端
2. 进入项目目录：`cd D:\迅雷下载\HealthMate-AI-Powered-Diet-Planner--main\HealthMate-AI-Powered-Diet-Planner--main`
3. 执行创建表脚本：
   ```bash
   python create_tables_simple.py
   ```
4. 如果成功，会看到类似以下的输出：
   ```
   ============================================================
   执行完成！
   成功: 50 个语句
   失败/跳过: 0 个语句
   ============================================================

   ✅ 数据库迁移完成！
   ```
5. 重新启动应用：`python app.py`
6. 访问 `http://localhost:5000/` 并登录
7. 点击左侧导航栏的"家庭管理" → "我的家庭"

## ✨ 完成后

现在您可以：
- ✅ 创建家庭
- ✅ 添加家庭成员
- ✅ 查看健康看板
- ✅ 生成 AI 健康分析报告

如果还有任何问题，请查看错误日志或联系技术支持。
