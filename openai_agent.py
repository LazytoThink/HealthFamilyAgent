"""
OpenRouter Agent - 家庭健康分析模块
使用OpenRouter API（支持多种模型如DeepSeek、Gemini等）分析家庭健康数据，生成健康报告和建议
"""

import json
import datetime
from models import db, Families, FamilyMembers, HealthDataDaily, FamilyMedicalHistory, GeneticRiskRecords
from sqlalchemy import text


class OpenRouterHealthAgent:
    """
    家庭健康分析Agent
    集成OpenRouter API进行智能健康分析
    """
    
    def __init__(self, api_key=None, base_url="https://openrouter.ai/api/v1", model="deepseek/deepseek-chat"):
        """
        初始化Agent
        
        Args:
            api_key: OpenRouter API密钥
            base_url: API基础URL（默认OpenRouter）
            model: 使用的模型（默认deepseek/deepseek-chat，也可用google/gemini-2.0-flash-exp等）
        """
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.client = None
        
        if api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(
                    base_url=base_url,
                    api_key=api_key
                )
                print(f"✓ OpenRouter Agent初始化成功（模型：{model}）")
            except ImportError:
                print("✗ 请先安装openai库: pip install openai")
    
    def _query_openrouter(self, prompt, temperature=0.7, max_tokens=2000):
        """
        查询OpenRouter API
        
        Args:
            prompt: 提示词
            temperature: 温度参数
            max_tokens: 最大token数
            
        Returns:
            AI回复内容
        """
        if not self.client:
            raise Exception("OpenRouter客户端未初始化，请提供有效的API密钥")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system", 
                        "content": "你是一个专业的家庭健康管理AI助手，基于医学知识为家庭成员提供健康分析和建议。回答需要准确、专业、实用。"
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenRouter API调用失败: {str(e)}")
    
    def _prepare_family_data(self, family_id):
        """
        准备家庭数据用于分析
        
        Args:
            family_id: 家庭ID
            
        Returns:
            包含家庭健康数据的字典
        """
        # 获取家庭信息
        family = Families.query.get(family_id)
        if not family:
            raise Exception("家庭不存在")
        
        # 获取家庭成员
        members_query = text("""
            SELECT fm.*, u.username, u.gender, YEAR(CURDATE()) - YEAR(u.date_of_birth) as age
            FROM family_members fm
            JOIN users u ON fm.user_id = u.user_id
            WHERE fm.family_id = :family_id AND fm.is_active = 1
        """)
        members = db.session.execute(members_query, {'family_id': family_id}).fetchall()
        
        # 获取近期健康数据（最近7天）
        health_data_query = text("""
            SELECT hd.*, u.username, fm.relationship
            FROM health_data_daily hd
            JOIN users u ON hd.user_id = u.user_id
            JOIN family_members fm ON hd.user_id = fm.user_id
            WHERE fm.family_id = :family_id 
              AND fm.is_active = 1
              AND hd.record_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
            ORDER BY hd.record_date DESC
        """)
        health_data = db.session.execute(health_data_query, {'family_id': family_id}).fetchall()
        
        # 获取家族病史
        medical_history = FamilyMedicalHistory.query.filter_by(family_id=family_id).all()
        
        # 获取遗传风险记录
        genetic_risks = GeneticRiskRecords.query.filter_by(family_id=family_id).all()
        
        return {
            'family': {
                'family_id': family.family_id,
                'family_name': family.family_name,
                'description': family.description
            },
            'members': [dict(m) for m in members],
            'health_data': [dict(h) for h in health_data],
            'medical_history': [
                {
                    'relation': h.relation_to_user,
                    'disease': h.disease_name,
                    'type': h.disease_type,
                    'age': h.diagnosis_age,
                    'genetic': h.is_genetic
                } for h in medical_history
            ],
            'genetic_risks': [
                {
                    'disease_type': r.disease_type,
                    'risk_level': r.risk_level,
                    'risk_score': r.risk_score
                } for r in genetic_risks
            ]
        }
    
    def analyze_family_health(self, family_id):
        """
        分析家庭健康状况
        
        Args:
            family_id: 家庭ID
            
        Returns:
            分析结果字典
        """
        # 准备数据
        data = self._prepare_family_data(family_id)
        
        # 构建分析提示词
        prompt = self._build_analysis_prompt(data)
        
        # 调用OpenRouter进行分析
        analysis_text = self._query_openrouter(prompt)
        
        # 解析AI回复
        analysis_result = self._parse_analysis_result(analysis_text)
        
        # 添加元数据
        analysis_result.update({
            'analysis_date': datetime.date.today(),
            'analysis_type': 'weekly',
            'family_id': family_id
        })
        
        return analysis_result
    
    def _build_analysis_prompt(self, data):
        """
        构建分析提示词
        
        Args:
            data: 家庭数据字典
            
        Returns:
            提示词字符串
        """
        family_info = f"""
家庭名称: {data['family']['family_name']}
家庭描述: {data['family']['description']}

家庭成员信息:
"""
        
        for member in data['members']:
            family_info += f"\n- {member['username']} ({member['relationship']}, {member['age']}岁, {member['gender']})"
        
        # 健康数据摘要
        health_summary = "\n\n近期健康数据摘要（最近7天）:\n"
        
        # 按成员统计
        member_stats = {}
        for record in data['health_data']:
            username = record['username']
            if username not in member_stats:
                member_stats[username] = {
                    'avg_heart_rate': [],
                    'total_steps': [],
                    'sleep_hours': [],
                    'bp_sys': [],
                    'bp_dia': []
                }
            
            if record['avg_heart_rate']:
                member_stats[username]['avg_heart_rate'].append(record['avg_heart_rate'])
            if record['total_steps']:
                member_stats[username]['total_steps'].append(record['total_steps'])
            if record['sleep_hours']:
                member_stats[username]['sleep_hours'].append(record['sleep_hours'])
            if record['avg_blood_pressure_sys']:
                member_stats[username]['bp_sys'].append(record['avg_blood_pressure_sys'])
            if record['avg_blood_pressure_dia']:
                member_stats[username]['bp_dia'].append(record['avg_blood_pressure_dia'])
        
        # 生成摘要
        for username, stats in member_stats.items():
            health_summary += f"\n{username}:\n"
            if stats['avg_heart_rate']:
                avg_hr = sum(stats['avg_heart_rate']) / len(stats['avg_heart_rate'])
                health_summary += f"  - 平均心率: {avg_hr:.1f} bpm\n"
            if stats['total_steps']:
                avg_steps = sum(stats['total_steps']) / len(stats['total_steps'])
                health_summary += f"  - 平均步数: {avg_steps:.0f} 步/天\n"
            if stats['sleep_hours']:
                avg_sleep = sum(stats['sleep_hours']) / len(stats['sleep_hours'])
                health_summary += f"  - 平均睡眠: {avg_sleep:.1f} 小时\n"
            if stats['bp_sys'] and stats['bp_dia']:
                avg_sys = sum(stats['bp_sys']) / len(stats['bp_sys'])
                avg_dia = sum(stats['bp_dia']) / len(stats['bp_dia'])
                health_summary += f"  - 平均血压: {avg_sys:.0f}/{avg_dia:.0f} mmHg\n"
        
        # 家族病史
        medical_history = "\n\n家族病史:\n"
        if data['medical_history']:
            for history in data['medical_history']:
                genetic_text = "遗传性疾病" if history['genetic'] else "非遗传性疾病"
                medical_history += f"- {history['relation']}: {history['disease']} ({genetic_text}, {history['age']}岁确诊)\n"
        else:
            medical_history += "暂无记录\n"
        
        # 遗传风险
        genetic_risks = "\n\n已识别的遗传风险:\n"
        if data['genetic_risks']:
            for risk in data['genetic_risks']:
                genetic_risks += f"- {risk['disease_type']}: {risk['risk_level']} 风险 (评分: {risk['risk_score']})\n"
        else:
            genetic_risks += "暂无评估\n"
        
        # 完整提示词
        full_prompt = f"""请基于以下家庭健康数据，进行全面的健康分析：

{family_info}
{health_summary}
{medical_history}
{genetic_risks}

请提供以下分析（以JSON格式返回）:

{{
  "overall_health_score": 0-100的整体健康评分,
  "health_summary": "整体健康状况总结（2-3句话）",
  "individual_analysis": [
    {{
      "username": "成员用户名",
      "health_status": "健康状态评估",
      "concerns": ["关注点1", "关注点2"],
      "recommendations": ["建议1", "建议2"]
    }}
  ],
  "family_concerns": ["家庭整体关注点1", "家庭整体关注点2"],
  "recommendations": [
    {{
      "type": "饮食/运动/医疗/生活方式",
      "content": "具体建议内容",
      "priority": "high/medium/low"
    }}
  ],
  "care_alerts": [
    {{
      "type": "medication/checkup/exercise/diet/abnormal_health",
      "target_user": "需要关怀的成员用户名",
      "message": "关怀提醒内容",
      "priority": "normal/high/urgent"
    }}
  ]
}}

要求:
1. 基于医学知识进行专业分析
2. 如果发现异常指标（如心率过高、血压异常、睡眠不足等），需要特别关注
3. 结合家族病史和遗传风险进行综合评估
4. 提供实用可行的建议
5. 如果发现需要医疗关注的情况，请在care_alerts中标记为high或urgent优先级
6. 只返回JSON，不要包含其他文字

请开始分析:"""

        return full_prompt
    
    def _parse_analysis_result(self, analysis_text):
        """
        解析AI分析结果
        
        Args:
            analysis_text: AI返回的文本
            
        Returns:
            解析后的字典
        """
        # 尝试提取JSON
        try:
            # 提取第一个{和最后一个}之间的内容
            start_idx = analysis_text.find('{')
            end_idx = analysis_text.rfind('}') + 1
            
            if start_idx != -1 and end_idx > start_idx:
                json_str = analysis_text[start_idx:end_idx]
                result = json.loads(json_str)
                return result
            else:
                # 如果没有找到JSON，返回默认结构
                return self._get_default_result(analysis_text)
        except json.JSONDecodeError as e:
            # JSON解析失败，返回默认结构
            print(f"JSON解析失败: {str(e)}")
            return self._get_default_result(analysis_text)
    
    def _get_default_result(self, analysis_text):
        """
        获取默认结果（当JSON解析失败时使用）
        
        Args:
            analysis_text: 原始AI回复
            
        Returns:
            默认结果字典
        """
        return {
            'overall_health_score': 75,
            'health_summary': analysis_text[:200] + "..." if len(analysis_text) > 200 else analysis_text,
            'individual_analysis': [],
            'family_concerns': [],
            'recommendations': [],
            'care_alerts': []
        }


# 全局函数：分析家庭健康（供routes.py调用）
def analyze_family_health(family_id, api_key=None, model="deepseek/deepseek-chat"):
    """
    分析家庭健康的全局函数
    
    Args:
        family_id: 家庭ID
        api_key: OpenRouter API密钥（可选，如果为None则从配置读取）
        model: 模型名称（默认deepseek/deepseek-chat）
    
    Returns:
        分析结果字典
    """
    # 从配置读取API密钥
    if not api_key:
        from flask import current_app
        api_key = current_app.config.get('OPENROUTER_API_KEY')
    
    if not api_key:
        raise Exception("未配置OpenRouter API密钥，请在app.py中添加OPENROUTER_API_KEY配置")
    
    # 创建Agent实例
    agent = OpenRouterHealthAgent(api_key=api_key, model=model)
    
    # 执行分析
    return agent.analyze_family_health(family_id)


if __name__ == "__main__":
    # 测试代码
    print("OpenRouter Agent模块已加载")
    print("使用方法：from openai_agent import analyze_family_health")
    print("配置：在app.py中设置 OPENROUTER_API_KEY")
