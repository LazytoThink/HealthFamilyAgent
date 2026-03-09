from flask import render_template, request, session, redirect, url_for, flash, jsonify
from database import db
from models import User, UserProfile, Families, FamilyMembers, FamilyMedicalHistory
from datetime import datetime

# 从__init__.py导入蓝图
from . import family_history_bp

@family_history_bp.route('/')
def index():
    """家族病史首页"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    user = User.query.get(user_id)
    profile = UserProfile.query.filter_by(user_id=user_id).first()

    # 查询用户加入的家庭
    family_membership = FamilyMembers.query.filter_by(user_id=user_id).first()

    if family_membership:
        family = Families.query.get(family_membership.family_id)

        # 查询该家庭的家族病史
        histories = FamilyMedicalHistory.query.filter_by(
            family_id=family.family_id
        ).order_by(FamilyMedicalHistory.created_at.desc()).all()

        # 按疾病类型分组统计
        disease_stats = {}
        for history in histories:
            disease_type = history.disease_type
            if disease_type not in disease_stats:
                disease_stats[disease_type] = {
                    'count': 0,
                    'histories': []
                }
            disease_stats[disease_type]['count'] += 1
            disease_stats[disease_type]['histories'].append(history)

        # 预先查询所有相关的用户信息
        user_ids = set(history.user_id for history in histories)
        users_map = {user.user_id: user for user in User.query.filter(User.user_id.in_(user_ids)).all()}

        return render_template('family_history/index.html',
                             user=user,
                             profile=profile,
                             family=family,
                             histories=histories,
                             disease_stats=disease_stats,
                             users_map=users_map)
    else:
        # 用户未加入任何家庭
        return render_template('family_history/no_family.html',
                             user=user,
                             profile=profile)

@family_history_bp.route('/add', methods=['GET', 'POST'])
def add():
    """添加家族病史"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    # 检查用户是否在家庭中
    family_membership = FamilyMembers.query.filter_by(user_id=user_id).first()
    if not family_membership:
        flash('请先加入一个家庭', 'error')
        return redirect(url_for('family.index'))

    family = Families.query.get(family_membership.family_id)

    if request.method == 'POST':
        relation = request.form.get('relation')
        disease_name = request.form.get('disease_name')
        disease_type = request.form.get('disease_type')
        diagnosis_age = request.form.get('diagnosis_age')
        is_genetic = request.form.get('is_genetic') == 'on'
        severity = request.form.get('severity')
        current_status = request.form.get('current_status')
        notes = request.form.get('notes')

        new_history = FamilyMedicalHistory(
            user_id=user_id,
            family_id=family.family_id,
            relation_to_user=relation,
            disease_name=disease_name,
            disease_type=disease_type,
            diagnosis_age=int(diagnosis_age) if diagnosis_age else None,
            is_genetic=is_genetic,
            severity=severity,
            current_status=current_status,
            notes=notes
        )

        db.session.add(new_history)
        db.session.commit()

        flash('家族病史添加成功！', 'success')
        return redirect(url_for('family_history.index'))

    return render_template('family_history/add.html', family=family)

@family_history_bp.route('/edit/<int:history_id>', methods=['GET', 'POST'])
def edit(history_id):
    """编辑家族病史"""
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))

    history = FamilyMedicalHistory.query.get_or_404(history_id)

    # 权限检查：只能编辑自己家庭的记录
    family_membership = FamilyMembers.query.filter_by(user_id=user_id).first()
    if not family_membership or family_membership.family_id != history.family_id:
        flash('无权访问此记录', 'error')
        return redirect(url_for('family_history.index'))

    family = Families.query.get(family_membership.family_id)

    if request.method == 'POST':
        history.relation_to_user = request.form.get('relation')
        history.disease_name = request.form.get('disease_name')
        history.disease_type = request.form.get('disease_type')
        diagnosis_age = request.form.get('diagnosis_age')
        history.diagnosis_age = int(diagnosis_age) if diagnosis_age else None
        history.is_genetic = request.form.get('is_genetic') == 'on'
        history.severity = request.form.get('severity')
        history.current_status = request.form.get('current_status')
        history.notes = request.form.get('notes')
        history.updated_at = datetime.utcnow()

        db.session.commit()

        flash('家族病史更新成功！', 'success')
        return redirect(url_for('family_history.index'))

    return render_template('family_history/edit.html', family=family, history=history)

@family_history_bp.route('/delete/<int:history_id>', methods=['POST'])
def delete(history_id):
    """删除家族病史"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    history = FamilyMedicalHistory.query.get_or_404(history_id)

    # 权限检查
    family_membership = FamilyMembers.query.filter_by(user_id=user_id).first()
    if not family_membership or family_membership.family_id != history.family_id:
        return jsonify({'success': False, 'message': '无权访问此记录'}), 403

    try:
        db.session.delete(history)
        db.session.commit()
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'}), 500

@family_history_bp.route('/api/stats')
def api_stats():
    """API：获取家族病史统计信息"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '请先登录'}), 401

    family_membership = FamilyMembers.query.filter_by(user_id=user_id).first()
    if not family_membership:
        return jsonify({'success': False, 'message': '未加入家庭'}), 400

    histories = FamilyMedicalHistory.query.filter_by(
        family_id=family_membership.family_id
    ).all()

    # 统计各种疾病数量
    disease_counts = {
        'diabetes': 0,
        'hypertension': 0,
        'heart_disease': 0,
        'cancer': 0,
        'stroke': 0,
        'obesity': 0,
        'other': 0
    }

    genetic_counts = {
        'genetic': 0,
        'non_genetic': 0
    }

    for history in histories:
        if history.disease_type in disease_counts:
            disease_counts[history.disease_type] += 1
        if history.is_genetic:
            genetic_counts['genetic'] += 1
        else:
            genetic_counts['non_genetic'] += 1

    return jsonify({
        'success': True,
        'data': {
            'disease_counts': disease_counts,
            'genetic_counts': genetic_counts,
            'total_count': len(histories)
        }
    })
