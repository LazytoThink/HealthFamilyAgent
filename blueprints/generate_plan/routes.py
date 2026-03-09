from flask import render_template, request, jsonify, session, Blueprint, redirect, url_for
from models import User, UserProfile, PhysiologicalIndicators, HealthAnalysisReport, DietExercisePlan, FoodNutritionInfo
from .common import OutputParser, extract_meal_plan
from database import db
import requests

from typing import Optional

# 创建蓝图实例
generate_plan_bp = Blueprint('generate_plan', __name__, template_folder='templates')

def calculate_percentage(numerator: int, denominator: Optional[int]) -> int:
    if denominator is None or denominator == 0:
        return 0
    return int((numerator / denominator) * 100)


@generate_plan_bp.route('/generate_plan')
def generate_plan():
    user_id = session.get('user_id')  # 从会话中获取当前用户的 ID
    if not user_id:
        return redirect(url_for('nutrition_storage_login.login'))
    
    user = User.query.get(user_id)  # 根据用户 ID 查询用户
    if not user:
        return redirect(url_for('nutrition_storage_login.login'))
    
    diet_plan = (DietExercisePlan.query
                 .filter_by(user_id=user_id)
                 .order_by(DietExercisePlan.generated_at.desc())
                 .first())
    
    # 如果用户没有饮食计划，使用默认数据
    if not diet_plan:
        # 创建默认的空数据
        default_menu = {
            "breakfast": {"燕麦粥": {"燕麦": 50, "牛奶": 200}},
            "lunch": {"鸡胸肉沙拉": {"鸡胸肉": 100, "蔬菜": 200}},
            "dinner": {"清蒸鱼": {"鱼": 150, "蔬菜": 200}},
            "snack": {"水果": {"苹果": 1}}
        }
        
        default_nutrition = {
            "卡路里": 1800,
            "蛋白质": 65,
            "脂肪": 55,
            "碳水化合物": 250,
            "膳食纤维": 25,
            "维生素A": 900,
            "胡萝卜素": 3000,
            "视黄醇单量": 900,
            "维生素B1": 1.2,
            "维生素B2": 1.3,
            "烟酸": 16,
            "维生素C": 90,
            "维生素E": 15,
            "胆固醇": 300,
            "钾": 3500,
            "钠": 2000,
            "钙": 800,
            "镁": 350,
            '铁': 15,
            '锰': 2.3,
            '锌': 11,
            '铜': 0.9,
            '磷': 700,
            "硒": 55
        }
        
        return render_template(
            'generate_plan/generate_plan.html',
            nutrition_data={
                "categories": list(default_nutrition.keys())[:19],
                "series": [
                    {"name": "目标值", "data": list(default_nutrition.values())[:19]},
                    {"name": "完成量", "data": list(default_nutrition.values())[:19]}
                ]
            },
            calorie_data={
                "categories": [{"value": 0.2, "color": "#1890ff"}, {"value": 0.8, "color": "#2fc25b"}, {"value": 1, "color": "#f04864"}],
                "series": [{"name": "完成率", "data": 0.8}]
            },
            calorie=default_nutrition["卡路里"],
            menu_data={"menu": default_menu, "options": {}},
            user=user,
            diet_plan=None,
            all_dishes={},
            nutrient_percentages={"热量": 80, "碳水化合物": 80, "蛋白质": 80, "脂肪": 80, "膳食纤维": 80}
        )
    
    # 如果有饮食计划数据，正常处理
    breakfast = OutputParser.extract_struct(diet_plan.breakfast_details, dict)
    lunch = OutputParser.extract_struct(diet_plan.lunch_details, dict)
    dinner = OutputParser.extract_struct(diet_plan.dinner_details, dict)
    snack = OutputParser.extract_struct(diet_plan.snacks_details, dict)
    # 在 blueprints/generate_plan/views.py 中修改
    if diet_plan and diet_plan.addition_options is not None:
        addition_options = OutputParser.extract_struct(diet_plan.addition_options, dict)
    else:
        addition_options = {}  # 或者提供一个合适的默认值
        # 也可以记录日志或采取其他处理措施
        print("Warning: diet_plan.addition_options is None")
    all_dishes = {}
    all_dishes.update(breakfast)
    all_dishes.update(lunch)
    all_dishes.update(dinner)
    all_dishes.update(snack)
    all_dishes.update(addition_options)

    menu_data = {
        "menu": {
            "breakfast": breakfast,
            "lunch": lunch,
            "dinner": dinner,
            "snack": snack
        },
        "options": all_dishes
    }

    # 计算营养总和
    nutrition_sum = calculate_nutrition_sum(menu_data.get("menu"))

    # 构建 nutrition_data
    nutrition_data = {
        "categories": ["维生素A", "胡萝卜素", "视黄醇单量", "维生素B1", "维生素B2", "烟酸", "维生素C", "维生素E",
                       "胆固醇", "钾", "钠", "钙", "镁", '铁', '锰', '锌', '铜', '磷', "硒"],
        "series": [
            {
                "name": "目标值",
                "data": [900, 3000, 900, 1.2, 1.3, 16, 90, 15, 300, 4700, 2300, 1000, 420, 18, 2.3, 11, 0.9, 700, 55]
            },
            {
                "name": "完成量",
                "data": [nutrition_sum.get("维生素A", 0), nutrition_sum.get("胡萝卜素", 0),
                         nutrition_sum.get("视黄醇单量", 0),
                         nutrition_sum.get("维生素B1", 0), nutrition_sum.get("维生素B2", 0),
                         nutrition_sum.get("烟酸", 0),
                         nutrition_sum.get("维生素C", 0), nutrition_sum.get("维生素E", 0),
                         nutrition_sum.get("胆固醇", 0),
                         nutrition_sum.get("钾", 0), nutrition_sum.get("钠", 0), nutrition_sum.get("钙", 0),
                         nutrition_sum.get("镁", 0), nutrition_sum.get("铁", 0), nutrition_sum.get("锰", 0),
                         nutrition_sum.get("锌", 0), nutrition_sum.get("铜", 0), nutrition_sum.get("磷", 0),
                         nutrition_sum.get("硒", 0)]
            }
        ]
    }

    calorie_data = {
        "categories": [{"value": 0.2, "color": "#1890ff"}, {"value": 0.8, "color": "#2fc25b"},
                       {"value": 1, "color": "#f04864"}],
        "series": [
            {
                "name": "完成率",
                "data": nutrition_sum.get("卡路里", 0) / diet_plan.daily_caloric_intake
            }
        ]
    }
    # 计算营养成分百分比
    nutrient_percentages = {
        "热量": int((nutrition_sum.get("卡路里", 0) / diet_plan.daily_caloric_intake) * 100),
        "碳水化合物": int((nutrition_sum.get("碳水化合物", 0) / diet_plan.carbohydrate_intake) * 100),
        "蛋白质": int((nutrition_sum.get("蛋白质", 0) / diet_plan.protein_intake) * 100),
        "脂肪": int((nutrition_sum.get("脂肪", 0) / diet_plan.fat_intake) * 100),
        "膳食纤维": calculate_percentage(nutrition_sum.get("膳食纤维", 0), diet_plan.dietary_fibre_intake)
    }

    return render_template('generate_plan/generate_plan.html', nutrition_data=nutrition_data, calorie_data=calorie_data,
                           calorie=nutrition_sum.get("卡路里", 0), menu_data=menu_data, user=user, diet_plan=diet_plan,
                           all_dishes=all_dishes, nutrient_percentages=nutrient_percentages)


# 查询食物营养成分的函数
def get_nutrition_data(dish_data):
    # 初始化营养成分字典
    nutrition_sum = {
        "卡路里": 0, "蛋白质": 0, "膳食纤维": 0, "脂肪": 0, "碳水化合物": 0, "维生素A": 0, "胡萝卜素": 0,
        "视黄醇单量": 0, "维生素B1": 0, "维生素B2": 0, "烟酸": 0, "维生素C": 0,
        "维生素E": 0, "胆固醇": 0, "钾": 0, "钠": 0, "钙": 0, "镁": 0, '铁': 0, '锰': 0, '锌': 0, '铜': 0, '磷': 0,
        "硒": 0
    }

    # 遍历 dish_data 中的每个食材及其用量
    for ingredient, quantity in dish_data.items():
        # 查询数据库，获取食材的营养成分
        food_info = FoodNutritionInfo.query.filter(FoodNutritionInfo.name.like(f'%{ingredient}%')).first()

        if food_info:
            # 计算每种营养成分的总量
            nutrition_sum["卡路里"] += food_info.kcal * quantity / 100
            nutrition_sum["蛋白质"] += food_info.protein * quantity / 100
            nutrition_sum["膳食纤维"] += food_info.vitamin_a * quantity / 100
            nutrition_sum["脂肪"] += food_info.fat * quantity / 100
            nutrition_sum["碳水化合物"] += food_info.carbohydrates * quantity / 100
            nutrition_sum["维生素A"] += food_info.vitamin_a * quantity / 100
            nutrition_sum["胡萝卜素"] += food_info.carotene * quantity / 100
            nutrition_sum["视黄醇单量"] += food_info.retinol * quantity / 100
            nutrition_sum["维生素B1"] += food_info.vitamin_b1 * quantity / 100
            nutrition_sum["维生素B2"] += food_info.vitamin_b2 * quantity / 100
            nutrition_sum["烟酸"] += food_info.niacin * quantity / 100
            nutrition_sum["维生素C"] += food_info.vitamin_c * quantity / 100
            nutrition_sum["维生素E"] += food_info.vitamin_e * quantity / 100
            nutrition_sum["胆固醇"] += food_info.cholesterol * quantity / 100
            nutrition_sum["钾"] += food_info.potassium * quantity / 100
            nutrition_sum["钠"] += food_info.sodium * quantity / 100
            nutrition_sum["钙"] += food_info.calcium * quantity / 100
            nutrition_sum["镁"] += food_info.magnesium * quantity / 100
            nutrition_sum["铁"] += food_info.iron * quantity / 100
            nutrition_sum["锰"] += food_info.manganese * quantity / 100
            nutrition_sum["锌"] += food_info.zinc * quantity / 100
            nutrition_sum["铜"] += food_info.copper * quantity / 100
            nutrition_sum["磷"] += food_info.phosphorus * quantity / 100
            nutrition_sum["硒"] += food_info.selenium * quantity / 100

    return nutrition_sum


# 计算营养总和的函数
def calculate_nutrition_sum(menu_data):
    nutrition_sum = {
        "卡路里": 0, "蛋白质": 0, "膳食纤维": 0, "脂肪": 0, "碳水化合物": 0, "维生素A": 0, "胡萝卜素": 0,
        "视黄醇单量": 0, "维生素B1": 0, "维生素B2": 0, "烟酸": 0, "维生素C": 0,
        "维生素E": 0,
        "胆固醇": 0, "钾": 0, "钠": 0, "钙": 0, "镁": 0, '铁': 0, '锰': 0, '锌': 0, '铜': 0, '磷': 0, "硒": 0
    }

    for meal, dishes in menu_data.items():
        for dish, ingredients in dishes.items():
            nutrition_data = get_nutrition_data(ingredients)
            for nutrient, value in nutrition_data.items():
                nutrition_sum[nutrient] += value

    return nutrition_sum


@generate_plan_bp.route('/update-menu', methods=['POST'])
def update_menu():
    user_id = session.get('user_id')  # 从会话中获取当前用户的 ID
    diet_plan = (DietExercisePlan.query
                 .filter_by(user_id=user_id)
                 .order_by(DietExercisePlan.generated_at.desc())
                 .first())
    data = request.get_json()
    menu_data = data.get('menu', {})

    # 计算营养总和
    nutrition_sum = calculate_nutrition_sum(menu_data)

    # 构建 nutrition_data
    nutrition_data = {
        "categories": ["维生素A", "胡萝卜素", "视黄醇单量", "维生素B1", "维生素B2", "烟酸", "维生素C", "维生素E",
                       "胆固醇", "钾", "钠", "钙", "镁", '铁', '锰', '锌', '铜', '磷', "硒"],
        "series": [
            {
                "name": "目标值",
                "data": [900, 3000, 900, 1.2, 1.3, 16, 90, 15, 300, 4700, 2300, 1000, 420, 18, 2.3, 11, 0.9, 700, 55]
            },
            {
                "name": "完成量",
                "data": [nutrition_sum.get("维生素A", 0), nutrition_sum.get("胡萝卜素", 0),
                         nutrition_sum.get("视黄醇单量", 0),
                         nutrition_sum.get("维生素B1", 0), nutrition_sum.get("维生素B2", 0),
                         nutrition_sum.get("烟酸", 0),
                         nutrition_sum.get("维生素C", 0), nutrition_sum.get("维生素E", 0),
                         nutrition_sum.get("胆固醇", 0),
                         nutrition_sum.get("钾", 0), nutrition_sum.get("钠", 0), nutrition_sum.get("钙", 0),
                         nutrition_sum.get("镁", 0), nutrition_sum.get("铁", 0), nutrition_sum.get("锰", 0),
                         nutrition_sum.get("锌", 0), nutrition_sum.get("铜", 0), nutrition_sum.get("磷", 0),
                         nutrition_sum.get("硒", 0)]
            }
        ]
    }

    calorie_data = {
        "categories": [{"value": 0.2, "color": "#1890ff"}, {"value": 0.8, "color": "#2fc25b"},
                       {"value": 1, "color": "#f04864"}],
        "series": [
            {
                "name": "完成率",
                "data": nutrition_sum.get("卡路里", 0) / diet_plan.daily_caloric_intake
            }
        ]
    }

    # 计算营养成分百分比
    nutrient_percentages = {
        "热量": int((nutrition_sum.get("卡路里", 0) / diet_plan.daily_caloric_intake) * 100),
        "碳水化合物": int((nutrition_sum.get("碳水化合物", 0) / diet_plan.carbohydrate_intake) * 100),
        "蛋白质": int((nutrition_sum.get("蛋白质", 0) / diet_plan.protein_intake) * 100),
        "脂肪": int((nutrition_sum.get("脂肪", 0) / diet_plan.fat_intake) * 100),
        "膳食纤维": calculate_percentage(nutrition_sum.get("膳食纤维", 0), diet_plan.dietary_fibre_intake)
    }

    return jsonify({
        'nutrition_data': nutrition_data,
        'calorie_data': calorie_data,
        'calorie': nutrition_sum.get("卡路里", 0),
        'menu_data': menu_data,
        'nutrient_percentages': nutrient_percentages
    })


@generate_plan_bp.route('/send_data', methods=['POST'])
def send_data():
    """生成个性化饮食计划"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'User not logged in'}), 401
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    user_profile = UserProfile.query.filter_by(user_id=user.user_id).first()
    physiological_indicators = (PhysiologicalIndicators.query
                                .filter_by(user_id=user_id)
                                .order_by(PhysiologicalIndicators.measurement_date.desc())
                                .first())
    
    if not user_profile or not physiological_indicators:
        return jsonify({'error': 'User profile or physiological indicators not found'}), 404

    # 获取前端传来的 want_eat 数据
    want_eat = request.form.get('want_eat', '')

    # 构建 prompt（简化版本，实际应该调用 AI API）
    prompt = (f"user_id：{user_id};性别：{user.gender}；饮食偏好：{user_profile.dietary_preference}，{want_eat}；"
              f"身高：{user_profile.height}cm；体重：{physiological_indicators.weight}kg；"
              f"血压：{physiological_indicators.blood_pressure_sys}/{physiological_indicators.blood_pressure_dia}mmHg；"
              f"血糖：{physiological_indicators.random_blood_glucose}mmol/L；")

    print("当前提示词：" + prompt)

    # TODO: 调用大语言模型 API 生成计划
    # 这里需要根据实际使用的 API（FastGPT 或 OpenRouter）实现
    # api_url = current_app.config.get('FASTGPT_API_URL')
    # api_key = current_app.config.get('FASTGPT_API_KEY')
    
    # 临时返回成功响应（实际应该调用 API）
    return jsonify({'success': 'Data processed successfully', 'message': 'AI plan generation - coming soon'}), 200
