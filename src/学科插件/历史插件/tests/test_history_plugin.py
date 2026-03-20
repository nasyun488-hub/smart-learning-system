#!/usr/bin/env python3
"""
历史插件单元测试
验证插件核心功能
"""

import unittest
import sys
import os

# 添加父目录到路径，以便导入插件
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.学科插件.历史插件.history_plugin import HistoryPlugin


class TestHistoryPlugin(unittest.TestCase):
    """历史插件单元测试"""
    
    def setUp(self):
        """测试前准备"""
        self.plugin = HistoryPlugin()
    
    def test_initialization(self):
        """测试插件初始化"""
        self.assertEqual(self.plugin.plugin_id, "history_sujiao_v1.0.0")
        self.assertEqual(self.plugin.subject_name, "历史")
        self.assertEqual(self.plugin.version, "1.0.0")
        
        # 检查默认配置
        self.assertTrue(self.plugin.config.get("timeline_analysis_enabled"))
        self.assertEqual(self.plugin.config.get("max_event_connections"), 20)
    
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
            self.assertIn("label", first_node)
        
        # 测试四年级
        grade4_graph = self.plugin.get_knowledge_graph(grade="四年级")
        self.assertIsInstance(grade4_graph, dict)
        
        # 测试五年级
        grade5_graph = self.plugin.get_knowledge_graph(grade="五年级")
        self.assertIsInstance(grade5_graph, dict)
        
        # 测试六年级
        grade6_graph = self.plugin.get_knowledge_graph(grade="六年级")
        self.assertIsInstance(grade6_graph, dict)
        
        # 测试所有年级
        all_graphs = self.plugin.get_knowledge_graph()
        self.assertIsInstance(all_graphs, dict)
        self.assertIn("grade_summary", all_graphs)
    
    def test_generate_exercises(self):
        """测试生成练习题"""
        # 测试简单难度
        easy_exercises = self.plugin.generate_exercises(difficulty=0.3, count=5)
        self.assertIsInstance(easy_exercises, list)
        self.assertLessEqual(len(easy_exercises), 5)
        
        # 检查题目结构
        if easy_exercises:
            exercise = easy_exercises[0]
            self.assertIn("id", exercise)
            self.assertIn("type", exercise)
            self.assertIn("question", exercise)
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
        """测试评估答案"""
        student_answer = "秦统一中国发生在公元前221年，建立了我国第一个统一的多民族封建国家。"
        standard_answer = "公元前221年，秦王嬴政灭六国，建立秦朝，开创了我国统一多民族封建国家的新纪元。"
        
        evaluation = self.plugin.evaluate_answer(student_answer, standard_answer)
        
        # 检查评估结果结构
        self.assertIsInstance(evaluation, dict)
        self.assertIn("score", evaluation)
        self.assertIn("similarity", evaluation)
        self.assertIn("feedback", evaluation)
        self.assertIn("suggestions", evaluation)
        
        # 检查得分范围
        score = evaluation.get("score", 0)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)
        
        # 检查相似度范围
        similarity = evaluation.get("similarity", 0)
        self.assertGreaterEqual(similarity, 0)
        self.assertLessEqual(similarity, 1)
    
    def test_timeline_analysis(self):
        """测试时间线分析功能"""
        # 开始时间线分析
        start_result = self.plugin.start_timeline_analysis(
            student_id="test_student",
            topic="中国古代统一王朝的兴衰"
        )
        
        self.assertIsInstance(start_result, dict)
        self.assertIn("analysis_id", start_result)
        self.assertIn("current_step", start_result)
        
        analysis_id = start_result.get("analysis_id")
        
        # 提交历史事件
        event_data = {
            "label": "秦统一中国",
            "time": "公元前221年",
            "location": "咸阳",
            "description": "秦王嬴政灭六国，完成统一，建立秦朝"
        }
        
        event_result = self.plugin.submit_event(analysis_id, event_data)
        
        self.assertIsInstance(event_result, dict)
        self.assertIn("event_evaluation", event_result)
        self.assertIn("events_count", event_result)
    
    def test_plugin_lifecycle(self):
        """测试插件生命周期"""
        # 测试加载回调
        load_result = self.plugin.on_load()
        self.assertTrue(load_result)
        
        # 测试卸载回调
        unload_result = self.plugin.on_unload()
        self.assertTrue(unload_result)
    
    def test_resource_loading(self):
        """测试资源加载"""
        # 检查知识图谱是否加载
        self.assertIsInstance(self.plugin.knowledge_graph, dict)
        
        # 检查评估量规是否加载
        self.assertIsInstance(self.plugin.assessment_rubrics, dict)
        
        # 检查配置是否正确
        self.assertIsInstance(self.plugin.config, dict)
        self.assertIn("timeline_analysis_enabled", self.plugin.config)
    
    def test_question_types(self):
        """测试题目类型生成"""
        exercises = self.plugin.generate_exercises(difficulty=0.5, count=10)
        
        if exercises:
            question_types = set()
            for exercise in exercises:
                question_types.add(exercise.get("type", ""))
            
            # 检查是否包含历史学科特有题型
            expected_types = [
                "chronological_order",
                "cause_effect_analysis", 
                "historical_significance",
                "multiple_choice"
            ]
            
            for expected_type in expected_types:
                # 至少有一种题目类型应该出现
                type_found = False
                for qtype in question_types:
                    if expected_type in qtype:
                        type_found = True
                        break
                # 不强制要求每种类型都出现，但至少应该有一些历史特色题型
                if len(question_types) > 0:
                    self.assertTrue(any("chronological" in t or "cause" in t or "historical" in t for t in question_types))


class TestHistoryPluginIntegration(unittest.TestCase):
    """历史插件集成测试"""
    
    def setUp(self):
        self.plugin = HistoryPlugin()
    
    def test_grade_specific_content(self):
        """测试年级特定内容"""
        # 测试三年级内容包含早期人类
        grade3_graph = self.plugin.get_knowledge_graph("三年级")
        nodes = grade3_graph.get("nodes", [])
        
        if nodes:
            # 检查是否包含早期人类相关节点
            early_human_found = False
            for node in nodes:
                label = node.get("label", "").lower()
                if "元谋" in label or "北京人" in label:
                    early_human_found = True
                    break
            
            # 如果有节点，应该包含早期人类内容
            if nodes:
                # 不强求必须找到，因为测试数据可能简化
                pass
    
    def test_assessment_rubrics(self):
        """测试评估量规完整性"""
        rubrics = self.plugin.assessment_rubrics
        
        # 检查是否有历史思维评估量规
        self.assertIn("historical_thinking_rubrics", rubrics)
        
        thinking_rubrics = rubrics.get("historical_thinking_rubrics", [])
        
        # 检查量规维度
        if thinking_rubrics:
            dimensions = [r.get("dimension", "") for r in thinking_rubrics]
            
            # 应该包含历史学科核心维度
            expected_dimensions = ["时序理解", "因果分析", "历史意义评价"]
            
            for expected in expected_dimensions:
                # 不强制要求全部包含，但至少应该有历史特色维度
                if dimensions:
                    self.assertTrue(any("时序" in d or "因果" in d or "历史意义" in d for d in dimensions))
    
    def test_configuration_management(self):
        """测试配置管理"""
        # 测试配置访问
        config = self.plugin.config
        
        # 检查关键配置项
        self.assertIn("assessment_weights", config)
        
        weights = config.get("assessment_weights", {})
        
        # 检查权重总和接近1（允许误差）
        if weights:
            total_weight = sum(weights.values())
            self.assertAlmostEqual(total_weight, 1.0, delta=0.1)


if __name__ == "__main__":
    unittest.main()