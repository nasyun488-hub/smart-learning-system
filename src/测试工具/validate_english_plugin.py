#!/usr/bin/env python3
"""
验证英语插件实现并生成JSON报告
"""

import sys
import os
import json
import traceback
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath('.'))

from src.plugin_framework.plugin_registry import PluginRegistry

def validate_english_plugin():
    """验证英语插件实现"""
    result = {
        "validation_time": datetime.now().isoformat(),
        "plugin_id": "english_sujiao_v1.0.0",
        "status": "pending",
        "issues_fixed": [],
        "verification_results": {},
        "errors": []
    }
    
    try:
        # 1. 验证描述符配置
        print("1. 验证描述符配置...")
        descriptor_path = "src/学科插件/英语插件/descriptor.json"
        if os.path.exists(descriptor_path):
            with open(descriptor_path, 'r', encoding='utf-8') as f:
                descriptor = json.load(f)
            
            # 检查必要字段
            required_fields = ["plugin_id", "subject_name", "version", "entry_point", "supported_grades"]
            missing_fields = [field for field in required_fields if field not in descriptor]
            
            if missing_fields:
                result["errors"].append(f"描述符缺少必要字段: {missing_fields}")
            else:
                result["verification_results"]["descriptor_fields"] = "all_present"
                print(f"  ✅ 描述符字段完整")
                
                # 检查字段值
                if descriptor["plugin_id"] == "english_sujiao_v1.0.0":
                    result["issues_fixed"].append("plugin_id格式正确")
                if descriptor["subject_name"] == "英语":
                    result["issues_fixed"].append("subject_name正确")
                if descriptor["version"] == "1.0.0":
                    result["issues_fixed"].append("version正确")
                if descriptor["entry_point"] == "english_plugin.EnglishPlugin":
                    result["issues_fixed"].append("entry_point正确")
                if descriptor["supported_grades"] == ["三年级", "四年级", "五年级", "六年级"]:
                    result["issues_fixed"].append("supported_grades正确")
        else:
            result["errors"].append(f"描述符文件不存在: {descriptor_path}")
        
        # 2. 验证插件加载
        print("2. 验证插件加载...")
        registry = PluginRegistry(plugins_base_dir="src/学科插件")
        scan_result = registry.scan_plugins()
        
        english_plugin_found = False
        english_plugin_info = None
        
        for plugin_path in scan_result:
            if "英语插件" in plugin_path:
                english_plugin_found = True
                print(f"  ✅ 找到英语插件: {plugin_path}")
                
                # 获取插件信息
                plugin_id = "english_sujiao_v1.0.0"
                plugin_info = registry.get_plugin_by_id(plugin_id)
                if plugin_info:
                    english_plugin_info = plugin_info
                    result["verification_results"]["plugin_info"] = plugin_info
                    print(f"  ✅ 插件信息获取成功")
                    break
        
        if not english_plugin_found:
            result["errors"].append("PluginRegistry未能找到英语插件")
        else:
            result["issues_fixed"].append("插件被正确扫描和识别")
        
        # 3. 验证插件实例化
        print("3. 验证插件实例化...")
        if english_plugin_info:
            plugin_instance = registry.get_plugin("英语")
            if plugin_instance:
                result["verification_results"]["plugin_instance"] = "created_successfully"
                print(f"  ✅ 插件实例化成功")
                
                # 4. 验证核心方法
                print("4. 验证核心方法...")
                
                # 4.1 get_subject_name
                try:
                    subject_name = plugin_instance.get_subject_name()
                    if subject_name == "英语":
                        result["verification_results"]["get_subject_name"] = "correct"
                        print(f"  ✅ get_subject_name() 返回正确: {subject_name}")
                    else:
                        result["errors"].append(f"get_subject_name返回错误: {subject_name}")
                except Exception as e:
                    result["errors"].append(f"get_subject_name调用失败: {e}")
                
                # 4.2 get_supported_grades
                try:
                    supported_grades = plugin_instance.get_supported_grades()
                    expected_grades = ["三年级", "四年级", "五年级", "六年级"]
                    if supported_grades == expected_grades:
                        result["verification_results"]["get_supported_grades"] = "correct"
                        print(f"  ✅ get_supported_grades() 返回正确: {supported_grades}")
                    else:
                        result["errors"].append(f"get_supported_grades返回错误: {supported_grades}")
                except Exception as e:
                    result["errors"].append(f"get_supported_grades调用失败: {e}")
                
                # 4.3 get_knowledge_graph
                try:
                    knowledge_graph = plugin_instance.get_knowledge_graph()
                    if "nodes" in knowledge_graph and "edges" in knowledge_graph:
                        node_count = len(knowledge_graph["nodes"])
                        edge_count = len(knowledge_graph["edges"])
                        result["verification_results"]["get_knowledge_graph"] = {
                            "node_count": node_count,
                            "edge_count": edge_count
                        }
                        print(f"  ✅ get_knowledge_graph() 返回成功: {node_count}个节点, {edge_count}条边")
                        
                        # 检查知识点数量
                        keyword_count = 0
                        for node in knowledge_graph["nodes"]:
                            if "keywords" in node:
                                keyword_count += len(node["keywords"])
                        
                        result["verification_results"]["keyword_count"] = keyword_count
                        print(f"  ✅ 关键词总数: {keyword_count}")
                    else:
                        result["errors"].append(f"get_knowledge_graph返回格式错误")
                except Exception as e:
                    result["errors"].append(f"get_knowledge_graph调用失败: {e}")
                
                # 4.4 generate_word_learning_plan
                try:
                    learning_plan = plugin_instance.generate_word_learning_plan(0.5)
                    if isinstance(learning_plan, dict) and "student_level" in learning_plan:
                        result["verification_results"]["generate_word_learning_plan"] = "correct"
                        print(f"  ✅ generate_word_learning_plan() 返回成功")
                    else:
                        result["errors"].append(f"generate_word_learning_plan返回格式错误")
                except Exception as e:
                    result["errors"].append(f"generate_word_learning_plan调用失败: {e}")
                
                # 4.5 evaluate_word_mastery
                try:
                    word_list = ["apple", "book", "cat", "dog", "green"]
                    mastery_report = plugin_instance.evaluate_word_mastery(word_list)
                    if isinstance(mastery_report, dict) and "word_count" in mastery_report:
                        result["verification_results"]["evaluate_word_mastery"] = "correct"
                        print(f"  ✅ evaluate_word_mastery() 返回成功: 评估了{len(word_list)}个单词")
                    else:
                        result["errors"].append(f"evaluate_word_mastery返回格式错误")
                except Exception as e:
                    result["errors"].append(f"evaluate_word_mastery调用失败: {e}")
                
                # 4.6 generate_exercises (BasePlugin要求)
                try:
                    exercises = plugin_instance.generate_exercises(0.5, 3)
                    if isinstance(exercises, list) and len(exercises) > 0:
                        result["verification_results"]["generate_exercises"] = "correct"
                        print(f"  ✅ generate_exercises() 返回成功: 生成{len(exercises)}个练习")
                    else:
                        result["errors"].append(f"generate_exercises返回格式错误")
                except Exception as e:
                    result["errors"].append(f"generate_exercises调用失败: {e}")
                
                # 4.7 evaluate_answer (BasePlugin要求)
                try:
                    evaluation = plugin_instance.evaluate_answer("apple", "苹果")
                    if isinstance(evaluation, dict) and "is_correct" in evaluation:
                        result["verification_results"]["evaluate_answer"] = "correct"
                        print(f"  ✅ evaluate_answer() 返回成功")
                    else:
                        result["errors"].append(f"evaluate_answer返回格式错误")
                except Exception as e:
                    result["errors"].append(f"evaluate_answer调用失败: {e}")
                
                # 5. 统计知识图谱信息
                print("5. 统计知识图谱信息...")
                try:
                    knowledge_graph = plugin_instance.get_knowledge_graph()
                    total_nodes = len(knowledge_graph["nodes"])
                    total_edges = len(knowledge_graph["edges"])
                    
                    # 统计单词数量
                    word_count = 0
                    grammar_count = 0
                    
                    for node in knowledge_graph["nodes"]:
                        category = node.get("category", "")
                        if "词汇" in category or "单词" in category:
                            if "keywords" in node:
                                word_count += len(node["keywords"])
                        elif "语法" in category:
                            grammar_count += 1
                    
                    result["verification_results"]["knowledge_graph_stats"] = {
                        "total_nodes": total_nodes,
                        "total_edges": total_edges,
                        "word_count": word_count,
                        "grammar_count": grammar_count
                    }
                    
                    print(f"  ✅ 知识图谱统计: {total_nodes}个节点, {total_edges}条边")
                    print(f"  ✅ 单词数量: {word_count}")
                    print(f"  ✅ 语法知识点: {grammar_count}")
                    
                    # 检查是否满足最低要求
                    if word_count >= 100:
                        result["issues_fixed"].append(f"单词库满足要求({word_count}个单词)")
                    else:
                        result["errors"].append(f"单词库不足: {word_count}个单词，需要至少100个")
                    
                    if grammar_count >= 20:
                        result["issues_fixed"].append(f"语法知识点满足要求({grammar_count}个)")
                    else:
                        result["errors"].append(f"语法知识点不足: {grammar_count}个，需要至少20个")
                    
                except Exception as e:
                    result["errors"].append(f"知识图谱统计失败: {e}")
            else:
                result["errors"].append("插件实例化失败")
        else:
            result["errors"].append("插件信息获取失败")
        
        # 6. 综合评估
        print("6. 综合评估...")
        if len(result["errors"]) == 0:
            result["status"] = "success"
            print(f"  ✅ 英语插件验证通过!")
        else:
            result["status"] = "failed"
            print(f"  ❌ 英语插件验证失败，发现{len(result['errors'])}个错误")
        
    except Exception as e:
        result["status"] = "error"
        result["errors"].append(f"验证过程异常: {str(e)}")
        result["errors"].append(traceback.format_exc())
        print(f"  ❌ 验证过程异常: {e}")
    
    return result

if __name__ == "__main__":
    print("开始验证英语插件...")
    print("=" * 50)
    
    result = validate_english_plugin()
    
    print("=" * 50)
    print("验证完成，生成报告...")
    
    # 保存报告
    report_file = "temp/英语插件验证.json"
    os.makedirs(os.path.dirname(report_file), exist_ok=True)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"报告已保存到: {report_file}")
    print(f"验证状态: {result['status']}")
    
    if result["status"] != "success":
        sys.exit(1)