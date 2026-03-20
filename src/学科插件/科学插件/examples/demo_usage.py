#!/usr/bin/env python3
"""
科学插件使用示例
演示完整功能
"""

import sys
import os

# 添加父目录到路径，以便导入插件
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.学科插件.科学插件.science_plugin import SciencePlugin

def main():
    print("=== 科学学科插件完整功能演示 ===\n")
    
    # 1. 创建插件实例
    print("1. 创建科学插件实例...")
    plugin = SciencePlugin(plugin_id="science_sujiao_v1.0.0", 
                          subject_name="科学", 
                          version="1.0.0")
    print("   插件创建成功！")
    
    # 2. 配置插件
    print("\n2. 配置插件参数...")
    plugin.configure({
        "experiment_simulation_enabled": True,
        "max_concurrent_experiments": 3,
        "default_curiosity_threshold": 0.7,
        "assessment_weights": {
            "conceptual": 0.4,
            "experimental": 0.35,
            "reasoning": 0.25
        }
    })
    print("   配置完成！")
    
    # 3. 获取插件信息
    print("\n3. 获取插件信息...")
    info = plugin.get_plugin_info()
    print(f"   插件ID: {info['plugin_id']}")
    print(f"   学科: {info['subject_name']}")
    print(f"   版本: {info['version']}")
    print(f"   支持年级: {', '.join(info['supported_grades'])}")
    print(f"   节点类型: {', '.join(info['node_types_supported'])}")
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
        print(f"   评估维度: {', '.join(nodes[0].get('assessment_dimensions', []))}")
    
    # 5. 获取四年级实验图谱
    print("\n5. 获取四年级实验知识图谱...")
    grade4_graph = plugin.get_knowledge_graph(grade="四年级")
    exp_nodes = grade4_graph.get('nodes', [])
    print(f"   包含 {len(exp_nodes)} 个实验操作节点")
    
    if exp_nodes:
        print(f"   示例实验: {exp_nodes[0]['name']}")
        print(f"   实验类型: {exp_nodes[0].get('experiment_type', 'N/A')}")
        print(f"   安全注意事项: {', '.join(exp_nodes[0].get('safety_precautions', []))}")
    
    # 6. 生成练习题
    print("\n6. 生成科学练习题（难度0.6）...")
    exercises = plugin.generate_exercises(difficulty=0.6, count=3)
    print(f"   生成 {len(exercises)} 道题目")
    
    for i, exercise in enumerate(exercises):
        print(f"\n   第{i+1}题:")
        print(f"   题目类型: {exercise.get('type', 'N/A')}")
        print(f"   题目内容: {exercise.get('stem', 'N/A')[:80]}...")
        print(f"   关联知识点: {exercise.get('concept_id', 'N/A')}")
        print(f"   题目难度: {exercise.get('difficulty', 0)}")
    
    # 7. 评估答案
    print("\n7. 评估学生答案...")
    
    # 测试案例1：正确答案
    student_answer1 = "水在标准大气压下100°C时沸腾，从液态变为气态"
    standard_answer1 = "水在标准大气压下100°C时沸腾，从液态变为气态"
    
    evaluation1 = plugin.evaluate_answer(student_answer1, standard_answer1)
    print(f"\n   测试案例1 - 正确答案:")
    print(f"   学生答案: {student_answer1}")
    print(f"   标准答案: {standard_answer1}")
    print(f"   评估得分: {evaluation1['score']}")
    print(f"   相似度: {evaluation1['similarity']}")
    print(f"   反馈: {evaluation1['feedback']}")
    print(f"   建议: {evaluation1['suggestions']}")
    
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
    
    # 8. 探究式学习流程演示
    print("\n8. 探究式学习流程演示...")
    
    # 开始探究
    inquiry_start = plugin.start_scientific_inquiry("stu_001", "水的三态变化")
    print(f"   探究ID: {inquiry_start['inquiry_id']}")
    print(f"   当前步骤: {inquiry_start['current_step']}")
    print(f"   指导: {inquiry_start['guidance']}")
    
    inquiry_id = inquiry_start['inquiry_id']
    
    # 提交问题
    question_result = plugin.submit_question(inquiry_id, "温度如何影响水的状态变化？")
    print(f"\n   提交问题评估:")
    print(f"   得分: {question_result['question_evaluation']['score']}")
    print(f"   反馈: {question_result['question_evaluation']['feedback']}")
    
    # 提交第二个问题
    plugin.submit_question(inquiry_id, "不同海拔地区水的沸点有什么不同？")
    
    # 提交实验设计
    experiment_design = {
        "hypothesis": "水的沸点随海拔升高而降低",
        "materials": ["温度计", "烧杯", "水", "加热装置", "不同海拔数据"],
        "procedure": [
            "准备实验材料",
            "在不同海拔地点测量水的沸点",
            "记录数据并分析"
        ],
        "control_variables": ["水的纯度", "大气压力测量方法", "温度计校准"]
    }
    
    design_result = plugin.submit_experiment_design(inquiry_id, experiment_design)
    print(f"\n   实验设计评估:")
    print(f"   得分: {design_result['design_evaluation']['score']}")
    print(f"   反馈: {design_result['design_evaluation']['feedback']}")
    
    # 提交观察数据
    observation1 = {
        "location": "平原地区（海拔100米）",
        "boiling_point": 100.0,
        "observation": "水在100°C时剧烈沸腾"
    }
    
    plugin.submit_observation_data(inquiry_id, observation1)
    
    observation2 = {
        "location": "高原地区（海拔3000米）", 
        "boiling_point": 90.0,
        "observation": "水在90°C时开始沸腾"
    }
    
    plugin.submit_observation_data(inquiry_id, observation2)
    
    observation3 = {
        "location": "高山地区（海拔5000米）",
        "boiling_point": 83.0,
        "observation": "水在83°C时沸腾，沸腾不如平原剧烈"
    }
    
    plugin.submit_observation_data(inquiry_id, observation3)
    
    # 提交结论
    conclusion = {
        "main_finding": "水的沸点随海拔升高而降低，海拔每升高1000米，沸点约下降6°C",
        "supporting_evidence": "平原100°C，高原90°C，高山83°C的测量数据",
        "limitations": "实验地点有限，未考虑湿度等因素影响",
        "future_research": "可以进一步研究气压、水质等因素对沸点的影响"
    }
    
    conclusion_result = plugin.submit_conclusion(inquiry_id, conclusion)
    print(f"\n   结论评估:")
    print(f"   得分: {conclusion_result['conclusion_evaluation']['score']}")
    print(f"   反馈: {conclusion_result['conclusion_evaluation']['feedback']}")
    print(f"   总体评估: {conclusion_result['overall_assessment']}")
    
    # 9. 其他功能
    print("\n9. 其他功能演示...")
    
    # 获取支持的节点类型
    node_types = plugin.get_supported_node_types()
    print(f"   支持的节点类型: {', '.join(node_types)}")
    
    # 获取可用主题
    topics = plugin.list_available_topics("四年级")
    print(f"   四年级可用主题（前5个）: {', '.join(topics[:5])}")
    
    print("\n=== 演示完成 ===")
    print("\n插件功能验证清单：")
    print("✓ 插件创建和配置")
    print("✓ 知识图谱查询（支持多种节点类型）")
    print("✓ 练习题生成（难度分级）")
    print("✓ 答案评估和反馈")
    print("✓ 探究式学习流程支持（完整周期）")
    print("✓ 额外功能方法")
    print("\n科学学科插件功能完整，符合苏教版教材要求！")

if __name__ == "__main__":
    main()