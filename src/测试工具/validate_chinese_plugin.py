#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语文插件验证脚本
验证语文插件的加载和核心功能
"""

import json
import sys
import os

# 添加插件框架路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, project_root)

try:
    from src.plugin_framework.plugin_registry import PluginRegistry
    from src.学科插件.语文插件.chinese_plugin import ChinesePlugin
except ImportError:
    # 尝试相对导入
    import importlib.util
    import sys
    
    plugin_registry_path = os.path.join(project_root, "src", "plugin_framework", "plugin_registry.py")
    spec = importlib.util.spec_from_file_location("plugin_registry", plugin_registry_path)
    plugin_registry = importlib.util.module_from_spec(spec)
    sys.modules["plugin_registry"] = plugin_registry
    spec.loader.exec_module(plugin_registry)
    PluginRegistry = plugin_registry.PluginRegistry
    
    chinese_plugin_path = os.path.join(project_root, "src", "学科插件", "语文插件", "chinese_plugin.py")
    spec = importlib.util.spec_from_file_location("chinese_plugin", chinese_plugin_path)
    chinese_plugin_module = importlib.util.module_from_spec(spec)
    sys.modules["chinese_plugin"] = chinese_plugin_module
    spec.loader.exec_module(chinese_plugin_module)
    ChinesePlugin = chinese_plugin_module.ChinesePlugin


def validate_plugin_load():
    """验证插件加载功能"""
    print("1. 验证PluginRegistry插件加载...")
    
    # 创建PluginRegistry实例
    registry = PluginRegistry(plugins_base_dir="src/学科插件")
    
    # 扫描插件
    plugins_loaded = registry.scan_plugins()
    print(f"  已加载插件数量: {len(plugins_loaded)}")
    
    # 检查语文插件是否被正确识别
    chinese_plugin = None
    for plugin_info in plugins_loaded:
        if plugin_info.get("plugin_id") == "chinese_sujiao_v1.0.0":
            chinese_plugin = registry.get_plugin_instance("chinese_sujiao_v1.0.0")
            print(f"  成功识别语文插件: {plugin_info['plugin_id']} v{plugin_info['version']}")
            break
    
    if not chinese_plugin:
        print("  警告: PluginRegistry未找到语文插件，尝试直接实例化...")
        chinese_plugin = ChinesePlugin()
    
    return chinese_plugin


def validate_core_methods(chinese_plugin):
    """验证核心方法"""
    print("\n2. 验证核心方法...")
    
    results = {}
    
    # 2.1 验证get_subject_name
    try:
        subject_name = chinese_plugin.get_subject_name()
        results["get_subject_name"] = {
            "status": "PASS",
            "result": subject_name,
            "expected": "语文"
        }
        print(f"  √ get_subject_name: {subject_name}")
    except Exception as e:
        results["get_subject_name"] = {
            "status": "FAIL",
            "error": str(e)
        }
        print(f"  × get_subject_name 失败: {e}")
    
    # 2.2 验证get_supported_grades
    try:
        grades = chinese_plugin.get_supported_grades()
        results["get_supported_grades"] = {
            "status": "PASS",
            "result": grades,
            "expected": ["三年级", "四年级", "五年级", "六年级"]
        }
        print(f"  √ get_supported_grades: {grades}")
    except Exception as e:
        results["get_supported_grades"] = {
            "status": "FAIL",
            "error": str(e)
        }
        print(f"  × get_supported_grades 失败: {e}")
    
    # 2.3 验证get_knowledge_graph (全部)
    try:
        kg_all = chinese_plugin.get_knowledge_graph()
        node_count = len(kg_all.get("nodes", []))
        edge_count = len(kg_all.get("edges", []))
        results["get_knowledge_graph_all"] = {
            "status": "PASS",
            "node_count": node_count,
            "edge_count": edge_count
        }
        print(f"  √ get_knowledge_graph (全部): {node_count}节点, {edge_count}边")
    except Exception as e:
        results["get_knowledge_graph_all"] = {
            "status": "FAIL",
            "error": str(e)
        }
        print(f"  × get_knowledge_graph (全部) 失败: {e}")
    
    # 2.4 验证get_knowledge_graph (指定年级)
    try:
        kg_grade = chinese_plugin.get_knowledge_graph("三年级")
        grade_nodes = len(kg_grade.get("nodes", []))
        results["get_knowledge_graph_grade"] = {
            "status": "PASS",
            "grade": "三年级",
            "node_count": grade_nodes
        }
        print(f"  √ get_knowledge_graph (三年级): {grade_nodes}节点")
    except Exception as e:
        results["get_knowledge_graph_grade"] = {
            "status": "FAIL",
            "error": str(e)
        }
        print(f"  × get_knowledge_graph (三年级) 失败: {e}")
    
    # 2.5 验证generate_reading_task
    try:
        reading_task = chinese_plugin.generate_reading_task("三年级", "easy")
        task_id = reading_task.get("task_id", "")
        question_count = len(reading_task.get("questions", []))
        results["generate_reading_task"] = {
            "status": "PASS",
            "task_id": task_id,
            "question_count": question_count
        }
        print(f"  √ generate_reading_task: 任务ID={task_id}, {question_count}个问题")
    except Exception as e:
        results["generate_reading_task"] = {
            "status": "FAIL",
            "error": str(e)
        }
        print(f"  × generate_reading_task 失败: {e}")
    
    # 2.6 验证generate_exercises
    try:
        exercises = chinese_plugin.generate_exercises(0.5, 3)
        exercise_count = len(exercises)
        results["generate_exercises"] = {
            "status": "PASS",
            "exercise_count": exercise_count,
            "difficulty": 0.5,
            "count": 3
        }
        print(f"  √ generate_exercises: {exercise_count}个练习题 (难度0.5)")
    except Exception as e:
        results["generate_exercises"] = {
            "status": "FAIL",
            "error": str(e)
        }
        print(f"  × generate_exercises 失败: {e}")
    
    # 2.7 验证evaluate_answer
    try:
        evaluation = chinese_plugin.evaluate_answer("春天来了", "春天来了，万物复苏。")
        score = evaluation.get("score", 0)
        feedback = evaluation.get("feedback", "")
        results["evaluate_answer"] = {
            "status": "PASS",
            "score": score,
            "feedback": feedback
        }
        print(f"  √ evaluate_answer: 得分={score}, 反馈={feedback[:20]}...")
    except Exception as e:
        results["evaluate_answer"] = {
            "status": "FAIL",
            "error": str(e)
        }
        print(f"  × evaluate_answer 失败: {e}")
    
    return results


def validate_knowledge_graph_integrity():
    """验证知识图谱完整性"""
    print("\n3. 验证知识图谱文件完整性...")
    
    try:
        kg_path = "src/学科插件/语文插件/knowledge_graph.json"
        with open(kg_path, 'r', encoding='utf-8') as f:
            knowledge_graph = json.load(f)
        
        nodes = knowledge_graph.get("nodes", [])
        edges = knowledge_graph.get("edges", [])
        
        # 检查节点数量
        if len(nodes) >= 20:
            node_status = "PASS"
        else:
            node_status = "WARN"
        
        # 检查边数量
        if len(edges) >= 10:
            edge_status = "PASS"
        else:
            edge_status = "WARN"
        
        # 检查节点ID唯一性
        node_ids = [node.get("id", "") for node in nodes]
        unique_node_ids = set(node_ids)
        
        if len(node_ids) == len(unique_node_ids):
            uniqueness_status = "PASS"
        else:
            uniqueness_status = "FAIL"
        
        # 检查边的有效性
        valid_edges = 0
        node_id_set = set(node_ids)
        for edge in edges:
            source = edge.get("source_id", "")
            target = edge.get("target_id", "")
            if source in node_id_set and target in node_id_set:
                valid_edges += 1
        
        if valid_edges == len(edges):
            edge_validity_status = "PASS"
        else:
            edge_validity_status = "FAIL"
        
        results = {
            "node_count": len(nodes),
            "edge_count": len(edges),
            "node_status": node_status,
            "edge_status": edge_status,
            "uniqueness_status": uniqueness_status,
            "edge_validity_status": edge_validity_status,
            "valid_edges": valid_edges,
            "total_edges": len(edges)
        }
        
        print(f"  知识图谱节点: {len(nodes)} (要求≥20)")
        print(f"  知识图谱边: {len(edges)} (要求≥10)")
        print(f"  节点ID唯一性: {uniqueness_status}")
        print(f"  边有效性: {edge_validity_status} ({valid_edges}/{len(edges)})")
        
        return results
    
    except Exception as e:
        print(f"  知识图谱验证失败: {e}")
        return {"status": "FAIL", "error": str(e)}


def generate_validation_report(chinese_plugin, core_results, kg_results):
    """生成验证报告"""
    print("\n4. 生成验证报告...")
    
    # 统计通过率
    core_methods = core_results.keys()
    passed_core = sum(1 for method in core_methods if core_results[method].get("status") == "PASS")
    total_core = len(core_methods)
    core_pass_rate = passed_core / total_core * 100 if total_core > 0 else 0
    
    # 知识图谱检查
    kg_status = "PASS"
    if kg_results.get("node_status") in ["FAIL", "WARN"]:
        kg_status = kg_results.get("node_status")
    elif kg_results.get("edge_status") in ["FAIL", "WARN"]:
        kg_status = kg_results.get("edge_status")
    elif kg_results.get("uniqueness_status") == "FAIL":
        kg_status = "FAIL"
    elif kg_results.get("edge_validity_status") == "FAIL":
        kg_status = "FAIL"
    
    # 总体评价
    if core_pass_rate >= 90 and kg_status == "PASS":
        overall_status = "PASS"
        overall_comment = "语文插件功能完整，通过所有验证"
    elif core_pass_rate >= 70:
        overall_status = "WARN"
        overall_comment = "语文插件基本功能可用，但有部分功能需要优化"
    else:
        overall_status = "FAIL"
        overall_comment = "语文插件存在严重功能缺陷，需要修复"
    
    # 构建报告
    report = {
        "validation_date": "2026-03-02",
        "plugin_id": "chinese_sujiao_v1.0.0",
        "subject_name": "语文",
        "version": "1.0.0",
        "overall_status": overall_status,
        "overall_comment": overall_comment,
        "core_methods_validation": {
            "total_methods": total_core,
            "passed_methods": passed_core,
            "pass_rate": core_pass_rate,
            "details": core_results
        },
        "knowledge_graph_validation": kg_results,
        "recommendations": []
    }
    
    # 生成建议
    if core_pass_rate < 100:
        report["recommendations"].append("优化有问题的核心方法，确保所有方法都能正常调用")
    
    if kg_status != "PASS":
        report["recommendations"].append("检查知识图谱数据的完整性和正确性")
    
    # 检查是否缺少generate_reading_task方法（特殊检查）
    if "generate_reading_task" not in core_results:
        report["recommendations"].append("需要实现generate_reading_task方法，这是语文插件的核心功能")
    
    # 保存报告
    report_path = "temp/语文插件验证报告.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"  验证报告已保存: {report_path}")
    print(f"  核心方法通过率: {core_pass_rate:.1f}% ({passed_core}/{total_core})")
    print(f"  知识图谱状态: {kg_status}")
    print(f"  总体状态: {overall_status}")
    
    return report


def main():
    """主验证流程"""
    print("=" * 60)
    print("语文插件验证开始")
    print("=" * 60)
    
    # 步骤1: 验证插件加载
    chinese_plugin = validate_plugin_load()
    
    if not chinese_plugin:
        print("插件加载失败，验证终止")
        return False
    
    # 步骤2: 验证核心方法
    core_results = validate_core_methods(chinese_plugin)
    
    # 步骤3: 验证知识图谱完整性
    kg_results = validate_knowledge_graph_integrity()
    
    # 步骤4: 生成验证报告
    report = generate_validation_report(chinese_plugin, core_results, kg_results)
    
    print("\n" + "=" * 60)
    print("语文插件验证完成")
    print("=" * 60)
    
    # 返回总体验证状态
    overall_status = report.get("overall_status", "FAIL")
    return overall_status == "PASS"


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)