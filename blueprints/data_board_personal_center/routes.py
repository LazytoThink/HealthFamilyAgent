from flask import Blueprint, render_template, request, session, redirect, url_for, flash, jsonify, send_file
from database import db
from models import User, UserProfile, PhysiologicalIndicators
from datetime import datetime, timedelta
import random
import csv
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

data_board_bp = Blueprint('data_board_personal_center', __name__,
                         url_prefix='/data_board')

@data_board_bp.route('/data_board')
def data_board():
    """数据看板首页 - 优化版本（综合健康指标）"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    # 获取用户档案
    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    # 计算BMI
    bmi = None
    bmi_status = '未计算'
    if profile and profile.height and profile.weight:
        height_m = profile.height / 100  # 转换为米
        bmi = round(profile.weight / (height_m ** 2), 1)

        if bmi < 18.5:
            bmi_status = '偏瘦'
        elif bmi < 24:
            bmi_status = '正常'
        elif bmi < 28:
            bmi_status = '超重'
        else:
            bmi_status = '肥胖'

    # 获取最近30天的健康数据
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)

    # 查询血糖数据
    blood_sugar_data = []
    dates_30 = []
    for i in range(30):
        date = start_date + timedelta(days=i)
        dates_30.append(date.strftime('%m-%d'))

        # 模拟血糖数据（空腹、餐后1小时、餐后2小时）
        fasting = random.uniform(4.5, 7.0)
        after_meal_1h = random.uniform(6.5, 10.0)
        after_meal_2h = random.uniform(5.5, 8.5)

        blood_sugar_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'fasting': round(fasting, 1),
            'after_meal_1h': round(after_meal_1h, 1),
            'after_meal_2h': round(after_meal_2h, 1)
        })

    # 查询血压数据（最近7天）
    blood_pressure_data = []
    dates_7 = []
    for i in range(7):
        date = end_date - timedelta(days=i)
        dates_7.append(date.strftime('%m-%d'))

        # 模拟血压数据
        systolic = random.randint(110, 140)
        diastolic = random.randint(70, 90)
        pulse_pressure = systolic - diastolic

        blood_pressure_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'systolic': systolic,
            'diastolic': diastolic,
            'pulse_pressure': pulse_pressure
        })
    blood_pressure_data = blood_pressure_data[::-1]

    # 查询心率数据（最近7天，每半小时一个数据点）
    heart_rate_data = []
    dates_7 = []
    for i in range(7):
        date = end_date - timedelta(days=i)
        dates_7.append(date.strftime('%m-%d'))

        # 生成当天的48个时间点（每半小时一个）
        for hour in range(0, 24):
            for minute in [0, 30]:
                time_str = f"{hour:02d}:{minute:02d}"

                # 模拟心率数据（考虑昼夜节律）
                # 夜间（23:00-6:00）：心率较低（55-65）
                # 早晨（6:00-9:00）：心率逐渐上升（65-80）
                # 白天（9:00-18:00）：正常心率（70-85）
                # 晚上（18:00-23:00）：心率逐渐下降（70-75）

                if 23 <= hour or hour < 6:
                    # 夜间
                    base_hr = random.randint(55, 65)
                elif 6 <= hour < 9:
                    # 早晨
                    base_hr = random.randint(65, 80)
                elif 9 <= hour < 18:
                    # 白天
                    base_hr = random.randint(70, 85)
                else:
                    # 晚上
                    base_hr = random.randint(70, 75)

                # 添加一些随机波动
                heart_rate = base_hr + random.randint(-5, 5)

                heart_rate_data.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'time': time_str,
                    'datetime': f"{date.strftime('%Y-%m-%d')} {time_str}",
                    'heart_rate': heart_rate
                })

    heart_rate_data = heart_rate_data[::-1]  # 按时间正序排列

    # 查询睡眠数据（最近7天）
    sleep_data = []
    for i in range(7):
        date = end_date - timedelta(days=i)

        # 模拟睡眠数据
        sleep_hours = round(random.uniform(5.5, 9.0), 1)
        sleep_quality_score = random.randint(70, 95)

        # 睡眠质量评级
        if sleep_quality_score >= 85:
            sleep_quality = '优秀'
        elif sleep_quality_score >= 70:
            sleep_quality = '良好'
        elif sleep_quality_score >= 60:
            sleep_quality = '一般'
        else:
            sleep_quality = '较差'

        sleep_data.append({
            'date': date.strftime('%Y-%m-%d'),
            'sleep_hours': sleep_hours,
            'sleep_score': sleep_quality_score,
            'sleep_quality': sleep_quality
        })
    sleep_data = sleep_data[::-1]

    # 查询步数数据（最近7天）
    steps_data = []
    for i in range(7):
        date = end_date - timedelta(days=i)
        steps = random.randint(3000, 10000)
        steps_data.append({
            'date': date.strftime('%m-%d'),
            'steps': steps
        })

    # 今日数据概览
    today_blood_sugar = blood_sugar_data[-1]['fasting']
    today_blood_pressure_sys = blood_pressure_data[-1]['systolic']
    today_blood_pressure_dia = blood_pressure_data[-1]['diastolic']
    today_heart_rate = heart_rate_data[-1]['heart_rate']
    today_sleep = sleep_data[-1]['sleep_hours']
    today_steps = steps_data[-1]['steps']

    # 判断健康状态
    # 血压状态
    if today_blood_pressure_sys < 120 and today_blood_pressure_dia < 80:
        bp_status = 'normal'
        bp_status_text = '正常'
    elif today_blood_pressure_sys < 140 and today_blood_pressure_dia < 90:
        bp_status = 'elevated'
        bp_status_text = '偏高'
    else:
        bp_status = 'high'
        bp_status_text = '高血压'

    # 心率状态
    if 60 <= today_heart_rate <= 100:
        hr_status = 'normal'
        hr_status_text = '正常'
    elif today_heart_rate < 60:
        hr_status = 'low'
        hr_status_text = '偏低'
    else:
        hr_status = 'high'
        hr_status_text = '偏高'

    # 睡眠状态
    if today_sleep >= 7 and today_sleep <= 9:
        sleep_status = 'good'
        sleep_status_text = '充足'
    elif today_sleep >= 6:
        sleep_status = 'fair'
        sleep_status_text = '一般'
    else:
        sleep_status = 'poor'
        sleep_status_text = '不足'

    return render_template('data_board_personal_center/data_board.html',
                         # 基本数据
                         user=user,
                         profile=profile,

                         # BMI
                         bmi=bmi,
                         bmi_status=bmi_status,

                         # 血糖数据
                         blood_sugar_data=blood_sugar_data,
                         dates_30=dates_30,

                         # 血压数据
                         blood_pressure_data=blood_pressure_data,
                         dates_7=dates_7,

                         # 心率数据
                         heart_rate_data=heart_rate_data,

                         # 睡眠数据
                         sleep_data=sleep_data,

                         # 步数数据
                         steps_data=steps_data[::-1],

                         # 今日数据
                         today_blood_sugar=today_blood_sugar,
                         today_blood_pressure_sys=today_blood_pressure_sys,
                         today_blood_pressure_dia=today_blood_pressure_dia,
                         today_heart_rate=today_heart_rate,
                         today_sleep=today_sleep,
                         today_steps=today_steps,

                         # 健康状态
                         bp_status=bp_status,
                         bp_status_text=bp_status_text,
                         hr_status=hr_status,
                         hr_status_text=hr_status_text,
                         sleep_status=sleep_status,
                         sleep_status_text=sleep_status_text)

@data_board_bp.route('/data_board_enhanced')
def data_board_enhanced():
    """增强版数据看板 - 带图表"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    # 获取用户档案
    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    # 计算BMI
    bmi = None
    bmi_status = '未计算'
    if profile and profile.height and profile.weight:
        height_m = profile.height / 100  # 转换为米
        bmi = round(profile.weight / (height_m ** 2), 1)

        if bmi < 18.5:
            bmi_status = '偏瘦'
        elif bmi < 24:
            bmi_status = '正常'
        elif bmi < 28:
            bmi_status = '超重'
        else:
            bmi_status = '肥胖'

    # 获取最近健康数据
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)

    # 查询最近7天的生理指标数据
    recent_data = PhysiologicalIndicators.query.filter(
        PhysiologicalIndicators.user_id == user_id,
        PhysiologicalIndicators.measurement_date >= start_date
    ).order_by(PhysiologicalIndicators.measurement_date.desc()).limit(10).all()

    # 今日数据
    today_data = PhysiologicalIndicators.query.filter(
        PhysiologicalIndicators.user_id == user_id,
        PhysiologicalIndicators.measurement_date >= end_date.replace(hour=0, minute=0, second=0)
    ).first()

    # 设置今日数据
    bp_sys = today_data.blood_pressure_sys if today_data else None
    bp_dia = today_data.blood_pressure_dia if today_data else None
    blood_sugar = today_data.random_blood_glucose if today_data else None
    heart_rate = today_data.heart_rate if today_data else None
    sleep_hours = today_data.sleep_hours if today_data else None
    steps = today_data.steps if today_data else None

    # 判断血压状态
    if bp_sys and bp_dia:
        if bp_sys < 120 and bp_dia < 80:
            bp_status = 'normal'
        elif bp_sys < 140 and bp_dia < 90:
            bp_status = 'elevated'
        else:
            bp_status = 'high'
    else:
        bp_status = 'normal'

    # 判断血糖状态
    if blood_sugar:
        if blood_sugar < 5.6:
            bs_status = 'normal'
        elif blood_sugar < 6.1:
            bs_status = 'impaired'
        else:
            bs_status = 'diabetic'
    else:
        bs_status = 'normal'

    return render_template('data_board_personal_center/data_board_enhanced.html',
                         # 基本数据
                         user=user,
                         profile=profile,

                         # BMI
                         bmi=bmi,
                         bmi_status=bmi_status,

                         # 今日数据
                         bp_sys=bp_sys,
                         bp_dia=bp_dia,
                         bp_status=bp_status,
                         blood_sugar=blood_sugar,
                         bs_status=bs_status,
                         heart_rate=heart_rate,
                         sleep_hours=sleep_hours,
                         steps=steps,

                         # 最近数据
                         recent_data=recent_data)

@data_board_bp.route('/user_profile', methods=['GET', 'POST'])
def user_profile():
    """用户档案"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    if request.method == 'POST':
        try:
            # 如果档案不存在，创建新档案
            if not profile:
                profile = UserProfile(user_id=user_id)
                db.session.add(profile)
                # 先刷新以获取数据库生成的ID
                db.session.flush()

            # 更新基本信息
            profile.gender = request.form.get('gender')

            # 获取并验证身高体重
            height_str = request.form.get('height')
            weight_str = request.form.get('weight')
            if height_str:
                profile.height = float(height_str)
            if weight_str:
                profile.weight = float(weight_str)

            # 获取出生日期
            date_of_birth_str = request.form.get('date_of_birth')
            if date_of_birth_str:
                profile.date_of_birth = datetime.strptime(date_of_birth_str, '%Y-%m-%d').date()

            # 更新医疗信息
            profile.medical_history = request.form.get('medical_history')
            profile.allergies = request.form.get('allergies')
            profile.medications = request.form.get('medications')
            profile.chronic_conditions = request.form.get('chronic_conditions')

            # 更新生活习惯
            profile.smoking_status = request.form.get('smoking_status')
            profile.alcohol_consumption = request.form.get('alcohol_consumption')
            profile.dietary_preference = request.form.get('dietary_preference')
            profile.exercise_preference = request.form.get('exercise_preference')

            # 计算BMI
            if profile.height and profile.weight:
                height_m = float(profile.height) / 100
                profile.bmi = round(float(profile.weight) / (height_m ** 2), 2)

            # 提交到数据库
            db.session.commit()
            flash('档案更新成功！', 'success')

        except ValueError as e:
            db.session.rollback()
            flash(f'数据格式错误：{str(e)}', 'error')
        except Exception as e:
            db.session.rollback()
            flash(f'保存失败：{str(e)}', 'error')
            print(f"用户档案保存错误: {e}")  # 调试输出

        return redirect(url_for('data_board_personal_center.user_profile'))

    return render_template('data_board_personal_center/user_profile.html',
                         user=user, profile=profile)

@data_board_bp.route('/change_password', methods=['GET', 'POST'])
def change_password():
    """修改密码"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        user = User.query.get(user_id)

        # 验证当前密码
        if not user or not user.check_password(current_password):
            flash('当前密码错误！', 'error')
        elif new_password != confirm_password:
            flash('两次输入的密码不一致！', 'error')
        elif len(new_password) < 6:
            flash('密码长度至少为6位！', 'error')
        else:
            user.set_password(new_password)
            db.session.commit()
            flash('密码修改成功！', 'success')
            return redirect(url_for('data_board_personal_center.data_board'))

    return render_template('data_board_personal_center/change_password.html')

@data_board_bp.route('/data_entry')
def data_entry():
    """健康数据录入页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    return render_template('data_board_personal_center/data_entry.html',
                         user=user,
                         profile=profile)

@data_board_bp.route('/data_history')
def data_history():
    """健康数据历史记录页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    # 获取查询参数
    data_type = request.args.get('type', 'all')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    # 默认查询最近30天
    if not start_date:
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

    start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    end_date = datetime.strptime(end_date, '%Y-%m-%d').date()

    # 查询健康数据（使用PhysiologicalIndicators表）
    query = PhysiologicalIndicators.query.filter(
        PhysiologicalIndicators.user_id == user_id,
        PhysiologicalIndicators.record_date >= start_date,
        PhysiologicalIndicators.record_date <= end_date
    )

    # 根据类型过滤
    if data_type == 'blood_pressure':
        query = query.filter(PhysiologicalIndicators.systolic_bp.isnot(None))
    elif data_type == 'heart_rate':
        query = query.filter(PhysiologicalIndicators.heart_rate.isnot(None))
    elif data_type == 'sleep':
        query = query.filter(PhysiologicalIndicators.sleep_hours.isnot(None))

    health_data = query.order_by(PhysiologicalIndicators.record_date.desc()).all()

    return render_template('data_board_personal_center/data_history.html',
                         health_data=health_data,
                         data_type=data_type,
                         start_date=start_date.strftime('%Y-%m-%d'),
                         end_date=end_date.strftime('%Y-%m-%d'))

@data_board_bp.route('/api/data_entry', methods=['POST'])
def api_data_entry():
    """API：保存健康数据"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data = request.get_json()

        # 单条数据录入
        if data.get('type') == 'single':
            record_date = datetime.strptime(data.get('date'), '%Y-%m-%d').date()

            # 检查是否已有当天的数据
            existing = PhysiologicalIndicators.query.filter_by(
                user_id=user_id,
                record_date=record_date
            ).first()

            if existing:
                # 更新现有记录
                if data.get('blood_pressure_sys') and data.get('blood_pressure_dia'):
                    existing.systolic_bp = data.get('blood_pressure_sys')
                    existing.diastolic_bp = data.get('blood_pressure_dia')

                if data.get('heart_rate'):
                    existing.heart_rate = data.get('heart_rate')

                if data.get('sleep_hours'):
                    existing.sleep_hours = data.get('sleep_hours')

                if data.get('total_steps'):
                    existing.total_steps = data.get('total_steps')
            else:
                # 创建新记录
                new_data = PhysiologicalIndicators(
                    user_id=user_id,
                    record_date=record_date,
                    systolic_bp=data.get('blood_pressure_sys'),
                    diastolic_bp=data.get('blood_pressure_dia'),
                    heart_rate=data.get('heart_rate'),
                    sleep_hours=data.get('sleep_hours'),
                    total_steps=data.get('total_steps'),
                    data_source='manual'
                )
                db.session.add(new_data)

            db.session.commit()
            return jsonify({'success': True, 'message': '数据保存成功'})

        # 批量数据录入
        elif data.get('type') == 'batch':
            batch_data = data.get('data', [])

            for item in batch_data:
                record_date = datetime.strptime(item.get('date'), '%Y-%m-%d').date()

                existing = PhysiologicalIndicators.query.filter_by(
                    user_id=user_id,
                    record_date=record_date
                ).first()

                if existing:
                    # 更新
                    if item.get('blood_pressure_sys'):
                        existing.systolic_bp = item.get('blood_pressure_sys')
                    if item.get('blood_pressure_dia'):
                        existing.diastolic_bp = item.get('blood_pressure_dia')
                    if item.get('heart_rate'):
                        existing.heart_rate = item.get('heart_rate')
                    if item.get('sleep_hours'):
                        existing.sleep_hours = item.get('sleep_hours')
                    if item.get('total_steps'):
                        existing.total_steps = item.get('total_steps')
                else:
                    # 创建新记录
                    new_data = PhysiologicalIndicators(
                        user_id=user_id,
                        record_date=record_date,
                        systolic_bp=item.get('blood_pressure_sys'),
                        diastolic_bp=item.get('blood_pressure_dia'),
                        heart_rate=item.get('heart_rate'),
                        sleep_hours=item.get('sleep_hours'),
                        total_steps=item.get('total_steps'),
                        data_source='manual'
                    )
                    db.session.add(new_data)

            db.session.commit()
            return jsonify({'success': True, 'message': f'成功保存 {len(batch_data)} 条数据'})

        return jsonify({'success': False, 'message': '不支持的数据类型'}), 400

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'保存失败: {str(e)}'}), 500

@data_board_bp.route('/api/data_delete/<int:data_id>', methods=['DELETE'])
def api_data_delete(data_id):
    """API：删除健康数据"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data = PhysiologicalIndicators.query.filter_by(id=data_id, user_id=user_id).first()
        if data:
            db.session.delete(data)
            db.session.commit()
            return jsonify({'success': True, 'message': '删除成功'})
        else:
            return jsonify({'success': False, 'message': '数据不存在'}), 404

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

@data_board_bp.route('/batch_entry')
def batch_entry():
    """批量数据录入页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    return render_template('data_board_personal_center/batch_entry.html')

@data_board_bp.route('/batch_save', methods=['POST'])
def batch_save():
    """批量保存健康数据"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data_list = request.json.get('data', [])
        saved_count = 0
        skipped_count = 0

        for item in data_list:
            if not item.get('date'):
                continue

            # 解析日期
            measurement_date = datetime.strptime(item['date'], '%Y-%m-%d').date()

            # 检查是否已存在该日期的数据
            existing = PhysiologicalIndicators.query.filter(
                PhysiologicalIndicators.user_id == user_id,
                PhysiologicalIndicators.measurement_date == measurement_date
            ).first()

            if existing:
                # 更新现有记录
                if item.get('bp_sys') is not None:
                    existing.blood_pressure_sys = item['bp_sys']
                if item.get('bp_dia') is not None:
                    existing.blood_pressure_dia = item['bp_dia']
                if item.get('blood_sugar') is not None:
                    existing.random_blood_glucose = item['blood_sugar']
                if item.get('heart_rate') is not None:
                    existing.heart_rate = item['heart_rate']
                if item.get('sleep_hours') is not None:
                    existing.sleep_hours = item['sleep_hours']
                if item.get('steps') is not None:
                    existing.steps = item['steps']
                db.session.merge(existing)
                saved_count += 1
            else:
                # 创建新记录
                new_data = PhysiologicalIndicators(
                    user_id=user_id,
                    measurement_date=measurement_date,
                    blood_pressure_sys=item.get('bp_sys'),
                    blood_pressure_dia=item.get('bp_dia'),
                    random_blood_glucose=item.get('blood_sugar'),
                    heart_rate=item.get('heart_rate'),
                    sleep_hours=item.get('sleep_hours'),
                    steps=item.get('steps')
                )
                db.session.add(new_data)
                saved_count += 1

        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'成功保存 {saved_count} 条数据',
            'saved_count': saved_count
        })

    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'保存失败: {str(e)}'}), 500


@data_board_bp.route('/data_export')
def data_export():
    """数据导出页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    # 获取用户的健康分析报告
    from models import HealthAnalysisReport
    reports = HealthAnalysisReport.query.filter_by(user_id=user_id)\
        .order_by(HealthAnalysisReport.created_at.desc())\
        .limit(10)\
        .all()

    return render_template('data_board_personal_center/data_export.html', reports=reports)


@data_board_bp.route('/export_data')
def export_data():
    """导出健康数据"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data_type = request.args.get('type', 'all')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        format_type = request.args.get('format', 'csv')

        # 解析日期
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()

        # 查询数据
        query = PhysiologicalIndicators.query.filter(
            PhysiologicalIndicators.user_id == user_id,
            PhysiologicalIndicators.measurement_date >= start_date,
            PhysiologicalIndicators.measurement_date <= end_date
        )

        # 根据类型过滤
        if data_type == 'blood_pressure':
            query = query.filter(PhysiologicalIndicators.blood_pressure_sys.isnot(None))
        elif data_type == 'blood_sugar':
            query = query.filter(PhysiologicalIndicators.random_blood_glucose.isnot(None))
        elif data_type == 'heart_rate':
            query = query.filter(PhysiologicalIndicators.heart_rate.isnot(None))
        elif data_type == 'sleep':
            query = query.filter(PhysiologicalIndicators.sleep_hours.isnot(None))
        elif data_type == 'steps':
            query = query.filter(PhysiologicalIndicators.steps.isnot(None))

        health_data = query.order_by(PhysiologicalIndicators.measurement_date).all()

        if format_type == 'csv':
            return export_to_csv(health_data, data_type)
        elif format_type == 'pdf':
            return export_to_pdf(health_data, data_type)
        else:
            return jsonify({'success': False, 'message': '不支持的导出格式'}), 400

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'导出失败: {str(e)}'}), 500


def export_to_csv(data, data_type):
    """导出为CSV格式"""
    output = io.StringIO()
    writer = csv.writer(output)

    # 写入表头
    headers = ['日期', '血压收缩压', '血压舒张压', '血糖', '心率', '睡眠时长', '步数']

    # 根据类型调整表头
    if data_type != 'all':
        headers = ['日期']
        if data_type == 'blood_pressure':
            headers.extend(['血压收缩压', '血压舒张压'])
        elif data_type == 'blood_sugar':
            headers.append('血糖')
        elif data_type == 'heart_rate':
            headers.append('心率')
        elif data_type == 'sleep':
            headers.append('睡眠时长')
        elif data_type == 'steps':
            headers.append('步数')

    writer.writerow(headers)

    # 写入数据
    for item in data:
        row = [item.measurement_date.strftime('%Y-%m-%d')]

        if data_type == 'all':
            row.extend([
                item.blood_pressure_sys or '',
                item.blood_pressure_dia or '',
                item.random_blood_glucose or '',
                item.heart_rate or '',
                item.sleep_hours or '',
                item.steps or ''
            ])
        elif data_type == 'blood_pressure':
            row.extend([item.blood_pressure_sys or '', item.blood_pressure_dia or ''])
        elif data_type == 'blood_sugar':
            row.append(item.random_blood_glucose or '')
        elif data_type == 'heart_rate':
            row.append(item.heart_rate or '')
        elif data_type == 'sleep':
            row.append(item.sleep_hours or '')
        elif data_type == 'steps':
            row.append(item.steps or '')

        writer.writerow(row)

    output.seek(0)

    # 创建响应
    from flask import Response
    response = Response(output.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = f'attachment; filename=health_data_{datetime.now().strftime("%Y%m%d")}.csv'

    return response


def export_to_pdf(data, data_type):
    """导出为PDF格式"""
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4)

    elements = []

    # 标题
    styles = getSampleStyleSheet()
    title = Paragraph(f'健康数据报告 - {data_type if data_type != "all" else "全部"}', styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))

    # 日期范围
    date_range = f'导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
    elements.append(Paragraph(date_range, styles['Normal']))
    elements.append(Spacer(1, 12))

    # 准备表格数据
    table_data = [['日期', '血压收缩压', '血压舒张压', '血糖', '心率', '睡眠时长', '步数']]

    if data_type != 'all':
        table_data = [['日期']]
        if data_type == 'blood_pressure':
            table_data[0].extend(['血压收缩压', '血压舒张压'])
        elif data_type == 'blood_sugar':
            table_data[0].append('血糖')
        elif data_type == 'heart_rate':
            table_data[0].append('心率')
        elif data_type == 'sleep':
            table_data[0].append('睡眠时长')
        elif data_type == 'steps':
            table_data[0].append('步数')

    for item in data:
        row = [item.measurement_date.strftime('%Y-%m-%d')]

        if data_type == 'all':
            row.extend([
                str(item.blood_pressure_sys) if item.blood_pressure_sys else '',
                str(item.blood_pressure_dia) if item.blood_pressure_dia else '',
                str(item.random_blood_glucose) if item.random_blood_glucose else '',
                str(item.heart_rate) if item.heart_rate else '',
                str(item.sleep_hours) if item.sleep_hours else '',
                str(item.steps) if item.steps else ''
            ])
        elif data_type == 'blood_pressure':
            row.extend([
                str(item.blood_pressure_sys) if item.blood_pressure_sys else '',
                str(item.blood_pressure_dia) if item.blood_pressure_dia else ''
            ])
        elif data_type == 'blood_sugar':
            row.append(str(item.random_blood_glucose) if item.random_blood_glucose else '')
        elif data_type == 'heart_rate':
            row.append(str(item.heart_rate) if item.heart_rate else '')
        elif data_type == 'sleep':
            row.append(str(item.sleep_hours) if item.sleep_hours else '')
        elif data_type == 'steps':
            row.append(str(item.steps) if item.steps else '')

        table_data.append(row)

    # 创建表格
    table = Table(table_data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))

    elements.append(table)

    # 生成PDF
    doc.build(elements)
    output.seek(0)

    # 创建响应
    response = send_file(
        output,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'health_data_{datetime.now().strftime("%Y%m%d")}.pdf'
    )

    return response
