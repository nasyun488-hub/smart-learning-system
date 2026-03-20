#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试PluginRegistry能否正确加载语文插件
"""

import os
import sys

# 添加项目根目录到路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from src.plugin_framework.plugin_registry import PluginRegistry
    print("✓ 成功导入PluginRegistry")
except ImportError as e:
    print(f"✗ 导入PluginRegistry失败: {e}")
    sys.exit(1)

def test_chinese_plugin_load():
    """测试语文插件加载"""
    print("\n" + "="*60)
    print("测试语文插件通过PluginRegistry加载")
    print("="*60)
    
    # 创建PluginRegistry实例
    registry = PluginRegistry(plugins_base_dir="src/学科插件")
    
    # 扫描插件
    plugin_ids = registry.scan_plugins()
    print(f"扫描到的插件ID列表: {plugin_ids}")
    print(f"总插件数量: {len(plugin_ids)}")
    
    # 检查语文插件是否存在
    chinese_found = False
    chinese_plugin_id = None
    
    for plugin_id in plugin_ids:
        if "chinese" in plugin_id.lower():
            chinese_found = True
            chinese_plugin_id = plugin_id
            print(f"  ✓ 找到语文插件: {plugin_id}")
            break
    
    if not chinese_found:
        print("  ✗ 未找到语文插件")
        return False
    
    # 获取插件实例
    try:
        plugin_instance = registry.get_plugin_instance(chinese_plugin_id)
        if plugin_instance:
            print(f"  ✓ 成功获取语文插件实例")
            
            # 测试插件功能
            subject_name = plugin_instance.get_subject_name()
            grades = plugin_instance.get_supported_grades()
            
            print(f"  ✓ 学科名称: {subject_name}")
            print(f"  ✓ 支持年级: {grades}")
            
            return True
        else:
            print(f"  ✗ 获取插件实例失败")
            return False
    
    except Exception as e:
        print(f"  ✗ 获取插件实例时发生错误: {e}")
        return False

def check_plugin_capabilities():
    """检查插件能力"""
    print("\n" + "="*60)
    print("检查语文插件完整能力")
    print("="*60)
    
    # 直接创建插件实例
    try:
        from src.学科插件.语文插件.chinese_plugin import ChinesePlugin
        plugin = ChinesePlugin()
        
        # 1. 检查插件信息
        plugin_info = plugin.get_plugin_info()
        print(f"✓ 插件信息:")
        print(f"  ID: {plugin_info.get('plugin_id')}")
        print(f"  学科: {plugin_info.get('subject_name')}")
        print(f"  版本: {plugin_info.get('version')}")
        print(f"  能力: {plugin_info.get('capabilities', [])}")
        
        # 2. 检查知识图谱
        kg_all = plugin.get_knowledge_graph()
        kg_grade = plugin.get_knowledge_graph("三年级")
        
        print(f"✓ 知识图谱:")
        print(f"  全部节点: {len(kg_all.get('nodes', []))}")
        print(f"  全部边: {len(kg_all.get('edges', []))}")
        print(f"  三年级节点: {len(kg_grade.get('nodes', []))}")
        
        # 3. 检查阅读任务生成
        reading_task = plugin.generate_reading_task("四年级", "medium")
        print(f"✓ 阅读任务:")
        print(f"  任务ID: {reading_task.get('task_id')}")
        print(f"  文章标题: {reading_task.get('task_info', {}).get('article_title')}")
        print(f"  问题数量: {len(reading_task.get('questions', []))}")
        
        # 4. 检查练习生成
        exercises = plugin.generate_exercises(0.6, 2)
        print(f"✓ 练习题:")
        print(f"  生成数量: {len(exercises)}")
        print(f"  题目类型: {exercises[0].get('type') if exercises else 'N/A'}")
        
        # 5. 检查答案评估
        evaluation = plugin.evaluate_answer("这是一段测试文本", "这是一段测试文本，用于评估功能。")
        print(f"✓ 答案评估:")
        print(f"  得分: {evaluation.get('score')}")
        print(f"  反馈: {evaluation.get('feedback')[:30]}...")
        
        return True
    
    except Exception as e:
        print(f"✗ 检查插件能力时发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def generate_final_report():
    """生成最终验证报告"""
    print("\n" + "="*60)
    print("语文插件最终验证报告")
    print("="*60)
    
    # 测试结果
    registry_load_success = test_chinese_plugin_load()
    plugin_capabilities_success = check_plugin_capabilities()
    
    # 总体评价
    if registry_load_success and plugin_capabilities_success:
        overall_status = "PASS"
        overall_comment = "语文插件功能完整，可以通过PluginRegistry正常加载和使用"
    elif plugin_capabilities_success:
        overall_status = "WARN"
        overall_comment = "语文插件功能完整，但PluginRegistry加载存在小问题"
    else:
        overall_status = "FAIL"
        overall_comment = "语文插件功能存在缺陷，需要修复"
    
    # 插件目录结构检查
    print("\n插件目录结构检查:")
    plugin_dir = "src/学科插件/语文插件"
    if os.path.exists(plugin_dir):
        files = os.listdir(plugin_dir)
        print(f"  ✓ 插件目录存在，包含文件: {len(files)}个")
        for file in files:
            print(f"    - {file}")
    else:
        print(f"  ✗ 插件目录不存在: {plugin_dir}")
    
    # 生成报告
    report = {
        "validation_date": "2026-03-02",
        "plugin_id": "chinese_sujiao_v1.0.0",
        "subject_name": "语文",
        "version": "1.0.0",
        "tests": {
            "plugin_registry_load": registry_load_success,
            "plugin_capabilities": plugin_capabilities_success
        },
        "overall_status": overall_status,
        "overall_comment": overall_comment,
        "recommendations": [
            "确保所有依赖的包都已正确安装",
            "验证插件描述符文件格式正确",
            "确保PluginRegistry配置的插件基础目录正确"
        ]
    }
    
    # 保存报告
    import json
    report_path = "temp/语文插件最终验证报告.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n✓ 验证报告已保存: {report_path}")
    print(f"✓ 总体状态: {overall_status}")
    print(f"✓ 评价: {overall_comment}")
    
    return overall_status == "PASS"

def main():
    """主函数"""
    print("语文插件验证测试")
    
    success = generate_final_report()
    
    if success:
        print("\n" + "="*60)
        print("验证通过！语文插件可以正常使用。")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("验证失败！需要修复语文插件。")
        print("="*60)
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)