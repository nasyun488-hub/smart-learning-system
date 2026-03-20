#!/usr/bin/env python3
"""
验证历史插件修复结果并生成JSON报告
"""

import sys
import os
import json
import traceback
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath('.'))

from src.plugin_framework.plugin_registry import PluginRegistry

def validate_history_plugin():
    """验证历史插件修复结果"""
    result = {
        "validation_time": datetime.now().isoformat(),
        "plugin_id": "history_sujiao_v1.0.0",
        "status": "pending",
        "issues_fixed": [],
        "verification_results": {},
        "errors": []
    }
    
    try:
        # 1. 验证描述符配置
        print("1. 验证描述符配置...")
        descriptor_path = "src/学科插件/历史插件/descriptor.json"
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
                if descriptor["plugin_id"] == "history_sujiao_v1.0.0":
                    result["issues_fixed"].append("plugin_id格式正确")
                if descriptor["subject_name"] == "历史":
                    result["issues_fixed"].append("subject_name正确")
                if descriptor["version"] == "1.0.0":
                    result["issues_fixed"].append("version格式正确")
                if "三年级" in descriptor["supported_grades"]:
                    result["issues_fixed"].append("supported_grades包含三年级")
        else:
            result["errors"].append(f"描述符文件不存在: {descriptor_path}")
        
        # 2. 验证PluginRegistry加载
        print("\n2. 验证PluginRegistry加载...")
        registry = PluginRegistry(plugins_base_dir="src/学科插件")
        registered_ids = registry.scan_plugins()
        
        result["verification_results"]["registered_plugins"] = registered_ids
        result["verification_results"]["total_plugins"] = len(registered_ids)
        
        if "history_sujiao_v1.0.0" in registered_ids:
            result["issues_fixed"].append("PluginRegistry正确注册历史插件")
            print(f"  ✅ 历史插件已注册")
        else:
            result["errors"].append("历史插件未在PluginRegistry中注册")
        
        # 3. 验证插件实例获取
        print("\n3. 验证插件实例获取...")
        plugin_instance = registry.get_plugin("历史", "三年级")
        
        if plugin_instance is None:
            result["errors"].append("获取历史插件实例失败，返回None")
        else:
            result["verification_results"]["plugin_instance"] = "success"
            result["issues_fixed"].append("成功获取历史插件实例")
            print(f"  ✅ 成功获取插件实例: {type(plugin_instance)}")
            
            # 4. 验证核心方法
            print("\n4. 验证核心方法...")
            core_methods = [
                ("get_timeline", "时间线分析"),
                ("get_knowledge_graph", "知识图谱"),
                ("get_subject_name", "学科名称"),
                ("get_supported_grades", "支持年级")
            ]
            
            method_results = {}
            for method_name, method_desc in core_methods:
                if hasattr(plugin_instance, method_name):
                    method_results[method_name] = "exists"
                    
                    # 尝试调用关键方法
                    if method_name == "get_knowledge_graph":
                        try:
                            kg_result = plugin_instance.get_knowledge_graph("三年级")
                            node_count = len(kg_result.get("nodes", []))
                            method_results[f"{method_name}_callable"] = "success"
                            method_results[f"{method_name}_nodes"] = node_count
                            print(f"  ✅ {method_desc}方法存在且可调用，返回{node_count}个节点")
                        except Exception as e:
                            method_results[f"{method_name}_callable"] = f"error: {e}"
                            result["errors"].append(f"调用{method_name}失败: {e}")
                    else:
                        print(f"  ✅ {method_desc}方法存在")
                else:
                    method_results[method_name] = "missing"
                    result["errors"].append(f"核心方法{method_name}缺失")
            
            result["verification_results"]["core_methods"] = method_results
            
            # 5. 验证与测试用例兼容性
            print("\n5. 验证与测试用例兼容性...")
            test_compatibility = {
                "INT-TC-001": "requires_plugin_registration",
                "INT-TC-002": "requires_core_methods"
            }
            
            # 检查INT-TC-002核心要求
            if "get_knowledge_graph" in method_results and method_results["get_knowledge_graph"] == "exists":
                test_compatibility["INT-TC-002"] = "passed"
                result["issues_fixed"].append("修复了INT-TC-002缺失get_knowledge_graph方法的问题")
                print("  ✅ 兼容INT-TC-002测试用例")
            
            # 检查INT-TC-001核心要求
            if "history_sujiao_v1.0.0" in registered_ids:
                test_compatibility["INT-TC-001"] = "plugin_registered"
                print("  ✅ 兼容INT-TC-001测试用例（插件已注册）")
            
            result["verification_results"]["test_compatibility"] = test_compatibility
        
        # 总体状态评估
        if len(result["errors"]) == 0:
            result["status"] = "success"
            result["summary"] = "历史插件修复验证通过，所有核心功能正常"
        else:
            result["status"] = "failed"
            result["summary"] = f"历史插件修复验证失败，发现{len(result['errors'])}个错误"
        
    except Exception as e:
        result["status"] = "error"
        result["errors"].append(f"验证过程中发生异常: {str(e)}")
        result["errors"].append(traceback.format_exc())
        result["summary"] = "验证脚本执行异常"
    
    return result

def save_validation_result(result, output_path="temp/历史插件修复验证.json"):
    """保存验证结果到JSON文件"""
    # 确保目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # 保存结果
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"\n验证结果已保存到: {output_path}")
    return output_path

if __name__ == "__main__":
    print("=== 历史插件修复验证 ===")
    
    # 运行验证
    validation_result = validate_history_plugin()
    
    # 保存结果
    output_file = save_validation_result(validation_result)
    
    # 输出摘要
    print(f"\n=== 验证摘要 ===")
    print(f"状态: {validation_result['status']}")
    print(f"总结: {validation_result.get('summary', '')}")
    print(f"已修复问题: {len(validation_result['issues_fixed'])}个")
    print(f"发现错误: {len(validation_result['errors'])}个")
    
    if validation_result['errors']:
        print("\n详细错误:")
        for i, error in enumerate(validation_result['errors'], 1):
            print(f"  {i}. {error}")
    
    # 返回退出码
    sys.exit(0 if validation_result['status'] in ['success', 'pending'] else 1)