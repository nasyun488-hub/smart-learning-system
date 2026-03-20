#!/usr/bin/env python3
"""
科学插件集成测试运行脚本
"""

import sys
import os
import unittest
import tempfile
import json
import shutil

# 添加必要的路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 现在导入必要的模块
try:
    from src.plugin_framework.plugin_registry import PluginRegistry
    from src.plugin_framework.config_manager import PluginConfigManager
    from src.学科插件.科学插件.science_plugin import SciencePlugin
    
    print("✓ 所有模块导入成功")
    
except ImportError as e:
    print(f"⚠ 导入失败: {e}")
    print("尝试使用相对导入...")
    
    # 尝试直接导入
    import importlib.util
    
    # 尝试导入插件框架
    plugin_framework_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "plugin_framework"
    )
    
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    
    # 直接导入
    from src.plugin_framework.plugin_registry import PluginRegistry
    from src.plugin_framework.config_manager import PluginConfigManager
    from src.学科插件.科学插件.science_plugin import SciencePlugin


def test_plugin_registration():
    """测试插件注册"""
    print("\n" + "="*70)
    print("测试 1: 插件注册到PluginRegistry")
    print("="*70)
    
    # 创建临时目录
    temp_dir = tempfile.mkdtemp()
    plugin_dir = os.path.join(temp_dir, "science_plugin")
    os.makedirs(plugin_dir, exist_ok=True)
    
    # 创建描述符文件
    descriptor = {
        "plugin_id": "science_sujiao_v1.0.0",
        "subject_name": "科学",
        "version": "1.0.0",
        "entry_point": "science_plugin.SciencePlugin",
        "supported_grades": ["三年级", "四年级", "五年级", "六年级"],
        "description": "苏教版科学学科插件"
    }
    
    descriptor_path = os.path.join(plugin_dir, "descriptor.json")
    with open(descriptor_path, 'w', encoding='utf-8') as f:
        json.dump(descriptor, f, indent=2, ensure_ascii=False)
    
    # 初始化注册中心
    registry = PluginRegistry()
    registry.add_search_path(plugin_dir)
    
    # 扫描插件
    found_plugins = registry.scan_plugins()
    
    print(f"扫描到的插件数量: {len(found_plugins)}")
    
    # 获取插件信息
    science_plugin = registry.get_plugin("science_sujiao_v1.0.0")
    
    if science_plugin:
        print("✅ 科学插件成功注册！")
        plugin_info = science_plugin.get_info()
        print(f"   插件ID: {plugin_info['plugin_id']}")
        print(f"   学科名称: {plugin_info['subject_name']}")
        print(f"   版本: {plugin_info['version']}")
    else:
        print("❌ 科学插件注册失败！")
        return False
    
    # 清理临时目录
    shutil.rmtree(temp_dir, ignore_errors=True)
    
    return True


def test_plugin_loading_and_functionality():
    """测试插件加载和功能"""
    print("\n" + "="*70)
    print("测试 2: 插件加载和核心功能")
    print("="*70)
    
    # 创建插件实例
    plugin = SciencePlugin()
    
    # 测试插件信息
    info = plugin.get_plugin_info()
    print("✅ 插件信息获取成功")
    print(f"   插件ID: {info['plugin_id']}")
    print(f"   学科名称: {info['subject_name']}")
    print(f"   版本: {info['version']}")
    print(f"   支持年级: {', '.join(info['supported_grades'])}")
    print(f"   功能能力: {', '.join(info['capabilities'][:3])}...")
    
    # 测试知识图谱
    print("\n📚 测试知识图谱功能...")
    grade3_graph = plugin.get_knowledge_graph(grade="三年级")
    
    if isinstance(grade3_graph, dict):
        print("✅ 知识图谱查询成功")
        nodes = grade3_graph.get('nodes', [])
        print(f"   节点数量: {len(nodes)}")
        
        if nodes:
            first_node = nodes[0]
            print(f"   示例节点: {first_node.get('name', 'N/A')}")
    else:
        print("❌ 知识图谱查询失败")
        return False
    
    # 测试练习题生成
    print("\n📝 测试练习题生成...")
    exercises = plugin.generate_exercises(difficulty=0.5, count=3)
    
    if isinstance(exercises, list):
        print("✅ 练习题生成成功")
        print(f"   生成题目数: {len(exercises)}")
        
        if exercises:
            first_exercise = exercises[0]
            print(f"   题目类型: {first_exercise.get('type', 'N/A')}")
    else:
        print("❌ 练习题生成失败")
        return False
    
    # 测试答案评估
    print("\n📊 测试答案评估...")
    student_answer = "水在标准大气压下100°C时沸腾"
    standard_answer = "水在标准大气压下100°C时沸腾"
    
    evaluation = plugin.evaluate_answer(student_answer, standard_answer)
    
    if isinstance(evaluation, dict) and 'score' in evaluation:
        print("✅ 答案评估成功")
        print(f"   评估得分: {evaluation['score']}")
        print(f"   相似度: {evaluation['similarity']}")
    else:
        print("❌ 答案评估失败")
        return False
    
    return True


def test_inquiry_workflow():
    """测试探究式学习流程"""
    print("\n" + "="*70)
    print("测试 3: 探究式学习流程")
    print("="*70)
    
    # 创建插件实例
    plugin = SciencePlugin()
    
    # 开始探究
    inquiry_start = plugin.start_scientific_inquiry("stu_001", "水的三态变化")
    
    if 'inquiry_id' not in inquiry_start:
        print("❌ 探究流程启动失败")
        return False
    
    inquiry_id = inquiry_start['inquiry_id']
    print("✅ 探究流程启动成功")
    print(f"   探究ID: {inquiry_id}")
    
    # 提交问题
    question_result = plugin.submit_question(inquiry_id, "温度如何影响水的状态变化？")
    
    if 'question_evaluation' not in question_result:
        print("❌ 问题提交失败")
        return False
    
    print("✅ 科学问题提交成功")
    evaluation = question_result['question_evaluation']
    print(f"   问题质量评分: {evaluation['score']}")
    
    # 获取探究进度
    progress = plugin.get_inquiry_progress(inquiry_id)
    
    if progress and progress['student_id'] == 'stu_001':
        print("✅ 探究进度查询成功")
    else:
        print("❌ 探究进度查询失败")
        return False
    
    return True


def test_configuration_and_error_handling():
    """测试配置管理和错误处理"""
    print("\n" + "="*70)
    print("测试 4: 配置管理和错误处理")
    print("="*70)
    
    # 创建插件实例
    plugin = SciencePlugin()
    
    # 测试配置更新
    new_config = {
        "experiment_simulation_enabled": False,
        "max_concurrent_experiments": 5,
        "custom_feature": "enabled"
    }
    
    success = plugin.configure(new_config)
    
    if not success:
        print("❌ 配置更新失败")
        return False
    
    print("✅ 配置更新成功")
    print(f"   实验模拟启用: {plugin.config.get('experiment_simulation_enabled')}")
    print(f"   最大并发实验数: {plugin.config.get('max_concurrent_experiments')}")
    
    # 测试错误处理 - 空答案评估
    print("\n🔍 测试错误处理...")
    evaluation = plugin.evaluate_answer("", "标准答案")
    
    if 'score' in evaluation:
        print("✅ 空答案处理正常")
        print(f"   空答案得分: {evaluation['score']}")
    else:
        print("❌ 错误处理异常")
        return False
    
    # 测试无效年级查询
    invalid_graph = plugin.get_knowledge_graph(grade="一年级")
    
    if invalid_graph == {}:
        print("✅ 无效输入处理正常")
    else:
        print("❌ 无效输入处理异常")
        return False
    
    return True


def main():
    """主测试函数"""
    print("\n" + "="*70)
    print("科学插件集成测试".center(70))
    print("验证插件与主系统的协同工作能力".center(70))
    print("="*70)
    
    test_results = []
    
    # 运行所有测试
    test_functions = [
        ("插件注册", test_plugin_registration),
        ("核心功能", test_plugin_loading_and_functionality),
        ("探究流程", test_inquiry_workflow),
        ("配置与错误处理", test_configuration_and_error_handling)
    ]
    
    total_tests = len(test_functions)
    passed_tests = 0
    
    for test_name, test_func in test_functions:
        print(f"\n▶ 开始测试: {test_name}")
        
        try:
            result = test_func()
            
            if result:
                print(f"\n✅ {test_name} - 测试通过")
                passed_tests += 1
                test_results.append((test_name, True, ""))
            else:
                print(f"\n❌ {test_name} - 测试失败")
                test_results.append((test_name, False, "功能测试失败"))
        
        except Exception as e:
            print(f"\n⚠ {test_name} - 测试异常: {e}")
            test_results.append((test_name, False, str(e)))
    
    # 输出测试总结
    print("\n" + "="*70)
    print("集成测试总结".center(70))
    print("="*70)
    
    print(f"\n📊 测试统计:")
    print(f"   总测试项目: {total_tests}")
    print(f"   通过项目: {passed_tests}")
    print(f"   失败项目: {total_tests - passed_tests}")
    print(f"   通过率: {passed_tests/total_tests*100:.1f}%")
    
    print("\n📋 详细结果:")
    for test_name, passed, message in test_results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"   {status} - {test_name}")
        if message:
            print(f"       说明: {message}")
    
    # 最终结论
    print("\n" + "="*70)
    
    if passed_tests == total_tests:
        print("🎉 所有集成测试通过！".center(70))
        print("科学插件已成功集成到主系统。".center(70))
        return True
    else:
        print("⚠ 部分测试未通过".center(70))
        print("需要进一步检查和修复。".center(70))
        return False


if __name__ == "__main__":
    success = main()
    
    if success:
        print("\n测试完成，集成验证通过！")
        sys.exit(0)
    else:
        print("\n测试完成，存在未通过项目，请检查。")
        sys.exit(1)