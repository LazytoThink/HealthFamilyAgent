from flask import Blueprint, render_template, request, session, redirect, url_for
from database import db
from models import HealthAnalysisReport, User
import random

health_report_bp = Blueprint('health_report_weight_prediction', __name__,
                            url_prefix='/')

@health_report_bp.route('/health_report')
def health_report():
    """健康分析报告"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    # 获取最新的健康分析报告
    report = HealthAnalysisReport.query.filter_by(user_id=user_id)\
                .order_by(HealthAnalysisReport.generated_at.desc())\
                .first()

    if not report:
        # 如果没有报告，显示示例数据
        report_data = {
            'overall_score': 85,
            'blood_sugar_status': '良好',
            'blood_pressure_status': '正常',
            'weight_status': '正常',
            'risk_level': '低风险',
            'recommendations': [
                '保持当前的健康饮食和运动习惯',
                '建议每天监测血糖水平',
                '继续保持良好的睡眠质量',
                '定期进行体检'
            ]
        }
    else:
        import json

        # 解析 health_status JSON
        try:
            health_status_data = json.loads(report.health_status) if report.health_status else {}
            recommendations = health_status_data.get('recommendations', [])
        except (json.JSONDecodeError, TypeError):
            recommendations = []

        # 解析 risk_factors JSON
        try:
            risk_factors = json.loads(report.risk_factors) if report.risk_factors else []
            risk_level = '有风险' if len(risk_factors) > 0 else '低风险'
        except (json.JSONDecodeError, TypeError):
            risk_level = '低风险'

        # 根据 body_type 判断体重状态
        weight_status_map = {
            'underweight': '偏瘦',
            'normal': '正常',
            'overweight': '超重',
            'obese': '肥胖'
        }

        report_data = {
            'overall_score': health_status_data.get('overall_health_score', 85),
            'blood_sugar_status': '正常',  # 可从其他字段获取
            'blood_pressure_status': '正常',  # 可从其他字段获取
            'weight_status': weight_status_map.get(report.body_type, '未知'),
            'risk_level': risk_level,
            'recommendations': recommendations if recommendations else ['暂无具体建议']
        }

    return render_template('health_report_weight_prediction/health_report.html',
                         report_data=report_data)

@health_report_bp.route('/weight_prediction')
def weight_prediction():
    """体重趋势预测"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    # 生成模拟数据（实际应从数据库查询）
    current_weight = 75.5
    historical_weights = []
    predicted_weights = []

    # 历史数据（过去6个月）
    for i in range(6):
        weight = current_weight + (5 - i) * random.uniform(-0.5, 0.5)
        historical_weights.append({
            'month': f'{6-i}月前',
            'weight': round(weight, 1)
        })

    # 预测数据（未来6个月）
    for i in range(6):
        weight = current_weight - i * random.uniform(0.2, 0.8)
        predicted_weights.append({
            'month': f'未来{i+1}个月',
            'weight': round(weight, 1)
        })

    return render_template('health_report_weight_prediction/weight_prediction.html',
                         historical_weights=historical_weights,
                         predicted_weights=predicted_weights,
                         current_weight=current_weight)
