#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Dify Assessment Agent - 集成测试脚本
用于测试学习评估智能体的完整流程
"""

import requests
import json
import time
import sqlite3
from pathlib import Path

# 配置
BACKEND_URL = "http://localhost:8000"
DB_PATH = Path(__file__).parent / "backend" / "behavior.db"

# 测试用户 ID
TEST_USER_ID = "test_assessment_001"

# ═══════════════════════════════════════════════════════════════
# 1. 初始化测试数据
# ═══════════════════════════════════════════════════════════════

def init_test_data():
    """初始化测试数据库和行为记录"""
    print("【初始化测试数据】")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 清空旧数据
    cursor.execute("DELETE FROM events WHERE user_id = ?", (TEST_USER_ID,))
    
    # 插入模拟学习行为
    test_events = [
        (TEST_USER_ID, "resource_generate", "冒泡排序", '{"resource_type": "讲解文档"}'),
        (TEST_USER_ID, "code_execute", "冒泡排序", '{"success": true}'),
        (TEST_USER_ID, "quiz_submit", "排序算法", '{"correct": true, "difficulty": "medium"}'),
        (TEST_USER_ID, "code_execute", "快速排序", '{"success": true}'),
        (TEST_USER_ID, "tutor_ask", "动态规划", '{"question_type": "state_transition"}'),
        (TEST_USER_ID, "resource_generate", "堆排序", '{"resource_type": "代码案例"}'),
        (TEST_USER_ID, "code_execute", "堆排序", '{"success": false}'),
        (TEST_USER_ID, "quiz_submit", "动态规划", '{"correct": false, "difficulty": "hard"}'),
        (TEST_USER_ID, "recommend_accept", "二分查找", '{}'),
        (TEST_USER_ID, "plan_generate", "", '{}'),
    ]
    
    current_time = time.time()
    for event in test_events:
        user_id, event_type, topic, extra = event
        cursor.execute(
            "INSERT INTO events (user_id, event_type, topic, extra, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, event_type, topic, extra, current_time)
        )
        current_time += 3600  # 每条记录间隔 1 小时
    
    conn.commit()
    conn.close()
    print(f"✓ 已为用户 {TEST_USER_ID} 插入 {len(test_events)} 条行为记录\n")


# ═══════════════════════════════════════════════════════════════
# 2. 测试基础 API（不依赖 Dify）
# ═══════════════════════════════════════════════════════════════

def test_local_assessment():
    """测试本地评估（不需要 Dify API Key）"""
    print("【测试 1：本地评估模式】")
    
    # 构建学习画像
    profile = {
        "major": "计算机科学",
        "grade": "大二",
        "goal": "掌握核心算法",
        "level": "中级",
        "style": "动手实践",
        "weakness": "动态规划",
        "time_budget": 10
    }
    
    # 调用评估 API
    response = requests.get(
        f"{BACKEND_URL}/api/assessment/report",
        params={
            "user_id": TEST_USER_ID,
            "profile": json.dumps(profile)
        }
    )
    
    print(f"状态码: {response.status_code}")
    data = response.json()
    
    print("返回数据:")
    print(json.dumps(data, indent=2, ensure_ascii=False))
    
    # 验证返回结构
    assert "summary" in data, "缺少 summary 字段"
    assert "stats" in data, "缺少 stats 字段"
    assert data["stats"]["total_events"] == 10, "事件统计不正确"
    
    print("✓ 本地评估成功\n")
    return data


# ═══════════════════════════════════════════════════════════════
# 3. 测试 Dify 集成（需要 API Key）
# ═══════════════════════════════════════════════════════════════

def test_dify_assessment():
    """测试 Dify 集成的评估智能体"""
    print("【测试 2：Dify 评估智能体】")
    
    # 检查是否配置了 ASSESSMENT_AGENT_KEY
    from backend.config import ASSESSMENT_AGENT_KEY
    
    if not ASSESSMENT_AGENT_KEY:
        print("⚠ ASSESSMENT_AGENT_KEY 未配置，跳过 Dify 测试")
        print("  设置方法：编辑 backend/.env，填写 ASSESSMENT_AGENT_KEY=sk-xxx\n")
        return None
    
    profile = {
        "major": "计算机科学",
        "grade": "大二",
        "goal": "掌握核心算法",
        "level": "中级",
        "style": "动手实践",
        "weakness": "动态规划",
        "time_budget": 10
    }
    
    response = requests.get(
        f"{BACKEND_URL}/api/assessment/report",
        params={
            "user_id": TEST_USER_ID,
            "profile": json.dumps(profile)
        }
    )
    
    print(f"状态码: {response.status_code}")
    
    if response.status_code != 200:
        print(f"✗ 调用失败: {response.text}\n")
        return None
    
    data = response.json()
    print("Dify 返回数据:")
    print(json.dumps(data, indent=2, ensure_ascii=False)[:500] + "...")
    
    # 解析 summary
    if isinstance(data.get("summary"), str):
        try:
            summary = json.loads(data["summary"])
            print("\n解析后的评估报告:")
            print(f"整体评分: {summary.get('overall_grade')} ({summary.get('overall_score')}/100)")
            print(f"五维度评分: {summary.get('scores')}")
            print(f"亮点数: {len(summary.get('highlights', []))}")
            print(f"建议数: {len(summary.get('suggestions', []))}")
        except json.JSONDecodeError as e:
            print(f"✗ 无法解析 summary 中的 JSON: {e}\n")
            return None
    
    print("✓ Dify 评估成功\n")
    return data


# ═══════════════════════════════════════════════════════════════
# 4. 性能测试
# ═══════════════════════════════════════════════════════════════

def test_performance():
    """测试评估生成的性能"""
    print("【测试 3：性能测试】")
    
    profile = {
        "major": "计算机科学",
        "grade": "大二",
        "goal": "掌握核心算法",
        "level": "中级",
        "style": "动手实践"
    }
    
    start_time = time.time()
    response = requests.get(
        f"{BACKEND_URL}/api/assessment/report",
        params={
            "user_id": TEST_USER_ID,
            "profile": json.dumps(profile)
        }
    )
    elapsed_time = time.time() - start_time
    
    print(f"响应时间: {elapsed_time:.2f} 秒")
    
    if elapsed_time > 30:
        print("⚠ 响应时间过长，可能的原因：")
        print("  1. Dify API 连接缓慢")
        print("  2. 网络延迟")
        print("  3. 数据库查询需要优化")
    else:
        print("✓ 性能良好")
    
    print()


# ═══════════════════════════════════════════════════════════════
# 5. 前端集成测试
# ═══════════════════════════════════════════════════════════════

def generate_frontend_test_code():
    """生成前端测试代码"""
    print("【前端集成测试代码】")
    
    code = """
// 在浏览器控制台运行以下代码进行测试

// 1. 调用评估 API
async function testAssessment() {
    const userId = 'test_assessment_001';
    const profile = {
        major: "计算机科学",
        grade: "大二",
        goal: "掌握核心算法",
        level: "中级",
        style: "动手实践"
    };
    
    const response = await fetch(
        `/api/assessment/report?user_id=${userId}&profile=${encodeURIComponent(JSON.stringify(profile))}`
    );
    const data = await response.json();
    
    console.log('评估报告:', data);
    
    // 解析 summary
    try {
        const report = JSON.parse(data.summary);
        console.log('整体评分:', report.overall_grade);
        console.log('五维度评分:', report.scores);
        console.log('建议:', report.suggestions);
    } catch(e) {
        console.error('无法解析 JSON:', e);
    }
}

// 执行测试
testAssessment();
"""
    
    print(code)
    print()


# ═══════════════════════════════════════════════════════════════
# 6. 完整测试流程
# ═══════════════════════════════════════════════════════════════

def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("Dify 学习评估智能体 - 集成测试")
    print("=" * 60)
    print()
    
    try:
        # 初始化测试数据
        init_test_data()
        
        # 等待数据库完成写入
        time.sleep(1)
        
        # 运行测试
        local_result = test_local_assessment()
        dify_result = test_dify_assessment()
        test_performance()
        
        # 生成前端测试代码
        generate_frontend_test_code()
        
        # 总结
        print("=" * 60)
        print("✓ 测试完成")
        print("=" * 60)
        print()
        print("后续步骤:")
        print("1. 如果 Dify 测试失败，检查 ASSESSMENT_AGENT_KEY 配置")
        print("2. 在前端 AssessmentView.vue 中修改代码（参考 AssessmentView.enhanced.vue）")
        print("3. 运行前端，访问 /assessment 页面测试完整流程")
        print()
        
    except Exception as e:
        print(f"\n✗ 测试出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent / "backend"))
    
    run_all_tests()
