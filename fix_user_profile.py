"""
修复 user_profile 表的主键自增问题
运行方式：python fix_user_profile.py
"""

from app import create_app
from database import db

def fix_user_profile_table():
    app = create_app()
    
    with app.app_context():
        try:
            # 执行 SQL 修复语句
            sql_statements = [
                "ALTER TABLE user_profile DROP PRIMARY KEY",
                "ALTER TABLE user_profile ADD PRIMARY KEY (user_profile_id)",
                "ALTER TABLE user_profile MODIFY user_profile_id INT AUTO_INCREMENT",
                "ALTER TABLE user_profile MODIFY updated_at TIMESTAMP NULL DEFAULT NULL"
            ]
            
            for sql in sql_statements:
                print(f"执行: {sql}")
                db.session.execute(db.text(sql))
            
            db.session.commit()
            print("\n✅ user_profile 表修复成功！")
            
            # 验证表结构
            print("\n表结构验证：")
            result = db.session.execute(db.text("DESCRIBE user_profile"))
            for row in result:
                print(f"  {row[0]:20} {row[1]:20} {row[2]:10} {row[3]:10} {row[4]:10}")
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ 修复失败: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    fix_user_profile_table()
