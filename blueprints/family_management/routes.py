"""
家庭管理路由
包含家庭创建、成员管理、关系设置等路由
"""

from flask import (
    render_template, redirect, url_for, request, jsonify, session, flash
)
from blueprints.family_management import family_management_bp
from models import db, Families, FamilyMembers, HealthDataDaily, FamilyMedicalHistory, GeneticRiskRecords, FamilyHealthAnalysis, FamilyCareAlerts
from sqlalchemy import or_, and_
import random
import string


def generate_family_code(length=8):
    """生成家庭邀请码"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))


# ==================== 家庭管理路由 ====================

@family_management_bp.route('/')
def family_list():
    """家庭列表页"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))
    
    # 获取用户加入的所有家庭
    families = Families.query.join(FamilyMembers).filter(
        FamilyMembers.user_id == user_id,
        FamilyMembers.is_active == True
    ).all()
    
    return render_template('family/family_list.html', families=families)


@family_management_bp.route('/create', methods=['GET', 'POST'])
def create_family():
    """创建家庭"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))
    
    if request.method == 'POST':
        family_name = request.form.get('family_name')
        description = request.form.get('description', '')
        max_members = int(request.form.get('max_members', 10))
        
        # 生成唯一邀请码
        while True:
            family_code = generate_family_code()
            if not Families.query.filter_by(family_code=family_code).first():
                break
        
        # 创建家庭
        new_family = Families(
            family_name=family_name,
            family_code=family_code,
            creator_id=user_id,
            description=description,
            max_members=max_members
        )
        db.session.add(new_family)
        db.session.commit()
        
        # 将创建者添加为管理员
        member = FamilyMembers(
            family_id=new_family.family_id,
            user_id=user_id,
            role='admin',
            relationship='自己',
            permission_level='full'
        )
        db.session.add(member)
        db.session.commit()
        
        flash(f'家庭"{family_name}"创建成功！邀请码：{family_code}', 'success')
        return redirect(url_for('family_management.family_members', family_id=new_family.family_id))
    
    return render_template('family/create_family.html')


@family_management_bp.route('/join', methods=['POST'])
def join_family():
    """通过邀请码加入家庭"""
    user_id = session.get('user_id')
    if not user_id:
        flash('请先登录', 'error')
        return redirect(url_for('nutrition_storage_login.login'))
    
    family_code = request.form.get('family_code', '').strip().upper()
    relationship = request.form.get('relationship', '家庭成员')
    role = request.form.get('role', 'other')
    
    if not family_code:
        flash('请输入邀请码', 'error')
        return redirect(url_for('family_management.family_list'))
    
    # 查找家庭
    family = Families.query.filter_by(family_code=family_code).first()
    if not family:
        flash('邀请码无效，请检查后重试', 'error')
        return redirect(url_for('family_management.family_list'))
    
    # 检查用户是否已经是该家庭成员
    existing_member = FamilyMembers.query.filter_by(
        family_id=family.family_id,
        user_id=user_id
    ).first()
    
    if existing_member:
        if existing_member.is_active:
            flash('您已经是该家庭的成员', 'error')
        else:
            # 重新激活该成员
            existing_member.is_active = True
            existing_member.relationship = relationship
            existing_member.role = role
            existing_member.joined_at = db.func.current_timestamp()
            db.session.commit()
            flash(f'已重新加入家庭"{family.family_name}"', 'success')
        return redirect(url_for('family_management.family_members', family_id=family.family_id))
    
    # 检查家庭成员数量
    current_count = FamilyMembers.query.filter_by(
        family_id=family.family_id,
        is_active=True
    ).count()
    
    if current_count >= family.max_members:
        flash('该家庭成员已满，无法加入', 'error')
        return redirect(url_for('family_management.family_list'))
    
    # 添加用户到家庭
    new_member = FamilyMembers(
        family_id=family.family_id,
        user_id=user_id,
        role=role,
        relationship=relationship,
        permission_level='view_own'  # 默认权限
    )
    db.session.add(new_member)
    db.session.commit()
    
    flash(f'成功加入家庭"{family.family_name}"', 'success')
    return redirect(url_for('family_management.family_members', family_id=family.family_id))


@family_management_bp.route('/<int:family_id>')
def family_members(family_id):
    """家庭成员列表"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))
    
    # 检查用户是否是该家庭成员
    member_check = FamilyMembers.query.filter_by(
        family_id=family_id,
        user_id=user_id,
        is_active=True
    ).first()
    
    if not member_check:
        flash('您不是该家庭成员', 'error')
        return redirect(url_for('family_management.family_list'))
    
    # 获取家庭信息
    family = Families.query.get(family_id)

    # 使用原生SQL查询获取成员和用户信息
    from sqlalchemy import text
    query = text("""
        SELECT fm.*, u.username, u.gender, u.date_of_birth
        FROM family_members fm
        JOIN users u ON fm.user_id = u.user_id
        WHERE fm.family_id = :family_id AND fm.is_active = 1
    """)
    members = db.session.execute(query, {'family_id': family_id}).fetchall()
    
    return render_template('family/family_members.html', family=family, members=members, current_member=member_check)


@family_management_bp.route('/<int:family_id>/add', methods=['GET', 'POST'])
def add_member(family_id):
    """添加家庭成员"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))
    
    # 检查权限（只有管理员可以添加成员）
    current_member = FamilyMembers.query.filter_by(
        family_id=family_id,
        user_id=user_id,
        is_active=True
    ).first()
    
    if not current_member or current_member.permission_level != 'full':
        flash('只有家庭管理员可以添加成员', 'error')
        return redirect(url_for('family_management.family_members', family_id=family_id))
    
    # 检查家庭成员数量
    family = Families.query.get(family_id)
    current_count = FamilyMembers.query.filter_by(family_id=family_id, is_active=True).count()
    if current_count >= family.max_members:
        flash('家庭成员已达到上限', 'error')
        return redirect(url_for('family_management.family_members', family_id=family_id))
    
    if request.method == 'POST':
        # 这里简化处理，实际应该通过邀请码或用户名添加
        username = request.form.get('username')
        role = request.form.get('role', 'other')
        relationship = request.form.get('relationship', '家庭成员')
        permission_level = request.form.get('permission_level', 'view_own')
        
        # 查找用户（这里简化，实际应该用username查询）
        # 由于现有users表中username是唯一的
        from models import Users
        target_user = Users.query.filter_by(username=username).first()
        
        if not target_user:
            flash('用户不存在', 'error')
            return render_template('family/add_member.html', family_id=family_id)
        
        # 检查用户是否已经在家庭中
        existing = FamilyMembers.query.filter_by(
            family_id=family_id,
            user_id=target_user.user_id
        ).first()
        
        if existing:
            if existing.is_active:
                flash('该用户已经是家庭成员', 'error')
            else:
                existing.is_active = True
                existing.role = role
                existing.relationship = relationship
                existing.permission_level = permission_level
                db.session.commit()
                flash('成员已重新加入家庭', 'success')
            return redirect(url_for('family_management.family_members', family_id=family_id))
        
        # 添加成员
        new_member = FamilyMembers(
            family_id=family_id,
            user_id=target_user.user_id,
            role=role,
            relationship=relationship,
            permission_level=permission_level
        )
        db.session.add(new_member)
        db.session.commit()
        
        flash(f'已添加成员：{target_user.username}', 'success')
        return redirect(url_for('family_management.family_members', family_id=family_id))
    
    return render_template('family/add_member.html', family_id=family_id)


@family_management_bp.route('/<int:family_id>/remove/<int:user_id>')
def remove_member(family_id, user_id):
    """移除家庭成员"""
    current_user_id = session.get('user_id')
    if not current_user_id:
        return redirect(url_for('nutrition_storage_login.login'))
    
    # 检查权限
    current_member = FamilyMembers.query.filter_by(
        family_id=family_id,
        user_id=current_user_id,
        is_active=True
    ).first()
    
    # 不能移除自己，只有管理员可以移除其他人
    if user_id == current_user_id:
        flash('不能移除自己', 'error')
        return redirect(url_for('family_management.family_members', family_id=family_id))
    
    if not current_member or current_member.permission_level != 'full':
        flash('只有家庭管理员可以移除成员', 'error')
        return redirect(url_for('family_management.family_members', family_id=family_id))
    
    # 移除成员（软删除）
    member_to_remove = FamilyMembers.query.filter_by(
        family_id=family_id,
        user_id=user_id
    ).first()
    
    if member_to_remove:
        member_to_remove.is_active = False
        db.session.commit()
        flash('成员已移除', 'success')
    else:
        flash('成员不存在', 'error')
    
    return redirect(url_for('family_management.family_members', family_id=family_id))


# ==================== 健康数据看板路由 ====================

@family_management_bp.route('/<int:family_id>/dashboard')
def family_dashboard(family_id):
    """家庭健康数据看板"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    # 检查权限
    current_member = FamilyMembers.query.filter_by(
        family_id=family_id,
        user_id=user_id,
        is_active=True
    ).first()

    if not current_member:
        flash('您不是该家庭成员', 'error')
        return redirect(url_for('family_management.family_list'))

    family = Families.query.get(family_id)

    days = request.args.get('days', 7, type=int)

    # 获取健康数据（简化版，使用模拟数据）
    # 在实际使用中，这里应该从数据库查询真实数据
    health_data = {
        'avg_heart_rate': 75.5,
        'avg_steps': 8250,
        'avg_sleep_hours': 7.2,
        'avg_blood_pressure_sys': 120,
        'avg_blood_pressure_dia': 80
    }

    # 获取成员信息
    members = []
    if current_member.permission_level in ['full', 'view_all']:
        # 获取所有成员
        member_list = FamilyMembers.query.filter_by(
            family_id=family_id,
            is_active=True
        ).all()

        for member in member_list:
            user = Users.query.get(member.user_id)
            members.append({
                'username': user.username if user else '未知',
                'relationship': member.relationship,
                'latest_heart_rate': 75,
                'latest_steps': 8250,
                'latest_sleep_hours': 7.2,
                'health_status': 'good',
                'health_status_text': '良好'
            })
    else:
        # 只显示自己
        user = Users.query.get(user_id)
        members.append({
            'username': user.username if user else '未知',
            'relationship': current_member.relationship,
            'latest_heart_rate': 75,
            'latest_steps': 8250,
            'latest_sleep_hours': 7.2,
            'health_status': 'good',
            'health_status_text': '良好'
        })

    # 生成图表数据
    chart_data = {
        'labels': [f'第{i}天' for i in range(1, days + 1)],
        'datasets': [
            {
                'label': '心率 (次/分)',
                'data': [72 + i % 5 for i in range(days)],
                'borderColor': 'rgb(255, 99, 132)',
                'backgroundColor': 'rgba(255, 99, 132, 0.1)',
                'tension': 0.1
            },
            {
                'label': '步数 (千步)',
                'data': [8 + i % 3 for i in range(days)],
                'borderColor': 'rgb(75, 192, 192)',
                'backgroundColor': 'rgba(75, 192, 192, 0.1)',
                'tension': 0.1
            },
            {
                'label': '睡眠 (小时)',
                'data': [7 + i % 2 for i in range(days)],
                'borderColor': 'rgb(54, 162, 235)',
                'backgroundColor': 'rgba(54, 162, 235, 0.1)',
                'tension': 0.1
            }
        ]
    }

    return render_template('family_dashboard/dashboard.html',
                         family=family,
                         health_data=health_data,
                         current_member=current_member,
                         members=members,
                         chart_data=chart_data,
                         days=days)


# ==================== AI分析路由 ====================

@family_management_bp.route('/<int:family_id>/analysis')
def family_analysis(family_id):
    """家庭健康分析报告"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))
    
    # 检查权限
    current_member = FamilyMembers.query.filter_by(
        family_id=family_id,
        user_id=user_id,
        is_active=True
    ).first()
    
    if not current_member:
        flash('您不是该家庭成员', 'error')
        return redirect(url_for('family_management.family_list'))
    
    family = Families.query.get(family_id)
    
    # 获取最新的分析报告
    latest_analysis = FamilyHealthAnalysis.query.filter_by(
        family_id=family_id
    ).order_by(FamilyHealthAnalysis.created_at.desc()).first()
    
    return render_template('family/health_analysis.html',
                         family=family,
                         latest_analysis=latest_analysis,
                         current_member=current_member)


@family_management_bp.route('/<int:family_id>/analysis/generate', methods=['POST'])
def generate_analysis(family_id):
    """生成家庭健康分析（调用OpenAI Agent）"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录'})
    
    # 检查权限（只有管理员可以生成分析）
    current_member = FamilyMembers.query.filter_by(
        family_id=family_id,
        user_id=user_id,
        is_active=True
    ).first()
    
    if not current_member or current_member.permission_level != 'full':
        return jsonify({'success': False, 'message': '权限不足'})
    
    try:
        from openai_agent import analyze_family_health
        
        # 调用Agent分析
        analysis_result = analyze_family_health(family_id)
        
        # 保存分析结果到数据库
        new_analysis = FamilyHealthAnalysis(
            family_id=family_id,
            analysis_date=analysis_result['analysis_date'],
            analysis_type=analysis_result['analysis_type'],
            overall_health_score=analysis_result.get('overall_health_score'),
            health_summary=analysis_result.get('health_summary'),
            individual_analysis=analysis_result.get('individual_analysis'),
            family_concerns=analysis_result.get('family_concerns'),
            recommendations=analysis_result.get('recommendations'),
            care_alerts=analysis_result.get('care_alerts')
        )
        db.session.add(new_analysis)
        db.session.commit()
        
        return jsonify({'success': True, 'message': '分析完成', 'analysis_id': new_analysis.analysis_id})
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


# ==================== API路由（用于前后端交互）====================

@family_management_bp.route('/api/health_data', methods=['GET'])
def api_get_health_data():
    """API: 获取健康数据（用于图表）"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '未登录'})
    
    family_id = request.args.get('family_id', type=int)
    days = request.args.get('days', 7, type=int)  # 默认获取7天数据
    
    if not family_id:
        return jsonify({'success': False, 'message': '缺少家庭ID'})
    
    # 检查权限
    current_member = FamilyMembers.query.filter_by(
        family_id=family_id,
        user_id=user_id,
        is_active=True
    ).first()
    
    if not current_member:
        return jsonify({'success': False, 'message': '权限不足'})
    
    # 获取数据
    from sqlalchemy import text
    if current_member.permission_level in ['full', 'view_all']:
        query = text("""
            SELECT DATE(record_date) as date, 
                   AVG(avg_heart_rate) as avg_heart_rate,
                   SUM(total_steps) as total_steps,
                   AVG(sleep_hours) as avg_sleep,
                   AVG(avg_blood_pressure_sys) as avg_bp_sys,
                   AVG(avg_blood_pressure_dia) as avg_bp_dia
            FROM health_data_daily
            WHERE user_id IN (
                SELECT user_id FROM family_members 
                WHERE family_id = :family_id AND is_active = 1
            )
            AND record_date >= DATE_SUB(CURDATE(), INTERVAL :days DAY)
            GROUP BY DATE(record_date)
            ORDER BY date DESC
        """)
    else:
        query = text("""
            SELECT DATE(record_date) as date,
                   AVG(avg_heart_rate) as avg_heart_rate,
                   SUM(total_steps) as total_steps,
                   AVG(sleep_hours) as avg_sleep,
                   AVG(avg_blood_pressure_sys) as avg_bp_sys,
                   AVG(avg_blood_pressure_dia) as avg_bp_dia
            FROM health_data_daily
            WHERE user_id = :user_id
            AND record_date >= DATE_SUB(CURDATE(), INTERVAL :days DAY)
            GROUP BY DATE(record_date)
            ORDER BY date DESC
        """)
    
    result = db.session.execute(query, {'family_id': family_id, 'user_id': user_id, 'days': days}).fetchall()
    
    # 转换为字典列表
    data = []
    for row in result:
        data.append({
            'date': row.date.strftime('%Y-%m-%d') if row.date else '',
            'avg_heart_rate': float(row.avg_heart_rate) if row.avg_heart_rate else 0,
            'total_steps': int(row.total_steps) if row.total_steps else 0,
            'avg_sleep': float(row.avg_sleep) if row.avg_sleep else 0,
            'avg_bp_sys': float(row.avg_bp_sys) if row.avg_bp_sys else 0,
            'avg_bp_dia': float(row.avg_bp_dia) if row.avg_bp_dia else 0
        })
    
    return jsonify({'success': True, 'data': data})
