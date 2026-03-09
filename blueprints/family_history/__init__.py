"""
家族病史管理模块
用于记录和管理家族遗传病史
"""

from flask import Blueprint

# 创建蓝图
family_history_bp = Blueprint(
    'family_history',
    __name__,
    url_prefix='/family_history',
    template_folder='templates',  # 模板文件在全局templates目录中
    static_folder='static'
)

# 导入路由
from blueprints.family_history import routes

__all__ = ['family_history_bp']
