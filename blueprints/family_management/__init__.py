"""
家庭管理模块
用于管理家庭成员、家庭关系、权限等
"""

from flask import Blueprint

# 创建蓝图
family_management_bp = Blueprint(
    'family_management',
    __name__,
    url_prefix='/family',
    template_folder='templates',  # 模板文件将在全局templates目录中
    static_folder='static'
)

# 导入路由
from blueprints.family_management import routes
