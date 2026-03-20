#!/usr/bin/env python3
"""
简化英语插件验证脚本
"""

import sys
import os
import json
import traceback
from datetime import datetime

sys.path.insert(0, os.path.abspath('.'))

from src.plugin_framework.plugin_registry import PluginRegistry

def main():
    result = {
        "validation_time": datetime.now().isoformat(),
        "plugin_id": "english_sujiao_v1.0.0",
        "status": "pending",
        "issues_fixed": [],
        "verification_results": {},
        "errors": []
    }
    
    try:
        print("1. 验证描述符配置...")
        descriptor_path = "src/学科插件/英语插件/descriptor.json"
        if os.path.exists(descriptor_path):
            with open(descriptor_path, 'r', encoding='utf-8') as f:
                descriptor = json.load(f)
            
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
        
        print("2. 验证插件加载...")
        registry = PluginRegistry(plugins_base_dir="src/学科插件")
        scan_result = registry.scan_plugins()
        
        if "english_sujiao_v1.0.0" in scan_result:
            result["issues_fixed"].append("插件被正确扫描和识别")
            print(f"  ✅ 找到英语插件: english_sujiao_v1.0.0")
            
            plugin_info = registry.get_plugin_by_id("english_sujiao_v1.0.0")
            if plugin_info:
                result["verification_results"]["plugin_info"] = {
                    "plugin_id": plugin_info.plugin_id,
                    "subject_name": plugin_info.subject_name,
                    "version": plugin_info.version,
                    "entry_point": plugin_info.entry_point
                }
                print(f"  ✅ 插件信息获取成功")
        else:
            result["errors"].append(f"英语插件ID未在扫描结果中找到: {scan_result}")
            return result
        
        print("3. 验证插件实例化...")
        plugin_instance = registry.get_plugin("英语")
        if plugin_instance:
            result["verification_results"]["plugin_instance"] = "created_successfully"
            print(f"  ✅ 插件实例化成功")
            
            # 验证核心方法
            print("4. 验证核心方法...")
            methods_to_test = [
                ("get_subject_name", [], "英语"),
                ("get_supported_grades", [], ["三年级", "四年级", "五年级", "六年级"]),
                ("get_knowledge_graph", [None], {"has_nodes": True, "has_edges": True}),
                ("generate_word_learning_plan", [0.5], {"has_student_level": True}),
                ("evaluate_word_mastery", [["apple", "book", "cat"]], {"has_word_count": True}),
                ("generate_exercises", [0.5, 3], {"is_list": True}),
                ("evaluate_answer", ["apple", "苹果"], {"has_is_correct": True})
            ]
            
            for method_name, args, expected_check in methods_to_test:
                try:
                    method = getattr(plugin_instance, method_name)
                    output = method(*args)
                    
                    # 根据预期检查验证输出
                    if expected_check == "英语":
                        if output == "英语":
                            result["verification_results"][method_name] = "correct"
                            print(f"  ✅ {method_name}() 返回正确: {output}")
                        else:
                            result["errors"].append(f"{method_name}返回错误: {output}")
                    
                    elif expected_check == ["三年级", "四年级", "五年级", "六年级"]:
                        if output == ["三年级", "四年级", "五年级", "六年级"]:
                            result["verification_results"][method_name] = "correct"
                            print(f"  ✅ {method_name}() 返回正确: {output}")
                        else:
                            result["errors"].append(f"{method_name}返回错误: {output}")
                    
                    elif expected_check == {"has_nodes": True, "has_edges": True}:
                        if isinstance(output, dict) and "nodes" in output and "edges" in output:
                            node_count = len(output["nodes"])
                            edge_count = len(output["edges"])
                            result["verification_results"][method_name] = {
                                "node_count": node_count,
                                "edge_count": edge_count
                            }
                            print(f"  ✅ {method_name}() 返回成功: {node_count}个节点, {edge_count}条边")
                        else:
                            result["errors"].append(f"{method_name}返回格式错误")
                    
                    elif expected_check == {"has_student_level": True}:
                        if isinstance(output, dict) and "student_level" in output:
                            result["verification_results"][method_name] = "correct"
                            print(f"  ✅ {method_name}() 返回成功")
                        else:
                            result["errors"].append(f"{method_name}返回格式错误")
                    
                    elif expected_check == {"has_word_count": True}:
                        if isinstance(output, dict) and "word_count" in output:
                            result["verification_results"][method_name] = "correct"
                            print(f"  ✅ {method_name}() 返回成功")
                        else:
                            result["errors"].append(f"{method_name}返回格式错误")
                    
                    elif expected_check == {"is_list": True}:
                        if isinstance(output, list) and len(output) > 0:
                            result["verification_results"][method_name] = "correct"
                            print(f"  ✅ {method_name}() 返回成功")
                        else:
                            result["errors"].append(f"{method_name}返回格式错误")
                    
                    elif expected_check == {"has_is_correct": True}:
                        if isinstance(output, dict) and "is_correct" in output:
                            result["verification_results"][method_name] = "correct"
                            print(f"  ✅ {method_name}() 返回成功")
                        else:
                            result["errors"].append(f"{method_name}返回格式错误")
                    
                except Exception as e:
                    result["errors"].append(f"{method_name}调用失败: {e}")
            
            # 统计知识图谱信息
            print("5. 统计知识图谱信息...")
            try:
                knowledge_graph = plugin_instance.get_knowledge_graph()
                total_nodes = len(knowledge_graph.get("nodes", []))
                total_edges = len(knowledge_graph.get("edges", []))
                
                word_count = 0
                grammar_count = 0
                
                for node in knowledge_graph.get("nodes", []):
                    category = node.get("category", "")
                    if "词汇" in category or "单词" in category or "基础" in category or "扩展" in category:
                        if "keywords" in node:
                            word_count += len(node["keywords"])
                    elif "语法" in category or "句法" in category:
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
        
        # 综合评估
        if len(result["errors"]) == 0:
            result["status"] = "success"
            print(f"\n✅ 英语插件验证通过!")
        else:
            result["status"] = "failed"
            print(f"\n❌ 英语插件验证失败，发现{len(result['errors'])}个错误")
        
    except Exception as e:
        result["status"] = "error"
        result["errors"].append(f"验证过程异常: {str(e)}")
        result["errors"].append(traceback.format_exc())
        print(f"❌ 验证过程异常: {e}")
    
    return result

if __name__ == "__main__":
    print("开始验证英语插件...")
    print("=" * 50)
    
    result = main()
    
    print("=" * 50)
    print("验证完成，生成报告...")
    
    report_file = "temp/英语插件验证.json"
    os.makedirs(os.path.dirname(report_file), exist_ok=True)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"报告已保存到: {report_file}")
    print(f"验证状态: {result['status']}")
    
    if result["status"] != "success":
        sys.exit(1)