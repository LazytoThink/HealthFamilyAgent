# 📦 家庭健康管理系统 - 文件清单

## 🆕 新增文件列表

### 📄 根目录文件（需要复制）

| 文件名 | 大小 | 说明 |
|--------|------|------|
| `family_health_migration.sql` | 13KB | 数据库扩展SQL文件 |
| `openai_agent.py` | 15KB | OpenRouter Agent分析模块（支持多种模型） |
| `mock_health_data.py` | 14KB | 模拟健康数据生成器 |
| `requirements.txt` | 402B | Python依赖包（需要合并到原有） |
| `app.py` | 8.5KB | Flask应用主入口（**覆盖原有文件**，已集成OpenRouter） |
| `models.py` | 22KB | 数据模型定义（**覆盖原有文件**） |
| `README_FAMILY_MANAGEMENT.md` | 12KB | 详细集成指南（含OpenRouter配置） |
| `OPENROUTER_GUIDE.md` | 7KB | OpenRouter配置指南（新增） |

### 📁 蓝图文件夹（需要复制）

```
blueprints/family_management/
├── __init__.py    (403B)
└── routes.py      (19KB)
```

### 📁 模板文件夹（需要复制）

```
templates/family/
├── family_list.html        (3.5KB)
├── family_members.html     (8.2KB)
├── add_member.html         (4.5KB)
├── create_family.html      (4.2KB)
└── health_analysis.html    (9.8KB)

templates/family_dashboard/
└── dashboard.html          (13KB)
```

---

## 📋 文件复制步骤

### 1️⃣ 复制根目录文件

将以下文件复制到你本地healthoney项目的**根目录**：

- ✅ `family_health_migration.sql`
- ✅ `openai_agent.py`
- ✅ `mock_health_data.py`
- ✅ `requirements.txt`
- ✅ `OPENROUTER_GUIDE.md` (新增)
- ⚠️ `app.py` (覆盖)
- ⚠️ `models.py` (覆盖)
- ✅ `README_FAMILY_MANAGEMENT.md` (已更新)

### 2️⃣ 复制蓝图文件夹

复制整个 `blueprints/family_management/` 文件夹到你本地的 `blueprints/` 目录。

### 3️⃣ 复制模板文件夹

- 复制 `templates/family/` 文件夹到你本地的 `templates/` 目录
- 复制 `templates/family_dashboard/` 文件夹到你本地的 `templates/` 目录

---

## 🔧 配置步骤

### 第一步：安装依赖

```bash
pip install -r requirements.txt
```

### 第二步：执行数据库迁移

```bash
mysql -u root -p healthoney < family_health_migration.sql
```

### 第三步：配置 OpenRouter API 密钥

**重要**：本项目使用 OpenRouter API（支持 DeepSeek、Gemini、Claude 等多种模型）

编辑 `app.py`，找到以下配置：

```python
# ==================== OpenRouter API配置 ====================
app.config['OPENROUTER_API_KEY'] = ''  # 请在此处填入你的OpenRouter API密钥
app.config['OPENROUTER_MODEL'] = 'deepseek/deepseek-chat'  # 使用的模型
```

填入你的 OpenRouter API 密钥。

**获取密钥**：访问 https://openrouter.ai/keys

**详细配置**：查看 `OPENROUTER_GUIDE.md` 文件

**推荐模型**：
- `deepseek/deepseek-chat` (性价比高)
- `google/gemini-2.0-flash-exp` (速度快)

### 第四步：启动应用

```bash
python app.py
```

访问 http://localhost:5000

---

## 🧪 测试功能

### 生成模拟数据

创建 `generate_test_data.py` 文件：

```python
from app import create_app
from mock_health_data import generate_mock_data

app = create_app()
with app.app_context():
    generate_mock_data(family_id=1, days=7)
    print("模拟数据生成成功！")
```

执行：

```bash
python generate_test_data.py
```

---

## 📊 功能清单

| 功能 | 状态 | 路由 |
|------|------|------|
| 家庭列表 | ✅ | `/family/` |
| 创建家庭 | ✅ | `/family/create` |
| 查看成员 | ✅ | `/family/<family_id>` |
| 添加成员 | ✅ | `/family/<family_id>/add` |
| 移除成员 | ✅ | `/family/<family_id>/remove/<user_id>` |
| 健康看板 | ✅ | `/family/<family_id>/dashboard` |
| 健康分析 | ✅ | `/family/<family_id>/analysis` |
| 生成分析 | ✅ | `/family/<family_id>/analysis/generate` |
| 获取健康数据API | ✅ | `/family/api/health_data` |

---

## 🎯 核心特性

### 1. 家庭成员管理
- ✅ 多代家庭支持
- ✅ 灵活的关系设置（父子、母女、兄弟等）
- ✅ 精细的权限控制（管理员、查看全部、仅自己）
- ✅ 家庭邀请码系统

### 2. 健康数据看板
- ✅ 关键指标卡片（心率、步数、睡眠、血压）
- ✅ 可视化图表（使用Chart.js）
- ✅ 支持自定义时间范围
- ✅ 详细数据表格

### 3. AI健康分析
- ✅ 集成OpenAI GPT模型
- ✅ 智能分析家庭健康状况
- ✅ 生成个性化健康建议
- ✅ 自动生成关怀提醒

### 4. 模拟数据生成
- ✅ 逼真的健康数据生成
- ✅ 基于年龄、性别等因素
- ✅ 支持批量生成
- ✅ 详细的时间点数据

---

## 📝 注意事项

### ⚠️ 重要提醒

1. **备份原有文件**：
   在覆盖 `app.py` 和 `models.py` 之前，请先备份原有文件！

2. **OpenRouter API密钥**：
   本项目使用 OpenRouter API（支持 DeepSeek、Gemini、Claude 等多种模型）。
   如果没有OpenRouter API密钥，AI分析功能将不可用。可以暂时跳过此功能。
   获取密钥：https://openrouter.ai/keys

3. **数据库迁移**：
   确保在执行SQL之前数据库已正确创建。

4. **模板路径**：
   确保 `templates/` 目录下有 `family/` 和 `family_dashboard/` 文件夹。

5. **依赖安装**：
   如果原有 `requirements.txt` 中有其他依赖，请合并到新的 `requirements.txt` 中。

---

## 📞 问题排查

### 问题1：找不到模块
```bash
pip install -r requirements.txt
```

### 问题2：数据库连接失败
检查 `app.py` 中的数据库配置。

### 问题3：模板文件找不到
确认模板文件夹已正确复制。

### 问题4：AI分析失败
检查 OpenRouter API 密钥是否配置正确。
详细配置请查看 `OPENROUTER_GUIDE.md` 文件。

---

## 🎉 完成！

按照上述步骤完成配置后，你将拥有一个功能完整的家庭健康管理系统！

如有问题，请查看 `README_FAMILY_MANAGEMENT.md` 获取详细说明。
