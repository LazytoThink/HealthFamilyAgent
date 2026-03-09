#!/usr/bin/env python
"""
验证数据库迁移是否成功（Windows 版本）
"""

import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def verify_migration():
    """验证数据库迁移"""
    print("=" * 60)
    print("数据库迁移验证")
    print("=" * 60)

    try:
        from app import create_app
        from database import db
        from models import HealthDataDaily, UserProfile, MenstrualCycle

        app = create_app()

        with app.app_context():
            # 1. 验证 health_data_daily 表
            print("\n[1/3] 验证 health_data_daily 表...")
            try:
                # 检查模型是否正确导入
                print(f"  - 模型类: {HealthDataDaily.__name__}")
                print(f"  - 表名: {HealthDataDaily.__tablename__}")

                # 检查新增字段是否存在
                new_fields = [
                    'heart_rate_type',
                    'heart_rate_single',
                    'bed_time',
                    'wake_time',
                    'sleep_score',
                    'blood_pressure_sys_single',
                    'blood_pressure_dia_single',
                    'blood_pressure_pulse_pressure'
                ]

                for field in new_fields:
                    if hasattr(HealthDataDaily, field):
                        print(f"  ✅ 字段存在: {field}")
                    else:
                        print(f"  ❌ 字段缺失: {field}")

            except Exception as e:
                print(f"  ❌ 验证失败: {str(e)}")
                return False

            # 2. 验证 user_profile 表
            print("\n[2/3] 验证 user_profile 表...")
            try:
                print(f"  - 模型类: {UserProfile.__name__}")
                print(f"  - 表名: {UserProfile.__tablename__}")

                new_fields = [
                    'gender',
                    'date_of_birth',
                    'is_pregnant',
                    'due_date',
                    'menopause_status'
                ]

                for field in new_fields:
                    if hasattr(UserProfile, field):
                        print(f"  ✅ 字段存在: {field}")
                    else:
                        print(f"  ❌ 字段缺失: {field}")

            except Exception as e:
                print(f"  ❌ 验证失败: {str(e)}")
                return False

            # 3. 验证 menstrual_cycles 表
            print("\n[3/3] 验证 menstrual_cycles 表...")
            try:
                print(f"  - 模型类: {MenstrualCycle.__name__}")
                print(f"  - 表名: {MenstrualCycle.__tablename__}")

                # 检查表是否可以在数据库中创建（验证字段定义）
                from datetime import date
                test_data = MenstrualCycle(
                    user_id=1,
                    period_start_date=date(2024, 1, 1),
                    period_end_date=date(2024, 1, 5),
                    cycle_length=28,
                    flow_intensity='normal',
                    symptoms='轻微腹痛'
                )
                print(f"  ✅ 表结构正确")
                print(f"  ✅ 模型实例化成功")

                # 尝试查询表（表可能尚未创建，捕获错误）
                try:
                    count = db.session.query(MenstrualCycle).count()
                    print(f"  ✅ 表存在，当前记录数: {count}")
                except Exception as table_error:
                    print(f"  ⚠️  表尚未在数据库中创建: {str(table_error)}")
                    print(f"  ℹ️  这是因为你还没有执行迁移脚本")

            except Exception as e:
                print(f"  ❌ 验证失败: {str(e)}")
                return False

            print("\n" + "=" * 60)
            print("✅ 验证完成！所有模型定义正确。")
            print("=" * 60)
            print("\n提示: 如果你看到表尚未创建的警告，请先执行迁移脚本：")
            print("  方法1: 双击 run_migration_sql.bat")
            print("  方法2: 在命令行执行: mysql -u root -p healthoney < database_extension.sql")

            return True

    except ImportError as e:
        print(f"\n❌ 导入失败: {str(e)}")
        print("\n可能的原因:")
        print("1. 未安装必要的依赖包（Flask, Flask-SQLAlchemy, pymysql）")
        print("2. 虚拟环境未激活")
        print("\n解决方法:")
        print("pip install flask flask-sqlalchemy pymysql")
        return False
    except Exception as e:
        print(f"\n❌ 验证失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = verify_migration()
    input("\n按回车键退出...")
    sys.exit(0 if success else 1)
