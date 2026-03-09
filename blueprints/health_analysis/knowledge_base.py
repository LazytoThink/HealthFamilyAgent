"""
本地健康知识库
包含饮食、运动、疾病预防、健康指标等知识
"""

# ==================== 健康指标参考值 ====================

HEALTH_INDICATORS = {
    'blood_sugar': {
        'fasting': {
            'normal': {'min': 3.9, 'max': 6.1, 'unit': 'mmol/L'},
            'impaired': {'min': 6.1, 'max': 7.0, 'unit': 'mmol/L'},
            'diabetes': {'min': 7.0, 'max': float('inf'), 'unit': 'mmol/L'}
        },
        'postprandial_2h': {
            'normal': {'min': 3.9, 'max': 7.8, 'unit': 'mmol/L'},
            'impaired': {'min': 7.8, 'max': 11.1, 'unit': 'mmol/L'},
            'diabetes': {'min': 11.1, 'max': float('inf'), 'unit': 'mmol/L'}
        }
    },
    'blood_pressure': {
        'optimal': {'systolic_min': 90, 'systolic_max': 120, 'diastolic_min': 60, 'diastolic_max': 80},
        'normal': {'systolic_min': 120, 'systolic_max': 129, 'diastolic_min': 80, 'diastolic_max': 84},
        'elevated': {'systolic_min': 130, 'systolic_max': 139, 'diastolic_min': 85, 'diastolic_max': 89},
        'hypertension_stage1': {'systolic_min': 140, 'systolic_max': 159, 'diastolic_min': 90, 'diastolic_max': 99},
        'hypertension_stage2': {'systolic_min': 160, 'systolic_max': float('inf'), 'diastolic_min': 100, 'diastolic_max': float('inf')}
    },
    'heart_rate': {
        'resting': {
            'normal': {'min': 60, 'max': 100, 'unit': 'bpm'},
            'bradycardia': {'min': 0, 'max': 60, 'unit': 'bpm'},
            'tachycardia': {'min': 100, 'max': float('inf'), 'unit': 'bpm'}
        }
    },
    'bmi': {
        'underweight': {'min': 0, 'max': 18.5, 'description': '偏瘦'},
        'normal': {'min': 18.5, 'max': 24, 'description': '正常'},
        'overweight': {'min': 24, 'max': 28, 'description': '超重'},
        'obese': {'min': 28, 'max': float('inf'), 'description': '肥胖'}
    },
    'cholesterol': {
        'total': {'ideal': '<5.2', 'borderline': '5.2-6.2', 'high': '>6.2', 'unit': 'mmol/L'},
        'ldl': {'optimal': '<2.6', 'borderline': '2.6-4.1', 'high': '>4.1', 'unit': 'mmol/L'},
        'hdl': {'low': '<1.0', 'normal': '1.0-1.5', 'high': '>1.5', 'unit': 'mmol/L'}
    }
}

# ==================== 饮食知识库 ====================

NUTRIENTS = {
    'carbohydrates': {
        'name': '碳水化合物',
        'daily_recommendation': '45-65% 的总热量',
        'function': '提供能量，维持大脑和神经系统功能',
        'good_sources': ['全谷物', '蔬菜', '水果', '豆类'],
        'warnings': '过量可能导致血糖升高，不足可能导致低血糖'
    },
    'protein': {
        'name': '蛋白质',
        'daily_recommendation': '10-35% 的总热量（约0.8-1.2克/公斤体重）',
        'function': '构建和修复组织，支持免疫系统',
        'good_sources': ['瘦肉', '鱼类', '鸡蛋', '豆制品', '奶制品'],
        'warnings': '过量可能增加肾脏负担，不足可能导致肌肉流失'
    },
    'fat': {
        'name': '脂肪',
        'daily_recommendation': '20-35% 的总热量',
        'function': '提供能量，帮助吸收脂溶性维生素，保护器官',
        'good_sources': ['橄榄油', '坚果', '鱼类', '牛油果'],
        'warnings': '过量可能导致肥胖和心血管疾病，应选择健康脂肪'
    },
    'fiber': {
        'name': '膳食纤维',
        'daily_recommendation': '25-35克/天',
        'function': '促进消化，控制血糖和胆固醇',
        'good_sources': ['全谷物', '蔬菜', '水果', '豆类'],
        'warnings': '过量可能导致腹胀，应逐渐增加摄入量'
    },
    'sodium': {
        'name': '钠',
        'daily_recommendation': '<2000毫克/天',
        'function': '维持体液平衡和神经功能',
        'good_sources': ['食盐', '腌制食品', '加工食品'],
        'warnings': '过量可能导致高血压'
    },
    'calcium': {
        'name': '钙',
        'daily_recommendation': '1000-1200毫克/天',
        'function': '骨骼健康，肌肉功能，神经传导',
        'good_sources': ['奶制品', '绿叶蔬菜', '豆制品', '坚果'],
        'warnings': '不足可能导致骨质疏松'
    },
    'iron': {
        'name': '铁',
        'daily_recommendation': '男性8毫克/天，女性18毫克/天',
        'function': '形成血红蛋白，运输氧气',
        'good_sources': ['红肉', '禽类', '鱼类', '豆类', '绿叶蔬菜'],
        'warnings': '不足可能导致贫血'
    }
}

# 食物热量数据库（每100克）
FOOD_CALORIES = {
    # 谷物类
    '米饭': 116, '面条': 137, '面包': 265, '燕麦': 389, '全麦面包': 247,
    # 蔬菜类
    '菠菜': 23, '西兰花': 34, '胡萝卜': 41, '土豆': 77, '番茄': 18,
    '黄瓜': 16, '白菜': 17, '芹菜': 16, '茄子': 25, '青椒': 31,
    # 水果类
    '苹果': 52, '香蕉': 89, '橙子': 47, '葡萄': 69, '草莓': 32,
    '西瓜': 30, '梨': 57, '桃子': 39, '猕猴桃': 61, '蓝莓': 57,
    # 肉类
    '鸡胸肉': 165, '瘦猪肉': 143, '瘦牛肉': 250, '鱼肉': 140, '虾': 85,
    # 蛋奶豆类
    '鸡蛋': 155, '牛奶': 54, '酸奶': 59, '豆腐': 76, '豆浆': 33,
    # 坚果类
    '核桃': 654, '杏仁': 579, '花生': 567, '腰果': 553,
    # 其他
    '橄榄油': 884, '黄油': 717, '蜂蜜': 304, '巧克力': 546
}

# 饮食建议模板
DIET_RECOMMENDATIONS = {
    'diabetes': {
        'general': '选择低升糖指数（GI）食物，控制碳水化合物摄入',
        'foods_to_eat': ['全谷物', '非淀粉类蔬菜', '瘦肉', '鱼类', '豆类'],
        'foods_to_avoid': ['精制糖', '甜食', '含糖饮料', '精制谷物'],
        'meal_tips': '每餐包含蛋白质、膳食纤维和健康脂肪，有助于控制血糖'
    },
    'hypertension': {
        'general': '减少钠盐摄入，增加钾、镁、钙摄入',
        'foods_to_eat': ['富含钾的食物（香蕉、土豆）', '低脂奶制品', '蔬菜', '水果', '全谷物'],
        'foods_to_avoid': ['高盐食品', '腌制食品', '加工肉类', '含钠调味品'],
        'meal_tips': '使用香草和香料替代盐调味，限制酒精摄入'
    },
    'obesity': {
        'general': '控制总热量摄入，增加膳食纤维和蛋白质',
        'foods_to_eat': ['高纤维食物', '瘦肉蛋白', '低糖水果', '非淀粉类蔬菜'],
        'foods_to_avoid': ['高热量食物', '油炸食品', '甜食', '含糖饮料'],
        'meal_tips': '每餐控制在八分饱，细嚼慢咽，多喝水'
    },
    'normal': {
        'general': '保持均衡饮食，多样化摄入',
        'foods_to_eat': ['全谷物', '蔬菜', '水果', '瘦肉', '奶制品', '健康脂肪'],
        'foods_to_avoid': ['过量加工食品', '高糖食品', '高盐食品'],
        'meal_tips': '遵循"膳食宝塔"原则，合理搭配各类食物'
    }
}

# ==================== 运动知识库 ====================

EXERCISE_TYPES = {
    'aerobic': {
        'name': '有氧运动',
        'description': '提高心肺功能，燃烧脂肪',
        'examples': ['快走', '跑步', '游泳', '骑自行车', '跳绳'],
        'calories_burn_per_10min': {
            'light': 50,
            'moderate': 100,
            'vigorous': 150
        },
        'benefits': ['改善心血管健康', '降低血压', '控制体重', '提升情绪'],
        'recommendation': '每周至少150分钟中等强度或75分钟高强度'
    },
    'strength': {
        'name': '力量训练',
        'description': '增加肌肉质量，提高代谢',
        'examples': ['举重', '俯卧撑', '深蹲', '引体向上', '哑铃训练'],
        'calories_burn_per_10min': {
            'light': 40,
            'moderate': 80,
            'vigorous': 120
        },
        'benefits': ['增加骨密度', '改善体态', '提高代谢率', '增强功能性力量'],
        'recommendation': '每周2-3次，每次20-30分钟'
    },
    'flexibility': {
        'name': '柔韧性训练',
        'description': '提高关节活动度，减少受伤风险',
        'examples': ['瑜伽', '拉伸', '普拉提', '太极'],
        'calories_burn_per_10min': {
            'light': 30,
            'moderate': 50,
            'vigorous': 80
        },
        'benefits': ['改善姿势', '减少压力', '提高血液循环', '预防受伤'],
        'recommendation': '每天或每周2-3次，每次10-15分钟'
    },
    'balance': {
        'name': '平衡训练',
        'description': '提高身体稳定性，预防跌倒',
        'examples': ['单脚站立', '平衡球训练', '太极', '瑜伽平衡姿势'],
        'calories_burn_per_10min': {
            'light': 20,
            'moderate': 40,
            'vigorous': 60
        },
        'benefits': ['预防跌倒', '改善协调性', '增强核心稳定性'],
        'recommendation': '每周2-3次，每次10-15分钟'
    }
}

# 运动计划模板
EXERCISE_PLANS = {
    'beginner': {
        'level': '初级',
        'goals': ['建立运动习惯', '提高心肺功能', '增强基础力量'],
        'weekly_plan': [
            {'day': '周一', 'type': '有氧', 'duration': '20分钟', 'intensity': '中等', 'activity': '快走'},
            {'day': '周二', 'type': '力量', 'duration': '20分钟', 'intensity': '低', 'activity': '基础力量训练'},
            {'day': '周三', 'type': '休息', 'duration': '0分钟', 'intensity': '无', 'activity': '休息或轻度拉伸'},
            {'day': '周四', 'type': '有氧', 'duration': '20分钟', 'intensity': '中等', 'activity': '慢跑或游泳'},
            {'day': '周五', 'type': '力量', 'duration': '20分钟', 'intensity': '低', 'activity': '基础力量训练'},
            {'day': '周六', 'type': '柔韧性', 'duration': '30分钟', 'intensity': '低', 'activity': '瑜伽或拉伸'},
            {'day': '周日', 'type': '休息', 'duration': '0分钟', 'intensity': '无', 'activity': '休息'}
        ]
    },
    'intermediate': {
        'level': '中级',
        'goals': ['提高心肺耐力', '增加肌肉力量', '改善身体成分'],
        'weekly_plan': [
            {'day': '周一', 'type': '有氧', 'duration': '30分钟', 'intensity': '高', 'activity': '跑步或骑行'},
            {'day': '周二', 'type': '力量', 'duration': '40分钟', 'intensity': '中等', 'activity': '上肢训练'},
            {'day': '周三', 'type': '有氧', 'duration': '30分钟', 'intensity': '中等', 'activity': '游泳或跳绳'},
            {'day': '周四', 'type': '力量', 'duration': '40分钟', 'intensity': '中等', 'activity': '下肢训练'},
            {'day': '周五', 'type': '有氧', 'duration': '30分钟', 'intensity': '高', 'activity': 'HIIT训练'},
            {'day': '周六', 'type': '柔韧性', 'duration': '30分钟', 'intensity': '中等', 'activity': '瑜伽或普拉提'},
            {'day': '周日', 'type': '休息', 'duration': '0分钟', 'intensity': '无', 'activity': '积极休息或轻度活动'}
        ]
    },
    'advanced': {
        'level': '高级',
        'goals': ['达到最高运动表现', '全面身体素质', '竞技水平'],
        'weekly_plan': [
            {'day': '周一', 'type': '力量', 'duration': '60分钟', 'intensity': '高', 'activity': '全身训练'},
            {'day': '周二', 'type': '有氧', 'duration': '45分钟', 'intensity': '高', 'activity': '间歇训练'},
            {'day': '周三', 'type': '力量', 'duration': '60分钟', 'intensity': '高', 'activity': '下肢训练'},
            {'day': '周四', 'type': '有氧', 'duration': '45分钟', 'intensity': '中等', 'activity': '耐力训练'},
            {'day': '周五', 'type': '力量', 'duration': '60分钟', 'intensity': '高', 'activity': '上肢训练'},
            {'day': '周六', 'type': '混合', 'duration': '90分钟', 'intensity': '高', 'activity': '综合训练'},
            {'day': '周日', 'type': '恢复', 'duration': '30分钟', 'intensity': '低', 'activity': '恢复性训练'}
        ]
    }
}

# ==================== 疾病预防知识库 ====================

DISEASE_PREVENTION = {
    'diabetes': {
        'name': '糖尿病',
        'risk_factors': ['超重/肥胖', '家族史', '高血压', '高血脂', '缺乏运动', '不健康饮食'],
        'symptoms': ['多饮', '多尿', '多食', '体重下降', '疲劳', '视力模糊'],
        'prevention': ['控制体重', '规律运动', '健康饮食', '定期体检', '戒烟限酒'],
        'management': ['监测血糖', '按时服药', '饮食控制', '规律运动', '足部护理']
    },
    'hypertension': {
        'name': '高血压',
        'risk_factors': ['超重/肥胖', '高盐饮食', '缺乏运动', '饮酒', '压力', '家族史'],
        'symptoms': ['头痛', '头晕', '心悸', '耳鸣', '视力模糊', '疲劳'],
        'prevention': ['控制体重', '减少盐摄入', '规律运动', '限制酒精', '管理压力'],
        'management': ['定期监测血压', '按时服药', '低盐饮食', '规律运动', '戒烟限酒']
    },
    'heart_disease': {
        'name': '心脏病',
        'risk_factors': ['高血压', '高血脂', '糖尿病', '吸烟', '肥胖', '缺乏运动', '家族史'],
        'symptoms': ['胸痛', '气短', '心悸', '疲劳', '头晕', '水肿'],
        'prevention': ['控制血压血脂', '戒烟', '健康饮食', '规律运动', '控制体重', '管理压力'],
        'management': ['按时服药', '定期检查', '低脂低盐饮食', '适度运动', '戒烟限酒']
    },
    'obesity': {
        'name': '肥胖',
        'risk_factors': ['不健康饮食', '缺乏运动', '遗传因素', '睡眠不足', '压力'],
        'symptoms': ['体重超标', '疲劳', '呼吸困难', '关节疼痛', '睡眠呼吸暂停'],
        'prevention': ['均衡饮食', '规律运动', '控制热量摄入', '充足睡眠', '管理压力'],
        'management': ['减重计划', '营养咨询', '运动处方', '行为干预', '必要时药物治疗']
    },
    'cancer': {
        'name': '癌症',
        'risk_factors': ['吸烟', '饮酒', '不健康饮食', '缺乏运动', '肥胖', '紫外线暴露', '家族史'],
        'symptoms': ['体重下降', '疲劳', '疼痛', '肿块', '出血', '症状持续不缓解'],
        'prevention': ['戒烟', '限酒', '健康饮食', '规律运动', '控制体重', '避免紫外线'],
        'management': ['早期筛查', '规范治疗', '心理支持', '营养支持', '康复训练']
    }
}

# ==================== 年龄段健康建议 ====================

AGE_GROUPS = {
    'children': {
        'range': '0-18岁',
        'dietary_focus': '均衡营养，充足蛋白质和钙质',
        'exercise_focus': '多样化运动，培养运动习惯',
        'health_concerns': ['生长发育', '视力保护', '口腔健康']
    },
    'adults': {
        'range': '19-60岁',
        'dietary_focus': '控制热量，均衡营养',
        'exercise_focus': '有氧运动为主，配合力量训练',
        'health_concerns': ['慢性病预防', '压力管理', '睡眠质量']
    },
    'seniors': {
        'range': '60岁以上',
        'dietary_focus': '高蛋白、高钙、高纤维',
        'exercise_focus': '低强度运动，平衡训练',
        'health_concerns': ['骨质疏松', '心血管健康', '认知功能']
    }
}

# ==================== 特殊人群健康建议 ====================

SPECIAL_POPULATIONS = {
    'pregnant': {
        'dietary_notes': '增加叶酸、铁、钙摄入，避免生食',
        'exercise_notes': '适度运动，避免剧烈运动',
        'precautions': ['避免接触有害物质', '定期产检', '保持良好情绪']
    },
    'elderly': {
        'dietary_notes': '易消化食物，充足蛋白质和钙质',
        'exercise_notes': '低强度运动，注重平衡训练',
        'precautions': ['注意防跌倒', '定期体检', '保持社交活动']
    },
    'chronic_disease': {
        'dietary_notes': '根据疾病类型调整饮食',
        'exercise_notes': '在医生指导下进行运动',
        'precautions': ['遵医嘱用药', '定期监测', '及时就医']
    }
}

# ==================== 辅助函数 ====================

def get_bmi_status(bmi):
    """根据BMI值判断体重状态"""
    for status, range_info in HEALTH_INDICATORS['bmi'].items():
        if range_info['min'] <= bmi < range_info['max']:
            return {
                'status': status,
                'description': range_info['description']
            }
    return {'status': 'unknown', 'description': '未知'}

def get_blood_sugar_status(sugar_level, type='fasting'):
    """根据血糖值判断血糖状态"""
    if type not in HEALTH_INDICATORS['blood_sugar']:
        return 'unknown'
    
    ranges = HEALTH_INDICATORS['blood_sugar'][type]
    for status, range_info in ranges.items():
        if range_info['min'] <= sugar_level < range_info['max']:
            return status
    return 'unknown'

def get_blood_pressure_status(systolic, diastolic):
    """根据血压值判断血压状态"""
    bp_info = HEALTH_INDICATORS['blood_pressure']
    
    if systolic < 90 or diastolic < 60:
        return 'low'
    elif systolic >= 160 or diastolic >= 100:
        return 'hypertension_stage2'
    elif systolic >= 140 or diastolic >= 90:
        return 'hypertension_stage1'
    elif systolic >= 130 or diastolic >= 85:
        return 'elevated'
    elif systolic >= 120 or diastolic >= 80:
        return 'normal'
    else:
        return 'optimal'

def calculate_daily_calories(weight, height, age, gender, activity_level):
    """计算每日推荐热量摄入（使用Mifflin-St Jeor公式）"""
    # 基础代谢率（BMR）
    if gender == 'male':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    
    # 活动系数
    activity_factors = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very_active': 1.9
    }
    
    return bmr * activity_factors.get(activity_level, 1.2)

def get_exercise_plan_by_level(level):
    """根据运动水平获取运动计划"""
    if level not in EXERCISE_PLANS:
        level = 'beginner'
    return EXERCISE_PLANS[level]
