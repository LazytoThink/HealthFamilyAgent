"""
使用 SQLAlchemy 直接创建表（最简单的方法）
"""

from app import create_app
from models import db, Families, FamilyMembers, HealthDataDaily, FamilyMedicalHistory, GeneticRiskRecords, FamilyHealthAnalysis, FamilyCareAlerts

def create_tables():
    """使用 SQLAlchemy 创建所有表"""
    app = create_app()

    with app.app_context():
        try:
            print("正在创建表...")

            # 创建所有在 models.py 中定义的表
            db.create_all()

            print("\n✅ 表创建成功！")
            print("\n已创建的表：")

            # 列出所有表
            tables = [
                'families',
                'family_members',
                'health_data_daily',
                'family_medical_history',
                'genetic_risk_records',
                'family_health_analysis',
                'family_care_alerts'
            ]

            for table in tables:
                print(f"  ✓ {table}")

            print("\n现在您可以启动应用并访问家庭管理功能了。")
            return True

        except Exception as e:
            print(f"\n❌ 创建表失败: {e}")
            return False

if __name__ == '__main__':
    print("="*60)
    print("家庭健康管理系统 - 表创建工具（最简单版本）")
    print("使用 SQLAlchemy 自动创建表")
    print("="*60)
    print()

    if create_tables():
        print("\n🎉 完成！")
        print("\n下一步：")
        print("  1. 启动应用: python app.py")
        print("  2. 访问 http://localhost:5000/")
        print("  3. 登录后点击左侧导航栏的'家庭管理'")
        print("  4. 点击'创建家庭'开始使用")
    else:
        print("\n⚠️  创建失败，请检查错误信息")
