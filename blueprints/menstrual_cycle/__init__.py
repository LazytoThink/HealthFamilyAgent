"""
女性经期追踪模块
用于记录和预测女性生理周期
"""

from flask import Blueprint

# 创建蓝图
menstrual_cycle_bp = Blueprint(
    'menstrual_cycle',
    __name__,
    url_prefix='/menstrual_cycle',
    template_folder='templates',  # 模板文件在全局templates目录中
    static_folder='static'
)

# 导入路由
from blueprints.menstrual_cycle import routes

__all__ = ['menstrual_cycle_bp']
