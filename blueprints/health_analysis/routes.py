"""
健康分析与计划生成路由
核心功能：
1. 健康数据收集
2. 健康分析报告生成
3. 饮食计划生成
4. 运动计划生成
"""

from flask import render_template, request, session, redirect, url_for, flash, jsonify
from database import db
from models import User, UserProfile, PhysiologicalIndicators, FamilyMedicalHistory, HealthAnalysisReport
from datetime import datetime, date, timedelta
from .knowledge_base import (
    get_bmi_status, get_blood_sugar_status, get_blood_pressure_status,
    calculate_daily_calories, DIET_RECOMMENDATIONS, EXERCISE_PLANS
)
from .ai_service import HealthAIAnalyzer
import json

# 从__init__.py导入蓝图对象
from . import health_analysis_bp


# ==================== 页面路由 ====================

@health_analysis_bp.route('/')
def index():
    """健康分析首页"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    # 获取最新的健康分析报告
    latest_report = HealthAnalysisReport.query.filter_by(user_id=user_id)\
        .order_by(HealthAnalysisReport.generated_at.desc())\
        .first()

    return render_template('health_analysis/index.html',
                         user=user,
                         profile=profile,
                         latest_report=latest_report)


@health_analysis_bp.route('/analyze', methods=['GET', 'POST'])
def analyze():
    """健康分析页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    if request.method == 'POST':
        # 生成新的健康分析
        try:
            report_data = generate_health_analysis(user_id)
            flash('健康分析报告生成成功！', 'success')
            return redirect(url_for('health_analysis.view_report'))
        except Exception as e:
            flash(f'分析失败：{str(e)}', 'error')

    return render_template('health_analysis/analyze.html', user=user, profile=profile)


@health_analysis_bp.route('/diet_plan')
def diet_plan():
    """饮食计划页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    return render_template('health_analysis/diet_plan.html', user=user, profile=profile)


@health_analysis_bp.route('/exercise_plan')
def exercise_plan():
    """运动计划页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    return render_template('health_analysis/exercise_plan.html', user=user, profile=profile)


@health_analysis_bp.route('/report')
def view_report():
    """查看健康分析报告"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    # 获取最新的健康分析报告
    report = HealthAnalysisReport.query.filter_by(user_id=user_id)\
        .order_by(HealthAnalysisReport.generated_at.desc())\
        .first()

    if not report:
        flash('暂无健康分析报告，请先生成报告', 'info')
        return redirect(url_for('health_analysis.analyze'))

    return render_template('health_analysis/report.html',
                         user=user,
                         profile=profile,
                         report=report)


# ==================== API路由 ====================

@health_analysis_bp.route('/api/collect_data', methods=['POST'])
def api_collect_data():
    """收集用户健康数据"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data = request.get_json()

        # 收集健康指标数据
        # 这里可以扩展以收集更多数据
        health_data = {
            'height': data.get('height'),
            'weight': data.get('weight'),
            'blood_pressure_sys': data.get('blood_pressure_sys'),
            'blood_pressure_dia': data.get('blood_pressure_dia'),
            'blood_sugar': data.get('blood_sugar'),
            'heart_rate': data.get('heart_rate'),
            'sleep_hours': data.get('sleep_hours'),
            'steps': data.get('steps'),
            'dietary_habits': data.get('dietary_habits'),
            'exercise_habits': data.get('exercise_habits'),
            'smoking_status': data.get('smoking_status'),
            'alcohol_consumption': data.get('alcohol_consumption')
        }

        # 将数据保存到会话中
        session['health_analysis_data'] = health_data

        return jsonify({'success': True, 'message': '数据收集成功'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'数据收集失败: {str(e)}'}), 500


@health_analysis_bp.route('/api/generate_analysis', methods=['POST'])
def api_generate_analysis():
    """生成健康分析报告"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        # 收集数据
        user_data = collect_user_health_data(user_id)
        family_data = collect_family_health_data(user_id)

        # 调用AI进行分析
        analyzer = HealthAIAnalyzer()
        analysis_result = analyzer.analyze_health(user_data, family_data)

        if 'error' in analysis_result:
            return jsonify({'success': False, 'message': analysis_result['error']}), 500

        # 保存分析报告到数据库
        report = save_health_report(user_id, analysis_result)

        return jsonify({
            'success': True,
            'message': '健康分析报告生成成功',
            'report_id': report.report_id if report else None
        })

    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"生成健康分析失败，详细错误:\n{error_trace}")  # 打印到控制台
        return jsonify({
            'success': False,
            'message': f'分析失败: {str(e)}',
            'details': error_trace  # 返回详细错误信息
        }), 500


@health_analysis_bp.route('/api/generate_diet_plan', methods=['POST'])
def api_generate_diet_plan():
    """生成饮食计划"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data = request.get_json()
        preferences = data.get('preferences', {})

        # 收集用户数据
        user_data = collect_user_health_data(user_id)

        # 调用AI生成饮食计划
        analyzer = HealthAIAnalyzer()
        diet_plan = analyzer.generate_diet_plan(user_data, preferences)

        if 'error' in diet_plan:
            return jsonify({'success': False, 'message': diet_plan['error']}), 500

        return jsonify({
            'success': True,
            'message': '饮食计划生成成功',
            'plan': diet_plan
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'生成失败: {str(e)}'}), 500


@health_analysis_bp.route('/api/generate_exercise_plan', methods=['POST'])
def api_generate_exercise_plan():
    """生成运动计划"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data = request.get_json()
        fitness_level = data.get('fitness_level', 'beginner')

        # 收集用户数据
        user_data = collect_user_health_data(user_id)

        # 调用AI生成运动计划
        analyzer = HealthAIAnalyzer()
        exercise_plan = analyzer.generate_exercise_plan(user_data, fitness_level)

        if 'error' in exercise_plan:
            return jsonify({'success': False, 'message': exercise_plan['error']}), 500

        return jsonify({
            'success': True,
            'message': '运动计划生成成功',
            'plan': exercise_plan
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'生成失败: {str(e)}'}), 500


@health_analysis_bp.route('/api/health_summary')
def api_health_summary():
    """获取用户健康数据摘要"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        user_data = collect_user_health_data(user_id)
        return jsonify({'success': True, 'data': user_data})

    except Exception as e:
        return jsonify({'success': False, 'message': f'获取失败: {str(e)}'}), 500


@health_analysis_bp.route('/api/health_trend/<period>')
def api_health_trend(period):
    """获取健康趋势数据"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        # 根据周期确定天数
        period_days = {
            'week': 7,
            'month': 30,
            'year': 365
        }
        days = period_days.get(period, 7)

        # 查询历史数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        health_data = PhysiologicalIndicators.query.filter(
            PhysiologicalIndicators.user_id == user_id,
            PhysiologicalIndicators.measurement_date >= start_date
        ).order_by(PhysiologicalIndicators.measurement_date).all()

        # 格式化数据
        labels = []
        bp_sys_data = []
        bp_dia_data = []
        blood_sugar_data = []
        heart_rate_data = []
        sleep_data = []
        steps_data = []

        for data in health_data:
            labels.append(data.measurement_date.strftime('%m-%d'))
            if data.blood_pressure_sys:
                bp_sys_data.append(data.blood_pressure_sys)
            if data.blood_pressure_dia:
                bp_dia_data.append(data.blood_pressure_dia)
            if data.random_blood_glucose:
                blood_sugar_data.append(data.random_blood_glucose)
            if data.heart_rate:
                heart_rate_data.append(data.heart_rate)
            if data.sleep_hours:
                sleep_data.append(data.sleep_hours)
            if data.steps:
                steps_data.append(data.steps)

        return jsonify({
            'success': True,
            'data': {
                'labels': labels,
                'bp_sys': bp_sys_data,
                'bp_dia': bp_dia_data,
                'blood_sugar': blood_sugar_data,
                'heart_rate': heart_rate_data,
                'sleep': sleep_data,
                'steps': steps_data
            }
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'获取失败: {str(e)}'}), 500


@health_analysis_bp.route('/report_comparison')
def report_comparison():
    """健康报告对比页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    try:
        # 获取用户的所有健康分析报告
        reports = HealthAnalysisReport.query.filter_by(user_id=user_id)\
            .order_by(HealthAnalysisReport.created_at.desc())\
            .limit(20)\
            .all()

        return render_template('health_analysis/report_comparison.html', reports=reports)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return redirect(url_for('health_analysis.index'))


@health_analysis_bp.route('/api/report_detail/<int:report_id>')
def api_report_detail(report_id):
    """获取报告详情API"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        report = HealthAnalysisReport.query.filter_by(id=report_id, user_id=user_id).first()
        if not report:
            return jsonify({'success': False, 'message': '报告不存在'}), 404

        # 解析健康状态
        health_status = {}
        if report.health_status:
            try:
                health_status = json.loads(report.health_status) if isinstance(report.health_status, str) else report.health_status
            except:
                health_status = {}

        # 解析其他字段
        risk_factors = []
        if report.risk_factors:
            try:
                risk_factors = json.loads(report.risk_factors) if isinstance(report.risk_factors, str) else report.risk_factors
            except:
                risk_factors = []

        return jsonify({
            'success': True,
            'data': {
                'id': report.id,
                'report_id': report.report_id,
                'created_at': report.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'body_type': report.body_type,
                'overall_health_score': report.overall_health_score or 0,
                'health_status': health_status,
                'risk_factors': risk_factors
            }
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'获取失败: {str(e)}'}), 500


# ==================== 辅助函数 ====================

def collect_user_health_data(user_id):
    """收集用户健康数据"""
    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    # 计算年龄
    age = None
    if profile and profile.date_of_birth:
        today = date.today()
        age = today.year - profile.date_of_birth.year - (
            (today.month, today.day) < (profile.date_of_birth.month, profile.date_of_birth.day)
        )

    # 计算BMI
    bmi = None
    if profile and profile.height and profile.weight:
        height_m = profile.height / 100
        bmi = round(profile.weight / (height_m ** 2), 1)

    # 查询最近30天的健康数据
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)

    health_indicators = PhysiologicalIndicators.query.filter(
        PhysiologicalIndicators.user_id == user_id,
        PhysiologicalIndicators.measurement_date >= start_date,
        PhysiologicalIndicators.measurement_date <= end_date
    ).all()

    # 计算平均值
    avg_bp_sys = None
    avg_bp_dia = None
    avg_blood_sugar = None
    avg_heart_rate = None

    if health_indicators:
        bp_sys_values = [ind.blood_pressure_sys for ind in health_indicators if ind.blood_pressure_sys]
        bp_dia_values = [ind.blood_pressure_dia for ind in health_indicators if ind.blood_pressure_dia]
        blood_sugar_values = [ind.random_blood_glucose for ind in health_indicators if ind.random_blood_glucose]

        if bp_sys_values:
            avg_bp_sys = round(sum(bp_sys_values) / len(bp_sys_values), 1)
        if bp_dia_values:
            avg_bp_dia = round(sum(bp_dia_values) / len(bp_dia_values), 1)
        if blood_sugar_values:
            avg_blood_sugar = round(sum(blood_sugar_values) / len(blood_sugar_values), 1)

    # 判断健康状态
    bp_status = get_blood_pressure_status(avg_bp_sys, avg_bp_dia) if avg_bp_sys and avg_bp_dia else 'unknown'
    blood_sugar_status = get_blood_sugar_status(avg_blood_sugar) if avg_blood_sugar else 'unknown'

    # 构建用户数据
    user_data = {
        'username': user.username if user else '未知',
        'age': age,
        'gender': profile.gender if profile else 'unknown',
        'height': float(profile.height) if profile and profile.height else None,
        'weight': float(profile.weight) if profile and profile.weight else None,
        'bmi': bmi,
        'avg_bp_sys': avg_bp_sys,
        'avg_bp_dia': avg_bp_dia,
        'avg_blood_sugar': avg_blood_sugar,
        'avg_heart_rate': avg_heart_rate,
        'bp_status': bp_status,
        'blood_sugar_status': blood_sugar_status,
        'heart_rate_status': 'normal',  # 简化处理
        'smoking_status': profile.smoking_status if profile else 'unknown',
        'alcohol_consumption': profile.alcohol_consumption if profile else 'unknown',
        'exercise_preference': profile.exercise_preference if profile else 'unknown',
        'chronic_conditions': profile.chronic_conditions if profile else None,
        'allergies': profile.allergies if profile else None,
        'dietary_preference': profile.dietary_preference if profile else 'unknown',
        'activity_level': 'moderate'  # 默认值，可根据数据计算
    }

    return user_data


def collect_family_health_data(user_id):
    """收集家族健康数据"""
    # 查询家族病史
    family_histories = FamilyMedicalHistory.query.filter_by(user_id=user_id).all()

    family_data = []
    for history in family_histories:
        family_data.append({
            'relation': history.relation_to_user,
            'disease_name': history.disease_name,
            'disease_type': history.disease_type,
            'diagnosis_age': history.diagnosis_age,
            'is_genetic': history.is_genetic,
            'severity': history.severity,
            'current_status': history.current_status
        })

    return family_data


def generate_health_analysis(user_id):
    """生成完整的健康分析"""
    user_data = collect_user_health_data(user_id)
    family_data = collect_family_health_data(user_id)

    # 调用AI进行分析
    analyzer = HealthAIAnalyzer()
    analysis_result = analyzer.analyze_health(user_data, family_data)

    if 'error' in analysis_result:
        raise Exception(analysis_result['error'])

    # 保存分析报告
    save_health_report(user_id, analysis_result)

    return analysis_result


def save_health_report(user_id, analysis_result):
    """保存健康分析报告到数据库"""
    try:
        print(f"[DEBUG] 开始保存健康报告，user_id={user_id}")
        print(f"[DEBUG] analysis_result keys: {analysis_result.keys() if isinstance(analysis_result, dict) else type(analysis_result)}")

        # 将JSON结果转换为字符串存储
        health_status = analysis_result.get('health_status', '良好')

        # 判断body_type
        bmi = analysis_result.get('bmi', 22)
        if bmi < 18.5:
            body_type = 'underweight'
        elif bmi < 24:
            body_type = 'normal'
        elif bmi < 28:
            body_type = 'overweight'
        else:
            body_type = 'obese'

        # 判断population_category
        age = analysis_result.get('age', 30)
        if age < 18:
            population_category = 'chiled'
        elif age < 60:
            population_category = 'adult'
        else:
            population_category = 'old'

        # 判断physical_activity_level
        activity_level = 'moderate'  # 默认值

        # 计算每日热量消耗
        weight = analysis_result.get('weight', 65)
        daily_calorie_expenditure = calculate_daily_calories(
            weight,
            analysis_result.get('height', 170),
            age,
            analysis_result.get('gender', 'male'),
            activity_level
        )

        # 构建健康状态描述
        health_status_text = json.dumps({
            'overall_health_score': analysis_result.get('overall_health_score'),
            'main_concerns': analysis_result.get('main_health_concerns', []),
            'recommendations': analysis_result.get('recommendations', [])
        }, ensure_ascii=False)

        # 构建风险因素
        risk_factors_text = json.dumps(analysis_result.get('risk_factors', []), ensure_ascii=False)

        # 构建健康风险
        health_risks_text = json.dumps({
            'diet_recommendations': analysis_result.get('diet_recommendations', {}),
            'exercise_recommendations': analysis_result.get('exercise_recommendations', {}),
            'monitoring_plan': analysis_result.get('monitoring_plan', {})
        }, ensure_ascii=False)

        print(f"[DEBUG] 创建报告对象...")

        # 创建或更新报告
        report = HealthAnalysisReport(
            user_id=user_id,
            body_type=body_type,
            population_category=population_category,
            physical_activity_level=activity_level,
            daily_calorie_expenditure=daily_calorie_expenditure,
            health_status=health_status_text,
            risk_factors=risk_factors_text,
            health_risks=health_risks_text,
            tags='[]',  # 默认空标签
            generated_at=datetime.now()
        )

        print(f"[DEBUG] 添加到会话...")
        db.session.add(report)

        print(f"[DEBUG] 提交到数据库...")
        db.session.commit()

        print(f"[DEBUG] 报告保存成功，report_id={report.report_id}")

        return report

    except Exception as e:
        print(f"[ERROR] 保存报告失败: {str(e)}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        raise e
