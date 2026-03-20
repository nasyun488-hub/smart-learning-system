#!/usr/bin/env python3
"""
多学科协同学习引擎单元测试
测试核心组件的功能正确性
"""

import sys
import os
import unittest
import json
from unittest.mock import Mock, patch, MagicMock

# 添加路径以便导入模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.多学科协同.cross_disciplinary_engine import (
    CrossDisciplinaryEngine,
    KnowledgeLink,
    KnowledgeAssociator,
    CrossDisciplinaryQuestionGenerator,
    CollaborativePathPlanner,
    AssessmentIntegrator
)


class TestKnowledgeLink(unittest.TestCase):
    """测试KnowledgeLink类"""
    
    def setUp(self):
        """测试前准备"""
        self.source_concept = {
            "node_id": "MATH_001",
            "name": "函数概念",
            "subject": "数学",
            "difficulty": 0.6
        }
        
        self.target_concept = {
            "node_id": "SCI_001", 
            "name": "实验变量",
            "subject": "科学",
            "difficulty": 0.5
        }
        
        self.link = KnowledgeLink(
            link_id="LINK_MATH_001_SCI_001",
            source_concept=self.source_concept,
            target_concept=self.target_concept,
            link_type="applicative",
            strength=0.75,
            evidence=["数学函数用于科学实验数据分析"],
            pedagogical_value=0.8
        )
    
    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.link.link_id, "LINK_MATH_001_SCI_001")
        self.assertEqual(self.link.link_type, "applicative")
        self.assertEqual(self.link.strength, 0.75)
        self.assertEqual(self.link.pedagogical_value, 0.8)
        self.assertEqual(len(self.link.evidence), 1)
    
    def test_to_dict(self):
        """测试转换为字典"""
        link_dict = self.link.to_dict()
        
        self.assertEqual(link_dict["link_id"], self.link.link_id)
        self.assertEqual(link_dict["link_type"], self.link.link_type)
        self.assertEqual(link_dict["strength"], self.link.strength)
        self.assertEqual(link_dict["pedagogical_value"], self.link.pedagogical_value)
        self.assertEqual(link_dict["source_concept"]["node_id"], self.source_concept["node_id"])
        self.assertEqual(link_dict["target_concept"]["node_id"], self.target_concept["node_id"])
    
    def test_from_dict(self):
        """测试从字典创建"""
        link_dict = self.link.to_dict()
        new_link = KnowledgeLink.from_dict(link_dict)
        
        self.assertEqual(new_link.link_id, self.link.link_id)
        self.assertEqual(new_link.link_type, self.link.link_type)
        self.assertEqual(new_link.strength, self.link.strength)
        self.assertEqual(new_link.evidence, self.link.evidence)


class TestKnowledgeAssociator(unittest.TestCase):
    """测试KnowledgeAssociator类"""
    
    def setUp(self):
        """测试前准备"""
        self.associator = KnowledgeAssociator(similarity_threshold=0.7)
        
        # 模拟学科知识图谱
        self.subject_graphs = {
            "数学": {
                "nodes": [
                    {
                        "id": "MATH_001",
                        "name": "函数概念",
                        "description": "函数的定义和基本性质",
                        "difficulty": 0.6,
                        "category": "代数基础"
                    }
                ]
            },
            "科学": {
                "nodes": [
                    {
                        "id": "SCI_001",
                        "name": "实验变量",
                        "description": "科学实验中的变量控制",
                        "difficulty": 0.5,
                        "category": "实验方法"
                    }
                ]
            }
        }
    
    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.associator.similarity_threshold, 0.7)
        self.assertIn("link_type_keywords", self.associator.__dict__)
    
    def test_extract_all_concepts(self):
        """测试提取所有概念"""
        concepts = self.associator._extract_all_concepts(self.subject_graphs)
        
        self.assertEqual(len(concepts), 2)
        
        # 检查是否添加了学科标识
        subjects = [concept.get("subject") for concept in concepts]
        self.assertIn("数学", subjects)
        self.assertIn("科学", subjects)
        
        # 检查是否有node_id
        for concept in concepts:
            self.assertIn("node_id", concept)
    
    def test_generate_cross_subject_pairs(self):
        """测试生成跨学科概念对"""
        concepts = self.associator._extract_all_concepts(self.subject_graphs)
        pairs = self.associator._generate_cross_subject_pairs(concepts)
        
        # 应该有至少一对跨学科组合
        self.assertGreaterEqual(len(pairs), 1)
        
        # 每对概念应来自不同学科
        for concept_a, concept_b in pairs[:5]:  # 检查前5对
            self.assertNotEqual(
                concept_a.get("subject"), 
                concept_b.get("subject")
            )
    
    def test_calculate_concept_similarity(self):
        """测试计算概念相似度"""
        concept_a = {
            "name": "函数概念",
            "description": "数学中的函数定义"
        }
        
        concept_b = {
            "name": "变量关系",
            "description": "科学实验中的变量"
        }
        
        similarity = self.associator._calculate_concept_similarity(concept_a, concept_b)
        
        # 相似度应在合理范围内
        self.assertGreaterEqual(similarity, 0.0)
        self.assertLessEqual(similarity, 1.0)
    
    def test_infer_link_type(self):
        """测试推断关联类型"""
        # 测试时间关联（历史）
        history_concept = {"subject": "历史", "description": "唐朝时期"}
        other_concept = {"subject": "科学", "description": "科技发展"}
        
        link_type = self.associator._infer_link_type(history_concept, other_concept)
        self.assertEqual(link_type, "temporal")
        
        # 测试因果关系
        cause_concept = {"description": "因为气候变化"}
        effect_concept = {"description": "所以海平面上升"}
        
        link_type = self.associator._infer_link_type(cause_concept, effect_concept)
        self.assertEqual(link_type, "causal")
    
    def test_calculate_link_strength(self):
        """测试计算关联强度"""
        similarity = 0.8
        link_type = "causal"
        concept_a = {"difficulty": 0.6}
        concept_b = {"difficulty": 0.5}
        
        strength = self.associator._calculate_link_strength(
            similarity, link_type, concept_a, concept_b
        )
        
        self.assertGreaterEqual(strength, 0.0)
        self.assertLessEqual(strength, 1.0)


class TestCrossDisciplinaryQuestionGenerator(unittest.TestCase):
    """测试CrossDisciplinaryQuestionGenerator类"""
    
    def setUp(self):
        """测试前准备"""
        self.generator = CrossDisciplinaryQuestionGenerator()
        
        # 模拟知识关联
        self.knowledge_link = KnowledgeLink(
            link_id="LINK_001",
            source_concept={
                "node_id": "MATH_001",
                "name": "函数概念",
                "subject": "数学",
                "difficulty": 0.6
            },
            target_concept={
                "node_id": "SCI_001",
                "name": "实验变量", 
                "subject": "科学",
                "difficulty": 0.5
            },
            link_type="applicative",
            strength=0.75
        )
    
    def test_initialization(self):
        """测试初始化"""
        self.assertIn("question_templates", self.generator.__dict__)
        self.assertIn("scenario_templates", self.generator.__dict__)
        self.assertIn("product_templates", self.generator.__dict__)
        
        # 检查模板是否加载
        self.assertIn("analysis_synthesis", self.generator.question_templates)
    
    def test_select_template(self):
        """测试选择模板"""
        # 测试有效的类型
        template = self.generator._select_template("analysis_synthesis", 0.5)
        self.assertIsInstance(template, str)
        self.assertGreater(len(template), 10)
        
        # 测试无效类型（应返回默认模板）
        template = self.generator._select_template("unknown_type", 0.5)
        self.assertIsInstance(template, str)
    
    def test_prepare_fill_data(self):
        """测试准备填充数据"""
        fill_data = self.generator._prepare_fill_data(
            self.knowledge_link, "analysis_synthesis"
        )
        
        # 检查必要字段
        required_fields = ["concept_a", "concept_b", "subject_a", "subject_b", "link_type"]
        for field in required_fields:
            self.assertIn(field, fill_data)
            self.assertIsInstance(fill_data[field], str)
    
    def test_build_question_context(self):
        """测试构建问题上下文"""
        context = self.generator._build_question_context(
            self.knowledge_link, "analysis_synthesis"
        )
        
        # 检查上下文结构
        self.assertIn("background", context)
        self.assertIn("learning_objectives", context)
        self.assertIn("key_concepts", context)
        
        # 检查内容
        self.assertIsInstance(context["learning_objectives"], list)
        self.assertIsInstance(context["key_concepts"], list)
    
    def test_generate_expected_answer(self):
        """测试生成预期答案"""
        expected_answer = self.generator._generate_expected_answer(
            self.knowledge_link, "analysis_synthesis", "测试问题"
        )
        
        # 检查答案结构
        self.assertIn("answer_structure", expected_answer)
        self.assertIn("key_points", expected_answer)
        self.assertIn("scoring_criteria", expected_answer)
        
        # 检查类型
        self.assertIsInstance(expected_answer["key_points"], list)
        self.assertIsInstance(expected_answer["scoring_criteria"], list)


class TestCollaborativePathPlanner(unittest.TestCase):
    """测试CollaborativePathPlanner类"""
    
    def setUp(self):
        """测试前准备"""
        self.planner = CollaborativePathPlanner()
        
        # 模拟学习目标
        self.learning_objectives = [
            {
                "objective_id": "obj_001",
                "description": "理解函数概念在实验中的应用",
                "target_subjects": ["数学", "科学"],
                "priority": "high"
            }
        ]
        
        # 模拟知识关联
        self.knowledge_links = [
            KnowledgeLink(
                link_id="LINK_001",
                source_concept={"node_id": "MATH_001", "name": "函数概念", "subject": "数学"},
                target_concept={"node_id": "SCI_001", "name": "实验变量", "subject": "科学"},
                link_type="applicative",
                strength=0.75
            )
        ]
    
    def test_initialization(self):
        """测试初始化"""
        self.assertIn("activity_types", self.planner.__dict__)
        self.assertIn("resource_recommendations", self.planner.__dict__)
        
        # 检查活动类型定义
        self.assertIn("concept_learning", self.planner.activity_types)
    
    def test_analyze_learning_objectives(self):
        """测试分析学习目标"""
        analyzed = self.planner._analyze_learning_objectives(
            self.learning_objectives, self.knowledge_links
        )
        
        self.assertIsInstance(analyzed, list)
        self.assertEqual(len(analyzed), 1)
        
        # 检查分析结果结构
        obj = analyzed[0]
        self.assertIn("objective_id", obj)
        self.assertIn("keywords", obj)
        self.assertIn("related_knowledge_links", obj)
        self.assertIn("required_skills", obj)
    
    def test_extract_keywords_from_text(self):
        """测试从文本提取关键词"""
        text = "理解函数概念在科学实验中的应用方法"
        keywords = self.planner._extract_keywords_from_text(text)
        
        self.assertIsInstance(keywords, list)
        self.assertGreater(len(keywords), 0)
        
        # 检查是否过滤停用词
        self.assertNotIn("的", keywords)
        self.assertNotIn("在", keywords)
    
    def test_identify_primary_subject(self):
        """测试识别主要学科"""
        objective = {
            "description": "理解函数概念在实验中的应用",
            "keywords": ["函数", "概念", "实验", "应用"]
        }
        
        primary = self.planner._identify_primary_subject(objective)
        
        # 应返回有效的学科名称
        valid_subjects = ["语文", "数学", "英语", "科学", "历史", "综合"]
        self.assertIn(primary, valid_subjects)
    
    def test_classify_objective_type(self):
        """测试分类学习目标类型"""
        # 概念理解型
        desc1 = "理解函数的基本概念"
        type1 = self.planner._classify_objective_type(desc1)
        self.assertEqual(type1, "conceptual_understanding")
        
        # 问题解决型
        desc2 = "设计实验方案解决实际问题"
        type2 = self.planner._classify_objective_type(desc2)
        self.assertEqual(type2, "problem_solving")
        
        # 分析思考型
        desc3 = "分析历史事件的影响因素"
        type3 = self.planner._classify_objective_type(desc3)
        self.assertEqual(type3, "analytical_thinking")


class TestAssessmentIntegrator(unittest.TestCase):
    """测试AssessmentIntegrator类"""
    
    def setUp(self):
        """测试前准备"""
        self.integrator = AssessmentIntegrator()
    
    def test_initialization(self):
        """测试初始化"""
        self.assertIn("cross_disciplinary_dimensions", self.integrator.__dict__)
        self.assertIn("rubrics", self.integrator.__dict__)
        
        # 检查能力维度定义
        self.assertIn("integration_ability", self.integrator.cross_disciplinary_dimensions)
    
    def test_collect_subject_scores(self):
        """测试收集学科分数"""
        subject_assessments = {
            "数学": {"score": 85.0},
            "科学": {"overall_theta": 0.9}
        }
        
        scores = self.integrator._collect_subject_scores(subject_assessments)
        
        self.assertEqual(scores["数学"], 85.0)
        self.assertEqual(scores["科学"], 90.0)  # 0.9 * 100
    
    def test_calculate_overall_score(self):
        """测试计算综合分数"""
        subject_scores = {
            "数学": 85.0,
            "科学": 90.0
        }
        
        cross_disciplinary_abilities = {
            "integration_ability": 80.0,
            "transfer_ability": 75.0
        }
        
        overall_score = self.integrator._calculate_overall_score(
            subject_scores, cross_disciplinary_abilities
        )
        
        # 应在合理范围内
        self.assertGreaterEqual(overall_score, 0.0)
        self.assertLessEqual(overall_score, 100.0)
    
    def test_generate_detailed_feedback(self):
        """测试生成详细反馈"""
        subject_scores = {"数学": 85.0, "科学": 90.0}
        cross_disciplinary_abilities = {"integration_ability": 80.0}
        overall_score = 85.0
        
        feedback = self.integrator._generate_detailed_feedback(
            subject_scores, cross_disciplinary_abilities, overall_score
        )
        
        self.assertIsInstance(feedback, list)
        self.assertGreater(len(feedback), 0)
        
        # 每条反馈应该是字符串
        for item in feedback:
            self.assertIsInstance(item, str)


class TestCrossDisciplinaryEngineIntegration(unittest.TestCase):
    """测试CrossDisciplinaryEngine集成功能"""
    
    def setUp(self):
        """测试前准备"""
        # 模拟插件注册中心
        self.mock_registry = Mock()
        self.mock_registry.list_plugins.return_value = [
            {"subject_name": "数学", "version": "1.0.0"},
            {"subject_name": "科学", "version": "1.0.0"}
        ]
        
        self.mock_registry.get_plugin.return_value = Mock(
            get_knowledge_graph=Mock(return_value={
                "nodes": [
                    {
                        "id": "MATH_001",
                        "name": "函数概念",
                        "description": "数学函数定义",
                        "difficulty": 0.6
                    }
                ]
            })
        )
    
    def test_engine_initialization(self):
        """测试引擎初始化"""
        engine = CrossDisciplinaryEngine(self.mock_registry)
        
        self.assertIsNotNone(engine.plugin_registry)
        self.assertIsInstance(engine.knowledge_associator, KnowledgeAssociator)
        self.assertIsInstance(engine.question_generator, CrossDisciplinaryQuestionGenerator)
        self.assertIsInstance(engine.path_planner, CollaborativePathPlanner)
        self.assertIsInstance(engine.assessment_integrator, AssessmentIntegrator)
    
    def test_discover_links_with_mocked_data(self):
        """测试发现关联（使用模拟数据）"""
        engine = CrossDisciplinaryEngine(self.mock_registry)
        
        with patch.object(engine.knowledge_associator, 'discover_links') as mock_discover:
            mock_discover.return_value = [
                KnowledgeLink(
                    link_id="LINK_001",
                    source_concept={"node_id": "MATH_001", "name": "函数概念", "subject": "数学"},
                    target_concept={"node_id": "SCI_001", "name": "实验变量", "subject": "科学"},
                    link_type="applicative",
                    strength=0.75
                )
            ]
            
            links = engine.discover_cross_disciplinary_links(
                subject_names=["数学", "科学"],
                grade="四年级",
                min_strength=0.6
            )
            
            self.assertEqual(len(links), 1)
            self.assertEqual(links[0].link_id, "LINK_001")
            
            # 检查缓存
            cache_key = "数学_科学_四年级"
            cached = engine.get_cross_disciplinary_graph(["数学", "科学"], "四年级")
            self.assertIsNotNone(cached)
    
    def test_generate_question_with_mocked_link(self):
        """测试生成问题（使用模拟关联）"""
        engine = CrossDisciplinaryEngine(self.mock_registry)
        
        # 模拟一个知识关联
        mock_link = KnowledgeLink(
            link_id="LINK_001",
            source_concept={"node_id": "MATH_001", "name": "函数概念", "subject": "数学"},
            target_concept={"node_id": "SCI_001", "name": "实验变量", "subject": "科学"},
            link_type="applicative",
            strength=0.75
        )
        
        with patch.object(engine.question_generator, 'generate_question') as mock_generate:
            mock_question = Mock(
                question_id="CDQ_001",
                type="analysis_synthesis",
                stem="测试问题",
                difficulty=0.6
            )
            mock_generate.return_value = mock_question
            
            question = engine.generate_integrated_question(
                knowledge_link=mock_link,
                question_type="analysis_synthesis",
                difficulty=0.6
            )
            
            self.assertEqual(question.question_id, "CDQ_001")
            self.assertEqual(question.type, "analysis_synthesis")
            
            # 检查缓存
            cached = engine.get_generated_question("CDQ_001")
            self.assertIsNotNone(cached)


def run_tests():
    """运行所有测试"""
    # 创建测试套件
    test_suite = unittest.TestSuite()
    
    # 添加测试类
    test_classes = [
        TestKnowledgeLink,
        TestKnowledgeAssociator,
        TestCrossDisciplinaryQuestionGenerator,
        TestCollaborativePathPlanner,
        TestAssessmentIntegrator,
        TestCrossDisciplinaryEngineIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # 运行测试
    print("运行多学科协同学习引擎单元测试...")
    print("=" * 60)
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    print("=" * 60)
    print(f"测试完成: {result.testsRun} 个测试")
    print(f"通过: {result.testsRun - len(result.failures) - len(result.errors)}")
    
    if result.failures:
        print(f"失败: {len(result.failures)}")
        for failure in result.failures:
            print(f"\n{failure[0]}: {failure[1]}")
    
    if result.errors:
        print(f"错误: {len(result.errors)}")
        for error in result.errors:
            print(f"\n{error[0]}: {error[1]}")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)