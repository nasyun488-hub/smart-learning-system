#!/usr/bin/env python3
"""
科学插件单元测试
验证插件核心功能
"""

import unittest
import sys
import os

# 添加父目录到路径，以便导入插件
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.学科插件.科学插件.science_plugin import SciencePlugin


class TestSciencePlugin(unittest.TestCase):
    """科学插件单元测试"""
    
    def setUp(self):
        """测试前准备"""
        self.plugin = SciencePlugin()
    
    def test_initialization(self):
        """测试插件初始化"""
        self.assertEqual(self.plugin.plugin_id, "science_sujiao_v1.0.0")
        self.assertEqual(self.plugin.subject_name, "科学")
        self.assertEqual(self.plugin.version, "1.0.0")
        
        # 检查默认配置
        self.assertTrue(self.plugin.config.get("experiment_simulation_enabled"))
        self.assertEqual(self.plugin.config.get("max_concurrent_experiments"), 3)
    
    def test_get_plugin_info(self):
        """测试获取插件信息"""
        info = self.plugin.get_plugin_info()
        
        # 检查关键字段
        self.assertEqual(info["plugin_id"], "science_sujiao_v1.0.0")
        self.assertEqual(info["subject_name"], "科学")
        self.assertEqual(info["version"], "1.0.0")
        
        # 检查能力列表
        self.assertIn("科学概念学习", info["capabilities"])
        self.assertIn("实验模拟与操作指导", info["capabilities"])
        
        # 检查支持的年级
        expected_grades = ["三年级", "四年级", "五年级", "六年级"]
        for grade in expected_grades:
            self.assertIn(grade, info["supported_grades"])
    
    def test_get_knowledge_graph_by_grade(self):
        """测试按年级获取知识图谱"""
        # 测试三年级
        grade3_graph = self.plugin.get_knowledge_graph(grade="三年级")
        self.assertIsInstance(grade3_graph, dict)
        
        # 检查节点数据
        if "nodes" in grade3_graph:
            self.assertGreater(len(grade3_graph["nodes"]), 0)
            first_node = grade3_graph["nodes"][0]
            self.assertIn("id", first_node)
            self.assertIn("type", first_node)
            self.assertIn("name", first_node)
        
        # 测试四年级
        grade4_graph = self.plugin.get_knowledge_graph(grade="四年级")
        self.assertIsInstance(grade4_graph, dict)
        
        # 测试所有年级
        all_graphs = self.plugin.get_knowledge_graph()
        self.assertIsInstance(all_graphs, dict)
        self.assertGreater(len(all_graphs), 0)
    
    def test_generate_exercises(self):
        """测试生成练习题"""
        # 测试简单难度
        easy_exercises = self.plugin.generate_exercises(difficulty=0.3, count=5)
        self.assertIsInstance(easy_exercises, list)
        self.assertLessEqual(len(easy_exercises), 5)
        
        # 检查题目结构
        if easy_exercises:
            exercise = easy_exercises[0]
            self.assertIn("question_id", exercise)
            self.assertIn("type", exercise)
            self.assertIn("stem", exercise)
            self.assertIn("difficulty", exercise)
            
            # 难度应该在合理范围内
            difficulty = exercise.get("difficulty", 0)
            self.assertGreaterEqual(difficulty, 0)
            self.assertLessEqual(difficulty, 1)
        
        # 测试中等难度
        medium_exercises = self.plugin.generate_exercises(difficulty=0.6, count=3)
        self.assertIsInstance(medium_exercises, list)
        
        # 测试困难难度
        hard_exercises = self.plugin.generate_exercises(difficulty=0.9, count=2)
        self.assertIsInstance(hard_exercises, list)
    
    def test_evaluate_answer(self):
        """测试答案评估"""
        # 测试正确答案
        student_answer = "水在标准大气压下100°C时沸腾"
        standard_answer = "水在标准大气压下100°C时沸腾"
        
        evaluation = self.plugin.evaluate_answer(student_answer, standard_answer)
        
        # 检查评估结果结构
        self.assertIn("score", evaluation)
        self.assertIn("similarity", evaluation)
        self.assertIn("feedback", evaluation)
        self.assertIn("suggestions", evaluation)
        
        # 相似度应该较高
        self.assertGreater(evaluation["similarity"], 0.7)
        self.assertGreater(evaluation["score"], 70)
        
        # 测试部分正确答案
        student_answer2 = "水加热会变热"
        standard_answer2 = "水加热至100°C会沸腾"
        
        evaluation2 = self.plugin.evaluate_answer(student_answer2, standard_answer2)
        self.assertIsInstance(evaluation2, dict)
        self.assertIn("score", evaluation2)
        
        # 测试完全错误的答案
        student_answer3 = "水不会沸腾"
        standard_answer3 = "水在100°C时沸腾"
        
        evaluation3 = self.plugin.evaluate_answer(student_answer3, standard_answer3)
        self.assertLess(evaluation3["score"], 50)
    
    def test_scientific_inquiry_workflow(self):
        """测试探究式学习流程"""
        # 开始探究
        inquiry_start = self.plugin.start_scientific_inquiry("test_student", "水的三态变化")
        self.assertIn("inquiry_id", inquiry_start)
        self.assertEqual(inquiry_start["current_step"], "question_formulation")
        
        inquiry_id = inquiry_start["inquiry_id"]
        
        # 提交问题
        question_result = self.plugin.submit_question(inquiry_id, "温度如何影响水的状态变化？")
        self.assertIn("question_evaluation", question_result)
        self.assertIn("score", question_result["question_evaluation"])
        
        # 检查问题评估逻辑
        evaluation = question_result["question_evaluation"]
        self.assertGreaterEqual(evaluation["score"], 0)
        self.assertLessEqual(evaluation["score"], 100)
        
        # 提交第二个问题完成问题提出步骤
        self.plugin.submit_question(inquiry_id, "不同海拔地区水的沸点有什么不同？")
        
        # 获取探究进度
        progress = self.plugin.get_inquiry_progress(inquiry_id)
        self.assertIsNotNone(progress)
        self.assertEqual(progress["student_id"], "test_student")
        
        # 提交实验设计
        experiment_design = {
            "hypothesis": "水的沸点随海拔升高而降低",
            "materials": ["温度计", "烧杯", "水"],
            "procedure": ["准备材料", "测量沸点", "记录数据"]
        }
        
        design_result = self.plugin.submit_experiment_design(inquiry_id, experiment_design)
        self.assertIn("design_evaluation", design_result)
        
        # 提交观察数据
        observation_data = {"location": "平原", "boiling_point": 100.0}
        data_result = self.plugin.submit_observation_data(inquiry_id, observation_data)
        self.assertIn("data_count", data_result)
        
        # 提交更多数据
        self.plugin.submit_observation_data(inquiry_id, {"location": "高原", "boiling_point": 90.0})
        self.plugin.submit_observation_data(inquiry_id, {"location": "高山", "boiling_point": 83.0})
        
        # 提交结论
        conclusion = {
            "main_finding": "水的沸点随海拔升高而降低",
            "supporting_evidence": "测量数据显示明确趋势"
        }
        
        conclusion_result = self.plugin.submit_conclusion(inquiry_id, conclusion)
        self.assertIn("status", conclusion_result)
        self.assertEqual(conclusion_result["status"], "completed")
    
    def test_configure_plugin(self):
        """测试插件配置"""
        new_config = {
            "experiment_simulation_enabled": False,
            "max_concurrent_experiments": 5,
            "custom_setting": "test_value"
        }
        
        success = self.plugin.configure(new_config)
        self.assertTrue(success)
        
        # 检查配置是否生效
        self.assertEqual(self.plugin.config.get("max_concurrent_experiments"), 5)
        self.assertFalse(self.plugin.config.get("experiment_simulation_enabled"))
        self.assertEqual(self.plugin.config.get("custom_setting"), "test_value")
    
    def test_supported_node_types(self):
        """测试支持的节点类型"""
        node_types = self.plugin.get_supported_node_types()
        
        expected_types = [
            "scientific_concept",
            "experiment_operation", 
            "scientific_principle",
            "observation_record"
        ]
        
        for expected_type in expected_types:
            self.assertIn(expected_type, node_types)
    
    def test_list_available_topics(self):
        """测试获取可用主题"""
        # 测试三年级
        grade3_topics = self.plugin.list_available_topics("三年级")
        self.assertIsInstance(grade3_topics, list)
        
        # 如果主题存在，检查内容
        if grade3_topics:
            self.assertIsInstance(grade3_topics[0], str)
        
        # 测试四年级
        grade4_topics = self.plugin.list_available_topics("四年级")
        self.assertIsInstance(grade4_topics, list)
        
        # 测试无效年级
        invalid_topics = self.plugin.list_available_topics("七年级")
        self.assertEqual(invalid_topics, [])
    
    def test_on_load_and_unload(self):
        """测试插件加载和卸载回调"""
        # 这些方法主要记录日志，确保它们能被调用而不出错
        self.assertTrue(self.plugin.on_load())
        self.assertTrue(self.plugin.on_unload())
    
    def test_plugin_capabilities(self):
        """测试插件能力完整性"""
        info = self.plugin.get_plugin_info()
        
        # 检查核心能力
        required_capabilities = [
            "科学概念学习",
            "实验模拟与操作指导",
            "科学推理能力评估"
        ]
        
        for capability in required_capabilities:
            self.assertIn(capability, info["capabilities"])
        
        # 检查额外能力
        optional_capabilities = [
            "教学资源推荐",
            "探究式学习流程支持"
        ]
        
        # 可选能力至少应该存在一个
        found_optional = False
        for capability in optional_capabilities:
            if capability in info["capabilities"]:
                found_optional = True
                break
        
        self.assertTrue(found_optional)


class TestSciencePluginEdgeCases(unittest.TestCase):
    """科学插件边界条件测试"""
    
    def setUp(self):
        """测试前准备"""
        self.plugin = SciencePlugin()
    
    def test_evaluate_empty_answer(self):
        """测试评估空答案"""
        evaluation = self.plugin.evaluate_answer("", "标准答案")
        self.assertIn("score", evaluation)
        self.assertEqual(evaluation["score"], 0)
    
    def test_generate_zero_exercises(self):
        """测试生成0道题目"""
        exercises = self.plugin.generate_exercises(difficulty=0.5, count=0)
        self.assertEqual(len(exercises), 0)
    
    def test_get_nonexistent_grade_graph(self):
        """测试获取不存在的年级图谱"""
        graph = self.plugin.get_knowledge_graph(grade="七年级")
        self.assertEqual(graph, {})
    
    def test_invalid_inquiry_id(self):
        """测试使用无效的探究ID"""
        result = self.plugin.submit_question("invalid_id", "问题")
        self.assertIn("error", result)


if __name__ == "__main__":
    print("开始运行科学插件单元测试...")
    unittest.main(verbosity=2)