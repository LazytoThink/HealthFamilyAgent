"""
数据库配置
创建 SQLAlchemy 实例
"""

from flask_sqlalchemy import SQLAlchemy

# 创建 db 对象
db = SQLAlchemy()

# 导出 db 对象供其他模块使用
__all__ = ['db']
