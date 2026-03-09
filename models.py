"""
数据模型定义
包含所有数据库表模型
"""

from database import db  # 从 database 导入 db 对象
from datetime import datetime


# ================================================================
# 原有模型（保持兼容）
# ================================================================

class Users(db.Model):
    """用户表"""
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_profile_id = db.Column(db.Integer, db.ForeignKey('user_profile.user_profile_id'))
    username = db.Column(db.String(50), unique=True, nullable=False)
    passwd = db.Column(db.String(16), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone_number = db.Column(db.String(20), unique=True)
    gender = db.Column(db.Enum('male', 'female', 'other'), nullable=False)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, onupdate=datetime.utcnow)
    date_of_birth = db.Column(db.DATE, nullable=False)
    
    def __repr__(self):
        return f'<User {self.username}>'


class UserProfile(db.Model):
    """用户档案表"""
    __tablename__ = 'user_profile'

    user_profile_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    gender = db.Column(db.Enum('male', 'female', 'other'), comment='性别')
    date_of_birth = db.Column(db.Date, comment='出生日期')
    dietary_preference = db.Column(db.String(255))
    exercise_preference = db.Column(db.String(255))
    medical_history = db.Column(db.TEXT)
    allergies = db.Column(db.String(255))
    smoking_status = db.Column(db.Enum('never', 'former', 'current'))
    alcohol_consumption = db.Column(db.Enum('none', 'low', 'moderate', 'high'))
    medications = db.Column(db.TEXT)
    height = db.Column(db.DECIMAL(5, 2))
    weight = db.Column(db.DECIMAL(5, 2))
    bmi = db.Column(db.DECIMAL(5, 2))

    # 女性专属字段
    is_pregnant = db.Column(db.Boolean, default=False, comment='是否怀孕')
    due_date = db.Column(db.Date, comment='预产期')
    menopause_status = db.Column(db.String(20), comment='更年期状态：pre/peri/post')

    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, onupdate=datetime.utcnow)
    chronic_conditions = db.Column(db.TEXT)


class PhysiologicalIndicators(db.Model):
    """生理指标表 - 保持与原有数据库表结构一致"""
    __tablename__ = 'physiological_indicators'

    indicator_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    measurement_date = db.Column(db.DATE, nullable=False)
    blood_pressure_sys = db.Column(db.DECIMAL(5, 2), nullable=False)
    blood_pressure_dia = db.Column(db.DECIMAL(5, 2), nullable=False)
    random_blood_glucose = db.Column(db.DECIMAL(5, 2), nullable=False)  # mmol/L
    glycated_hemoglobin = db.Column(db.DECIMAL(5, 2), nullable=False)  # %
    uric_acid = db.Column(db.DECIMAL(6, 2), nullable=False)  # 血尿酸 μmol/L
    oxygen_saturation = db.Column(db.DECIMAL(5, 2), nullable=False)  # 血氧饱和度 %
    total_cholesterol = db.Column(db.DECIMAL(6, 2), nullable=False)  # 总胆固醇 mmol/L
    triglycerides = db.Column(db.DECIMAL(6, 2), nullable=False)  # 甘油三酯 mmol/L
    hdl_cholesterol = db.Column(db.DECIMAL(6, 2), nullable=False)  # 高密度脂蛋白 mmol/L
    ldl_cholesterol = db.Column(db.DECIMAL(6, 2), nullable=False)  # 低密度脂蛋白 mmol/L
    height = db.Column(db.DECIMAL(5, 2), nullable=True)  # 身高 cm
    weight = db.Column(db.DECIMAL(5, 2), nullable=True)  # 体重 kg
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)

    def __repr__(self):
        return f'<PhysiologicalIndicators {self.indicator_id} for User {self.user_id}>'


class FoodCategories(db.Model):
    """食物类别表"""
    __tablename__ = 'food_categories'

    category_id = db.Column(db.String(16), primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.TEXT)
    status = db.Column(db.SMALLINT, default=0, nullable=False)
    icon = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)


class FoodNutritionInfo(db.Model):
    """食物营养信息表"""
    __tablename__ = 'food_nutrition_info'

    food_id = db.Column(db.String(16), primary_key=True)
    category_id = db.Column(db.String(16), db.ForeignKey('food_categories.category_id'), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    quantity = db.Column(db.DECIMAL(10, 2), default=100.00)
    kcal = db.Column(db.DECIMAL(10, 2), default=0.00)
    protein = db.Column(db.DECIMAL(10, 2), default=0.00)
    fat = db.Column(db.DECIMAL(10, 2), default=0.00)
    carbon_water = db.Column(db.DECIMAL(10, 2), default=0.00)
    carbohydrates = db.Column(db.DECIMAL(10, 2), default=0.00)
    dietary_fiber = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_a = db.Column(db.DECIMAL(10, 2), default=0.00)
    carotene = db.Column(db.DECIMAL(10, 2), default=0.00)
    retinol = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_b1 = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_b2 = db.Column(db.DECIMAL(10, 2), default=0.00)
    niacin = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_c = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_e = db.Column(db.DECIMAL(10, 2), default=0.00)
    cholesterol = db.Column(db.DECIMAL(10, 2), default=0.00)
    potassium = db.Column(db.DECIMAL(10, 2), default=0.00)
    sodium = db.Column(db.DECIMAL(10, 2), default=0.00)
    calcium = db.Column(db.DECIMAL(10, 2), default=0.00)
    magnesium = db.Column(db.DECIMAL(10, 2), default=0.00)
    iron = db.Column(db.DECIMAL(10, 2), default=0.00)
    manganese = db.Column(db.DECIMAL(10, 2), default=0.00)
    zinc = db.Column(db.DECIMAL(10, 2), default=0.00)
    copper = db.Column(db.DECIMAL(10, 2), default=0.00)
    phosphorus = db.Column(db.DECIMAL(10, 2), default=0.00)
    selenium = db.Column(db.DECIMAL(10, 2), default=0.00)
    deleted = db.Column(db.SMALLINT, default=0, nullable=False)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)


class DietExercisePlans(db.Model):
    """饮食运动计划表"""
    __tablename__ = 'diet_exercise_plans'

    plan_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    generated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    daily_caloric_intake = db.Column(db.DECIMAL(6, 2))
    protein_intake = db.Column(db.DECIMAL(5, 2))
    fat_intake = db.Column(db.DECIMAL(5, 2))
    carbohydrate_intake = db.Column(db.DECIMAL(5, 2))
    dietary_fibre_intake = db.Column(db.DECIMAL(5, 2))
    breakfast_details = db.Column(db.TEXT, nullable=False)
    lunch_details = db.Column(db.TEXT, nullable=False)
    dinner_details = db.Column(db.TEXT, nullable=False)
    snacks_details = db.Column(db.TEXT)
    addition_options = db.Column(db.TEXT)
    exercise_type = db.Column(db.String(255))
    exercise_duration = db.Column(db.Integer)
    feedback = db.Column(db.TEXT)
    vitamin_a = db.Column(db.DECIMAL(10, 2), default=0.00)
    carotene = db.Column(db.DECIMAL(10, 2), default=0.00)
    retinol = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_b1 = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_b2 = db.Column(db.DECIMAL(10, 2), default=0.00)
    niacin = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_c = db.Column(db.DECIMAL(10, 2), default=0.00)
    vitamin_e = db.Column(db.DECIMAL(10, 2), default=0.00)
    cholesterol = db.Column(db.DECIMAL(10, 2), default=0.00)
    potassium = db.Column(db.DECIMAL(10, 2), default=0.00)
    sodium = db.Column(db.DECIMAL(10, 2), default=0.00)
    calcium = db.Column(db.DECIMAL(10, 2), default=0.00)
    magnesium = db.Column(db.DECIMAL(10, 2), default=0.00)
    iron = db.Column(db.DECIMAL(10, 2), default=0.00)
    manganese = db.Column(db.DECIMAL(10, 2), default=0.00)
    zinc = db.Column(db.DECIMAL(10, 2), default=0.00)
    copper = db.Column(db.DECIMAL(10, 2), default=0.00)
    phosphorus = db.Column(db.DECIMAL(10, 2), default=0.00)
    selenium = db.Column(db.DECIMAL(10, 2), default=0.00)


class HealthAnalysisReport(db.Model):
    """健康分析报告表"""
    __tablename__ = 'health_analysis_report'

    report_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    generated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    body_type = db.Column(db.Enum('underweight', 'normal', 'overweight', 'obese'), nullable=False)
    population_category = db.Column(db.Enum('chiled', 'adult', 'old'), nullable=False)
    physical_activity_level = db.Column(db.Enum('sedentary', 'light', 'moderate', 'active'))
    daily_calorie_expenditure = db.Column(db.DECIMAL(6, 2), nullable=False)
    health_status = db.Column(db.TEXT, nullable=False)
    risk_factors = db.Column(db.TEXT)
    health_risks = db.Column(db.TEXT)
    tags = db.Column(db.TEXT)  # 新增：标签字段（允许为空）


class WeightPredictions(db.Model):
    """体重预测表"""
    __tablename__ = 'weight_predictions'

    predicttion_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    predicttion_date = db.Column(db.DATE, nullable=False)
    current_weight = db.Column(db.DECIMAL(5, 2), nullable=False)
    predicted_weight = db.Column(db.DECIMAL(5, 2), nullable=False)
    predicted_bmi = db.Column(db.DECIMAL(5, 2))
    weight_trend = db.Column(db.Enum('increase', 'decrease', 'stable'), nullable=False)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)


# ================================================================
# 新增模型：家庭健康管理
# ================================================================

class Families(db.Model):
    """家庭表"""
    __tablename__ = 'families'

    family_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    family_name = db.Column(db.String(100), nullable=False, comment='家庭名称')
    family_code = db.Column(db.String(20), unique=True, nullable=False, comment='家庭邀请码')
    creator_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, comment='创建者用户ID')
    description = db.Column(db.TEXT, comment='家庭描述')
    max_members = db.Column(db.Integer, default=10, comment='最大成员数')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')

    # 关系
    members = db.relationship('FamilyMembers', backref='family', lazy=True)

    def __repr__(self):
        return f'<Family {self.family_name}>'


class FamilyMembers(db.Model):
    """家庭成员关系表"""
    __tablename__ = 'family_members'

    member_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    family_id = db.Column(db.Integer, db.ForeignKey('families.family_id'), nullable=False, comment='家庭ID')
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, comment='用户ID')
    role = db.Column(db.Enum('admin', 'parent', 'child', 'spouse', 'sibling', 'other'),
                     default='other', nullable=False, comment='家庭角色')
    relationship = db.Column(db.String(50), nullable=False, comment='具体关系')
    permission_level = db.Column(db.Enum('full', 'view_own', 'view_all', 'none'),
                                 default='view_own', comment='权限级别')
    is_active = db.Column(db.Boolean, default=True, comment='是否激活')
    joined_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, comment='加入时间')

    # 关系
    user = db.relationship('Users', backref='family_memberships', lazy=True)

    def __repr__(self):
        return f'<FamilyMember {self.user_id} in {self.family_id}>'


class HealthDataDaily(db.Model):
    """每日健康数据表"""
    __tablename__ = 'health_data_daily'

    data_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, comment='用户ID')
    record_date = db.Column(db.DATE, nullable=False, comment='记录日期')

    # 心率数据
    avg_heart_rate = db.Column(db.DECIMAL(5, 2), comment='平均心率')
    max_heart_rate = db.Column(db.DECIMAL(5, 2), comment='最高心率')
    min_heart_rate = db.Column(db.DECIMAL(5, 2), comment='最低心率')
    heart_rate_data = db.Column(db.JSON, comment='详细心率数据')
    heart_rate_type = db.Column(db.String(20), comment='心率类型：resting/exercise')
    heart_rate_single = db.Column(db.Integer, comment='单次心率（次/分钟）')

    # 步数数据
    total_steps = db.Column(db.Integer, default=0, comment='总步数')
    distance_km = db.Column(db.DECIMAL(6, 2), comment='距离（公里）')
    calories_burned = db.Column(db.DECIMAL(6, 2), comment='消耗卡路里')
    steps_data = db.Column(db.JSON, comment='详细步数数据')

    # 睡眠数据
    sleep_hours = db.Column(db.DECIMAL(4, 2), comment='睡眠时长（小时）')
    deep_sleep_hours = db.Column(db.DECIMAL(4, 2), comment='深度睡眠时长（小时）')
    sleep_quality = db.Column(db.Enum('excellent', 'good', 'fair', 'poor'), comment='睡眠质量')
    bed_time = db.Column(db.Time, comment='入睡时间')
    wake_time = db.Column(db.Time, comment='起床时间')
    sleep_score = db.Column(db.Integer, comment='睡眠评分（0-100）')

    # 血压数据
    avg_blood_pressure_sys = db.Column(db.DECIMAL(5, 2), comment='平均收缩压')
    avg_blood_pressure_dia = db.Column(db.DECIMAL(5, 2), comment='平均舒张压')
    blood_pressure_sys_single = db.Column(db.Integer, comment='单次收缩压（mmHg）')
    blood_pressure_dia_single = db.Column(db.Integer, comment='单次舒张压（mmHg）')
    blood_pressure_pulse_pressure = db.Column(db.Integer, comment='脉压差（mmHg）')

    # 血糖数据
    avg_blood_glucose = db.Column(db.DECIMAL(5, 2), comment='平均血糖')

    # 数据来源
    data_source = db.Column(db.Enum('manual', 'ios_health', 'android_fit', 'wearable_device', 'mock'),
                           default='manual', comment='数据来源')
    notes = db.Column(db.TEXT, comment='备注')

    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 唯一约束
    __table_args__ = (
        db.UniqueConstraint('user_id', 'record_date', name='unique_user_date'),
    )

    def __repr__(self):
        return f'<HealthData {self.user_id} on {self.record_date}>'


class FamilyMedicalHistory(db.Model):
    """家族病史表"""
    __tablename__ = 'family_medical_history'

    history_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, comment='报告人用户ID')
    family_id = db.Column(db.Integer, db.ForeignKey('families.family_id'), nullable=False, comment='家庭ID')
    relation_to_user = db.Column(db.String(50), nullable=False, comment='与用户的关系')

    # 疾病信息
    disease_name = db.Column(db.String(100), nullable=False, comment='疾病名称')
    disease_type = db.Column(db.Enum('diabetes', 'hypertension', 'heart_disease', 'cancer', 'stroke', 'obesity', 'other'),
                           nullable=False, comment='疾病类型')
    diagnosis_age = db.Column(db.Integer, comment='确诊年龄')
    is_genetic = db.Column(db.Boolean, default=False, comment='是否遗传性疾病')

    # 额外信息
    severity = db.Column(db.Enum('mild', 'moderate', 'severe'), comment='严重程度')
    current_status = db.Column(db.Enum('recovered', 'ongoing', 'controlled', 'deceased'),
                              default='ongoing', comment='当前状态')
    notes = db.Column(db.TEXT, comment='备注信息')

    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<FamilyMedicalHistory {self.disease_name}>'


class MenstrualCycle(db.Model):
    """女性经期记录表"""
    __tablename__ = 'menstrual_cycles'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, comment='用户ID')
    period_start_date = db.Column(db.Date, nullable=False, comment='经期开始日期')
    period_end_date = db.Column(db.Date, comment='经期结束日期')
    cycle_length = db.Column(db.Integer, comment='周期长度（天）')
    flow_intensity = db.Column(db.String(20), comment='流量强度：light/normal/heavy')
    symptoms = db.Column(db.Text, comment='症状')
    notes = db.Column(db.Text, comment='备注')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')

    # 关系
    user = db.relationship('Users', backref='menstrual_cycles', lazy=True)

    def __repr__(self):
        return f'<MenstrualCycle {self.user_id} from {self.period_start_date}>'


class GeneticRiskRecords(db.Model):
    """遗传风险记录表"""
    __tablename__ = 'genetic_risk_records'

    risk_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, comment='用户ID')
    family_id = db.Column(db.Integer, db.ForeignKey('families.family_id'), nullable=False, comment='家庭ID')

    # 风险信息
    disease_type = db.Column(db.Enum('diabetes', 'hypertension', 'heart_disease', 'cancer', 'stroke', 'obesity'),
                           nullable=False, comment='疾病类型')
    risk_level = db.Column(db.Enum('low', 'moderate', 'high', 'very_high'),
                          nullable=False, comment='风险等级')
    risk_score = db.Column(db.DECIMAL(5, 2), comment='风险分数（0-100）')

    # 分析详情
    risk_factors = db.Column(db.JSON, comment='风险因素')
    recommendations = db.Column(db.TEXT, comment='建议')

    # 是否考虑实时健康数据
    health_data_adjusted = db.Column(db.Boolean, default=False, comment='是否根据健康数据调整')
    original_risk_level = db.Column(db.Enum('low', 'moderate', 'high', 'very_high'), comment='原始风险等级')

    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<GeneticRisk {self.disease_type} - {self.risk_level}>'


class FamilyHealthAnalysis(db.Model):
    """家庭健康分析报告表"""
    __tablename__ = 'family_health_analysis'

    analysis_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    family_id = db.Column(db.Integer, db.ForeignKey('families.family_id'), nullable=False, comment='家庭ID')

    # 分析基本信息
    analysis_date = db.Column(db.DATE, nullable=False, comment='分析日期')
    analysis_type = db.Column(db.Enum('daily', 'weekly', 'monthly', 'custom'),
                             default='weekly', comment='分析类型')

    # Agent分析结果
    overall_health_score = db.Column(db.DECIMAL(5, 2), comment='整体健康评分（0-100）')
    health_summary = db.Column(db.TEXT, nullable=False, comment='健康总结')

    # 详细分析（JSON格式存储）
    individual_analysis = db.Column(db.JSON, comment='个人分析结果')
    family_concerns = db.Column(db.JSON, comment='家庭健康关注点')
    recommendations = db.Column(db.JSON, comment='建议列表')

    # 是否需要关怀提醒
    care_alerts = db.Column(db.JSON, comment='关怀提醒列表')

    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)

    def __repr__(self):
        return f'<FamilyHealthAnalysis {self.family_id} on {self.analysis_date}>'


class FamilyCareAlerts(db.Model):
    """家庭关怀提醒表"""
    __tablename__ = 'family_care_alerts'

    alert_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    family_id = db.Column(db.Integer, db.ForeignKey('families.family_id'), nullable=False, comment='家庭ID')
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, comment='提醒者ID')
    target_user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False, comment='被提醒用户ID')

    # 提醒内容
    alert_type = db.Column(db.Enum('medication', 'checkup', 'exercise', 'diet', 'abnormal_health', 'custom'),
                          nullable=False, comment='提醒类型')
    title = db.Column(db.String(200), nullable=False, comment='提醒标题')
    content = db.Column(db.TEXT, nullable=False, comment='提醒内容')

    # 提醒状态
    status = db.Column(db.Enum('pending', 'sent', 'read', 'completed'),
                      default='pending', comment='提醒状态')
    priority = db.Column(db.Enum('low', 'normal', 'high', 'urgent'),
                        default='normal', comment='优先级')

    # 提醒方式
    notification_method = db.Column(db.Enum('app', 'email', 'sms', 'all'),
                                   default='app', comment='通知方式')

    # 时间信息
    scheduled_time = db.Column(db.DATETIME, comment='计划发送时间')
    sent_time = db.Column(db.TIMESTAMP, comment='实际发送时间')
    read_time = db.Column(db.TIMESTAMP, comment='阅读时间')

    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<FamilyCareAlert {self.alert_id}>'


# ================================================================
# 健康目标追踪模型
# ================================================================

class HealthGoals(db.Model):
    """健康目标表"""
    __tablename__ = 'health_goals'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    goal_type = db.Column(db.Enum('weight_loss', 'weight_gain', 'exercise', 'sleep', 'blood_pressure', 'blood_sugar'), nullable=False, comment='目标类型')
    target_value = db.Column(db.DECIMAL(10, 2), comment='目标值')
    current_value = db.Column(db.DECIMAL(10, 2), comment='当前值')
    start_date = db.Column(db.DATE, comment='开始日期')
    end_date = db.Column(db.DATE, comment='目标完成日期')
    is_achieved = db.Column(db.Boolean, default=False, comment='是否达成')
    achieved_date = db.Column(db.DATE, comment='达成日期')
    reward = db.Column(db.String(255), comment='达成奖励')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<HealthGoal {self.goal_type}>'


class GoalProgress(db.Model):
    """目标进度记录表"""
    __tablename__ = 'goal_progress'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    goal_id = db.Column(db.Integer, db.ForeignKey('health_goals.id'), nullable=False)
    record_date = db.Column(db.DATE, comment='记录日期')
    value = db.Column(db.DECIMAL(10, 2), comment='记录值')
    notes = db.Column(db.TEXT, comment='备注')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)

    def __repr__(self):
        return f'<GoalProgress {self.goal_id}>'


# ================================================================
# 向后兼容别名
# ================================================================
# 为了兼容原有项目的导入语句，添加以下别名
# 原有项目使用单数类名，新项目使用复数类名

# 核心用户相关
User = Users  # 原有项目使用 User（单数）
UserProfile = UserProfile  # 已经是正确的类名
PhysiologicalIndicators = PhysiologicalIndicators  # 已经是正确的类名

# 营养与食物相关
FoodCategory = FoodCategories  # 原有项目使用 FoodCategory（单数）
FoodNutritionInfo = FoodNutritionInfo  # 已经是正确的类名

# 健康管理相关
DietExercisePlan = DietExercisePlans  # 原有项目使用 DietExercisePlan（单数）
HealthAnalysisReport = HealthAnalysisReport  # 已经是正确的类名
WeightPrediction = WeightPredictions  # 原有项目使用 WeightPrediction（单数）
