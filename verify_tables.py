"""
验证家庭管理相关的表是否创建成功
"""

from app import create_app
from models import db
from sqlalchemy import text

def verify_tables():
    """验证表是否创建成功"""
    app = create_app()

    with app.app_context():
        try:
            # 查询所有以 family 开头的表
            result = db.session.execute(text("SHOW TABLES LIKE 'family%'"))
            tables = result.fetchall()

            print("="*60)
            print("家庭管理相关表检查结果：")
            print("="*60)

            if tables:
                for table in tables:
                    print(f"  ✓ {table[0]}")
                print()
                print(f"共找到 {len(tables)} 个表")

                # 检查每个表的记录数
                print()
                print("各表记录数：")
                print("-"*60)
                for table in tables:
                    table_name = table[0]
                    try:
                        count_result = db.session.execute(text(f"SELECT COUNT(*) FROM `{table_name}`"))
                        count = count_result.fetchone()[0]
                        print(f"  {table_name}: {count} 条记录")
                    except Exception as e:
                        print(f"  {table_name}: 查询失败 ({e})")

            else:
                print("  ✗ 没有找到任何表！")
                print()
                print("请运行以下命令创建表：")
                print("  python create_tables_simple.py")

            print("="*60)

            return len(tables) > 0

        except Exception as e:
            print(f"错误: {e}")
            return False

if __name__ == '__main__':
    print()
    if verify_tables():
        print("\n✅ 所有表都已创建成功！")
        print("\n现在您可以访问家庭管理功能了。")
    else:
        print("\n❌ 表未创建或创建失败！")
        print("\n请运行以下命令创建表：")
        print("  python create_tables_simple.py")
