"""
AI健康分析服务
调用OpenRouter API进行健康分析和计划生成
"""

import sys
import io
import json
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from flask import current_app

# 设置标准输出编码为 UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')


class HealthAIAnalyzer:
    """健康AI分析器"""

    def __init__(self):
        self.api_key = current_app.config.get('OPENROUTER_API_KEY', '')
        self.base_url = current_app.config.get('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
        self.model = current_app.config.get('OPENROUTER_MODEL', 'deepseek/deepseek-chat')

        # 创建带重试机制的会话
        self.session = self._create_session()

    def _create_session(self):
        """创建带有重试机制和SSL配置的会话"""
        session = requests.Session()

        # 配置重试策略
        retry_strategy = Retry(
            total=3,  # 总共重试3次
            backoff_factor=1,  # 重试间隔：1, 2, 4秒
            status_forcelist=[429, 500, 502, 503, 504],  # 这些状态码触发重试
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST"]  # 允许重试的方法
        )

        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=10,
            pool_maxsize=10
        )

        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def _call_api(self, messages, temperature=0.7, max_tokens=2000):
        """调用OpenRouter API"""
        if not self.api_key:
            return {"error": "API密钥未配置"}

        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'HTTP-Referer': 'http://localhost:5000',
            'X-Title': 'Healthoney',
            'User-Agent': 'Healthoney/1.0'
        }

        data = {
            'model': self.model,
            'messages': messages,
            'temperature': temperature,
            'max_tokens': max_tokens
        }

        try:
            response = self.session.post(
                f'{self.base_url}/chat/completions',
                headers=headers,
                json=data,  # 使用 json 参数，让 requests 自动处理编码
                timeout=120,
                verify=False
            )
            response.raise_for_status()
            result = response.json()
            return result['choices'][0]['message']['content']
        except requests.exceptions.SSLError as e:
            return {"error": f"SSL连接失败: {str(e)}"}
        except requests.exceptions.Timeout as e:
            return {"error": f"请求超时: {str(e)}"}
        except requests.exceptions.ConnectionError as e:
            return {"error": f"网络连接错误: {str(e)}"}
        except requests.exceptions.HTTPError as e:
            return {"error": f"HTTP错误 {response.status_code}: {str(e)}"}
        except Exception as e:
            # 打印详细错误信息用于调试
            import traceback
            error_trace = traceback.format_exc()
            print(f"API调用异常详情:\n{error_trace}")
            return {"error": f"API调用失败: {str(e)}"}
            result = response.json()
            return result['choices'][0]['message']['content']
        except requests.exceptions.SSLError as e:
            return {"error": f"SSL连接失败: {str(e)}"}
        except requests.exceptions.Timeout as e:
            return {"error": f"请求超时: {str(e)}"}
        except requests.exceptions.ConnectionError as e:
            return {"error": f"网络连接错误: {str(e)}"}
        except requests.exceptions.HTTPError as e:
            return {"error": f"HTTP错误 {response.status_code}: {str(e)}"}
        except Exception as e:
            return {"error": f"API调用失败: {str(e)}"}
    
    def analyze_health(self, user_data, family_data=None):
        """
        分析用户健康状况
        
        Args:
            user_data: 用户健康数据字典
            family_data: 家庭健康数据列表
            
        Returns:
            健康分析报告JSON
        """
        # 构建提示词
        system_prompt = """你是一位专业的健康管理顾问，擅长分析个人和家庭健康数据，
并根据数据提供专业的健康建议、饮食计划和运动计划。

请基于提供的健康数据进行分析，并按照以下JSON格式返回结果：

{
    "overall_health_score": 85,
    "health_status": "良好",
    "main_health_concerns": [
        {
            "concern": "血压偏高",
            "severity": "moderate",
            "recommendation": "建议减少钠盐摄入，增加有氧运动"
        }
    ],
    "risk_factors": [
        {
            "factor": "家族高血压病史",
            "impact": "high",
            "mitigation": "定期监测血压，保持健康生活方式"
        }
    ],
    "recommendations": [
        "每天测量血压并记录",
        "每周进行至少150分钟中等强度有氧运动",
        "采用DASH饮食法（低钠、高钾、高钙）"
    ],
    "diet_recommendations": {
        "daily_calories": 1800,
        "macronutrients": {
            "carbohydrates": "50%",
            "protein": "20%",
            "fat": "30%"
        },
        "food_suggestions": [
            {"type": "早餐", "foods": ["全麦面包", "鸡蛋", "牛奶"], "calories": 350},
            {"type": "午餐", "foods": ["糙米饭", "鸡肉", "蔬菜"], "calories": 600},
            {"type": "晚餐", "foods": ["鱼", "蔬菜沙拉", "少量主食"], "calories": 500},
            {"type": "加餐", "foods": ["水果", "坚果"], "calories": 150}
        ],
        "foods_to_avoid": ["高盐食品", "油炸食品", "甜食"],
        "special_notes": "每餐控制盐摄入量不超过2克"
    },
    "exercise_recommendations": {
        "level": "moderate",
        "weekly_plan": [
            {"day": "周一", "type": "有氧", "activity": "快走30分钟", "calories": 150},
            {"day": "周三", "type": "有氧", "activity": "慢跑20分钟", "calories": 200},
            {"day": "周五", "type": "有氧", "activity": "游泳30分钟", "calories": 250},
            {"day": "周二/四/六", "type": "力量", "activity": "力量训练20分钟", "calories": 100}
        ],
        "exercise_types": ["有氧运动", "力量训练", "柔韧性训练"],
        "tips": ["运动前后充分热身和拉伸", "循序渐进增加强度"]
    },
    "monitoring_plan": {
        "daily": ["测量血压", "记录饮食"],
        "weekly": ["测量体重", "总结运动量"],
        "monthly": ["全面体检", "评估健康目标"]
    }
}

分析时请考虑：
1. 用户的年龄、性别、身高、体重、BMI等基础信息
2. 血压、血糖、心率、睡眠、步数等健康指标
3. 家族病史和遗传风险
4. 生活习惯（饮食、运动、睡眠）
5. 给出具体的、可执行的建议和计划"""

        user_prompt = f"""
请分析以下用户的健康状况：

【用户基本信息】
- 姓名: {user_data.get('username', '未知')}
- 年龄: {user_data.get('age', 0)}岁
- 性别: {user_data.get('gender', '未知')}
- 身高: {user_data.get('height', 0)}cm
- 体重: {user_data.get('weight', 0)}kg
- BMI: {user_data.get('bmi', 0)}

【健康指标（最近30天平均）】
- 血压: {user_data.get('avg_bp_sys', 0)}/{user_data.get('avg_bp_dia', 0)} mmHg
- 血糖: {user_data.get('avg_blood_sugar', 0)} mmol/L
- 心率: {user_data.get('avg_heart_rate', 0)} bpm
- 睡眠: {user_data.get('avg_sleep', 0)}小时/天
- 步数: {user_data.get('avg_steps', 0)}步/天

【健康状况】
- 血压状态: {user_data.get('bp_status', '未知')}
- 血糖状态: {user_data.get('blood_sugar_status', '未知')}
- 心率状态: {user_data.get('heart_rate_status', '未知')}

【家族病史】"""
        
        if family_data:
            user_prompt += "\n"
            for history in family_data:
                user_prompt += f"- {history.get('relation', '未知')}: {history.get('disease_name', '未知')}（{history.get('disease_type', '未知')}）\n"
        else:
            user_prompt += "\n- 无家族病史记录"
        
        user_prompt += f"""

【生活习惯】
- 吸烟: {user_data.get('smoking_status', '未知')}
- 饮酒: {user_data.get('alcohol_consumption', '未知')}
- 运动频率: {user_data.get('exercise_frequency', '未知')}

【疾病史】
- 慢性疾病: {user_data.get('chronic_conditions', '无')}
- 过敏史: {user_data.get('allergies', '无')}

请基于以上信息，按照指定的JSON格式返回完整的健康分析报告。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        result = self._call_api(messages)
        
        # 尝试解析JSON
        try:
            if isinstance(result, str):
                # 提取JSON部分
                if "```json" in result:
                    json_str = result.split("```json")[1].split("```")[0].strip()
                elif "```" in result:
                    json_str = result.split("```")[1].split("```")[0].strip()
                else:
                    json_str = result
                return json.loads(json_str)
            else:
                return result
        except json.JSONDecodeError:
            # 如果解析失败，返回原始文本
            return {"raw_response": result, "error": "无法解析AI响应为JSON"}
    
    def generate_diet_plan(self, user_data, preferences=None):
        """
        生成个性化饮食计划
        
        Args:
            user_data: 用户数据
            preferences: 饮食偏好（素食、无麸质等）
            
        Returns:
            饮食计划JSON
        """
        system_prompt = """你是一位专业的营养师，擅长根据用户的健康状况和需求
制定个性化的饮食计划。

请按照以下JSON格式返回饮食计划：

{
    "plan_name": "高血压管理饮食计划",
    "daily_calories": 1800,
    "meal_plan": [
        {
            "meal": "早餐",
            "time": "07:00-08:00",
            "foods": [
                {"name": "全麦面包", "amount": "2片", "calories": 120},
                {"name": "水煮蛋", "amount": "1个", "calories": 70},
                {"name": "低脂牛奶", "amount": "250ml", "calories": 80},
                {"name": "苹果", "amount": "1个", "calories": 60}
            ],
            "total_calories": 330,
            "nutrition_notes": "提供优质蛋白质和膳食纤维"
        }
    ],
    "weekly_menu": [
        {
            "day": "周一",
            "meals": {
                "breakfast": "全麦面包+鸡蛋+牛奶+水果",
                "lunch": "糙米饭+鸡胸肉+蔬菜",
                "dinner": "鱼+蔬菜沙拉+少量主食"
            }
        }
    ],
    "nutritional_goals": {
        "carbohydrates": "50%",
        "protein": "20%",
        "fat": "30%",
        "fiber": "25-35g",
        "sodium": "<2000mg"
    },
    "food_groups": {
        "grains": ["全谷物", "糙米", "燕麦"],
        "proteins": ["瘦肉", "鱼类", "蛋类", "豆制品"],
        "vegetables": ["绿叶蔬菜", "十字花科蔬菜", "根茎类蔬菜"],
        "fruits": ["低糖水果", "浆果类"]
    },
    "foods_to_avoid": ["高盐食品", "加工肉类", "甜食"],
    "special_instructions": [
        "每餐控制盐摄入量不超过2克",
        "选择低升糖指数碳水化合物",
        "保证每餐有蔬菜"
    ],
    "shopping_list": ["全麦面包", "鸡蛋", "牛奶", "鸡胸肉", "鱼类", "蔬菜", "水果"]
}"""

        user_prompt = f"""
请为以下用户制定个性化饮食计划：

【用户信息】
- 年龄: {user_data.get('age', 0)}岁
- 性别: {user_data.get('gender', '未知')}
- 身高: {user_data.get('height', 0)}cm
- 体重: {user_data.get('weight', 0)}kg
- BMI: {user_data.get('bmi', 0)}
- 活动水平: {user_data.get('activity_level', '中等')}

【健康状况】
- 主要关注: {user_data.get('main_concern', '一般健康管理')}
- 血压状态: {user_data.get('bp_status', '正常')}
- 血糖状态: {user_data.get('blood_sugar_status', '正常')}
- 慢性疾病: {user_data.get('chronic_conditions', '无')}
- 过敏史: {user_data.get('allergies', '无')}

【饮食偏好】
"""
        if preferences:
            for key, value in preferences.items():
                user_prompt += f"- {key}: {value}\n"
        else:
            user_prompt += "- 无特殊饮食偏好"
        
        user_prompt += "\n请根据以上信息，制定一个科学、实用的饮食计划。"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        result = self._call_api(messages)
        
        try:
            if isinstance(result, str):
                if "```json" in result:
                    json_str = result.split("```json")[1].split("```")[0].strip()
                elif "```" in result:
                    json_str = result.split("```")[1].split("```")[0].strip()
                else:
                    json_str = result
                return json.loads(json_str)
            else:
                return result
        except json.JSONDecodeError:
            return {"raw_response": result, "error": "无法解析AI响应为JSON"}
    
    def generate_exercise_plan(self, user_data, fitness_level='beginner'):
        """
        生成个性化运动计划
        
        Args:
            user_data: 用户数据
            fitness_level: 运动水平（beginner/intermediate/advanced）
            
        Returns:
            运动计划JSON
        """
        system_prompt = """你是一位专业的健身教练，擅长根据用户的身体状况和运动水平
制定个性化的运动计划。

请按照以下JSON格式返回运动计划：

{
    "plan_name": "初级健身计划",
    "fitness_level": "beginner",
    "goals": ["建立运动习惯", "提高心肺功能", "增强基础力量"],
    "weekly_plan": [
        {
            "day": "周一",
            "activities": [
                {
                    "type": "有氧运动",
                    "activity": "快走",
                    "duration": 30,
                    "intensity": "中等",
                    "calories": 150,
                    "instructions": "保持心率在最大心率的50-60%"
                },
                {
                    "type": "拉伸",
                    "activity": "全身拉伸",
                    "duration": 10,
                    "intensity": "低",
                    "calories": 30,
                    "instructions": "重点拉伸下肢和背部"
                }
            ],
            "total_duration": 40,
            "total_calories": 180
        }
    ],
    "exercise_library": [
        {
            "name": "快走",
            "type": "有氧",
            "benefits": ["提高心肺功能", "燃烧脂肪"],
            "instructions": "保持自然步态，摆动双臂"
        }
    ],
    "weekly_goals": {
        "total_duration": "150分钟",
        "cardio_sessions": 3,
        "strength_sessions": 2,
        "flexibility_sessions": 2
    },
    "safety_notes": [
        "运动前充分热身5-10分钟",
        "运动后拉伸放松",
        "循序渐进，避免过度训练",
        "如有不适应立即停止"
    ],
    "progression_plan": [
        {"week": "1-2", "focus": "建立习惯", "intensity": "低"},
        {"week": "3-4", "focus": "提高强度", "intensity": "中"},
        {"week": "5-6", "focus": "增加多样性", "intensity": "中高"}
    ]
}"""

        user_prompt = f"""
请为以下用户制定个性化运动计划：

【用户信息】
- 年龄: {user_data.get('age', 0)}岁
- 性别: {user_data.get('gender', '未知')}
- 身高: {user_data.get('height', 0)}cm
- 体重: {user_data.get('weight', 0)}kg
- BMI: {user_data.get('bmi', 0)}
- 活动水平: {user_data.get('activity_level', '低')}

【健康状况】
- 主要关注: {user_data.get('main_concern', '一般健身')}
- 血压状态: {user_data.get('bp_status', '正常')}
- 心率状态: {user_data.get('heart_rate_status', '正常')}
- 慢性疾病: {user_data.get('chronic_conditions', '无')}

【运动偏好】
- 运动水平: {fitness_level}
- 偏好运动: {user_data.get('exercise_preference', '无')}

请根据以上信息，制定一个科学、安全、有效的运动计划。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        result = self._call_api(messages)
        
        try:
            if isinstance(result, str):
                if "```json" in result:
                    json_str = result.split("```json")[1].split("```")[0].strip()
                elif "```" in result:
                    json_str = result.split("```")[1].split("```")[0].strip()
                else:
                    json_str = result
                return json.loads(json_str)
            else:
                return result
        except json.JSONDecodeError:
            return {"raw_response": result, "error": "无法解析AI响应为JSON"}
