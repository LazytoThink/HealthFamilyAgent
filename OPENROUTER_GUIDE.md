# 🔧 OpenRouter 配置指南

## 📋 概述

本项目使用 **OpenRouter** API 进行AI健康分析，而不是 OpenAI API。OpenRouter 是一个AI模型聚合平台，支持多种模型（如 DeepSeek、Gemini、Claude 等），具有性价比高、灵活性强等优势。

---

## 🚀 快速配置

### 第一步：获取 OpenRouter API 密钥

1. 访问 [OpenRouter官网](https://openrouter.ai/)
2. 注册/登录账号
3. 访问 [API密钥页面](https://openrouter.ai/keys)
4. 点击 "Create New Key" 创建新密钥
5. 复制密钥（格式类似：`sk-or-v1-xxxxx...`）

### 第二步：配置 app.py

编辑 `app.py` 文件，找到以下配置项：

```python
# ==================== OpenRouter API配置 ====================
app.config['OPENROUTER_API_KEY'] = ''  # 请在此处填入你的OpenRouter API密钥
app.config['OPENROUTER_MODEL'] = 'deepseek/deepseek-chat'  # 使用的模型
app.config['OPENROUTER_BASE_URL'] = 'https://openrouter.ai/api/v1'  # API地址
```

将你的API密钥填入第一行：

```python
app.config['OPENROUTER_API_KEY'] = 'sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'  # 替换为你的密钥
```

### 第三步：选择模型（可选）

OpenRouter 支持多种模型，根据需求选择：

| 模型名称 | 说明 | 价格 | 推荐场景 |
|---------|------|------|----------|
| `deepseek/deepseek-chat` | DeepSeek国产大模型 | $0.27/M tokens | ✅ **推荐**，性价比高，适合健康分析 |
| `deepseek/deepseek-coder` | DeepSeek代码模型 | $0.17/M tokens | 代码生成场景 |
| `google/gemini-2.0-flash-exp` | Google最新模型 | 免费或低价 | ✅ **推荐**，速度快 |
| `google/gemini-pro` | Google标准模型 | $0.50/M tokens | 高质量对话 |
| `anthropic/claude-3-haiku` | Anthropic轻量模型 | $0.25/M tokens | 快速响应 |
| `openai/gpt-3.5-turbo` | OpenAI经典模型 | $0.50/M tokens | 兼容场景 |
| `openai/gpt-4-turbo` | OpenAI最新模型 | $10.00/M tokens | 高质量分析 |

**修改模型**：在 `app.py` 中修改：

```python
app.config['OPENROUTER_MODEL'] = 'google/gemini-2.0-flash-exp'  # 使用Google模型
```

---

## 💡 使用示例

### 示例1：使用 DeepSeek 模型（默认）

```python
# app.py 配置
app.config['OPENROUTER_API_KEY'] = 'sk-or-v1-xxxxxxxx'
app.config['OPENROUTER_MODEL'] = 'deepseek/deepseek-chat'
```

### 示例2：使用 Google Gemini 模型

```python
# app.py 配置
app.config['OPENROUTER_API_KEY'] = 'sk-or-v1-xxxxxxxx'
app.config['OPENROUTER_MODEL'] = 'google/gemini-2.0-flash-exp'
```

### 示例3：使用 Claude 模型

```python
# app.py 配置
app.config['OPENROUTER_API_KEY'] = 'sk-or-v1-xxxxxxxx'
app.config['OPENROUTER_MODEL'] = 'anthropic/claude-3-haiku'
```

---

## 🧪 测试配置

### 测试1：检查API密钥是否配置

在 Python 交互环境中执行：

```python
from app import create_app

app = create_app()
api_key = app.config.get('OPENROUTER_API_KEY')
print(f"API密钥: {api_key[:10]}...{api_key[-10:] if api_key else '未配置'}")
```

**预期输出**：
```
API密钥: sk-or-v1-xx...xxxxx
```

### 测试2：生成健康分析

1. 启动应用：`python app.py`
2. 访问：http://localhost:5000/family/1/analysis
3. 点击"生成新分析"按钮
4. 查看是否成功生成报告

### 测试3：手动调用Agent

创建 `test_agent.py`：

```python
from app import create_app
from openai_agent import analyze_family_health

app = create_app()

with app.app_context():
    try:
        result = analyze_family_health(family_id=1)
        print("✓ 分析成功！")
        print(f"整体评分: {result.get('overall_health_score')}")
        print(f"健康总结: {result.get('health_summary')}")
    except Exception as e:
        print(f"✗ 分析失败: {str(e)}")
```

执行：

```bash
python test_agent.py
```

---

## ⚠️ 常见问题

### 问题1：API密钥未配置

**错误信息**：`未配置OpenRouter API密钥`

**解决方法**：
```python
# 检查 app.py 中的配置
app.config['OPENROUTER_API_KEY'] = 'sk-or-v1-xxxxxxxx'  # 确保填入了密钥
```

### 问题2：API调用失败

**错误信息**：`OpenRouter API调用失败: ...`

**可能原因**：
1. API密钥无效
2. 账户余额不足
3. 网络连接问题
4. 模型名称错误

**解决方法**：
1. 检查API密钥是否正确复制
2. 访问 OpenRouter 查看账户余额
3. 检查网络连接
4. 确认模型名称正确（参考上面的模型列表）

### 问题3：JSON解析失败

**错误信息**：`JSON解析失败: ...`

**说明**：这是正常现象，系统会自动降级为文本模式。

**解决方法**：无需处理，系统会使用默认结构保存结果。

---

## 💰 费用说明

### OpenRouter 定价

OpenRouter 按实际使用的 tokens 计费，不同模型价格不同。

**估算**：
- 一次家庭健康分析约消耗 500-1000 tokens
- 使用 `deepseek/deepseek-chat` 模型，每次分析成本约 $0.0001-$0.0002
- 100次分析约 $0.01-$0.02

**查看费用**：
访问 [OpenRouter账单页面](https://openrouter.ai/billing)

---

## 🔒 安全建议

### 1. 不要硬编码API密钥

**不推荐**：
```python
app.config['OPENROUTER_API_KEY'] = 'sk-or-v1-xxxxxxxx'  # 硬编码
```

**推荐**：使用环境变量

```python
import os
app.config['OPENROUTER_API_KEY'] = os.getenv('OPENROUTER_API_KEY', '')
```

然后创建 `.env` 文件：

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxx
```

### 2. 不要提交到版本控制

在 `.gitignore` 中添加：

```gitignore
.env
```

### 3. 定期轮换密钥

建议每3-6个月更换一次API密钥。

---

## 📊 模型性能对比

| 模型 | 响应速度 | 分析质量 | 成本 | 推荐度 |
|------|---------|---------|------|--------|
| deepseek/deepseek-chat | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| google/gemini-2.0-flash-exp | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| google/gemini-pro | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| anthropic/claude-3-haiku | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

**综合推荐**：
- 日常使用：`deepseek/deepseek-chat`（性价比最高）
- 快速响应：`google/gemini-2.0-flash-exp`（速度快且免费）
- 高质量分析：`google/gemini-pro`（质量最好）

---

## 🎯 完整配置示例

### 使用环境变量（推荐）

**1. 创建 `.env` 文件**：

```env
# OpenRouter API配置
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENROUTER_MODEL=deepseek/deepseek-chat
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```

**2. 修改 `app.py`**：

```python
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

def create_app():
    app = Flask(__name__)
    app.secret_key = '12345678'
    
    # 数据库配置
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost/healthoney'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # OpenRouter API配置（从环境变量读取）
    app.config['OPENROUTER_API_KEY'] = os.getenv('OPENROUTER_API_KEY', '')
    app.config['OPENROUTER_MODEL'] = os.getenv('OPENROUTER_MODEL', 'deepseek/deepseek-chat')
    app.config['OPENROUTER_BASE_URL'] = os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
    
    # ... 其他配置
```

**3. 安装依赖**：

```bash
pip install python-dotenv
```

---

## 📚 相关资源

- [OpenRouter 官网](https://openrouter.ai/)
- [OpenRouter 文档](https://openrouter.ai/docs)
- [模型列表和价格](https://openrouter.ai/models)
- [API密钥管理](https://openrouter.ai/keys)
- [使用示例](https://openrouter.ai/usage)

---

## ✅ 配置检查清单

- [ ] 已注册 OpenRouter 账号
- [ ] 已获取 API 密钥
- [ ] 已在 `app.py` 中配置 `OPENROUTER_API_KEY`
- [ ] 已选择合适的模型（`OPENROUTER_MODEL`）
- [ ] 已安装 `openai` 库：`pip install openai`
- [ ] 已测试 API 调用成功
- [ ] 已配置环境变量（可选）

---

**祝使用愉快！** 🎉
