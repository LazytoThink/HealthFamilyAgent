"""
初始化数据库 - 创建新增的健康目标追踪表
运行此脚本以创建 health_goals 和 goal_progress 表
"""

from app import create_app
from database import db

# 创建应用实例
app = create_app()

with app.app_context():
    try:
        # 创建所有表（包括新增的表）
        db.create_all()

        # 验证表是否创建成功
        from sqlalchemy import inspect
        inspector = inspect(db.engine)

        tables = inspector.get_table_names()
        print("✅ 数据库表创建成功！")
        print(f"\n当前数据库中的表：")
        for table in sorted(tables):
            print(f"  - {table}")

        # 检查新增的表
        if 'health_goals' in tables:
            print("\n✅ health_goals 表已创建")
        else:
            print("\n❌ health_goals 表创建失败")

        if 'goal_progress' in tables:
            print("✅ goal_progress 表已创建")
        else:
            print("❌ goal_progress 表创建失败")

    except Exception as e:
        print(f"❌ 创建表时出错: {e}")
        import traceback
        traceback.print_exc()
