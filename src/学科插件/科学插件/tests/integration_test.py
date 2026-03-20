#!/usr/bin/env python3
"""
科学插件集成测试
验证插件与主系统的协同工作能力
"""

import unittest
import sys
import os
import json
import tempfile
import shutil

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.plugin_framework.plugin_registry import PluginRegistry
from src.plugin_framework.config_manager import PluginConfigManager
from src.学科插件.科学插件.science_plugin import SciencePlugin


class TestSciencePluginIntegration(unittest.TestCase):
    """科学插件集成测试"""
    
    def setUp(self):
        """测试前准备"""
        # 创建临时目录用于测试
        self.temp_dir = tempfile.mkdtemp()
        
        # 创建插件目录结构
        self.plugin_dir = os.path.join(self.temp_dir, "science_plugin")
        os.makedirs(self.plugin_dir, exist_ok=True)
        
        # 创建子目录
        os.makedirs(os.path.join(self.plugin_dir, "knowledge_graph"), exist_ok=True)
        os.makedirs(os.path.join(self.plugin_dir, "assessment"), exist_ok=True)
        
        # 创建描述符文件
        descriptor = {
            "plugin_id": "science_sujiao_v1.0.0",
            "subject_name": "科学",
            "version": "1.0.0",
            "entry_point": "science_plugin.SciencePlugin",
            "supported_grades": ["三年级", "四年级", "五年级", "六年级"],
            "dependencies": [
                {"module": "knowledge_graph", "version": ">=2.0"},
                {"module": "irt_engine", "version": ">=1.5"}
            ],
            "config_schema": {
                "type": "object",
                "properties": {
                    "experiment_simulation_enabled": {
                        "type": "boolean",
                        "default": True
                    },
                    "max_concurrent_experiments": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 10,
                        "default": 3
                    }
                }
            },
            "description": "苏教版科学学科插件",
            "author": "智能伴学系统团队",
            "license": "Apache-2.0"
        }
        
        with open(os.path.join(self.plugin_dir, "descriptor.json"), 'w', encoding='utf-8') as f:
            json.dump(descriptor, f, indent=2, ensure_ascii=False)
        
        # 创建简单的知识图谱文件
        grade3_graph = {
            "nodes": [
                {
                    "id": "SCI_003_001",
                    "type": "scientific_concept",
                    "name": "水的三态变化",
                    "grade": "三年级",
                    "difficulty": 0.6
                }
            ]
        }
        
        with open(os.path.join(self.plugin_dir, "knowledge_graph", "grade3_concepts.json"), 
                 'w', encoding='utf-8') as f:
            json.dump(grade3_graph, f, indent=2, ensure_ascii=False)
        
        # 创建评估量规文件
        rubrics = {
            "assessment_framework": {
                "name": "科学评估框架",
                "version": "1.0"
            }
        }
        
        with open(os.path.join(self.plugin_dir, "assessment", "rubrics.json"), 
                 'w', encoding='utf-8') as f:
            json.dump(rubrics, f, indent=2, ensure_ascii=False)
        
        # 初始化插件注册中心
        self.registry = PluginRegistry()
        
        # 初始化配置管理器
        self.config_manager = PluginConfigManager(
            config_dir=os.path.join(self.temp_dir, "configs")
        )
    
    def tearDown(self):
        """测试后清理"""
        # 删除临时目录
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_plugin_registration(self):
        """测试插件注册到PluginRegistry"""
        print("\n1. 测试插件注册到PluginRegistry...")
        
        # 将插件目录添加到搜索路径
        self.registry.add_search_path(self.plugin_dir)
        
        # 扫描插件
        found_plugins = self.registry.scan_plugins()
        print(f"   扫描到 {len(found_plugins)} 个插件")
        
        # 检查是否找到科学插件
        science_plugin = self.registry.get_plugin("science_sujiao_v1.0.0")
        self.assertIsNotNone(science_plugin, "科学插件应该被找到")
        
        plugin_info = science_plugin.get_info()
        print(f"   插件ID: {plugin_info['plugin_id']}")
        print(f"   学科名称: {plugin_info['subject_name']}")
        print(f"   版本: {plugin_info['version']}")
        
        self.assertEqual(plugin_info['plugin_id'], "science_sujiao_v1.0.0")
        self.assertEqual(plugin_info['subject_name'], "科学")
        self.assertEqual(plugin_info['version'], "1.0.0")
        
        print("   ✓ 插件注册测试通过")
    
    def test_plugin_loading(self):
        """测试插件加载"""
        print("\n2. 测试插件加载...")
        
        # 添加搜索路径并扫描
        self.registry.add_search_path(self.plugin_dir)
        self.registry.scan_plugins()
        
        # 加载插件
        load_success = self.registry.load_plugin("science_sujiao_v1.0.0", self.config_manager)
        self.assertTrue(load_success, "插件加载应该成功")
        
        # 获取插件实例
        plugin_instance = self.registry.get_plugin_instance("science_sujiao_v1.0.0")
        self.assertIsNotNone(plugin_instance, "应该能获取到插件实例")
        
        # 检查实例类型
        self.assertIsInstance(plugin_instance, SciencePlugin)
        
        # 测试插件功能
        info = plugin_instance.get_plugin_info()
        self.assertEqual(info['plugin_id'], "science_sujiao_v1.0.0")
        
        print(f"   插件加载成功，实例类型: {type(plugin_instance)}")
        print(f"   插件能力: {', '.join(info['capabilities'][:3])}...")
        print("   ✓ 插件加载测试通过")
    
    def test_knowledge_graph_integration(self):
        """测试知识图谱集成"""
        print("\n3. 测试知识图谱集成...")
        
        # 加载插件
        self.registry.add_search_path(self.plugin_dir)
        self.registry.scan_plugins()
        self.registry.load_plugin("science_sujiao_v1.0.0", self.config_manager)
        
        plugin_instance = self.registry.get_plugin_instance("science_sujiao_v1.0.0")
        
        # 获取知识图谱
        grade3_graph = plugin_instance.get_knowledge_graph(grade="三年级")
        
        # 检查图谱结构
        self.assertIsInstance(grade3_graph, dict)
        self.assertIn("nodes", grade3_graph)
        
        nodes = grade3_graph.get("nodes", [])
        self.assertGreater(len(nodes), 0)
        
        first_node = nodes[0]
        print(f"   节点ID: {first_node['id']}")
        print(f"   节点类型: {first_node['type']}")
        print(f"   节点名称: {first_node['name']}")
        
        # 检查节点包含必要字段
        required_fields = ["id", "type", "name"]
        for field in required_fields:
            self.assertIn(field, first_node)
        
        # 测试所有年级图谱
        all_graphs = plugin_instance.get_knowledge_graph()
        self.assertIsInstance(all_graphs, dict)
        self.assertGreater(len(all_graphs), 0)
        
        print(f"   知识图谱包含 {len(nodes)} 个节点")
        print("   ✓ 知识图谱集成测试通过")
    
    def test_exercise_generation_integration(self):
        """测试练习题生成集成"""
        print("\n4. 测试练习题生成集成...")
        
        # 加载插件
        self.registry.add_search_path(self.plugin_dir)
        self.registry.scan_plugins()
        self.registry.load_plugin("science_sujiao_v1.0.0", self.config_manager)
        
        plugin_instance = self.registry.get_plugin_instance("science_sujiao_v1.0.0")
        
        # 生成练习题
        exercises = plugin_instance.generate_exercises(difficulty=0.5, count=5)
        
        # 检查练习题目
        self.assertIsInstance(exercises, list)
        self.assertLessEqual(len(exercises), 5)
        
        if exercises:
            # 检查题目结构
            exercise = exercises[0]
            print(f"   题目类型: {exercise.get('type', 'N/A')}")
            print(f"   题目难度: {exercise.get('difficulty', 0)}")
            
            # 检查必要字段
            self.assertIn("question_id", exercise)
            self.assertIn("type", exercise)
            self.assertIn("stem", exercise)
            
            # 验证难度范围
            difficulty = exercise.get("difficulty", 0.5)
            self.assertGreaterEqual(difficulty, 0)
            self.assertLessEqual(difficulty, 1)
        
        print(f"   生成 {len(exercises)} 道练习题")
        print("   ✓ 练习题生成集成测试通过")
    
    def test_answer_evaluation_integration(self):
        """测试答案评估集成"""
        print("\n5. 测试答案评估集成...")
        
        # 加载插件
        self.registry.add_search_path(self.plugin_dir)
        self.registry.scan_plugins()
        self.registry.load_plugin("science_sujiao_v1.0.0", self.config_manager)
        
        plugin_instance = self.registry.get_plugin_instance("science_sujiao_v1.0.0")
        
        # 测试评估功能
        student_answer = "水在标准大气压下100°C时沸腾"
        standard_answer = "水在标准大气压下100°C时沸腾"
        
        evaluation = plugin_instance.evaluate_answer(student_answer, standard_answer)
        
        # 检查评估结果结构
        required_fields = ["score", "similarity", "feedback", "suggestions"]
        for field in required_fields:
            self.assertIn(field, evaluation)
        
        print(f"   评估得分: {evaluation['score']}")
        print(f"   相似度: {evaluation['similarity']}")
        print(f"   反馈: {evaluation['feedback'][:50]}...")
        
        # 测试部分正确的答案
        student_answer2 = "水加热会变热"
        standard_answer2 = "水加热至100°C会沸腾"
        
        evaluation2 = plugin_instance.evaluate_answer(student_answer2, standard_answer2)
        self.assertIsInstance(evaluation2, dict)
        
        print(f"   部分正确答案得分: {evaluation2['score']}")
        print("   ✓ 答案评估集成测试通过")
    
    def test_inquiry_workflow_integration(self):
        """测试探究式学习流程集成"""
        print("\n6. 测试探究式学习流程集成...")
        
        # 加载插件
        self.registry.add_search_path(self.plugin_dir)
        self.registry.scan_plugins()
        self.registry.load_plugin("science_sujiao_v1.0.0", self.config_manager)
        
        plugin_instance = self.registry.get_plugin_instance("science_sujiao_v1.0.0")
        
        # 开始探究
        inquiry_start = plugin_instance.start_scientific_inquiry("stu_001", "水的三态变化")
        
        self.assertIn("inquiry_id", inquiry_start)
        self.assertEqual(inquiry_start["current_step"], "question_formulation")
        
        inquiry_id = inquiry_start["inquiry_id"]
        print(f"   探究ID: {inquiry_id}")
        
        # 提交问题
        question_result = plugin_instance.submit_question(inquiry_id, "温度如何影响水的状态变化？")
        
        self.assertIn("question_evaluation", question_result)
        evaluation = question_result["question_evaluation"]
        print(f"   问题评估得分: {evaluation['score']}")
        
        # 检查探究进度
        progress = plugin_instance.get_inquiry_progress(inquiry_id)
        self.assertIsNotNone(progress)
        self.assertEqual(progress["student_id"], "stu_001")
        
        print("   探究式学习流程启动成功")
        print("   ✓ 探究式学习流程集成测试通过")
    
    def test_plugin_configuration_integration(self):
        """测试插件配置集成"""
        print("\n7. 测试插件配置集成...")
        
        # 加载插件
        self.registry.add_search_path(self.plugin_dir)
        self.registry.scan_plugins()
        self.registry.load_plugin("science_sujiao_v1.0.0", self.config_manager)
        
        plugin_instance = self.registry.get_plugin_instance("science_sujiao_v1.0.0")
        
        # 更新插件配置
        new_config = {
            "experiment_simulation_enabled": False,
            "max_concurrent_experiments": 5,
            "custom_feature": "enabled"
        }
        
        success = plugin_instance.configure(new_config)
        self.assertTrue(success)
        
        # 检查配置是否生效
        self.assertFalse(plugin_instance.config.get("experiment_simulation_enabled"))
        self.assertEqual(plugin_instance.config.get("max_concurrent_experiments"), 5)
        
        print(f"   实验模拟启用: {plugin_instance.config.get('experiment_simulation_enabled')}")
        print(f"   最大并发实验数: {plugin_instance.config.get('max_concurrent_experiments')}")
        print("   ✓ 插件配置集成测试通过")
    
    def test_multi_plugin_coexistence(self):
        """测试多插件共存"""
        print("\n8. 测试多插件共存...")
        
        # 创建另一个简单的插件目录
        math_plugin_dir = os.path.join(self.temp_dir, "math_plugin")
        os.makedirs(math_plugin_dir, exist_ok=True)
        
        # 创建简单的数学插件描述符
        math_descriptor = {
            "plugin_id": "math_sujiao_v1.0.0",
            "subject_name": "数学",
            "version": "1.0.0",
            "entry_point": "placeholder.PlaceholderPlugin",
            "description": "数学插件占位符"
        }
        
        with open(os.path.join(math_plugin_dir, "descriptor.json"), 'w', encoding='utf-8') as f:
            json.dump(math_descriptor, f, indent=2, ensure_ascii=False)
        
        # 添加多个搜索路径
        self.registry.add_search_path(self.plugin_dir)
        self.registry.add_search_path(math_plugin_dir)
        
        # 扫描插件
        found_plugins = self.registry.scan_plugins()
        print(f"   扫描到 {len(found_plugins)} 个插件")
        
        # 检查是否找到多个插件
        self.assertGreaterEqual(len(found_plugins), 1)
        
        # 验证科学插件存在
        science_plugin_info = self.registry.get_plugin("science_sujiao_v1.0.0")
        self.assertIsNotNone(science_plugin_info)
        
        print("   多插件共存测试通过")
        print("   ✓ 多插件共存测试通过")


class TestSciencePluginWithMainSystem(unittest.TestCase):
    """测试科学插件与主系统协同工作"""
    
    def setUp(self):
        """测试前准备"""
        # 创建测试用的注册中心
        self.registry = PluginRegistry()
        
        # 创建配置管理器
        self.config_manager = PluginConfigManager()
        
        # 创建科学插件实例
        self.science_plugin = SciencePlugin()
    
    def test_plugin_interface_consistency(self):
        """测试插件接口一致性"""
        print("\n9. 测试插件接口一致性...")
        
        # 检查必须实现的抽象方法
        required_methods = [
            'get_knowledge_graph',
            'generate_exercises', 
            'evaluate_answer'
        ]
        
        for method in required_methods:
            self.assertTrue(hasattr(self.science_plugin, method))
            self.assertTrue(callable(getattr(self.science_plugin, method)))
        
        print("   插件接口符合基类要求")
        
        # 测试基类方法
        info = self.science_plugin.get_plugin_info()
        self.assertEqual(info['plugin_id'], "science_sujiao_v1.0.0")
        
        print("   ✓ 插件接口一致性测试通过")
    
    def test_error_handling_integration(self):
        """测试错误处理集成"""
        print("\n10. 测试错误处理集成...")
        
        # 测试无效输入
        exercises = self.science_plugin.generate_exercises(difficulty=-0.1, count=0)
        self.assertIsInstance(exercises, list)
        
        # 测试空答案评估
        evaluation = self.science_plugin.evaluate_answer("", "标准答案")
        self.assertIn("score", evaluation)
        
        # 测试无效年级图谱
        graph = self.science_plugin.get_knowledge_graph(grade="一年级")
        self.assertEqual(graph, {})
        
        print("   错误处理机制正常工作")
        print("   ✓ 错误处理集成测试通过")


def run_integration_test_suite():
    """运行完整的集成测试套件"""
    print("\n" + "="*70)
    print("科学插件集成测试套件".center(70))
    print("验证插件与主系统的协同工作能力".center(70))
    print("="*70)
    
    # 创建测试套件
    loader = unittest.TestLoader()
    
    # 添加测试类
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestSciencePluginIntegration))
    suite.addTests(loader.loadTestsFromTestCase(TestSciencePluginWithMainSystem))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出测试总结
    print("\n" + "="*70)
    print("集成测试总结".center(70))
    print("="*70)
    
    total_tests = result.testsRun
    failures = len(result.failures)
    errors = len(result.errors)
    
    print(f"总测试数: {total_tests}")
    print(f"失败: {failures}")
    print(f"错误: {errors}")
    print(f"通过率: {((total_tests - failures - errors) / total_tests * 100):.1f}%")
    
    if failures == 0 and errors == 0:
        print("\n✓ 所有集成测试通过！")
        print("科学插件与主系统协同工作能力验证完成。")
    else:
        print("\n⚠ 部分测试未通过，请检查问题。")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    print("科学插件集成测试开始...")
    
    # 运行测试套件
    success = run_integration_test_suite()
    
    # 返回退出码
    sys.exit(0 if success else 1)