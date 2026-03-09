"""
健康分析与计划生成蓝图
"""

from flask import Blueprint

health_analysis_bp = Blueprint('health_analysis', __name__,
                              url_prefix='/health_analysis',
                              template_folder='templates',
                              static_folder='static')

from . import routes
