from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify
from database import db
from models import User, HealthGoals, GoalProgress
from datetime import datetime, timedelta

health_goals_bp = Blueprint('health_goals', __name__,
                           url_prefix='/health_goals',
                           template_folder='templates')


def get_goal_type_name(goal_type):
    """获取目标类型中文名"""
    type_names = {
        'weight_loss': '减重目标',
        'weight_gain': '增重目标',
        'exercise': '运动目标',
        'sleep': '睡眠目标',
        'blood_pressure': '血压控制',
        'blood_sugar': '血糖控制'
    }
    return type_names.get(goal_type, goal_type)


def get_progress_percentage(goal):
    """计算目标完成百分比"""
    if not goal.target_value or not goal.current_value:
        return 0

    target = float(goal.target_value)
    current = float(goal.current_value)

    # 根据目标类型计算进度
    if goal.goal_type in ['weight_loss', 'blood_pressure', 'blood_sugar']:
        # 下降型目标
        start_value = float(goal.target_value) * 1.1  # 假设起始值比目标高10%
        if start_value <= target:
            return 100 if current <= target else 0
        progress = ((start_value - current) / (start_value - target)) * 100
        return max(0, min(100, progress))
    else:
        # 上升型目标（增重、运动、睡眠）
        start_value = float(goal.target_value) * 0.8  # 假设起始值比目标低20%
        if start_value >= target:
            return 100 if current >= target else 0
        progress = ((current - start_value) / (target - start_value)) * 100
        return max(0, min(100, progress))


def get_progress_bar_class(goal):
    """获取进度条样式类"""
    percentage = get_progress_percentage(goal)
    if goal.is_achieved:
        return 'bg-success'
    elif percentage >= 80:
        return 'bg-info'
    elif percentage >= 50:
        return 'bg-warning'
    else:
        return 'bg-danger'


@health_goals_bp.route('/tracking')
def tracking():
    """健康目标追踪页面"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    try:
        # 获取用户的所有目标
        goals = HealthGoals.query.filter_by(user_id=user_id)\
            .order_by(HealthGoals.is_achieved, HealthGoals.end_date)\
            .all()

        # 准备图表数据
        goals_data = {
            'dates': [],
            'datasets': []
        }

        # 获取最近30天的日期
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        dates = []
        current = start_date
        while current <= end_date:
            dates.append(current.strftime('%m-%d'))
            current += timedelta(days=1)

        goals_data['dates'] = dates

        # 为每个未完成的目标创建数据集
        colors = [
            'rgb(99, 102, 241)',
            'rgb(16, 185, 129)',
            'rgb(245, 158, 11)',
            'rgb(236, 72, 153)',
            'rgb(6, 182, 212)',
            'rgb(139, 92, 246)'
        ]

        for idx, goal in enumerate(goals[:5]):  # 最多显示5个目标
            if goal.is_achieved:
                continue

            # 获取该目标的进度记录
            progress_records = GoalProgress.query.filter_by(goal_id=goal.id)\
                .filter(GoalProgress.record_date >= start_date)\
                .order_by(GoalProgress.record_date)\
                .all()

            # 创建日期到值的映射
            value_map = {pr.record_date.strftime('%m-%d'): float(pr.value) for pr in progress_records}

            # 填充数据
            data = []
            for date in dates:
                data.append(value_map.get(date, None))

            goals_data['datasets'].append({
                'label': get_goal_type_name(goal.goal_type),
                'data': data,
                'borderColor': colors[idx % len(colors)],
                'backgroundColor': colors[idx % len(colors)].replace('rgb', 'rgba').replace(')', ', 0.1)'),
                'tension': 0.4,
                'fill': False
            })

        return render_template('health_goals/tracking.html',
                             goals=goals,
                             goals_data=goals_data,
                             get_goal_type_name=get_goal_type_name,
                             get_progress_percentage=get_progress_percentage,
                             get_progress_bar_class=get_progress_bar_class)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return redirect(url_for('health_analysis.index'))


@health_goals_bp.route('/create', methods=['POST'])
def create_goal():
    """创建新目标"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data = request.get_json()

        new_goal = HealthGoals(
            user_id=user_id,
            goal_type=data.get('goal_type'),
            target_value=data.get('target_value'),
            start_date=datetime.strptime(data.get('start_date'), '%Y-%m-%d').date(),
            end_date=datetime.strptime(data.get('end_date'), '%Y-%m-%d').date(),
            reward=data.get('reward')
        )

        db.session.add(new_goal)
        db.session.commit()

        return jsonify({'success': True, 'message': '目标创建成功'})

    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'创建失败: {str(e)}'}), 500


@health_goals_bp.route('/update_progress', methods=['POST'])
def update_progress():
    """更新目标进度"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        data = request.get_json()
        goal_id = data.get('goal_id')
        value = data.get('value')
        notes = data.get('notes')

        # 验证目标所有权
        goal = HealthGoals.query.filter_by(id=goal_id, user_id=user_id).first()
        if not goal:
            return jsonify({'success': False, 'message': '目标不存在'}), 404

        # 更新目标的当前值
        goal.current_value = value

        # 检查是否达成目标
        target_value = float(goal.target_value)
        current_value = float(value)

        if goal.goal_type in ['weight_loss', 'blood_pressure', 'blood_sugar']:
            # 下降型目标
            if current_value <= target_value:
                goal.is_achieved = True
                goal.achieved_date = datetime.now().date()
        else:
            # 上升型目标
            if current_value >= target_value:
                goal.is_achieved = True
                goal.achieved_date = datetime.now().date()

        # 创建进度记录
        progress = GoalProgress(
            goal_id=goal_id,
            record_date=datetime.now().date(),
            value=value,
            notes=notes
        )
        db.session.add(progress)

        db.session.commit()

        return jsonify({'success': True, 'message': '进度更新成功'})

    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'}), 500


@health_goals_bp.route('/delete/<int:goal_id>', methods=['DELETE'])
def delete_goal(goal_id):
    """删除目标"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    try:
        # 验证目标所有权
        goal = HealthGoals.query.filter_by(id=goal_id, user_id=user_id).first()
        if not goal:
            return jsonify({'success': False, 'message': '目标不存在'}), 404

        # 删除相关的进度记录
        GoalProgress.query.filter_by(goal_id=goal_id).delete()

        # 删除目标
        db.session.delete(goal)
        db.session.commit()

        return jsonify({'success': True, 'message': '目标删除成功'})

    except Exception as e:
        db.session.rollback()
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500
