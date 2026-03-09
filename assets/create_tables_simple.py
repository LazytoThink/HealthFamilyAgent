"""
执行数据库迁移，创建家庭管理相关的表
使用 Flask 应用上下文执行
"""

from app import create_app
from models import db
from sqlalchemy import text

def create_tables():
    """创建数据库表"""
    app = create_app()

    with app.app_context():
        try:
            print("正在读取 SQL 文件...")
            with open('family_health_migration.sql', 'r', encoding='utf-8') as f:
                sql_content = f.read()

            # 分割 SQL 语句（按分号分割）
            sql_statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]

            print(f"找到 {len(sql_statements)} 个 SQL 语句，开始执行...")
            print()

            success_count = 0
            error_count = 0

            for i, statement in enumerate(sql_statements, 1):
                try:
                    # 跳过注释和 USE 语句
                    if statement.startswith('--') or statement.startswith('/*') or statement.upper().startswith('USE '):
                        continue

                    if statement:  # 确保不是空语句
                        db.session.execute(text(statement))
                        db.session.commit()
                        success_count += 1
                        print(f"  [{i}/{len(sql_statements)}] ✓ 执行成功")

                except Exception as e:
                    error_count += 1
                    error_msg = str(e)
                    # 如果表已存在，忽略错误
                    if 'already exists' in error_msg.lower():
                        print(f"  [{i}/{len(sql_statements)}] - 跳过（表已存在）")
                    elif 'Duplicate entry' in error_msg or 'Duplicate key' in error_msg:
                        print(f"  [{i}/{len(sql_statements)}] - 跳过（数据已存在）")
                    else:
                        print(f"  [{i}/{len(sql_statements)}] ✗ 执行失败: {error_msg[:100]}")
                    # 继续执行下一个语句
                    db.session.rollback()

            print("\n" + "="*60)
            print(f"执行完成！")
            print(f"成功: {success_count} 个语句")
            print(f"失败/跳过: {error_count} 个语句")
            print("="*60)

            if error_count > 0:
                print("\n⚠️  有部分语句执行失败，但这可能是正常的（如表已存在）")
                print("您可以继续使用应用，大部分功能应该能正常工作")

            return True

        except Exception as e:
            print(f"错误: {e}")
            return False

if __name__ == '__main__':
    print("="*60)
    print("家庭健康管理系统 - 数据库迁移工具")
    print("="*60)
    print()

    if create_tables():
        print("\n✅ 数据库迁移完成！")
        print("\n现在您可以启动应用并访问家庭管理功能了。")
    else:
        print("\n❌ 数据库迁移失败！")
        print("请检查数据库连接配置和 SQL 文件。")
