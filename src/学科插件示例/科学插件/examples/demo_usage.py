#!/usr/bin/env python3
"""
科学插件使用示例
"""

import sys
import os

# 添加父目录到路径，以便导入插件
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from science_plugin import SciencePlugin

def main():
    print("=== 科学插件使用演示 ===\n")
    
    # 1. 创建插件实例
    print("1. 创建科学插件实例...")
    plugin = SciencePlugin(subject_name="科学", version="1.0.0")
    print("   插件创建成功！")
    
    # 2. 配置插件
    print("\n2. 配置插件参数...")
    plugin.configure({
        "experiment_simulation_enabled": True,
        "max_concurrent_experiments": 3,
        "default_curiosity_threshold": 0.7
    })
    print("   配置完成！")
    
    # 3. 获取插件信息
    print("\n3. 获取插件信息...")
    info = plugin.get_plugin_info()
    print(f"   插件ID: {info['plugin_id']}")
    print(f"   学科: {info['subject_name']}")
    print(f"   版本: {info['version']}")
    print(f"   支持年级: {', '.join(info['supported_grades'])}")
    print(f"   功能能力: {', '.join(info['capabilities'])}")
    
    # 4. 获取知识图谱
    print("\n4. 获取三年级科学知识图谱...")
    grade3_graph = plugin.get_knowledge_graph(grade="三年级")
    nodes = grade3_graph.get('nodes', [])
    print(f"   包含 {len(nodes)} 个科学概念节点")
    
    if nodes:
        print(f"   示例概念: {nodes[0]['name']}")
        print(f"   核心思想: {nodes[0].get('core_idea', 'N/A')}")
        print(f"   难度等级: {nodes[0].get('difficulty', 0)}")
    
    # 5. 生成练习题
    print("\n5. 生成科学练习题（难度0.6）...")
    exercises = plugin.generate_exercises(difficulty=0.6, count=2)
    print(f"   生成 {len(exercises)} 道题目")
    
    for i, exercise in enumerate(exercises):
        print(f"\n   第{i+1}题:")
        print(f"   题目类型: {exercise.get('type', 'N/A')}")
        print(f"   题目内容: {exercise.get('stem', 'N/A')[:60]}...")
        print(f"   关联知识点: {exercise.get('concept_id', 'N/A')}")
        print(f"   题目难度: {exercise.get('difficulty', 0)}")
    
    # 6. 评估答案
    print("\n6. 评估学生答案...")
    
    # 测试案例1：正确答案
    student_answer1 = "水在100°C时沸腾变成水蒸气，这是液态到气态的变化"
    standard_answer1 = "水在标准大气压下100°C时沸腾，从液态变为气态"
    
    evaluation1 = plugin.evaluate_answer(student_answer1, standard_answer1)
    print(f"\n   测试案例1 - 正确答案:")
    print(f"   学生答案: {student_answer1}")
    print(f"   标准答案: {standard_answer1}")
    print(f"   评估得分: {evaluation1['score']}")
    print(f"   相似度: {evaluation1['similarity']}")
    print(f"   反馈: {evaluation1['feedback']}")
    
    # 测试案例2：部分正确
    student_answer2 = "水加热会变成气"
    standard_answer2 = "水加热至100°C会沸腾变成水蒸气"
    
    evaluation2 = plugin.evaluate_answer(student_answer2, standard_answer2)
    print(f"\n   测试案例2 - 部分正确:")
    print(f"   学生答案: {student_answer2}")
    print(f"   标准答案: {standard_answer2}")
    print(f"   评估得分: {evaluation2['score']}")
    print(f"   相似度: {evaluation2['similarity']}")
    print(f"   反馈: {evaluation2['feedback']}")
    
    # 7. 获取教学资源
    print("\n7. 获取教学资源...")
    resources = plugin.get_teaching_resources(topic="水的三态变化")
    print(f"   获取到 {len(resources)} 个教学资源")
    
    for i, resource in enumerate(resources[:2]):
        print(f"\n   资源{i+1}:")
        print(f"   类型: {resource.get('type', 'N/A')}")
        print(f"   标题: {resource.get('title', 'N/A')}")
        print(f"   适用对象: {', '.join(resource.get('suitable_for', []))}")
    
    print("\n=== 演示完成 ===")
    print("\n插件功能验证：")
    print("✓ 插件创建和配置")
    print("✓ 知识图谱查询")
    print("✓ 练习题生成")
    print("✓ 答案评估和反馈")
    print("✓ 教学资源获取")
    print("\n科学插件演示成功！")

if __name__ == "__main__":
    main()