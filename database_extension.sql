-- ================================================================
-- 数据库扩展迁移脚本 (SQL 版本)
-- 用于添加血压、心率、睡眠等健康指标字段，以及创建女性经期追踪表
-- ================================================================
-- 执行方式：mysql -u root -p healthoney < database_extension.sql
-- ================================================================

USE healthoney;

-- ================================================================
-- 1. 扩展 health_data_daily 表
-- ================================================================

-- 检查并添加心率相关字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'health_data_daily'
                   AND COLUMN_NAME = 'heart_rate_type');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE health_data_daily ADD COLUMN heart_rate_type VARCHAR(20) COMMENT ''心率类型：resting/exercise''',
    'SELECT ''Column heart_rate_type already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'health_data_daily'
                   AND COLUMN_NAME = 'heart_rate_single');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE health_data_daily ADD COLUMN heart_rate_single INT COMMENT ''单次心率（次/分钟）''',
    'SELECT ''Column heart_rate_single already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加睡眠相关字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'health_data_daily'
                   AND COLUMN_NAME = 'bed_time');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE health_data_daily ADD COLUMN bed_time TIME COMMENT ''入睡时间''',
    'SELECT ''Column bed_time already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'health_data_daily'
                   AND COLUMN_NAME = 'wake_time');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE health_data_daily ADD COLUMN wake_time TIME COMMENT ''起床时间''',
    'SELECT ''Column wake_time already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'health_data_daily'
                   AND COLUMN_NAME = 'sleep_score');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE health_data_daily ADD COLUMN sleep_score INT COMMENT ''睡眠评分（0-100）''',
    'SELECT ''Column sleep_score already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 检查并添加血压相关字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'health_data_daily'
                   AND COLUMN_NAME = 'blood_pressure_sys_single');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE health_data_daily ADD COLUMN blood_pressure_sys_single INT COMMENT ''单次收缩压（mmHg）''',
    'SELECT ''Column blood_pressure_sys_single already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'health_data_daily'
                   AND COLUMN_NAME = 'blood_pressure_dia_single');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE health_data_daily ADD COLUMN blood_pressure_dia_single INT COMMENT ''单次舒张压（mmHg）''',
    'SELECT ''Column blood_pressure_dia_single already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'health_data_daily'
                   AND COLUMN_NAME = 'blood_pressure_pulse_pressure');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE health_data_daily ADD COLUMN blood_pressure_pulse_pressure INT COMMENT ''脉压差（mmHg）''',
    'SELECT ''Column blood_pressure_pulse_pressure already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ================================================================
-- 2. 扩展 user_profile 表
-- ================================================================

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'user_profile'
                   AND COLUMN_NAME = 'gender');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE user_profile ADD COLUMN gender ENUM(''male'', ''female'', ''other'') COMMENT ''性别''',
    'SELECT ''Column gender already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'user_profile'
                   AND COLUMN_NAME = 'date_of_birth');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE user_profile ADD COLUMN date_of_birth DATE COMMENT ''出生日期''',
    'SELECT ''Column date_of_birth already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'user_profile'
                   AND COLUMN_NAME = 'is_pregnant');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE user_profile ADD COLUMN is_pregnant BOOLEAN DEFAULT FALSE COMMENT ''是否怀孕''',
    'SELECT ''Column is_pregnant already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'user_profile'
                   AND COLUMN_NAME = 'due_date');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE user_profile ADD COLUMN due_date DATE COMMENT ''预产期''',
    'SELECT ''Column due_date already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS
                   WHERE TABLE_SCHEMA = 'healthoney'
                   AND TABLE_NAME = 'user_profile'
                   AND COLUMN_NAME = 'menopause_status');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE user_profile ADD COLUMN menopause_status VARCHAR(20) COMMENT ''更年期状态：pre/peri/post''',
    'SELECT ''Column menopause_status already exists'' AS message');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ================================================================
-- 3. 创建 menstrual_cycles 表（女性经期追踪）
-- ================================================================

CREATE TABLE IF NOT EXISTS menstrual_cycles (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='经期记录表';

-- ================================================================
-- 完成消息
-- ================================================================
SELECT '数据库扩展迁移完成！' AS message;
