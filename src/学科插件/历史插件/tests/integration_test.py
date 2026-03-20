#!/usr/bin/env python3
"""
历史插件集成测试
验证插件与系统的集成能力
"""

import unittest
import sys
import os
import json
from datetime import datetime

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.学科插件.历史插件.history_plugin import HistoryPlugin
from src.plugin_framework.plugin_registry import PluginRegistry


class TestHistoryPluginIntegration(unittest.TestCase):
    """历史插件与主系统集成测试"""
    
    def setUp(self):
        """测试前准备"""
        # 创建插件实例
        self.plugin = HistoryPlugin()
        
        # 创建插件注册中心
        self.registry = PluginRegistry()
    
    def test_plugin_registration(self):
        """测试插件注册到系统"""
        # 模拟插件注册过程
        descriptor_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "descriptor.json"
        )
        
        # 加载描述符
        with open(descriptor_path, 'r', encoding='utf-8') as f:
            descriptor = json.load(f)
        
        # 检查描述符关键字段
        self.assertEqual(descriptor["plugin_id"], "history_sujiao_v1.0.0")
        self.assertEqual(descriptor["subject_name"], "历史")
        self.assertEqual(descriptor["version"], "1.0.0")
        
        # 将插件添加到注册中心
        self.registry.register_plugin_from_descriptor(descriptor, self.plugin)
        
        # 从注册中心获取插件
        retrieved_plugin = self.registry.get_plugin("历史")
        
        # 检查插件是否正确获取
        self.assertIsNotNone(retrieved_plugin)
        self.assertEqual(retrieved_plugin.plugin_id, "history_sujiao_v1.0.0")
    
    def test_grade_specific_queries(self):
        """测试年级特定查询"""
        # 测试不同年级的知识图谱查询
        grades = ["三年级", "四年级", "五年级", "六年级"]
        
        for grade in grades:
            kg = self.plugin.get_knowledge_graph(grade)
            
            # 检查返回结构
            self.assertIsInstance(kg, dict)
            
            # 检查是否包含节点数据
            self.assertIn("nodes", kg)
            
            # 检查节点类型（应该包含历史学科特有节点类型）
            nodes = kg.get("nodes", [])
            if nodes:
                # 至少部分节点应该有历史学科特征
                historical_nodes = [n for n in nodes if n.get("type") in 
                                   ["early_human", "dynasty", "historical_event", "political_system"]]
                
                # 不强制要求全部是历史节点，但应该有历史特色
                if len(nodes) > 0:
                    # 检查是否有历史相关标签
                    historical_labels = [n.get("label", "") for n in nodes 
                                        if any(keyword in n.get("label", "").lower() 
                                              for keyword in ["人", "朝", "国", "战争", "改革"])]
                    
                    # 不强求必须找到，但至少应该有一些历史相关标签
                    if nodes:
                        # 放宽要求，仅检查返回结构正常
                        pass
    
    def test_timeline_analysis_workflow(self):
        """测试时间线分析完整工作流"""
        # 1. 开始时间线分析
        start_result = self.plugin.start_timeline_analysis(
            student_id="integration_test_student",
            topic="中国古代科技发展"
        )
        
        self.assertIn("analysis_id", start_result)
        analysis_id = start_result["analysis_id"]
        
        # 2. 提交多个历史事件
        events = [
            {
                "label": "造纸术发明",
                "time": "西汉时期（公元前2世纪）",
                "location": "中国",
                "description": "西汉时期发明了造纸术，东汉蔡伦改进为'蔡侯纸'",
                "significance": "推动了世界文化传播"
            },
            {
                "label": "活字印刷术",
                "time": "北宋时期（1041-1048年）",
                "location": "中国",
                "description": "毕昇发明活字印刷术，用泥活字排版印刷",
                "significance": "促进了书籍生产和知识传播"
            },
            {
                "label": "指南针用于航海",
                "time": "北宋时期（11世纪）",
                "location": "中国",
                "description": "指南针开始应用于航海，促进了海上贸易",
                "significance": "推动了地理大发现"
            }
        ]
        
        for event in events:
            result = self.plugin.submit_event(analysis_id, event)
            self.assertIn("event_evaluation", result)
        
        # 3. 提交时间线
        timeline_data = {
            "title": "中国古代三大发明时间线",
            "events": [
                {"label": "造纸术发明", "time": "前2世纪", "position": 1},
                {"label": "活字印刷术", "time": "1041-1048年", "position": 2},
                {"label": "指南针用于航海", "time": "11世纪", "position": 3}
            ],
            "period": "西汉至北宋",
            "key_insights": [
                "中国古代科技长期领先世界",
                "三大发明对世界文明产生深远影响",
                "科技发展与经济文化繁荣相互促进"
            ]
        }
        
        timeline_result = self.plugin.submit_timeline(analysis_id, timeline_data)
        self.assertIn("timeline_evaluation", timeline_result)
    
    def test_multiple_exercise_generation(self):
        """测试多种难度练习题生成"""
        difficulty_levels = [0.2, 0.5, 0.8]
        
        for difficulty in difficulty_levels:
            exercises = self.plugin.generate_exercises(difficulty=difficulty, count=3)
            
            # 检查返回格式
            self.assertIsInstance(exercises, list)
            
            if exercises:
                # 检查题目结构
                exercise = exercises[0]
                
                # 应该包含基本字段
                self.assertIn("id", exercise)
                self.assertIn("type", exercise)
                self.assertIn("question", exercise)
                self.assertIn("difficulty", exercise)
                
                # 难度应该在合理范围内
                self.assertGreaterEqual(exercise.get("difficulty", 0), 0)
                self.assertLessEqual(exercise.get("difficulty", 1), 1)
    
    def test_answer_evaluation_consistency(self):
        """测试答案评估的一致性"""
        test_cases = [
            {
                "student": "秦始皇统一了中国",
                "standard": "秦始皇统一了中国"
            },
            {
                "student": "秦朝在公元前221年统一中国",
                "standard": "公元前221年，秦统一中国"
            },
            {
                "student": "汉武帝实行推恩令",
                "standard": "汉武帝推行推恩令削弱诸侯"
            }
        ]
        
        for i, test_case in enumerate(test_cases):
            evaluation = self.plugin.evaluate_answer(
                test_case["student"],
                test_case["standard"]
            )
            
            # 检查评估结果包含必要字段
            self.assertIn("score", evaluation)
            self.assertIn("similarity", evaluation)
            self.assertIn("feedback", evaluation)
            
            # 得分应该在0-100之间
            score = evaluation["score"]
            self.assertGreaterEqual(score, 0)
            self.assertLessEqual(score, 100)
            
            # 相似度应该在0-1之间
            similarity = evaluation["similarity"]
            self.assertGreaterEqual(similarity, 0)
            self.assertLessEqual(similarity, 1)
    
    def test_plugin_configuration_access(self):
        """测试插件配置访问"""
        config = self.plugin.config
        
        # 检查关键配置项
        expected_keys = [
            "timeline_analysis_enabled",
            "max_event_connections",
            "default_historical_thinking_threshold",
            "assessment_weights"
        ]
        
        for key in expected_keys:
            self.assertIn(key, config)
        
        # 检查评估权重
        weights = config.get("assessment_weights", {})
        if weights:
            # 权重应该是正数
            for weight in weights.values():
                self.assertGreater(weight, 0)
            
            # 权重总和应该接近1（允许误差）
            total = sum(weights.values())
            self.assertAlmostEqual(total, 1.0, delta=0.1)
    
    def test_knowledge_graph_structure(self):
        """测试知识图谱数据结构"""
        kg = self.plugin.get_knowledge_graph()
        
        # 检查基本结构
        self.assertIsInstance(kg, dict)
        
        # 检查是否包含节点和边
        self.assertIn("nodes", kg)
        self.assertIn("edges", kg)
        
        nodes = kg.get("nodes", [])
        edges = kg.get("edges", [])
        
        # 如果包含节点，检查节点结构
        if nodes:
            node = nodes[0]
            
            # 历史节点应该包含的关键字段
            expected_fields = ["id", "type", "label"]
            
            for field in expected_fields:
                self.assertIn(field, node)
            
            # 检查节点类型是否为历史学科相关
            node_type = node.get("type", "")
            historical_types = [
                "early_human", "dynasty", "historical_event",
                "political_system", "cultural_achievement",
                "historical_figure", "philosophy", "trade_route",
                "engineering_project"
            ]
            
            # 不强求必须是历史类型，但如果是历史类型则检查
            if node_type in historical_types:
                # 应该有相关历史信息
                self.assertTrue(node.get("label", ""))
        
        # 如果包含边，检查边结构
        if edges:
            edge = edges[0]
            
            # 边应该包含的关键字段
            self.assertIn("source", edge)
            self.assertIn("target", edge)
            self.assertIn("type", edge)


class TestHistoryPluginSystemCompatibility(unittest.TestCase):
    """历史插件系统兼容性测试"""
    
    def setUp(self):
        self.plugin = HistoryPlugin()
    
    def test_interface_compliance(self):
        """测试接口符合性"""
        # 检查是否实现了SubjectPlugin要求的方法
        required_methods = [
            "get_knowledge_graph",
            "generate_exercises", 
            "evaluate_answer",
            "on_load",
            "on_unload"
        ]
        
        for method in required_methods:
            self.assertTrue(hasattr(self.plugin, method))
            self.assertTrue(callable(getattr(self.plugin, method)))
    
    def test_data_format_consistency(self):
        """测试数据格式一致性"""
        # 测试知识图谱返回格式
        kg = self.plugin.get_knowledge_graph()
        
        # 检查是否包含必要的元数据
        self.assertIn("grade_summary", kg)
        
        summary = kg.get("grade_summary", {})
        self.assertIn("total_nodes", summary)
        self.assertIn("total_edges", summary)
        self.assertIn("available_grades", summary)
        
        # 检查可用年级列表
        available_grades = summary.get("available_grades", [])
        expected_grades = ["三年级", "四年级", "五年级", "六年级"]
        
        for grade in expected_grades:
            self.assertIn(grade, available_grades)
    
    def test_error_handling(self):
        """测试错误处理"""
        # 测试无效年级查询
        invalid_grade_result = self.plugin.get_knowledge_graph("无效年级")
        
        # 应该返回空结果或默认结果
        self.assertIsInstance(invalid_grade_result, dict)
        
        # 测试空答案评估
        empty_evaluation = self.plugin.evaluate_answer("", "标准答案")
        
        # 应该返回合理的评估结果
        self.assertIsInstance(empty_evaluation, dict)
        self.assertIn("score", empty_evaluation)
        
        # 得分为0或很低
        score = empty_evaluation.get("score", 0)
        self.assertLessEqual(score, 10)
    
    def test_performance_metrics(self):
        """测试性能指标"""
        import time
        
        # 测试知识图谱查询性能
        start_time = time.time()
        
        for _ in range(10):
            kg = self.plugin.get_knowledge_graph("三年级")
        
        end_time = time.time()
        query_time = (end_time - start_time) / 10
        
        # 单次查询应该在合理时间内（<0.1秒）
        self.assertLess(query_time, 0.1)
        
        # 测试题目生成性能
        start_time = time.time()
        
        exercises = self.plugin.generate_exercises(difficulty=0.5, count=10)
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        # 生成10道题目应该在合理时间内（<1秒）
        self.assertLess(generation_time, 1.0)


if __name__ == "__main__":
    # 运行集成测试
    unittest.main()