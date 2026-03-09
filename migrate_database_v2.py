#!/usr/bin/env python
"""
数据库扩展迁移脚本
用于添加血压、心率、睡眠等健康指标字段，以及创建女性经期追踪表
"""

import sys
from app import create_app
from database import db

def migrate_database():
    """执行数据库迁移"""
    app = create_app()

    with app.app_context():
        print("=" * 60)
        print("开始数据库迁移...")
        print("=" * 60)

        try:
            # 步骤1: 扩展 health_data_daily 表
            print("\n[1/3] 扩展 health_data_daily 表...")
            extend_health_data_daily_table()
            print("✅ health_data_daily 表扩展完成")

            # 步骤2: 扩展 user_profile 表
            print("\n[2/3] 扩展 user_profile 表...")
            extend_user_profile_table()
            print("✅ user_profile 表扩展完成")

            # 步骤3: 创建 menstrual_cycles 表
            print("\n[3/3] 创建 menstrual_cycles 表...")
            create_menstrual_cycles_table()
            print("✅ menstrual_cycles 表创建完成")

            print("\n" + "=" * 60)
            print("✅ 数据库迁移完成！")
            print("=" * 60)

        except Exception as e:
            print(f"\n❌ 数据库迁移失败: {str(e)}")
            import traceback
            traceback.print_exc()
            sys.exit(1)


def extend_health_data_daily_table():
    """扩展 health_data_daily 表"""
    from sqlalchemy import text

    # 检查并添加新字段
    new_columns = [
        {
            'name': 'heart_rate_type',
            'sql': "ADD COLUMN heart_rate_type VARCHAR(20) COMMENT '心率类型：resting/exercise'",
            'check': "SHOW COLUMNS FROM health_data_daily LIKE 'heart_rate_type'"
        },
        {
            'name': 'bed_time',
            'sql': "ADD COLUMN bed_time TIME COMMENT '入睡时间'",
            'check': "SHOW COLUMNS FROM health_data_daily LIKE 'bed_time'"
        },
        {
            'name': 'wake_time',
            'sql': "ADD COLUMN wake_time TIME COMMENT '起床时间'",
            'check': "SHOW COLUMNS FROM health_data_daily LIKE 'wake_time'"
        },
        {
            'name': 'sleep_score',
            'sql': "ADD COLUMN sleep_score INT COMMENT '睡眠评分（0-100）'",
            'check': "SHOW COLUMNS FROM health_data_daily LIKE 'sleep_score'"
        },
        {
            'name': 'blood_pressure_sys_single',
            'sql': "ADD COLUMN blood_pressure_sys_single INT COMMENT '单次收缩压（mmHg）'",
            'check': "SHOW COLUMNS FROM health_data_daily LIKE 'blood_pressure_sys_single'"
        },
        {
            'name': 'blood_pressure_dia_single',
            'sql': "ADD COLUMN blood_pressure_dia_single INT COMMENT '单次舒张压（mmHg）'",
            'check': "SHOW COLUMNS FROM health_data_daily LIKE 'blood_pressure_dia_single'"
        },
        {
            'name': 'blood_pressure_pulse_pressure',
            'sql': "ADD COLUMN blood_pressure_pulse_pressure INT COMMENT '脉压差（mmHg）'",
            'check': "SHOW COLUMNS FROM health_data_daily LIKE 'blood_pressure_pulse_pressure'"
        },
        {
            'name': 'heart_rate_single',
            'sql': "ADD COLUMN heart_rate_single INT COMMENT '单次心率（次/分钟）'",
            'check': "SHOW COLUMNS FROM health_data_daily LIKE 'heart_rate_single'"
        },
    ]

    for column in new_columns:
        try:
            # 检查字段是否已存在
            result = db.session.execute(text(column['check']))
            exists = result.fetchone()

            if not exists:
                # 字段不存在，添加字段
                print(f"  - 添加字段: {column['name']}")
                db.session.execute(text(column['sql']))
                db.session.commit()
            else:
                print(f"  - 字段已存在，跳过: {column['name']}")
        except Exception as e:
            print(f"  ⚠️  添加字段 {column['name']} 时出错: {str(e)}")
            db.session.rollback()


def extend_user_profile_table():
    """扩展 user_profile 表"""
    from sqlalchemy import text

    new_columns = [
        {
            'name': 'gender',
            'sql': "ADD COLUMN gender ENUM('male', 'female', 'other') COMMENT '性别'",
            'check': "SHOW COLUMNS FROM user_profile LIKE 'gender'"
        },
        {
            'name': 'date_of_birth',
            'sql': "ADD COLUMN date_of_birth DATE COMMENT '出生日期'",
            'check': "SHOW COLUMNS FROM user_profile LIKE 'date_of_birth'"
        },
        {
            'name': 'is_pregnant',
            'sql': "ADD COLUMN is_pregnant BOOLEAN DEFAULT FALSE COMMENT '是否怀孕'",
            'check': "SHOW COLUMNS FROM user_profile LIKE 'is_pregnant'"
        },
        {
            'name': 'due_date',
            'sql': "ADD COLUMN due_date DATE COMMENT '预产期'",
            'check': "SHOW COLUMNS FROM user_profile LIKE 'due_date'"
        },
        {
            'name': 'menopause_status',
            'sql': "ADD COLUMN menopause_status VARCHAR(20) COMMENT '更年期状态：pre/peri/post'",
            'check': "SHOW COLUMNS FROM user_profile LIKE 'menopause_status'"
        },
    ]

    for column in new_columns:
        try:
            # 检查字段是否已存在
            result = db.session.execute(text(column['check']))
            exists = result.fetchone()

            if not exists:
                # 字段不存在，添加字段
                print(f"  - 添加字段: {column['name']}")
                db.session.execute(text(column['sql']))
                db.session.commit()
            else:
                print(f"  - 字段已存在，跳过: {column['name']}")
        except Exception as e:
            print(f"  ⚠️  添加字段 {column['name']} 时出错: {str(e)}")
            db.session.rollback()


def create_menstrual_cycles_table():
    """创建 menstrual_cycles 表"""
    from sqlalchemy import text

    # 检查表是否已存在
    check_sql = "SHOW TABLES LIKE 'menstrual_cycles'"
    result = db.session.execute(text(check_sql))
    exists = result.fetchone()

    if exists:
        print("  - 表已存在，跳过创建")
        return

    # 创建表的SQL语句
    create_sql = """
    CREATE TABLE menstrual_cycles (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        period_start_date DATE NOT NULL COMMENT '经期开始日期',
        period_end_date DATE COMMENT '经期结束日期',
        cycle_length INT COMMENT '周期长度（天）',
        flow_intensity VARCHAR(20) COMMENT '流量强度：light/normal/heavy',
        symptoms TEXT COMMENT '症状',
        notes TEXT COMMENT '备注',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
        INDEX idx_user_id (user_id),
        INDEX idx_period_date (period_start_date)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='经期记录表'
    """

    print("  - 创建 menstrual_cycles 表...")
    db.session.execute(text(create_sql))
    db.session.commit()


if __name__ == '__main__':
    migrate_database()
