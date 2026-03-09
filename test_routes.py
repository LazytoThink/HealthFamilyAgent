#!/usr/bin/env python
"""
测试所有路由
"""
import requests
import sys

BASE_URL = "http://localhost:5000"

def test_route(path, name):
    """测试单个路由"""
    try:
        response = requests.get(f"{BASE_URL}{path}", timeout=5)
        status = "✅" if response.status_code == 200 else f"❌ ({response.status_code})"
        print(f"{status} {name}: {path}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ {name}: {path} - Error: {str(e)}")
        return False

def main():
    print("=" * 60)
    print("测试 Healthoney 家庭健康管理系统路由")
    print("=" * 60)

    routes = [
        ("/login", "登录页面"),
        ("/enroll", "注册页面"),
        ("/data_board/data_board", "数据看板"),
        ("/health_report", "健康分析报告"),
        ("/weight_prediction", "体重趋势预测"),
        ("/generate_plan", "生成计划"),
        ("/nutrition/nutrition_storage", "食物营养成分库"),
        ("/family/", "家庭管理列表"),
        ("/family/create", "创建家庭"),
        ("/data_board/user_profile", "用户档案"),
        ("/data_board/change_password", "修改密码"),
    ]

    results = []
    for path, name in routes:
        results.append(test_route(path, name))

    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"测试完成: {passed}/{total} 路由通过")
    print("=" * 60)

    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
