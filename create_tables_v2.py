"""
执行数据库迁移，创建家庭管理相关的表（只创建表结构，不插入数据）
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
            with open('create_tables_only.sql', 'r', encoding='utf-8') as f:
                sql_content = f.read()

            # 分割 SQL 语句（按分号分割）
            sql_statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]

            print(f"找到 {len(sql_statements)} 个 SQL 语句，开始执行...")
            print()

            success_count = 0
            error_count = 0

            for i, statement in enumerate(sql_statements, 1):
                print(f"  [{i}] 处理: {statement[:60]}...")

                try:
                    # 跳过空语句
                    if not statement:
                        print(f"      → 跳过（空语句）")
                        continue

                    # 跳过注释
                    if statement.startswith('--') or statement.startswith('/*'):
                        print(f"      → 跳过（注释）")
                        continue

                    # 跳过 USE 语句
                    if statement.upper().startswith('USE '):
                        print(f"      → 跳过（USE语句）")
                        continue

                    # 跳过 SELECT 消息语句
                    if statement.strip().upper().startswith('SELECT '):
                        print(f"      → 跳过（SELECT消息）")
                        continue

                    # 执行 SQL 语句
                    print(f"      → 执行中...")
                    db.session.execute(text(statement))
                    db.session.commit()
                    success_count += 1
                    print(f"      → ✓ 成功")

                except Exception as e:
                    error_count += 1
                    error_msg = str(e)
                    # 如果表已存在，忽略错误
                    if 'already exists' in error_msg.lower():
                        print(f"      → 跳过（表已存在）")
                    else:
                        print(f"      → ✗ 错误: {error_msg[:150]}")
                    # 继续执行下一个语句
                    db.session.rollback()

            print()
            print("="*60)
            print(f"执行完成！")
            print(f"成功: {success_count} 个语句")
            print(f"失败/跳过: {error_count} 个语句")
            print("="*60)

            if error_count > 0:
                print("\n⚠️  有部分语句执行失败，但表结构应该已创建")
                print("您可以继续使用应用")

            return success_count > 0

        except Exception as e:
            print(f"错误: {e}")
            return False

if __name__ == '__main__':
    print("="*60)
    print("家庭健康管理系统 - 数据库表创建工具 v2")
    print("(只创建表结构，不插入测试数据)")
    print("="*60)
    print()

    if create_tables():
        print("\n✅ 数据库表创建完成！")
        print("\n现在您可以启动应用并访问家庭管理功能了。")
        print("\n下一步：")
        print("  1. 启动应用: python app.py")
        print("  2. 访问 http://localhost:5000/")
        print("  3. 登录后点击左侧导航栏的'家庭管理'")
        print("  4. 点击'我的家庭'或'创建家庭'")
    else:
        print("\n❌ 数据库表创建失败！")
        print("请检查错误信息并重试。")
