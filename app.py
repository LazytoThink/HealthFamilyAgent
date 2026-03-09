"""
家庭健康管理系统 - Flask应用主入口
"""

from flask import Flask, render_template
from flask_mail import Mail
from flask_migrate import Migrate

# 导入原有蓝图
from blueprints.data_board_personal_center import data_board_bp
from blueprints.nutrition_storage_login import nutrition_storage_login_bp, nutrition_storage_bp
from blueprints.health_report_weight_prediction import health_report_bp
from blueprints.generate_plan import generate_plan_bp

# 导入新的家庭管理蓝图
from blueprints.family_management import family_management_bp
from blueprints.family_history import family_history_bp
from blueprints.menstrual_cycle import menstrual_cycle_bp

# 导入健康分析蓝图
from blueprints.health_analysis import health_analysis_bp

# 导入健康目标追踪蓝图
from blueprints.health_goals import health_goals_bp

# 导入数据库和模型
from database import db  # 导入db对象（从database.py导入，保持向后兼容）
import models  # 导入所有模型（确保所有表都被注册）

mail2 = Mail()


def create_app():
    app = Flask(__name__)
    app.secret_key = '12345678'  # 替换为你的随机字符串
    
    # ==================== 数据库配置 ====================
    # mysql+pymysql://(用户名):(密码)@localhost/healthoney?charset=utf8mb4
    # 添加 charset=utf8mb4 以支持中文
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:123456@localhost/healthoney?charset=utf8mb4'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # ==================== FastGpt API配置 ====================
    app.config['FASTGPT_API_URL'] = "http://localhost:3000/api/v1/chat/completions"
    app.config['FASTGPT_API_KEY'] = 'fastgpt-tAN5X7i0KxjTGGkWFsWiNHMXYfu6ZA3O5vYWZUbXF1mvkaR3ZxcMdDUAVjyQT5h'  # 替换为你的api密钥

    # ==================== OpenRouter API配置（用于AI健康分析） ====================
    # 这里配置你的OpenRouter API密钥，用于AI健康分析
    # OpenRouter支持多种模型：deepseek/deepseek-chat, google/gemini-2.0-flash-exp 等
    app.config['OPENROUTER_API_KEY'] = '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'  # 请在此处填入你的OpenRouter API密钥
    
    # 使用的模型（可选，默认为 deepseek/deepseek-chat）
    # 可选模型：
    # - deepseek/deepseek-chat (推荐，性价比高)
    # - deepseek/deepseek-coder
    # - google/gemini-2.0-flash-exp (速度快)
    # - google/gemini-pro
    # - anthropic/claude-3-haiku
    app.config['OPENROUTER_MODEL'] = 'deepseek/deepseek-chat'
    
    # API基础URL（默认OpenRouter）
    app.config['OPENROUTER_BASE_URL'] = 'https://openrouter.ai/api/v1'

    # ==================== 邮件服务器配置 ====================
    app.config['MAIL_SERVER'] = 'smtp.qq.com'
    app.config['MAIL_PORT'] = 465
    app.config['MAIL_USE_SSL'] = True
    app.config['MAIL_USERNAME'] = 'xxx@qq.com'  # 替换为你的邮箱
    app.config['MAIL_PASSWORD'] = 'xxx'  # 替换为你的授权码
    app.config['MAIL_DEFAULT_SENDER'] = 'xxx@qq.com'  # 默认发件人

    # 初始化数据库
    db.init_app(app)

    # 初始化 Flask-Mail
    mail2.init_app(app)

    # ==================== 注册蓝图 ====================
    # 原有蓝图
    app.register_blueprint(data_board_bp, name='data_board_personal_center')
    app.register_blueprint(nutrition_storage_login_bp, name='nutrition_storage_login')
    app.register_blueprint(nutrition_storage_bp, name='nutrition_storage')
    app.register_blueprint(health_report_bp, name='health_report_weight_prediction')
    app.register_blueprint(generate_plan_bp, name='generate_plan')

    # 新增家庭管理蓝图
    app.register_blueprint(family_management_bp, name='family_management')
    app.register_blueprint(family_history_bp, name='family_history')
    app.register_blueprint(menstrual_cycle_bp, name='menstrual_cycle')

    # 健康分析与计划生成蓝图
    app.register_blueprint(health_analysis_bp, name='health_analysis')

    # 健康目标追踪蓝图
    app.register_blueprint(health_goals_bp, name='health_goals')

    # 初始化数据库迁移
    migrate = Migrate(app, db)

    return app


# 启动应用
if __name__ == '__main__':
    app = create_app()
    # 开发环境配置
    app.run(host='0.0.0.0', port=5000, debug=True)


# ==================== 使用说明 ====================
"""
系统启动后，访问以下URL：

1. 家庭管理功能：
   - 家庭列表: http://localhost:5000/family/
   - 创建家庭: http://localhost:5000/family/create
   - 成员管理: http://localhost:5000/family/<family_id>
   - 健康看板: http://localhost:5000/family/<family_id>/dashboard
   - 健康分析: http://localhost:5000/family/<family_id>/analysis

2. 原有功能（保持不变）：
   - 数据看板: /data_board
   - 计划生成: /generate_plan
   - 健康报告: /health_report
   - 营养库: /nutrition_storage
   - 个人中心: /personal_center
   - 体重预测: /weight_prediction
   - 登录/注册: /login

==================== 重要配置步骤 ====================

1. 安装依赖：
   pip install flask flask-sqlalchemy flask-migrate pymysql openai

2. 配置OpenRouter API密钥：
   在 app.py 中修改：
   app.config['OPENROUTER_API_KEY'] = '你的OpenRouter_API密钥'
   
   获取密钥：https://openrouter.ai/keys

3. （可选）选择模型：
   在 app.py 中修改：
   app.config['OPENROUTER_MODEL'] = 'deepseek/deepseek-chat'
   
   推荐模型：
   - deepseek/deepseek-chat (性价比高，适合分析)
   - google/gemini-2.0-flash-exp (速度快)
   - anthropic/claude-3-haiku (质量好)

4. 执行数据库迁移：
   mysql -u root -p healthoney < family_health_migration.sql

5. 启动应用：
   python app.py

==================== 功能说明 ====================

新增功能：
✅ 家庭成员管理（创建家庭、添加成员、设置关系和权限）
✅ 健康数据看板（可视化展示心率、步数、睡眠、血压等）
✅ AI健康分析（利用OpenRouter AI模型生成智能分析报告）
✅ 模拟健康数据生成器（快速生成演示数据）
✅ 家族病史记录
✅ 遗传风险评估（预留接口）
✅ 家庭关怀提醒（预留接口）

==================== 数据模型说明 ====================

新增表：
- families: 家庭信息表
- family_members: 家庭成员关系表
- health_data_daily: 每日健康数据表
- family_medical_history: 家族病史表
- genetic_risk_records: 遗传风险记录表
- family_health_analysis: 家庭健康分析报告表
- family_care_alerts: 家庭关怀提醒表

==================== API接口说明 ====================

新增API接口：
- GET /family/api/health_data: 获取健康数据（用于图表）
- POST /family/<family_id>/analysis/generate: 生成健康分析报告

==================== 开发建议 ====================

1. 生成模拟数据用于测试：
   在Python交互环境或脚本中执行：
   ```python
   from app import create_app
   from mock_health_data import generate_mock_data
   
   app = create_app()
   with app.app_context():
       generate_mock_data(family_id=1, days=7)  # 为家庭1生成7天的模拟数据
   ```

2. 测试AI分析功能：
   确保已配置有效的OpenRouter API密钥，然后点击"生成新分析"按钮

3. 数据存储策略：
   - 建议定期清理旧数据（如保留最近3年的数据）
   - 可以使用MySQL的分区表功能优化查询性能
   - 考虑使用Redis缓存热点数据

4. 性能优化：
   - 使用Celery实现异步任务（如生成分析报告）
   - 使用CDN加速静态资源加载
   - 使用Nginx反向代理和负载均衡

==================== OpenRouter 使用说明 ====================

OpenRouter 是一个AI模型聚合平台，支持多种模型：
- DeepSeek (国产大模型，性价比高)
- Google Gemini (谷歌最新模型)
- Anthropic Claude (高质量对话模型)
- OpenAI GPT (如果需要)

优势：
- 一个API密钥访问多个模型
- 按需付费，价格透明
- 支持流式输出
- 兼容OpenAI API格式

获取API密钥：
1. 访问 https://openrouter.ai/
2. 注册账号
3. 在 https://openrouter.ai/keys 获取API密钥
4. 复制密钥到 app.py 的 OPENROUTER_API_KEY 配置项
"""
