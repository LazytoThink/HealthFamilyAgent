"""
检查健康分析报告数据格式
"""

import sys
import os
import json

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from database import db
from models import HealthAnalysisReport

def main():
    print("=" * 60)
    print("检查健康分析报告数据格式")
    print("=" * 60)
    print()

    # 创建应用上下文
    app = create_app()
    with app.app_context():
        # 获取最新的报告
        report = HealthAnalysisReport.query.order_by(
            HealthAnalysisReport.generated_at.desc()
        ).first()

        if not report:
            print("❌ 没有找到健康分析报告")
            return

        print(f"报告ID: {report.report_id}")
        print(f"用户ID: {report.user_id}")
        print(f"生成时间: {report.generated_at}")
        print(f"体型分类: {report.body_type}")
        print(f"人口类别: {report.population_category}")
        print(f"运动水平: {report.physical_activity_level}")
        print(f"每日消耗: {report.daily_calorie_expenditure}")
        print()

        # 检查 health_status 字段
        print("-" * 60)
        print("health_status 字段:")
        print("-" * 60)
        print(f"类型: {type(report.health_status)}")
        print(f"内容前200字符: {str(report.health_status)[:200]}")
        print()

        try:
            health_status = json.loads(report.health_status)
            print("✓ health_status 是有效的 JSON")
            print(f"  解析后的键: {list(health_status.keys())}")
            print(f"  overall_health_score: {health_status.get('overall_health_score')}")
            print(f"  health_status: {health_status.get('health_status')}")
            print(f"  main_concerns 数量: {len(health_status.get('main_concerns', []))}")
            print(f"  recommendations 数量: {len(health_status.get('recommendations', []))}")
        except json.JSONDecodeError as e:
            print(f"✗ health_status 不是有效的 JSON: {e}")
        print()

        # 检查 risk_factors 字段
        print("-" * 60)
        print("risk_factors 字段:")
        print("-" * 60)
        print(f"类型: {type(report.risk_factors)}")
        print(f"内容前200字符: {str(report.risk_factors)[:200] if report.risk_factors else 'NULL'}")
        print()

        if report.risk_factors:
            try:
                risk_factors = json.loads(report.risk_factors)
                print("✓ risk_factors 是有效的 JSON")
                print(f"  解析后的类型: {type(risk_factors)}")
                if isinstance(risk_factors, list):
                    print(f"  数量: {len(risk_factors)}")
                    if len(risk_factors) > 0:
                        print(f"  第一个元素: {risk_factors[0]}")
                else:
                    print(f"  键: {list(risk_factors.keys())}")
            except json.JSONDecodeError as e:
                print(f"✗ risk_factors 不是有效的 JSON: {e}")
        else:
            print("⚠ risk_factors 为空")
        print()

        # 检查 health_risks 字段
        print("-" * 60)
        print("health_risks 字段:")
        print("-" * 60)
        print(f"类型: {type(report.health_risks)}")
        print(f"内容前200字符: {str(report.health_risks)[:200]}")
        print()

        try:
            health_risks = json.loads(report.health_risks)
            print("✓ health_risks 是有效的 JSON")
            print(f"  解析后的键: {list(health_risks.keys())}")
            print(f"  diet_recommendations 存在: {'diet_recommendations' in health_risks}")
            print(f"  exercise_recommendations 存在: {'exercise_recommendations' in health_risks}")
            print(f"  monitoring_plan 存在: {'monitoring_plan' in health_risks}")
        except json.JSONDecodeError as e:
            print(f"✗ health_risks 不是有效的 JSON: {e}")
        print()

        print("=" * 60)
        print("检查完成")
        print("=" * 60)

if __name__ == '__main__':
    main()
