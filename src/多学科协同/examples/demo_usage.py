#!/usr/bin/env python3
"""
多学科协同学习引擎使用示例
演示如何发现跨学科知识关联、生成问题、规划学习路径和评估表现
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.多学科协同.cross_disciplinary_engine import (
    CrossDisciplinaryEngine,
    KnowledgeLink,
    CrossDisciplinaryQuestion,
    CollaborativeLearningPath,
    IntegratedAssessmentResult
)
import json
from datetime import datetime


def load_sample_data():
    """加载示例数据"""
    
    # 示例学生画像
    student_profile = {
        "student_id": "stu_20260228_001",
        "name": "张三",
        "grade": "四年级",
        "age": 10,
        "capabilities": {
            "语文": {
                "overall_theta": 0.72,
                "dimension_scores": {
                    "阅读理解": 0.75,
                    "写作表达": 0.68,
                    "语言运用": 0.73
                }
            },
            "数学": {
                "overall_theta": 0.65,
                "dimension_scores": {
                    "计算能力": 0.70,
                    "逻辑推理": 0.62,
                    "空间想象": 0.63
                }
            },
            "科学": {
                "overall_theta": 0.81,
                "dimension_scores": {
                    "概念理解": 0.85,
                    "实验设计": 0.78,
                    "科学推理": 0.80
                }
            },
            "历史": {
                "overall_theta": 0.58,
                "dimension_scores": {
                    "时间线理解": 0.55,
                    "事件分析": 0.60,
                    "历史意义": 0.59
                }
            }
        },
        "preferences": {
            "preferred_subjects": ["科学", "历史"],
            "avoided_topics": ["复杂计算"],
            "learning_style": "visual",  # visual, auditory, kinesthetic
            "preferred_time": "afternoon"
        },
        "performance": {
            "average_score": 78.5,
            "strengths": ["观察能力", "好奇心"],
            "weaknesses": ["记忆细节", "时间管理"]
        }
    }
    
    # 示例学习目标
    learning_objectives = [
        {
            "objective_id": "obj_001",
            "description": "理解工业革命对科学技术发展的影响",
            "target_subjects": ["历史", "科学"],
            "priority": "high",
            "success_criteria": [
                "能列举工业革命期间的重大科技发明",
                "能分析科技发明对社会生产的影响",
                "能说明科技进步与历史发展的关系"
            ]
        },
        {
            "objective_id": "obj_002",
            "description": "掌握历史时间线分析和数据可视化方法",
            "target_subjects": ["历史", "数学"],
            "priority": "medium",
            "success_criteria": [
                "能正确排列历史事件顺序",
                "能使用图表展示历史发展趋势",
                "能从数据中提取关键信息"
            ]
        },
        {
            "objective_id": "obj_003",
            "description": "探究古代建筑中的数学原理和科学知识",
            "target_subjects": ["数学", "科学", "历史"],
            "priority": "low",
            "success_criteria": [
                "能分析建筑结构中的几何原理",
                "能解释建筑材料中的科学特性",
                "能说明历史背景对建筑风格的影响"
            ]
        }
    ]
    
    # 示例活动数据
    activity_data = [
        {
            "activity_id": "act_001",
            "type": "concept_learning",
            "subjects": ["历史", "科学"],
            "duration": 35,  # 分钟
            "completion_rate": 0.95,
            "engagement_score": 0.85
        },
        {
            "activity_id": "act_002",
            "type": "skill_practice",
            "subjects": ["数学", "历史"],
            "duration": 25,
            "completion_rate": 0.88,
            "engagement_score": 0.78
        }
    ]
    
    # 示例问题回答
    question_responses = [
        {
            "question_id": "q_001",
            "response": "工业革命中的蒸汽机发明推动了工厂生产方式的变革，使生产效率大大提高。",
            "score": 85,
            "feedback": "回答基本正确，可以补充蒸汽机对交通运输的影响"
        }
    ]
    
    return student_profile, learning_objectives, activity_data, question_responses


def demonstrate_discovery():
    """演示知识关联发现"""
    print("=== 1. 跨学科知识关联发现演示 ===\n")
    
    # 创建引擎
    engine = CrossDisciplinaryEngine()
    
    # 发现关联
    print("正在发现语文、数学、科学、历史四科的跨学科知识关联...")
    links = engine.discover_cross_disciplinary_links(
        subject_names=["语文", "数学", "科学", "历史"],
        grade="四年级",
        min_strength=0.6
    )
    
    print(f"\n发现的知识关联数量: {len(links)}")
    
    if links:
        print("\n前3个知识关联详情:")
        for i, link in enumerate(links[:3]):
            print(f"\n{i+1}. 关联ID: {link.link_id}")
            print(f"   源概念: {link.source_concept.get('name', link.source_concept.get('label', '未知'))} ({link.source_concept.get('subject', '未知学科')})")
            print(f"   目标概念: {link.target_concept.get('name', link.target_concept.get('label', '未知'))} ({link.target_concept.get('subject', '未知学科')})")
            print(f"   关联类型: {link.link_type}")
            print(f"   关联强度: {link.strength}")
            print(f"   教学价值: {link.pedagogical_value}")
            
            if link.evidence:
                print(f"   证据: {link.evidence[0]}")
    
    return links


def demonstrate_question_generation(links):
    """演示问题生成"""
    print("\n\n=== 2. 跨学科问题生成演示 ===\n")
    
    if not links:
        print("没有知识关联可用于生成问题")
        return None
    
    # 创建引擎
    engine = CrossDisciplinaryEngine()
    
    # 使用第一个关联生成问题
    first_link = links[0]
    print(f"使用知识关联生成问题:")
    print(f"源概念: {first_link.source_concept.get('name', first_link.source_concept.get('label', '未知'))} ({first_link.source_concept.get('subject', '未知学科')})")
    print(f"目标概念: {first_link.target_concept.get('name', first_link.target_concept.get('label', '未知'))} ({first_link.target_concept.get('subject', '未知学科')})")
    print(f"关联类型: {first_link.link_type}")
    
    print("\n生成分析综合型问题 (难度: 中等):")
    question = engine.generate_integrated_question(
        knowledge_link=first_link,
        question_type="analysis_synthesis",
        difficulty=0.6
    )
    
    print(f"\n生成的问题详情:")
    print(f"问题ID: {question.question_id}")
    print(f"问题类型: {question.type}")
    print(f"问题主干: {question.stem}")
    print(f"难度: {question.difficulty}")
    print(f"预计完成时间: {question.estimated_time} 分钟")
    
    print(f"\n涉及的概念:")
    for i, concept in enumerate(question.related_concepts):
        print(f"  {i+1}. {concept.get('name', concept.get('label', '未知'))} ({concept.get('subject', '未知学科')})")
    
    print(f"\n培养的技能:")
    for skill in question.target_skills:
        print(f"  - {skill['skill_name']} ({skill['skill_domain']})")
    
    print(f"\n预期答案框架:")
    expected = question.expected_answer
    print(f"  结构: {expected['answer_structure']}")
    print(f"  关键点:")
    for point in expected['key_points'][:2]:
        print(f"    • {point}")
    
    if expected.get('example_framework'):
        print(f"\n  示例框架:")
        print(f"    {expected['example_framework'][:100]}...")
    
    return question


def demonstrate_path_planning():
    """演示学习路径规划"""
    print("\n\n=== 3. 协同学习路径规划演示 ===\n")
    
    # 加载示例数据
    student_profile, learning_objectives, _, _ = load_sample_data()
    
    # 创建引擎
    engine = CrossDisciplinaryEngine()
    
    print("学生基本信息:")
    print(f"姓名: {student_profile['name']}")
    print(f"年级: {student_profile['grade']}")
    print(f"年龄: {student_profile['age']}")
    
    print("\n学习目标:")
    for obj in learning_objectives:
        print(f"  {obj['objective_id']}: {obj['description']}")
        print(f"    涉及学科: {', '.join(obj['target_subjects'])}")
        print(f"    优先级: {obj['priority']}")
    
    print("\n正在规划跨学科学习路径 (时间限制: 5小时)...")
    learning_path = engine.plan_collaborative学习路径(
        student_profile=student_profile,
        learning_objectives=learning_objectives,
        time_constraint=5.0
    )
    
    if not learning_path:
        print("未能规划出有效的学习路径")
        return None
    
    print(f"\n学习路径规划完成:")
    print(f"路径ID: {learning_path.path_id}")
    print(f"创建时间: {learning_path.created_at}")
    print(f"预计完成总时长: {learning_path.estimated_completion_time} 小时")
    
    print(f"\n学习活动序列 (共{len(learning_path.sequence)}个活动):")
    for i, activity in enumerate(learning_path.sequence[:3]):  # 显示前3个活动
        print(f"\n{i+1}. {activity['step_id']}")
        print(f"   活动类型: {activity['activity_type']}")
        print(f"   主要学科: {activity['primary_subject']}")
        if activity.get('supporting_subjects'):
            print(f"   支持学科: {', '.join(activity['supporting_subjects'])}")
        print(f"   预计时长: {activity['estimated_duration']} 分钟")
        
        if activity.get('resources'):
            print(f"   推荐资源: {activity['resources'][0]}")
    
    print(f"\n自适应学习规则:")
    rules = learning_path.adaptive_rules
    if "difficulty_adjustment" in rules:
        adj = rules["difficulty_adjustment"]
        print(f"  难度调整阈值: 正确率>{adj['thresholds']['high_performance']}增加难度, <{adj['thresholds']['low_performance']}降低难度")
    
    print(f"\n进度跟踪初始化:")
    progress = learning_path.progress_tracking
    print(f"  总步骤数: {progress['total_steps']}")
    print(f"  当前步骤: {progress['current_step']}")
    print(f"  学科分布: {json.dumps(progress['subject_distribution'], ensure_ascii=False, indent=4)}")
    
    return learning_path


def demonstrate_assessment():
    """演示学习表现评估"""
    print("\n\n=== 4. 跨学科学习表现评估演示 ===\n")
    
    # 加载示例数据
    student_profile, _, activity_data, question_responses = load_sample_data()
    
    # 模拟各学科评估结果
    subject_assessments = {
        "语文": {
            "score": 85.0,
            "strengths": ["阅读理解", "写作逻辑"],
            "weaknesses": ["词汇积累", "文言文理解"]
        },
        "数学": {
            "score": 78.0,
            "strengths": ["几何证明", "计算准确"],
            "weaknesses": ["应用题分析", "复杂公式记忆"]
        },
        "科学": {
            "score": 92.0,
            "strengths": ["实验设计", "科学推理"],
            "weaknesses": ["理论记忆", "细节观察"]
        },
        "历史": {
            "score": 70.0,
            "strengths": ["事件理解", "意义分析"],
            "weaknesses": ["时间记忆", "人物关系"]
        }
    }
    
    print("各学科评估分数:")
    for subject, assessment in subject_assessments.items():
        print(f"  {subject}: {assessment['score']} 分")
    
    print("\n正在评估跨学科学习表现...")
    
    # 创建引擎
    engine = CrossDisciplinaryEngine()
    
    assessment_result = engine.assess_cross_disciplinary_ability(
        student_id=student_profile["student_id"],
        activity_data=activity_data,
        question_responses=question_responses,
        subject_assessments=subject_assessments
    )
    
    print(f"\n评估结果:")
    print(f"评估ID: {assessment_result.assessment_id}")
    print(f"学生ID: {assessment_result.student_id}")
    print(f"评估时间: {assessment_result.assessment_time}")
    print(f"综合分数: {assessment_result.overall_score}")
    
    print(f"\n学科分数:")
    for subject, score in assessment_result.subject_scores.items():
        print(f"  {subject}: {score} 分")
    
    print(f"\n跨学科能力分析:")
    for ability, score in assessment_result.cross_disciplinary_abilities.items():
        ability_name = ability.replace('_', ' ').title()
        print(f"  {ability_name}: {score} 分")
    
    print(f"\n详细反馈:")
    for feedback in assessment_result.detailed_feedback:
        print(f"  • {feedback}")
    
    print(f"\n改进建议:")
    for recommendation in assessment_result.improvement_recommendations:
        print(f"  - {recommendation}")
    
    return assessment_result


def save_results_to_file(results, filename):
    """将结果保存到文件"""
    # 转换结果对象为字典
    def to_serializable(obj):
        if hasattr(obj, 'to_dict'):
            return obj.to_dict()
        elif isinstance(obj, (list, tuple)):
            return [to_serializable(item) for item in obj]
        elif isinstance(obj, dict):
            return {k: to_serializable(v) for k, v in obj.items()}
        else:
            return obj
    
    serializable_results = to_serializable(results)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(serializable_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n结果已保存到: {filename}")


def main():
    """主演示函数"""
    print("多学科协同学习引擎演示程序")
    print("=" * 50)
    
    all_results = {}
    
    # 1. 演示知识关联发现
    links = demonstrate_discovery()
    all_results["knowledge_links"] = links
    
    # 2. 演示问题生成
    if links:
        question = demonstrate_question_generation(links)
        all_results["generated_question"] = question
    
    # 3. 演示路径规划
    learning_path = demonstrate_path_planning()
    all_results["learning_path"] = learning_path
    
    # 4. 演示评估
    assessment_result = demonstrate_assessment()
    all_results["assessment_result"] = assessment_result
    
    # 保存结果
    output_dir = "outputs/多学科协同演示"
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(output_dir, f"演示结果_{timestamp}.json")
    
    save_results_to_file(all_results, output_file)
    
    print("\n" + "=" * 50)
    print("演示程序完成!")
    print(f"所有结果已保存到: {output_file}")


if __name__ == "__main__":
    main()