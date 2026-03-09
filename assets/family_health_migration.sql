-- ================================================================
-- 家庭健康管理系统数据库扩展
-- ================================================================
-- 说明：此SQL文件需要在现有healthoney数据库基础上执行
-- 执行方式：mysql -u root -p healthoney < family_health_migration.sql
-- ================================================================

USE healthoney;

-- ================================================================
-- 1. 家庭表 (families)
-- ================================================================
CREATE TABLE IF NOT EXISTS families (
    family_id INT NOT NULL AUTO_INCREMENT,
    family_name VARCHAR(100) NOT NULL COMMENT '家庭名称',
    family_code VARCHAR(20) UNIQUE NOT NULL COMMENT '家庭邀请码',
    creator_id INT NOT NULL COMMENT '创建者用户ID',
    description TEXT COMMENT '家庭描述',
    max_members INT DEFAULT 10 COMMENT '最大成员数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (family_id),
    FOREIGN KEY (creator_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='家庭表';

-- ================================================================
-- 2. 家庭成员关系表 (family_members)
-- ================================================================
CREATE TABLE IF NOT EXISTS family_members (
    member_id INT NOT NULL AUTO_INCREMENT,
    family_id INT NOT NULL COMMENT '家庭ID',
    user_id INT NOT NULL COMMENT '用户ID',
    role ENUM('admin', 'parent', 'child', 'spouse', 'sibling', 'other') NOT NULL DEFAULT 'other' COMMENT '家庭角色',
    relationship VARCHAR(50) NOT NULL COMMENT '具体关系（父亲、母亲、儿子、女儿等）',
    permission_level ENUM('full', 'view_own', 'view_all', 'none') DEFAULT 'view_own' COMMENT '权限级别',
    is_active TINYINT(1) DEFAULT 1 COMMENT '是否激活',
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '加入时间',
    PRIMARY KEY (member_id),
    UNIQUE KEY unique_family_user (family_id, user_id),
    FOREIGN KEY (family_id) REFERENCES families(family_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='家庭成员关系表';

-- ================================================================
-- 3. 每日健康数据表 (health_data_daily)
-- ================================================================
CREATE TABLE IF NOT EXISTS health_data_daily (
    data_id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '用户ID',
    record_date DATE NOT NULL COMMENT '记录日期',
    
    -- 心率数据
    avg_heart_rate DECIMAL(5,2) COMMENT '平均心率 (bpm)',
    max_heart_rate DECIMAL(5,2) COMMENT '最高心率 (bpm)',
    min_heart_rate DECIMAL(5,2) COMMENT '最低心率 (bpm)',
    heart_rate_data JSON COMMENT '详细心率数据 (时间点-心率值)',
    
    -- 步数数据
    total_steps INT DEFAULT 0 COMMENT '总步数',
    distance_km DECIMAL(6,2) COMMENT '距离 (公里)',
    calories_burned DECIMAL(6,2) COMMENT '消耗卡路里',
    steps_data JSON COMMENT '详细步数数据 (时间点-步数)',
    
    -- 睡眠数据
    sleep_hours DECIMAL(4,2) COMMENT '睡眠时长 (小时)',
    deep_sleep_hours DECIMAL(4,2) COMMENT '深度睡眠时长 (小时)',
    sleep_quality ENUM('excellent', 'good', 'fair', 'poor') COMMENT '睡眠质量',
    
    -- 其他健康指标
    avg_blood_pressure_sys DECIMAL(5,2) COMMENT '平均收缩压',
    avg_blood_pressure_dia DECIMAL(5,2) COMMENT '平均舒张压',
    avg_blood_glucose DECIMAL(5,2) COMMENT '平均血糖 (mmol/L)',
    
    -- 数据来源
    data_source ENUM('manual', 'ios_health', 'android_fit', 'wearable_device', 'mock') DEFAULT 'manual' COMMENT '数据来源',
    notes TEXT COMMENT '备注',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    PRIMARY KEY (data_id),
    UNIQUE KEY unique_user_date (user_id, record_date),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_record_date (record_date),
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日健康数据表';

-- ================================================================
-- 4. 家族病史表 (family_medical_history)
-- ================================================================
CREATE TABLE IF NOT EXISTS family_medical_history (
    history_id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '报告人用户ID',
    family_id INT NOT NULL COMMENT '家庭ID',
    relation_to_user VARCHAR(50) NOT NULL COMMENT '与用户的关系',
    
    -- 疾病信息
    disease_name VARCHAR(100) NOT NULL COMMENT '疾病名称',
    disease_type ENUM('diabetes', 'hypertension', 'heart_disease', 'cancer', 'stroke', 'obesity', 'other') NOT NULL COMMENT '疾病类型',
    diagnosis_age INT COMMENT '确诊年龄',
    is_genetic TINYINT(1) DEFAULT 0 COMMENT '是否遗传性疾病',
    
    -- 额外信息
    severity ENUM('mild', 'moderate', 'severe') COMMENT '严重程度',
    current_status ENUM('recovered', 'ongoing', 'controlled', 'deceased') DEFAULT 'ongoing' COMMENT '当前状态',
    notes TEXT COMMENT '备注信息',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    PRIMARY KEY (history_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (family_id) REFERENCES families(family_id) ON DELETE CASCADE,
    INDEX idx_disease_type (disease_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='家族病史表';

-- ================================================================
-- 5. 遗传风险记录表 (genetic_risk_records)
-- ================================================================
CREATE TABLE IF NOT EXISTS genetic_risk_records (
    risk_id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '用户ID',
    family_id INT NOT NULL COMMENT '家庭ID',
    
    -- 风险信息
    disease_type ENUM('diabetes', 'hypertension', 'heart_disease', 'cancer', 'stroke', 'obesity') NOT NULL COMMENT '疾病类型',
    risk_level ENUM('low', 'moderate', 'high', 'very_high') NOT NULL COMMENT '风险等级',
    risk_score DECIMAL(5,2) COMMENT '风险分数 (0-100)',
    
    -- 分析详情
    risk_factors JSON COMMENT '风险因素',
    recommendations TEXT COMMENT '建议',
    
    -- 是否考虑实时健康数据
    health_data_adjusted TINYINT(1) DEFAULT 0 COMMENT '是否根据健康数据调整',
    original_risk_level ENUM('low', 'moderate', 'high', 'very_high') COMMENT '原始风险等级',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    PRIMARY KEY (risk_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (family_id) REFERENCES families(family_id) ON DELETE CASCADE,
    INDEX idx_user_disease (user_id, disease_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='遗传风险记录表';

-- ================================================================
-- 6. 家庭健康分析报告表 (family_health_analysis)
-- ================================================================
CREATE TABLE IF NOT EXISTS family_health_analysis (
    analysis_id INT NOT NULL AUTO_INCREMENT,
    family_id INT NOT NULL COMMENT '家庭ID',
    
    -- 分析基本信息
    analysis_date DATE NOT NULL COMMENT '分析日期',
    analysis_type ENUM('daily', 'weekly', 'monthly', 'custom') DEFAULT 'weekly' COMMENT '分析类型',
    
    -- Agent分析结果
    overall_health_score DECIMAL(5,2) COMMENT '整体健康评分 (0-100)',
    health_summary TEXT NOT NULL COMMENT '健康总结',
    
    -- 详细分析 (JSON格式存储)
    individual_analysis JSON COMMENT '个人分析结果',
    family_concerns JSON COMMENT '家庭健康关注点',
    recommendations JSON COMMENT '建议列表',
    
    -- 是否需要关怀提醒
    care_alerts JSON COMMENT '关怀提醒列表',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    PRIMARY KEY (analysis_id),
    FOREIGN KEY (family_id) REFERENCES families(family_id) ON DELETE CASCADE,
    INDEX idx_analysis_date (analysis_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='家庭健康分析报告表';

-- ================================================================
-- 7. 家庭关怀提醒表 (family_care_alerts)
-- ================================================================
CREATE TABLE IF NOT EXISTS family_care_alerts (
    alert_id INT NOT NULL AUTO_INCREMENT,
    family_id INT NOT NULL COMMENT '家庭ID',
    user_id INT NOT NULL COMMENT '提醒者ID',
    target_user_id INT NOT NULL COMMENT '被提醒用户ID',
    
    -- 提醒内容
    alert_type ENUM('medication', 'checkup', 'exercise', 'diet', 'abnormal_health', 'custom') NOT NULL COMMENT '提醒类型',
    title VARCHAR(200) NOT NULL COMMENT '提醒标题',
    content TEXT NOT NULL COMMENT '提醒内容',
    
    -- 提醒状态
    status ENUM('pending', 'sent', 'read', 'completed') DEFAULT 'pending' COMMENT '提醒状态',
    priority ENUM('low', 'normal', 'high', 'urgent') DEFAULT 'normal' COMMENT '优先级',
    
    -- 提醒方式
    notification_method ENUM('app', 'email', 'sms', 'all') DEFAULT 'app' COMMENT '通知方式',
    
    -- 时间信息
    scheduled_time DATETIME COMMENT '计划发送时间',
    sent_time TIMESTAMP NULL COMMENT '实际发送时间',
    read_time TIMESTAMP NULL COMMENT '阅读时间',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    PRIMARY KEY (alert_id),
    FOREIGN KEY (family_id) REFERENCES families(family_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (target_user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_status (status),
    INDEX idx_scheduled_time (scheduled_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='家庭关怀提醒表';

-- ================================================================
-- 8. 插入测试数据
-- ================================================================

-- 创建测试家庭
INSERT INTO families (family_name, family_code, creator_id, description, max_members) VALUES
('张三的家', 'FAMILY001', 1, '张三的家庭健康管理', 10),
('李四之家', 'FAMILY002', 2, '李四的家庭', 10);

-- 添加家庭成员
INSERT INTO family_members (family_id, user_id, role, relationship, permission_level) VALUES
(1, 1, 'admin', '自己', 'full'),
(1, 2, 'parent', '母亲', 'view_all'),
(1, 3, 'parent', '父亲', 'view_all'),
(1, 4, 'child', '儿子', 'view_own'),
(2, 2, 'admin', '自己', 'full'),
(2, 5, 'spouse', '配偶', 'view_all');

-- 添加家族病史示例
INSERT INTO family_medical_history (user_id, family_id, relation_to_user, disease_name, disease_type, diagnosis_age, is_genetic, severity, current_status, notes) VALUES
(1, 1, '父亲', '2型糖尿病', 'diabetes', 55, 1, 'moderate', 'controlled', '目前正在服用二甲双胍'),
(1, 1, '母亲', '高血压', 'hypertension', 50, 0, 'mild', 'controlled', '通过饮食控制'),
(1, 1, '祖父', '心脏病', 'heart_disease', 65, 1, 'severe', 'deceased', '65岁因心脏病去世');

-- 插入测试健康数据（模拟数据）
INSERT INTO health_data_daily (user_id, record_date, avg_heart_rate, max_heart_rate, min_heart_rate, total_steps, distance_km, calories_burned, sleep_hours, deep_sleep_hours, sleep_quality, avg_blood_pressure_sys, avg_blood_pressure_dia, avg_blood_glucose, data_source) VALUES
(1, CURDATE(), 75, 120, 60, 8500, 6.5, 450, 7.5, 2.5, 'good', 120, 80, 5.5, 'mock'),
(1, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 72, 115, 58, 7200, 5.5, 380, 6.8, 2.0, 'good', 118, 78, 5.3, 'mock'),
(2, CURDATE(), 70, 110, 55, 6500, 5.0, 320, 8.0, 3.0, 'excellent', 125, 82, 5.8, 'mock'),
(3, CURDATE(), 78, 125, 62, 5800, 4.5, 280, 6.5, 1.8, 'fair', 130, 85, 6.2, 'mock'),
(4, CURDATE(), 82, 135, 65, 12000, 9.0, 650, 7.0, 2.2, 'good', 115, 75, 5.0, 'mock');

-- ================================================================
-- 完成提示
-- ================================================================
SELECT '数据库扩展完成！' AS message;
SELECT '已创建以下表：' AS message;
