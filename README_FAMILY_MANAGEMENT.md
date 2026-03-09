# 家庭健康管理系统 - 新功能集成指南

## 📋 概述

本文档说明如何将新开发的"家庭健康管理"功能集成到现有的Healthoney项目中。

**重要说明**：本项目使用 **OpenRouter** API（支持 DeepSeek、Gemini、Claude 等多种模型），而不是 OpenAI API。

---

## 🆕 新增功能

### 1. 家庭成员管理
- ✅ 创建家庭并生成邀请码
- ✅ 添加家庭成员并设置关系（父子、母女、兄弟等）
- ✅ 权限管理（管理员、查看全部、仅自己）
- ✅ 移除成员

### 2. 健康数据看板
- ✅ 可视化展示心率、步数、睡眠、血压趋势
- ✅ 关键指标卡片（平均值展示）
- ✅ 详细数据表格
- ✅ 支持自定义时间范围（7天、14天、30天）

### 3. AI健康分析（使用 OpenRouter）
- ✅ 集成 OpenRouter API 进行智能分析
- ✅ 支持多种模型（DeepSeek、Gemini、Claude 等）
- ✅ 生成家庭健康报告
- ✅ 个人健康状况评估
- ✅ 健康建议和关怀提醒

### 4. 模拟健康数据生成器
- ✅ 自动生成逼真的健康数据（心率、步数、血压、睡眠等）
- ✅ 基于年龄、性别等因素生成合理数据
- ✅ 支持批量生成多天数据

---

## 📁 文件结构

### 新增文件列表

```
healthoney/
├── family_health_migration.sql        # 数据库扩展SQL
├── openai_agent.py                    # OpenRouter Agent分析模块
├── mock_health_data.py                # 模拟健康数据生成器
├── requirements.txt                   # Python依赖包（更新）
├── app.py                             # Flask应用主入口（更新）
├── models.py                          # 数据模型（更新）
├── OPENROUTER_GUIDE.md                # OpenRouter配置指南（新增）
│
├── blueprints/
│   └── family_management/             # 🆕 家庭管理模块
│       ├── __init__.py
│       └── routes.py
│
├── templates/
│   ├── family/                        # 🆕 家庭管理页面
│   │   ├── family_list.html
│   │   ├── family_members.html
│   │   ├── add_member.html
│   │   ├── create_family.html
│   │   └── health_analysis.html
│   └── family_dashboard/              # 🆕 家庭健康看板
│       └── dashboard.html
```

---

## 🚀 集成步骤

### 第一步：复制文件到本地项目

将以下文件/文件夹复制到你本地的healthoney项目中：

1. **根目录文件**：
   - `family_health_migration.sql`
   - `openai_agent.py`
   - `mock_health_data.py`
   - `requirements.txt`
   - `app.py`（覆盖原有文件）
   - `models.py`（覆盖原有文件）
   - `OPENROUTER_GUIDE.md`（新增配置指南）

2. **蓝图文件夹**：
   - 复制整个 `blueprints/family_management/` 文件夹到你的 `blueprints/` 目录

3. **模板文件夹**：
   - 复制 `templates/family/` 文件夹到你的 `templates/` 目录
   - 复制 `templates/family_dashboard/` 文件夹到你的 `templates/` 目录

### 第二步：安装依赖

打开终端，进入你的healthoney项目目录，执行：

```bash
pip install -r requirements.txt
```

**注意**：如果原有的requirements.txt中有其他依赖，请合并到新的requirements.txt中。

### 第三步：配置数据库

1. 确保MySQL服务已启动
2. 执行数据库迁移SQL：

```bash
mysql -u root -p healthoney < family_health_migration.sql
```

**验证**：执行以下命令查看新增的表：

```sql
USE healthoney;
SHOW TABLES LIKE '%family%' OR SHOW TABLES LIKE '%health_data_daily%';
```

应该看到以下表：
- `families`
- `family_members`
- `health_data_daily`
- `family_medical_history`
- `genetic_risk_records`
- `family_health_analysis`
- `family_care_alerts`

### 第四步：配置 OpenRouter API 密钥

**重要**：本项目使用 OpenRouter API，而不是 OpenAI API。

#### 方法1：直接配置（简单方式）

编辑 `app.py` 文件，找到以下配置项：

```python
# ==================== OpenRouter API配置 ====================
app.config['OPENROUTER_API_KEY'] = ''  # 请在此处填入你的OpenRouter API密钥
app.config['OPENROUTER_MODEL'] = 'deepseek/deepseek-chat'  # 使用的模型
app.config['OPENROUTER_BASE_URL'] = 'https://openrouter.ai/api/v1'  # API地址
```

填入你的 OpenRouter API 密钥：

```python
app.config['OPENROUTER_API_KEY'] = 'sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'
```

#### 方法2：使用环境变量（推荐方式）

1. 创建 `.env` 文件：

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENROUTER_MODEL=deepseek/deepseek-chat
```

2. 修改 `app.py`：

```python
import os
from dotenv import load_dotenv

load_dotenv()  # 加载环境变量

# 在 create_app() 函数中：
app.config['OPENROUTER_API_KEY'] = os.getenv('OPENROUTER_API_KEY', '')
app.config['OPENROUTER_MODEL'] = os.getenv('OPENROUTER_MODEL', 'deepseek/deepseek-chat')
```

3. 安装依赖：

```bash
pip install python-dotenv
```

#### 获取 OpenRouter API 密钥

1. 访问 [OpenRouter官网](https://openrouter.ai/)
2. 注册/登录账号
3. 访问 [API密钥页面](https://openrouter.ai/keys)
4. 点击 "Create New Key" 创建新密钥
5. 复制密钥

**详细配置指南**：请查看 `OPENROUTER_GUIDE.md` 文件。

### 第五步：选择模型（可选）

OpenRouter 支持多种模型，根据需求选择：

| 模型名称 | 说明 | 推荐度 |
|---------|------|--------|
| `deepseek/deepseek-chat` | DeepSeek国产大模型 | ⭐⭐⭐⭐⭐ |
| `google/gemini-2.0-flash-exp` | Google最新模型 | ⭐⭐⭐⭐⭐ |
| `google/gemini-pro` | Google标准模型 | ⭐⭐⭐⭐ |
| `anthropic/claude-3-haiku` | Anthropic轻量模型 | ⭐⭐⭐⭐ |

在 `app.py` 中修改：

```python
app.config['OPENROUTER_MODEL'] = 'google/gemini-2.0-flash-exp'
```

### 第六步：启动应用

```bash
python app.py
```

应用将在 `http://localhost:5000` 启动。

### 第七步：生成模拟数据（可选但推荐）

为了快速看到效果，建议先生成一些模拟健康数据。

**方法1：使用Python交互环境**

```python
# 在终端执行：
python

# 进入Python交互环境后：
from app import create_app
from mock_health_data import generate_mock_data

app = create_app()
with app.app_context():
    # 为家庭1生成7天的模拟数据
    generate_mock_data(family_id=1, days=7)
    print("模拟数据生成成功！")
```

**方法2：创建脚本文件**

创建 `generate_test_data.py` 文件：

```python
from app import create_app
from mock_health_data import generate_mock_data

app = create_app()
with app.app_context():
    generate_mock_data(family_id=1, days=7)
    print("模拟数据生成成功！")
```

然后执行：

```bash
python generate_test_data.py
```

---

## 🌐 访问新功能

启动应用后，访问以下URL：

### 1. 家庭管理
- **家庭列表**: http://localhost:5000/family/
- **创建家庭**: http://localhost:5000/family/create
- **查看成员**: http://localhost:5000/family/1  （假设家庭ID为1）
- **添加成员**: http://localhost:5000/family/1/add

### 2. 健康看板
- **健康数据看板**: http://localhost:5000/family/1/dashboard

### 3. AI分析（使用 OpenRouter）
- **健康分析报告**: http://localhost:5000/family/1/analysis

### 4. API接口
- **获取健康数据**: http://localhost:5000/family/api/health_data?family_id=1&days=7

---

## 📊 数据库表说明

### families（家庭表）
- 存储家庭基本信息
- 包含邀请码、创建者、最大成员数等

### family_members（家庭成员表）
- 存储家庭成员关系
- 包含角色、权限、加入时间等

### health_data_daily（每日健康数据表）
- 存储每日健康数据
- 包含心率、步数、睡眠、血压等

### family_medical_history（家族病史表）
- 存储家族疾病史
- 用于遗传风险分析

### genetic_risk_records（遗传风险记录表）
- 存储遗传风险评估结果

### family_health_analysis（家庭健康分析报告表）
- 存储OpenRouter AI生成的分析报告
- 包含JSON格式的详细分析

### family_care_alerts（家庭关怀提醒表）
- 存储关怀提醒信息
- 用于推送健康提醒

---

## 🔧 功能使用说明

### 创建家庭

1. 访问 http://localhost:5000/family/create
2. 填写家庭名称、描述、最大成员数
3. 点击"创建家庭"
4. 系统自动生成邀请码

### 添加家庭成员

1. 进入家庭成员列表页
2. 点击"添加成员"按钮
3. 输入用户名（必须是系统中已注册的用户）
4. 设置关系和权限
5. 点击"添加成员"

**注意**：只有管理员可以添加成员

### 查看健康看板

1. 进入家庭成员列表页
2. 点击"健康看板"按钮
3. 查看图表和数据

**权限说明**：
- 管理员和"查看全部"权限的成员可以看到所有成员数据
- "仅自己"权限的成员只能看到自己的数据

### 生成AI健康分析（使用 OpenRouter）

1. 进入家庭分析页面
2. 点击"生成新分析"按钮
3. 等待AI分析完成（约10-30秒）
4. 查看生成的报告

**前提条件**：
- 已配置有效的 OpenRouter API 密钥
- 家庭中有健康数据

---

## ⚠️ 常见问题

### 1. 数据库连接失败

**错误信息**：`Can't connect to MySQL server`

**解决方法**：
- 检查MySQL服务是否启动
- 检查 `app.py` 中的数据库配置是否正确
- 确认数据库 `healthoney` 是否已创建

### 2. 找不到模块

**错误信息**：`ModuleNotFoundError: No module named 'openai'`

**解决方法**：
```bash
pip install -r requirements.txt
```

### 3. OpenRouter API 配置问题

**错误信息**：`未配置OpenRouter API密钥`

**解决方法**：
- 查看 `OPENROUTER_GUIDE.md` 获取详细配置说明
- 在 `app.py` 中配置 `OPENROUTER_API_KEY`
- 确保API密钥有效

### 4. AI分析失败

**错误信息**：`OpenRouter API调用失败: ...`

**可能原因**：
- API密钥无效
- 账户余额不足
- 网络连接问题
- 模型名称错误

**解决方法**：
- 检查API密钥是否正确
- 访问 OpenRouter 查看账户余额
- 检查网络连接
- 确认模型名称正确

### 5. 模板文件找不到

**错误信息**：`TemplateNotFound: family/family_list.html`

**解决方法**：
- 确认 `templates/family/` 文件夹已正确复制
- 检查文件夹名称大小写是否正确

### 6. 蓝图未注册

**错误信息**：`404 Not Found`

**解决方法**：
- 确认 `blueprints/family_management/` 文件夹已正确复制
- 检查 `app.py` 中是否注册了蓝图

---

## 🎯 后续优化建议

### 1. 实现定时任务

使用Celery实现自动生成分析报告：

```python
from celery import Celery

app = Celery('tasks', broker='redis://localhost:6379')

@app.task
def generate_daily_analysis():
    # 每天凌晨自动生成分析报告
    pass
```

### 2. 实现真实设备数据对接

对接Apple Health、Google Fit等设备API。

### 3. 实现遗传风险算法

基于家族病史和健康数据，实现遗传风险预测算法。

### 4. 实现推送通知

集成邮件、短信、App内通知功能，推送关怀提醒。

### 5. 数据优化

- 使用Redis缓存热点数据
- 实现数据分区和归档策略
- 优化数据库查询性能

---

## 📞 技术支持

### 相关文档

- **OpenRouter配置指南**: `OPENROUTER_GUIDE.md`
- **文件清单**: `FILE_LIST.md`
- **代码注释**: 所有代码都有详细的中文注释

### 常用链接

- [OpenRouter 官网](https://openrouter.ai/)
- [OpenRouter 文档](https://openrouter.ai/docs)
- [Flask 官方文档](https://flask.palletsprojects.com/)
- [SQLAlchemy 文档](https://docs.sqlalchemy.org/)

---

## 📝 更新日志

### Version 2.0 (2025-03-05)
- ✅ 将 OpenAI API 改为 OpenRouter API
- ✅ 支持多种模型（DeepSeek、Gemini、Claude 等）
- ✅ 优化配置方式（支持环境变量）
- ✅ 新增 OpenRouter 配置指南

### Version 1.0 (2025-03-05)
- ✅ 实现家庭成员管理功能
- ✅ 实现健康数据看板
- ✅ 集成 AI Agent 进行健康分析
- ✅ 实现模拟健康数据生成器
- ✅ 创建家庭管理相关数据表

---

## 🔒 安全说明

### API 密钥安全

1. **不要将 API 密钥提交到版本控制**
2. **使用环境变量存储密钥**
3. **定期轮换密钥**

### 在 `.gitignore` 中添加：

```gitignore
.env
*.key
```

---

**祝使用愉快！** 🎉
