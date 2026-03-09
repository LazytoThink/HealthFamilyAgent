"""
模拟健康数据生成器
用于生成逼真的健康数据（心率、步数、血压等），供演示和测试使用
"""

import random
import json
from datetime import datetime, timedelta
from models import db, HealthDataDaily, Users, FamilyMembers
from sqlalchemy import text


class MockHealthDataGenerator:
    """
    模拟健康数据生成器
    """
    
    # 年龄相关的健康基准值
    AGE_BENCHMARKS = {
        'young': {  # 18-30岁
            'avg_heart_rate': (65, 80),
            'max_heart_rate': (110, 140),
            'min_heart_rate': (55, 65),
            'daily_steps': (7000, 12000),
            'sleep_hours': (6.5, 8.5),
            'deep_sleep_hours': (2.0, 3.0),
            'bp_sys': (110, 125),
            'bp_dia': (70, 80),
            'blood_glucose': (4.5, 6.0)
        },
        'middle': {  # 31-50岁
            'avg_heart_rate': (70, 85),
            'max_heart_rate': (115, 145),
            'min_heart_rate': (58, 68),
            'daily_steps': (5000, 10000),
            'sleep_hours': (6.0, 8.0),
            'deep_sleep_hours': (1.5, 2.5),
            'bp_sys': (115, 135),
            'bp_dia': (75, 85),
            'blood_glucose': (5.0, 6.5)
        },
        'senior': {  # 50岁以上
            'avg_heart_rate': (75, 90),
            'max_heart_rate': (120, 150),
            'min_heart_rate': (60, 70),
            'daily_steps': (3000, 8000),
            'sleep_hours': (5.5, 7.5),
            'deep_sleep_hours': (1.0, 2.0),
            'bp_sys': (120, 145),
            'bp_dia': (80, 90),
            'blood_glucose': (5.5, 7.5)
        }
    }
    
    def __init__(self):
        """初始化生成器"""
        pass
    
    def _get_age_group(self, age):
        """
        根据年龄获取年龄组
        
        Args:
            age: 年龄
            
        Returns:
            年龄组字符串
        """
        if age <= 30:
            return 'young'
        elif age <= 50:
            return 'middle'
        else:
            return 'senior'
    
    def _generate_value(self, benchmark, variability=0.15):
        """
        生成基于基准值的数据
        
        Args:
            benchmark: 基准值范围 (min, max)
            variability: 变异性（默认15%）
            
        Returns:
            生成的值
        """
        min_val, max_val = benchmark
        value = random.uniform(min_val, max_val)
        
        # 添加随机变异性
        variance = value * variability * (random.random() - 0.5) * 2
        return round(value + variance, 2)
    
    def _generate_detailed_heart_rate(self, benchmark, steps=None):
        """
        生成详细的心率数据（时间点-心率值）
        
        Args:
            benchmark: 心率基准值范围
            steps: 步数（影响心率）
            
        Returns:
            JSON格式的心率数据
        """
        heart_rates = []
        base_hr = self._generate_value(benchmark, variability=0.1)
        
        # 模拟一天24小时的心率变化
        # 深夜（0-6点）：最低
        # 早晨（6-9点）：逐渐上升
        # 白天（9-18点）：正常活动
        # 晚上（18-22点）：下降
        # 夜间（22-24点）：睡眠
        
        time_patterns = [
            (0, 6, 0.85),    # 深夜：降低15%
            (6, 9, 0.95),    # 早晨：降低5%
            (9, 18, 1.0),    # 白天：正常
            (18, 22, 0.9),   # 晚上：降低10%
            (22, 24, 0.8)    # 夜间：降低20%
        ]
        
        current_time = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        for start_hour, end_hour, factor in time_patterns:
            for hour in range(start_hour, end_hour):
                # 每小时生成1-2个数据点
                num_points = random.randint(1, 2)
                for i in range(num_points):
                    minute = random.randint(0, 59)
                    time_point = f"{hour:02d}:{minute:02d}"
                    
                    # 计算心率值
                    hr = base_hr * factor
                    
                    # 添加随机波动
                    hr += random.uniform(-5, 5)
                    
                    # 如果有步数，活动时段心率会更高
                    if steps and steps > 10000 and 9 <= hour <= 18:
                        hr += random.uniform(5, 15)
                    
                    hr = max(50, min(160, hr))  # 限制在合理范围内
                    
                    heart_rates.append({
                        'time': time_point,
                        'heart_rate': round(hr, 1)
                    })
        
        return json.dumps(heart_rates)
    
    def _generate_detailed_steps(self, benchmark):
        """
        生成详细的步数数据（时间点-步数）
        
        Args:
            benchmark: 步数基准值范围
            
        Returns:
            JSON格式的步数数据
        """
        steps_data = []
        total_steps = self._generate_value(benchmark, variability=0.3)
        total_steps = int(total_steps)
        
        # 将步数分配到一天的不同时段
        # 早晨（6-9点）：10-15%
        # 上午（9-12点）：20-25%
        # 午休（12-14点）：5-10%
        # 下午（14-18点）：25-30%
        # 傍晚（18-21点）：15-20%
        # 夜间（21-24点）：0-5%
        
        distributions = [
            (6, 9, 0.15),
            (9, 12, 0.25),
            (12, 14, 0.10),
            (14, 18, 0.30),
            (18, 21, 0.18),
            (21, 24, 0.02)
        ]
        
        remaining_steps = total_steps
        
        for start_hour, end_hour, ratio in distributions:
            period_steps = int(total_steps * ratio)
            if start_hour == 21:  # 最后一个时段分配剩余所有步数
                period_steps = remaining_steps
            
            # 将该时段的步数再细分到小时
            hours_in_period = end_hour - start_hour
            steps_per_hour = period_steps // hours_in_period
            
            for hour in range(start_hour, end_hour):
                if hour == 23:  # 最后一个小时分配剩余步数
                    steps_this_hour = remaining_steps
                else:
                    variation = random.uniform(0.8, 1.2)
                    steps_this_hour = int(steps_per_hour * variation)
                
                if steps_this_hour > 0:
                    time_point = f"{hour:02d}:00"
                    steps_data.append({
                        'time': time_point,
                        'steps': steps_this_hour
                    })
                    remaining_steps -= steps_this_hour
        
        return json.dumps(steps_data)
    
    def generate_daily_data(self, user_id, date=None):
        """
        生成某用户某日的健康数据
        
        Args:
            user_id: 用户ID
            date: 日期（默认为今天）
            
        Returns:
            HealthDataDaily对象
        """
        if date is None:
            date = datetime.now().date()
        
        # 获取用户信息
        user = Users.query.get(user_id)
        if not user:
            raise Exception(f"用户不存在: {user_id}")
        
        # 计算年龄
        today = datetime.now()
        age = today.year - user.date_of_birth.year
        
        # 获取年龄组
        age_group = self._get_age_group(age)
        benchmark = self.AGE_BENCHMARKS[age_group]
        
        # 生成基础数据
        avg_heart_rate = self._generate_value(benchmark['avg_heart_rate'])
        max_heart_rate = self._generate_value(benchmark['max_heart_rate'])
        min_heart_rate = self._generate_value(benchmark['min_heart_rate'])
        
        daily_steps = self._generate_value(benchmark['daily_steps'])
        distance_km = daily_steps * 0.0007  # 粗略估算：每步约0.7米
        calories_burned = daily_steps * 0.04  # 粗略估算：每步约0.04卡路里
        
        sleep_hours = self._generate_value(benchmark['sleep_hours'])
        deep_sleep_hours = self._generate_value(benchmark['deep_sleep_hours'])
        
        # 睡眠质量评估
        if sleep_hours >= 7 and deep_sleep_hours >= 2:
            sleep_quality = 'excellent'
        elif sleep_hours >= 6 and deep_sleep_hours >= 1.5:
            sleep_quality = 'good'
        elif sleep_hours >= 5 and deep_sleep_hours >= 1:
            sleep_quality = 'fair'
        else:
            sleep_quality = 'poor'
        
        avg_bp_sys = self._generate_value(benchmark['bp_sys'])
        avg_bp_dia = self._generate_value(benchmark['bp_dia'])
        avg_blood_glucose = self._generate_value(benchmark['blood_glucose'])
        
        # 生成详细数据
        heart_rate_data = self._generate_detailed_heart_rate(benchmark['avg_heart_rate'], daily_steps)
        steps_data_json = self._generate_detailed_steps(benchmark['daily_steps'])
        
        # 创建健康数据对象
        health_data = HealthDataDaily(
            user_id=user_id,
            record_date=date,
            avg_heart_rate=avg_heart_rate,
            max_heart_rate=max_heart_rate,
            min_heart_rate=min_heart_rate,
            heart_rate_data=heart_rate_data,
            total_steps=int(daily_steps),
            distance_km=round(distance_km, 2),
            calories_burned=round(calories_burned, 2),
            steps_data=steps_data_json,
            sleep_hours=round(sleep_hours, 2),
            deep_sleep_hours=round(deep_sleep_hours, 2),
            sleep_quality=sleep_quality,
            avg_blood_pressure_sys=avg_bp_sys,
            avg_blood_pressure_dia=avg_bp_dia,
            avg_blood_glucose=avg_blood_glucose,
            data_source='mock',
            notes='模拟生成的数据'
        )
        
        return health_data
    
    def generate_family_data(self, family_id, days=7, start_date=None):
        """
        生成家庭成员的健康数据
        
        Args:
            family_id: 家庭ID
            days: 生成天数
            start_date: 开始日期（默认为days天前）
            
        Returns:
            生成的数据列表
        """
        if start_date is None:
            start_date = datetime.now().date() - timedelta(days=days-1)
        
        # 获取家庭成员
        members = FamilyMembers.query.filter_by(
            family_id=family_id,
            is_active=True
        ).all()
        
        if not members:
            raise Exception(f"家庭 {family_id} 没有成员")
        
        generated_data = []
        
        # 为每个成员生成数据
        for member in members:
            for day_offset in range(days):
                date = start_date + timedelta(days=day_offset)
                
                # 检查是否已存在该日的数据
                existing = HealthDataDaily.query.filter_by(
                    user_id=member.user_id,
                    record_date=date
                ).first()
                
                if existing:
                    continue  # 跳过已存在的数据
                
                # 生成新数据
                health_data = self.generate_daily_data(member.user_id, date)
                generated_data.append(health_data)
        
        # 批量保存
        if generated_data:
            db.session.add_all(generated_data)
            db.session.commit()
            print(f"成功生成 {len(generated_data)} 条健康数据")
        else:
            print("没有生成新数据（可能已存在）")
        
        return generated_data


# 全局函数：为家庭生成模拟数据
def generate_mock_data(family_id, days=7):
    """
    为家庭生成模拟健康数据
    
    Args:
        family_id: 家庭ID
        days: 生成天数
    """
    generator = MockHealthDataGenerator()
    return generator.generate_family_data(family_id, days)


# 全局函数：为用户生成某日数据
def generate_user_daily_data(user_id, date=None):
    """
    为用户生成某日的健康数据
    
    Args:
        user_id: 用户ID
        date: 日期（默认为今天）
    """
    generator = MockHealthDataGenerator()
    health_data = generator.generate_daily_data(user_id, date)
    
    # 检查是否已存在
    existing = HealthDataDaily.query.filter_by(
        user_id=user_id,
        record_date=health_data.record_date
    ).first()
    
    if existing:
        # 更新现有数据
        existing.avg_heart_rate = health_data.avg_heart_rate
        existing.max_heart_rate = health_data.max_heart_rate
        existing.min_heart_rate = health_data.min_heart_rate
        existing.heart_rate_data = health_data.heart_rate_data
        existing.total_steps = health_data.total_steps
        existing.distance_km = health_data.distance_km
        existing.calories_burned = health_data.calories_burned
        existing.steps_data = health_data.steps_data
        existing.sleep_hours = health_data.sleep_hours
        existing.deep_sleep_hours = health_data.deep_sleep_hours
        existing.sleep_quality = health_data.sleep_quality
        existing.avg_blood_pressure_sys = health_data.avg_blood_pressure_sys
        existing.avg_blood_pressure_dia = health_data.avg_blood_pressure_dia
        existing.avg_blood_glucose = health_data.avg_blood_glucose
        existing.data_source = 'mock'
        existing.notes = '模拟生成的数据（已更新）'
        db.session.commit()
        print(f"更新用户 {user_id} 在 {health_data.record_date} 的数据")
    else:
        # 插入新数据
        db.session.add(health_data)
        db.session.commit()
        print(f"生成用户 {user_id} 在 {health_data.record_date} 的数据")
    
    return health_data


if __name__ == "__main__":
    # 测试代码
    print("模拟健康数据生成器已加载")
    print("使用方法：")
    print("  from mock_health_data import generate_mock_data")
    print("  generate_mock_data(family_id=1, days=7)")
