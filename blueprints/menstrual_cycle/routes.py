from flask import render_template, request, session, redirect, url_for, flash, jsonify
from database import db
from models import User, UserProfile, MenstrualCycle
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

# 从__init__.py导入蓝图
from . import menstrual_cycle_bp

@menstrual_cycle_bp.route('/')
def index():
    """经期追踪首页"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    # 检查用户是否为女性
    if profile and profile.gender == 'male':
        flash('该功能仅限女性用户使用', 'warning')
        return redirect(url_for('data_board_personal_center.data_board'))

    # 查询最近的经期记录（最近12个月）
    start_date = date.today() - relativedelta(months=12)
    cycles = MenstrualCycle.query.filter(
        MenstrualCycle.user_id == user_id,
        MenstrualCycle.period_start_date >= start_date
    ).order_by(MenstrualCycle.period_start_date.desc()).all()

    # 预测下一次经期
    predicted_next_period = None
    cycle_days_until = None
    ovulation_date = None

    if cycles:
        latest_cycle = cycles[0]
        if latest_cycle.cycle_length:
            # 预测下一次经期开始日期
            predicted_next_period = latest_cycle.period_start_date + timedelta(days=latest_cycle.cycle_length)
            cycle_days_until = (predicted_next_period - date.today()).days

            # 预测排卵期（下次经期前14天）
            ovulation_date = predicted_next_period - timedelta(days=14)

    # 查询当前周期的记录
    current_cycle = None
    if cycles:
        current_cycle = cycles[0]

    return render_template('menstrual_cycle/index.html',
                         user=user,
                         profile=profile,
                         cycles=cycles,
                         current_cycle=current_cycle,
                         predicted_next_period=predicted_next_period,
                         cycle_days_until=cycle_days_until,
                         ovulation_date=ovulation_date)

@menstrual_cycle_bp.route('/add', methods=['GET', 'POST'])
def add():
    """添加经期记录"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    profile = UserProfile.query.filter_by(user_id=user_id).first()
    if profile and profile.gender == 'male':
        flash('该功能仅限女性用户使用', 'warning')
        return redirect(url_for('data_board_personal_center.data_board'))

    if request.method == 'POST':
        period_start = datetime.strptime(request.form.get('period_start'), '%Y-%m-%d').date()
        period_end = datetime.strptime(request.form.get('period_end'), '%Y-%m-%d').date()
        cycle_length = int(request.form.get('cycle_length')) if request.form.get('cycle_length') else None
        period_length = int(request.form.get('period_length'))
        flow_intensity = request.form.get('flow_intensity')
        pain_level = request.form.get('pain_level')
        symptoms = request.form.get('symptoms')
        notes = request.form.get('notes')

        # 检查是否已有该日期的记录
        existing = MenstrualCycle.query.filter_by(
            user_id=user_id,
            period_start_date=period_start
        ).first()

        if existing:
            flash('该日期的记录已存在', 'error')
        else:
            new_cycle = MenstrualCycle(
                user_id=user_id,
                period_start_date=period_start,
                period_end_date=period_end,
                cycle_length=cycle_length,
                period_length=period_length,
                flow_intensity=flow_intensity,
                pain_level=pain_level,
                symptoms=symptoms,
                notes=notes
            )
            db.session.add(new_cycle)
            db.session.commit()

            flash('经期记录添加成功！', 'success')
            return redirect(url_for('menstrual_cycle.index'))

    return render_template('menstrual_cycle/add.html')

@menstrual_cycle_bp.route('/edit/<int:cycle_id>', methods=['GET', 'POST'])
def edit(cycle_id):
    """编辑经期记录"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    cycle = MenstrualCycle.query.get_or_404(cycle_id)

    # 权限检查
    if cycle.user_id != user_id:
        flash('无权访问此记录', 'error')
        return redirect(url_for('menstrual_cycle.index'))

    if request.method == 'POST':
        cycle.period_start_date = datetime.strptime(request.form.get('period_start'), '%Y-%m-%d').date()
        cycle.period_end_date = datetime.strptime(request.form.get('period_end'), '%Y-%m-%d').date()
        cycle.cycle_length = int(request.form.get('cycle_length')) if request.form.get('cycle_length') else None
        cycle.period_length = int(request.form.get('period_length'))
        cycle.flow_intensity = request.form.get('flow_intensity')
        cycle.pain_level = request.form.get('pain_level')
        cycle.symptoms = request.form.get('symptoms')
        cycle.notes = request.form.get('notes')
        cycle.updated_at = datetime.utcnow()

        db.session.commit()

        flash('经期记录更新成功！', 'success')
        return redirect(url_for('menstrual_cycle.index'))

    return render_template('menstrual_cycle/edit.html', cycle=cycle)

@menstrual_cycle_bp.route('/delete/<int:cycle_id>', methods=['POST'])
def delete(cycle_id):
    """删除经期记录"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    cycle = MenstrualCycle.query.get_or_404(cycle_id)

    # 权限检查
    if cycle.user_id != user_id:
        return jsonify({'success': False, 'message': '无权访问此记录'}), 403

    try:
        db.session.delete(cycle)
        db.session.commit()
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

@menstrual_cycle_bp.route('/api/calendar')
def api_calendar():
    """API：获取日历数据（用于前端日历展示）"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    # 查询最近12个月的记录
    start_date = date.today() - relativedelta(months=12)
    cycles = MenstrualCycle.query.filter(
        MenstrualCycle.user_id == user_id,
        MenstrualCycle.period_start_date >= start_date
    ).all()

    # 生成日历事件
    events = []
    for cycle in cycles:
        # 经期事件
        start_date_obj = cycle.period_start_date
        end_date_obj = cycle.period_end_date

        # 计算经期每一天的事件
        current_date = start_date_obj
        while current_date <= end_date_obj:
            events.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'type': 'period',
                'cycle_id': cycle.id
            })
            current_date += timedelta(days=1)

        # 排卵期事件（下次经期前14天）
        if cycle.cycle_length:
            next_period = start_date_obj + timedelta(days=cycle.cycle_length)
            ovulation_date = next_period - timedelta(days=14)

            # 排卵期窗口（排卵日前5天到后1天）
            for i in range(-5, 2):
                ov_day = ovulation_date + timedelta(days=i)
                events.append({
                    'date': ov_day.strftime('%Y-%m-%d'),
                    'type': 'ovulation',
                    'cycle_id': cycle.id
                })

    return jsonify({'success': True, 'data': events})

@menstrual_cycle_bp.route('/api/stats')
def api_stats():
    """API：获取经期统计数据"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    # 查询最近12个月的记录
    start_date = date.today() - relativedelta(months=12)
    cycles = MenstrualCycle.query.filter(
        MenstrualCycle.user_id == user_id,
        MenstrualCycle.period_start_date >= start_date
    ).all()

    # 计算平均周期长度
    avg_cycle_length = None
    if cycles:
        cycle_lengths = [c.cycle_length for c in cycles if c.cycle_length]
        if cycle_lengths:
            avg_cycle_length = round(sum(cycle_lengths) / len(cycle_lengths), 1)

    # 计算平均经期长度
    avg_period_length = None
    if cycles:
        period_lengths = [c.period_length for c in cycles if c.period_length]
        if period_lengths:
            avg_period_length = round(sum(period_lengths) / len(period_lengths), 1)

    # 统计症状
    symptom_count = {}
    for cycle in cycles:
        if cycle.symptoms:
            symptoms_list = cycle.symptoms.split(',')
            for symptom in symptoms_list:
                symptom = symptom.strip()
                if symptom:
                    symptom_count[symptom] = symptom_count.get(symptom, 0) + 1

    return jsonify({
        'success': True,
        'data': {
            'total_cycles': len(cycles),
            'avg_cycle_length': avg_cycle_length,
            'avg_period_length': avg_period_length,
            'symptom_count': symptom_count
        }
    })
