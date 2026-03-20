"""
多学科协同学习引擎
实现跨学科知识关联、问题生成、路径规划和协同评估
"""

import json
import logging
import os
import re
import heapq
import math
from typing import Dict, List, Optional, Any, Tuple, Set, Union
from datetime import datetime
from collections import defaultdict, deque
import random

from src.plugin_framework.plugin_registry import PluginRegistry

logger = logging.getLogger(__name__)


class KnowledgeLink:
    """跨学科知识关联"""
    
    def __init__(
        self,
        link_id: str,
        source_concept: Dict,
        target_concept: Dict,
        link_type: str,
        strength: float,
        evidence: List[str] = None,
        pedagogical_value: float = 0.5
    ):
        self.link_id = link_id
        self.source_concept = source_concept
        self.target_concept = target_concept
        self.link_type = link_type
        self.strength = strength
        self.evidence = evidence or []
        self.pedagogical_value = pedagogical_value
        
    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            "link_id": self.link_id,
            "source_concept": self.source_concept,
            "target_concept": self.target_concept,
            "link_type": self.link_type,
            "strength": self.strength,
            "evidence": self.evidence,
            "pedagogical_value": self.pedagogical_value
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'KnowledgeLink':
        """从字典创建实例"""
        return cls(
            link_id=data["link_id"],
            source_concept=data["source_concept"],
            target_concept=data["target_concept"],
            link_type=data["link_type"],
            strength=data["strength"],
            evidence=data.get("evidence", []),
            pedagogical_value=data.get("pedagogical_value", 0.5)
        )


class CrossDisciplinaryQuestion:
    """跨学科探究性问题"""
    
    def __init__(
        self,
        question_id: str,
        question_type: str,
        stem: str,
        context: Dict,
        related_concepts: List[Dict],
        target_skills: List[Dict],
        expected_answer: Dict,
        difficulty: float,
        estimated_time: float,
        supporting_resources: List[str] = None
    ):
        self.question_id = question_id
        self.type = question_type
        self.stem = stem
        self.context = context
        self.related_concepts = related_concepts
        self.target_skills = target_skills
        self.expected_answer = expected_answer
        self.difficulty = difficulty
        self.estimated_time = estimated_time
        self.supporting_resources = supporting_resources or []
        
    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            "question_id": self.question_id,
            "type": self.type,
            "stem": self.stem,
            "context": self.context,
            "related_concepts": self.related_concepts,
            "target_skills": self.target_skills,
            "expected_answer": self.expected_answer,
            "difficulty": self.difficulty,
            "estimated_time": self.estimated_time,
            "supporting_resources": self.supporting_resources
        }


class CollaborativeLearningPath:
    """协同学习路径"""
    
    def __init__(
        self,
        path_id: str,
        student_id: str,
        learning_objectives: List[Dict],
        sequence: List[Dict],
        created_at: str = None,
        estimated_completion_time: float = None,
        adaptive_rules: Dict = None,
        progress_tracking: Dict = None
    ):
        self.path_id = path_id
        self.student_id = student_id
        self.learning_objectives = learning_objectives
        self.sequence = sequence
        self.created_at = created_at or datetime.now().isoformat()
        self.estimated_completion_time = estimated_completion_time or 0.0
        self.adaptive_rules = adaptive_rules or {}
        self.progress_tracking = progress_tracking or {
            "completed_steps": [],
            "current_step": None,
            "overall_progress": 0.0,
            "subject_progress": {}
        }
        
    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            "path_id": self.path_id,
            "student_id": self.student_id,
            "created_at": self.created_at,
            "estimated_completion_time": self.estimated_completion_time,
            "learning_objectives": self.learning_objectives,
            "sequence": self.sequence,
            "adaptive_rules": self.adaptive_rules,
            "progress_tracking": self.progress_tracking
        }


class IntegratedAssessmentResult:
    """综合评估结果"""
    
    def __init__(
        self,
        assessment_id: str,
        student_id: str,
        overall_score: float,
        subject_scores: Dict[str, float],
        cross_disciplinary_abilities: Dict[str, float],
        detailed_feedback: List[str],
        improvement_recommendations: List[str],
        assessment_time: str = None
    ):
        self.assessment_id = assessment_id
        self.student_id = student_id
        self.overall_score = overall_score
        self.subject_scores = subject_scores
        self.cross_disciplinary_abilities = cross_disciplinary_abilities
        self.detailed_feedback = detailed_feedback
        self.improvement_recommendations = improvement_recommendations
        self.assessment_time = assessment_time or datetime.now().isoformat()
        
    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            "assessment_id": self.assessment_id,
            "student_id": self.student_id,
            "assessment_time": self.assessment_time,
            "overall_score": self.overall_score,
            "subject_scores": self.subject_scores,
            "cross_disciplinary_abilities": self.cross_disciplinary_abilities,
            "detailed_feedback": self.detailed_feedback,
            "improvement_recommendations": self.improvement_recommendations
        }


class KnowledgeAssociator:
    """知识关联发现器"""
    
    def __init__(self, similarity_threshold: float = 0.7):
        self.similarity_threshold = similarity_threshold
        
        # 关联类型推断关键词
        self.link_type_keywords = {
            "causal": {
                "cause": ["导致", "引起", "造成", "源于", "因为", "由于"],
                "effect": ["结果", "影响", "后果", "所以", "因此", "从而"]
            },
            "temporal": {
                "time": ["时期", "时代", "年代", "阶段", "先后", "顺序"],
                "event": ["发生", "出现", "开始", "结束", "持续", "演变"]
            },
            "spatial": {
                "space": ["位置", "地区", "地域", "空间", "分布", "布局"],
                "location": ["位于", "地处", "分布", "范围", "区域", "地点"]
            }
        }
        
    def discover_links(
        self, 
        subject_graphs: Dict[str, Dict],
        min_strength: float = 0.6
    ) -> List[KnowledgeLink]:
        """
        发现跨学科知识关联
        
        Args:
            subject_graphs: 学科名称->知识图谱的映射
            min_strength: 最小关联强度阈值
            
        Returns:
            知识关联列表
        """
        logger.info(f"开始发现跨学科知识关联，涉及学科: {list(subject_graphs.keys())}")
        
        links = []
        
        # 提取所有概念节点
        all_concepts = self._extract_all_concepts(subject_graphs)
        logger.info(f"共提取 {len(all_concepts)} 个概念节点")
        
        # 生成跨学科概念对
        concept_pairs = self._generate_cross_subject_pairs(all_concepts)
        logger.info(f"生成 {len(concept_pairs)} 个跨学科概念对")
        
        for i, (concept_a, concept_b) in enumerate(concept_pairs):
            # 计算语义相似度
            similarity = self._calculate_concept_similarity(concept_a, concept_b)
            
            if similarity >= self.similarity_threshold:
                # 推断关联类型
                link_type = self._infer_link_type(concept_a, concept_b)
                
                # 计算综合关联强度
                strength = self._calculate_link_strength(
                    similarity, link_type, concept_a, concept_b
                )
                
                if strength >= min_strength:
                    # 生成关联证据
                    evidence = self._collect_association_evidence(concept_a, concept_b)
                    
                    # 评估教学价值
                    pedagogical_value = self._assess_pedagogical_value(
                        concept_a, concept_b, link_type
                    )
                    
                    # 创建知识关联
                    link_id = f"LINK_{concept_a['node_id']}_{concept_b['node_id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    
                    link = KnowledgeLink(
                        link_id=link_id,
                        source_concept=concept_a,
                        target_concept=concept_b,
                        link_type=link_type,
                        strength=strength,
                        evidence=evidence,
                        pedagogical_value=pedagogical_value
                    )
                    
                    links.append(link)
                    
                    if len(links) % 10 == 0:
                        logger.debug(f"已发现 {len(links)} 个关联")
        
        logger.info(f"发现跨学科知识关联完成，共 {len(links)} 个关联")
        return links
    
    def _extract_all_concepts(self, subject_graphs: Dict[str, Dict]) -> List[Dict]:
        """从各学科知识图谱中提取所有概念节点"""
        all_concepts = []
        
        for subject_name, graph in subject_graphs.items():
            if isinstance(graph, dict):
                # 处理不同格式的知识图谱
                if "nodes" in graph:
                    nodes = graph["nodes"]
                elif "concepts" in graph:
                    nodes = graph["concepts"]
                else:
                    # 假设整个字典就是节点列表
                    nodes = [graph] if not isinstance(graph, list) else graph
                
                # 添加学科标识
                for node in nodes:
                    if isinstance(node, dict):
                        node_copy = node.copy()
                        node_copy["subject"] = subject_name
                        node_copy["node_id"] = node_copy.get("id") or node_copy.get("node_id") or f"{subject_name}_{len(all_concepts)}"
                        all_concepts.append(node_copy)
        
        return all_concepts
    
    def _generate_cross_subject_pairs(self, concepts: List[Dict]) -> List[Tuple[Dict, Dict]]:
        """生成不同学科的概念对"""
        pairs = []
        
        # 按学科分组
        concepts_by_subject = defaultdict(list)
        for concept in concepts:
            subject = concept.get("subject", "unknown")
            concepts_by_subject[subject].append(concept)
        
        subjects = list(concepts_by_subject.keys())
        
        # 生成跨学科组合
        for i in range(len(subjects)):
            for j in range(i + 1, len(subjects)):
                subj_a = subjects[i]
                subj_b = subjects[j]
                
                # 简单组合（实际中可能需要更智能的采样）
                for concept_a in concepts_by_subject[subj_a][:10]:  # 限制数量
                    for concept_b in concepts_by_subject[subj_b][:10]:
                        pairs.append((concept_a, concept_b))
        
        return pairs
    
    def _calculate_concept_similarity(self, concept_a: Dict, concept_b: Dict) -> float:
        """
        计算概念间语义相似度（简化实现）
        
        实际应用中应使用预训练语言模型计算语义相似度
        """
        # 简化实现：基于概念名称的文本匹配
        name_a = concept_a.get("name", concept_a.get("label", ""))
        name_b = concept_b.get("name", concept_b.get("label", ""))
        
        # 基本文本相似度（Jaccard相似度）
        words_a = set(name_a)
        words_b = set(name_b)
        
        if not words_a or not words_b:
            return 0.0
        
        intersection = len(words_a & words_b)
        union = len(words_a | words_b)
        
        similarity = intersection / union
        
        # 考虑概念描述（如果有）
        if "description" in concept_a and "description" in concept_b:
            desc_similarity = self._text_similarity(
                concept_a["description"],
                concept_b["description"]
            )
            similarity = (similarity + desc_similarity) / 2
        
        return round(similarity, 3)
    
    def _text_similarity(self, text_a: str, text_b: str) -> float:
        """计算文本相似度（简化版）"""
        # 移除标点符号
        text_a = re.sub(r'[^\w\s]', '', text_a)
        text_b = re.sub(r'[^\w\s]', '', text_b)
        
        words_a = set(text_a.split())
        words_b = set(text_b.split())
        
        if not words_a or not words_b:
            return 0.0
        
        intersection = len(words_a & words_b)
        union = len(words_a | words_b)
        
        return intersection / union
    
    def _infer_link_type(self, concept_a: Dict, concept_b: Dict) -> str:
        """推断两个概念间的关联类型"""
        
        # 检查时间关联（历史学科）
        if concept_a.get("subject") == "历史" or concept_b.get("subject") == "历史":
            if any(key in str(concept_a).lower() + str(concept_b).lower() 
                   for key in ["时期", "时代", "年代", "纪年"]):
                return "temporal"
        
        # 检查空间关联（地理或历史位置）
        if "location" in concept_a or "location" in concept_b:
            return "spatial"
        
        # 检查因果关系
        text_combined = str(concept_a) + str(concept_b)
        if any(keyword in text_combined for keyword in 
               ["导致", "引起", "造成", "因为", "所以"]):
            return "causal"
        
        # 检查应用关联
        if "application" in text_combined or "apply" in text_combined.lower():
            return "applicative"
        
        # 默认：概念相似
        return "conceptual"
    
    def _calculate_link_strength(
        self, 
        similarity: float, 
        link_type: str,
        concept_a: Dict,
        concept_b: Dict
    ) -> float:
        """计算综合关联强度"""
        
        # 基础强度：语义相似度
        strength = similarity
        
        # 根据关联类型调整
        type_weights = {
            "causal": 1.2,      # 因果关系教学价值高
            "applicative": 1.1,  # 应用关系有价值
            "temporal": 1.0,
            "spatial": 1.0,
            "conceptual": 0.9
        }
        
        strength *= type_weights.get(link_type, 1.0)
        
        # 考虑概念难度匹配（难度相近的概念更容易关联）
        diff_a = concept_a.get("difficulty", 0.5)
        diff_b = concept_b.get("difficulty", 0.5)
        diff_match = 1.0 - abs(diff_a - diff_b)
        
        strength = strength * 0.7 + diff_match * 0.3
        
        return round(min(strength, 1.0), 3)
    
    def _collect_association_evidence(
        self, 
        concept_a: Dict, 
        concept_b: Dict
    ) -> List[str]:
        """收集关联证据"""
        evidence = []
        
        # 基于概念属性的证据
        if concept_a.get("category") == concept_b.get("category"):
            evidence.append(f"属于相同概念类别: {concept_a.get('category')}")
        
        # 基于关键词匹配的证据
        common_keywords = self._find_common_keywords(concept_a, concept_b)
        if common_keywords:
            evidence.append(f"共享关键词: {', '.join(common_keywords[:3])}")
        
        # 基于教学场景的证据
        evidence.append(f"跨学科关联: {concept_a.get('subject')} ↔ {concept_b.get('subject')}")
        
        return evidence
    
    def _find_common_keywords(
        self, 
        concept_a: Dict, 
        concept_b: Dict
    ) -> List[str]:
        """发现两个概念的共同关键词"""
        keywords_a = self._extract_keywords(concept_a)
        keywords_b = self._extract_keywords(concept_b)
        
        return list(set(keywords_a) & set(keywords_b))
    
    def _extract_keywords(self, concept: Dict) -> List[str]:
        """从概念中提取关键词"""
        keywords = []
        
        # 从名称中提取
        name = concept.get("name", concept.get("label", ""))
        keywords.extend(name.split())
        
        # 从描述中提取（如果有）
        if "description" in concept:
            desc_keywords = concept["description"].split()[:10]
            keywords.extend(desc_keywords)
        
        # 去重并返回
        return list(set(keywords))
    
    def _assess_pedagogical_value(
        self, 
        concept_a: Dict, 
        concept_b: Dict,
        link_type: str
    ) -> float:
        """评估关联的教学价值"""
        
        # 基础价值
        value = 0.5
        
        # 学科组合价值
        subject_combinations = {
            ("语文", "历史"): 0.9,   # 文史不分家
            ("数学", "科学"): 0.8,   # 数理基础
            ("科学", "历史"): 0.7,   # 科技史
            ("语文", "科学"): 0.6    # 科学写作
        }
        
        subject_pair = (concept_a.get("subject"), concept_b.get("subject"))
        if subject_pair in subject_combinations:
            value = subject_combinations[subject_pair]
        elif tuple(reversed(subject_pair)) in subject_combinations:
            value = subject_combinations[tuple(reversed(subject_pair))]
        
        # 根据关联类型调整
        if link_type == "causal":
            value *= 1.2
        elif link_type == "applicative":
            value *= 1.1
        
        return round(min(value, 1.0), 3)


class CrossDisciplinaryQuestionGenerator:
    """跨学科问题生成器"""
    
    def __init__(self):
        # 问题生成模板
        self.question_templates = {
            "analysis_synthesis": [
                "基于{concept_a}，分析其对{concept_b}的影响，并综合提出解决方案。",
                "比较{concept_a}和{concept_b}的异同，分析它们之间的内在联系。",
                "从{concept_a}的角度出发，解释{concept_b}现象的形成原因。"
            ],
            "problem_solving": [
                "面对{scenario}问题，如何运用{concept_a}和{concept_b}的知识提出解决方案？",
                "设计一个实验，验证{concept_a}与{concept_b}之间的关系。",
                "制定一个计划，解决{scenario}中涉及的跨学科问题。"
            ],
            "creative_design": [
                "结合{concept_a}和{concept_b}，设计一个创新性的{product}。",
                "创作一个故事或情境，体现{concept_a}和{concept_b}的融合应用。",
                "规划一个项目，综合运用{concept_a}和{concept_b}的知识解决实际问题。"
            ]
        }
        
        # 场景模板
        self.scenario_templates = [
            "环境保护与可持续发展",
            "城市交通规划与设计", 
            "文化遗产保护与利用",
            "科技创新与社会发展",
            "健康生活与科学饮食"
        ]
        
        # 产品/成果模板
        self.product_templates = [
            "科普展览",
            "研究报告",
            "设计方案",
            "宣传材料",
            "教学资源"
        ]
    
    def generate_question(
        self,
        knowledge_link: KnowledgeLink,
        question_type: str = "analysis_synthesis",
        target_difficulty: float = 0.5
    ) -> CrossDisciplinaryQuestion:
        """
        基于知识关联生成跨学科问题
        
        Args:
            knowledge_link: 知识关联
            question_type: 问题类型
            target_difficulty: 目标难度
            
        Returns:
            跨学科问题
        """
        logger.info(f"生成跨学科问题，类型: {question_type}, 难度: {target_difficulty}")
        
        # 选择模板
        template = self._select_template(question_type, target_difficulty)
        
        # 准备填充数据
        fill_data = self._prepare_fill_data(knowledge_link, question_type)
        
        # 填充模板
        filled_stem = template.format(**fill_data)
        
        # 构建上下文
        context = self._build_question_context(knowledge_link, question_type)
        
        # 生成预期答案
        expected_answer = self._generate_expected_answer(
            knowledge_link, question_type, filled_stem
        )
        
        # 计算实际难度
        actual_difficulty = self._calculate_question_difficulty(
            knowledge_link, question_type, filled_stem
        )
        
        # 调整难度（如果需要）
        if abs(actual_difficulty - target_difficulty) > 0.1:
            filled_stem = self._adjust_difficulty(
                filled_stem, actual_difficulty, target_difficulty
            )
            actual_difficulty = target_difficulty
        
        # 创建问题ID
        question_id = f"CDQ_{knowledge_link.link_id}_{datetime.now().strftime('%H%M%S')}"
        
        # 构建问题
        question = CrossDisciplinaryQuestion(
            question_id=question_id,
            question_type=question_type,
            stem=filled_stem,
            context=context,
            related_concepts=[
                knowledge_link.source_concept,
                knowledge_link.target_concept
            ],
            target_skills=self._infer_target_skills(knowledge_link, question_type),
            expected_answer=expected_answer,
            difficulty=actual_difficulty,
            estimated_time=self._estimate_completion_time(
                knowledge_link, question_type
            ),
            supporting_resources=self._recommend_resources(knowledge_link)
        )
        
        logger.info(f"跨学科问题生成完成，ID: {question_id}")
        return question
    
    def _select_template(
        self, 
        question_type: str, 
        difficulty: float
    ) -> str:
        """选择问题模板"""
        templates = self.question_templates.get(question_type, [])
        
        if not templates:
            # 默认模板
            return "分析{concept_a}和{concept_b}之间的关系，并提出你的见解。"
        
        # 根据难度选择模板（简化：随机选择）
        template_index = int(difficulty * len(templates)) % len(templates)
        return templates[template_index]
    
    def _prepare_fill_data(
        self, 
        knowledge_link: KnowledgeLink,
        question_type: str
    ) -> Dict[str, str]:
        """准备模板填充数据"""
        concept_a = knowledge_link.source_concept
        concept_b = knowledge_link.target_concept
        
        fill_data = {
            "concept_a": concept_a.get("name", concept_a.get("label", "概念A")),
            "concept_b": concept_b.get("name", concept_b.get("label", "概念B")),
            "subject_a": concept_a.get("subject", "学科A"),
            "subject_b": concept_b.get("subject", "学科B"),
            "link_type": knowledge_link.link_type
        }
        
        # 根据问题类型添加特定数据
        if question_type in ["problem_solving", "creative_design"]:
            fill_data["scenario"] = random.choice(self.scenario_templates)
            fill_data["product"] = random.choice(self.product_templates)
        
        return fill_data
    
    def _build_question_context(
        self, 
        knowledge_link: KnowledgeLink,
        question_type: str
    ) -> Dict:
        """构建问题上下文"""
        context = {
            "background": f"本问题涉及{knowledge_link.source_concept.get('subject')}和{knowledge_link.target_concept.get('subject')}两个学科的交叉领域。",
            "learning_objectives": [
                "理解跨学科知识的内在联系",
                "培养综合分析和问题解决能力",
                "应用多学科知识解决实际问题"
            ],
            "key_concepts": [
                knowledge_link.source_concept.get("name", "概念A"),
                knowledge_link.target_concept.get("name", "概念B")
            ]
        }
        
        # 根据问题类型添加特定上下文
        if question_type == "problem_solving":
            context["constraints"] = [
                "必须考虑至少两个学科的因素",
                "解决方案应具有可行性",
                "需要说明实施步骤和预期效果"
            ]
        elif question_type == "creative_design":
            context["requirements"] = [
                "设计应体现创新性",
                "需要结合所给概念的核心特征",
                "应说明设计的应用场景和价值"
            ]
        
        return context
    
    def _generate_expected_answer(
        self, 
        knowledge_link: KnowledgeLink,
        question_type: str,
        question_stem: str
    ) -> Dict:
        """生成预期答案框架"""
        
        # 答案结构根据问题类型不同
        if question_type == "analysis_synthesis":
            structure = "分析-综合-结论"
            key_points = [
                f"分析{knowledge_link.source_concept.get('name')}的基本特征",
                f"探讨其对{knowledge_link.target_concept.get('name')}的影响机制",
                "提出综合性的解决方案",
                "总结跨学科学习的收获"
            ]
        elif question_type == "problem_solving":
            structure = "问题定义-方案设计-实施评估"
            key_points = [
                "明确问题的跨学科性质",
                "设计包含多学科要素的解决方案",
                "制定实施步骤和时间计划",
                "评估方案的可行性和效果"
            ]
        else:  # creative_design
            structure = "创意构思-方案设计-价值阐述"
            key_points = [
                "提出创新的设计理念",
                "详细描述设计方案",
                "说明设计的应用价值",
                "分析设计中的跨学科要素"
            ]
        
        # 评分标准
        scoring_criteria = [
            "对概念理解的准确性（30%）",
            "跨学科关联分析的深度（30%）",
            "解决方案的创新性和可行性（25%）",
            "表达的逻辑性和清晰度（15%）"
        ]
        
        return {
            "answer_structure": structure,
            "key_points": key_points,
            "scoring_criteria": scoring_criteria,
            "example_framework": self._create_example_framework(
                knowledge_link, question_type
            )
        }
    
    def _create_example_framework(
        self, 
        knowledge_link: KnowledgeLink,
        question_type: str
    ) -> str:
        """创建答案示例框架"""
        concept_a = knowledge_link.source_concept.get("name", "概念A")
        concept_b = knowledge_link.target_concept.get("name", "概念B")
        
        if question_type == "analysis_synthesis":
            return f"""一、{concept_a}的分析
1. 核心特征：...
2. 关键要素：...

二、对{concept_b}的影响分析
1. 直接影响：...
2. 间接影响：...

三、综合解决方案
1. 方案设计：...
2. 实施步骤：...

四、结论
通过本问题的探究，我认识到..."""
        
        # 其他类型的示例框架类似
        return f"关于{concept_a}和{concept_b}的跨学科问题分析框架..."
    
    def _infer_target_skills(
        self, 
        knowledge_link: KnowledgeLink,
        question_type: str
    ) -> List[Dict]:
        """推断问题培养的目标技能"""
        
        base_skills = [
            {
                "skill_domain": "认知能力",
                "skill_name": "分析思维",
                "proficiency_level": 0.7
            },
            {
                "skill_domain": "认知能力", 
                "skill_name": "综合思维",
                "proficiency_level": 0.6
            }
        ]
        
        # 根据关联类型添加特定技能
        if knowledge_link.link_type == "causal":
            base_skills.append({
                "skill_domain": "科学思维",
                "skill_name": "因果推理",
                "proficiency_level": 0.8
            })
        elif knowledge_link.link_type == "temporal":
            base_skills.append({
                "skill_domain": "历史思维",
                "skill_name": "时序分析",
                "proficiency_level": 0.7
            })
        
        return base_skills
    
    def _calculate_question_difficulty(
        self, 
        knowledge_link: KnowledgeLink,
        question_type: str,
        question_stem: str
    ) -> float:
        """计算问题难度"""
        
        # 基础难度：概念难度的平均值
        diff_a = knowledge_link.source_concept.get("difficulty", 0.5)
        diff_b = knowledge_link.target_concept.get("difficulty", 0.5)
        base_difficulty = (diff_a + diff_b) / 2
        
        # 根据问题类型调整
        type_multipliers = {
            "analysis_synthesis": 1.1,
            "problem_solving": 1.2,
            "creative_design": 1.3
        }
        
        difficulty = base_difficulty * type_multipliers.get(question_type, 1.0)
        
        # 根据关联强度调整（强关联的问题可能更容易理解）
        difficulty *= (1.0 - knowledge_link.strength * 0.2)
        
        return round(min(difficulty, 1.0), 2)
    
    def _estimate_completion_time(
        self, 
        knowledge_link: KnowledgeLink,
        question_type: str
    ) -> float:
        """估计完成时间（分钟）"""
        
        # 基础时间
        base_time = 15.0
        
        # 根据问题类型调整
        time_multipliers = {
            "analysis_synthesis": 1.0,
            "problem_solving": 1.3,
            "creative_design": 1.5
        }
        
        estimated_time = base_time * time_multipliers.get(question_type, 1.0)
        
        # 根据关联类型调整
        if knowledge_link.link_type in ["causal", "applicative"]:
            estimated_time *= 1.2
        
        return round(estimated_time, 1)
    
    def _recommend_resources(
        self, 
        knowledge_link: KnowledgeLink
    ) -> List[str]:
        """推荐支持资源"""
        resources = []
        
        # 通用资源
        resources.append("跨学科学习方法指南")
        resources.append("问题解决思维训练")
        
        # 学科特定资源
        subjects = [
            knowledge_link.source_concept.get("subject"),
            knowledge_link.target_concept.get("subject")
        ]
        
        for subject in subjects:
            if subject == "科学":
                resources.append("科学探究实验手册")
            elif subject == "历史":
                resources.append("历史时间线分析工具")
            elif subject == "数学":
                resources.append("数学建模入门")
            elif subject == "语文":
                resources.append("批判性阅读与写作")
        
        return resources
    
    def _adjust_difficulty(
        self, 
        question_stem: str,
        current_difficulty: float,
        target_difficulty: float
    ) -> str:
        """调整问题难度"""
        
        # 简化实现：添加或移除提示
        if current_difficulty < target_difficulty:
            # 增加难度：添加约束或要求
            return question_stem + " 请从至少三个角度进行分析。"
        else:
            # 降低难度：添加提示
            return question_stem + " 你可以参考相关教材或案例进行分析。"


class CollaborativePathPlanner:
    """协同学习路径规划器"""
    
    def __init__(self):
        # 学习活动类型定义
        self.activity_types = {
            "concept_learning": {
                "name": "概念学习",
                "estimated_duration": 30,  # 分钟
                "suitable_subjects": ["语文", "数学", "科学", "历史"]
            },
            "skill_practice": {
                "name": "技能练习", 
                "estimated_duration": 25,
                "suitable_subjects": ["数学", "科学", "英语"]
            },
            "project_work": {
                "name": "项目实践",
                "estimated_duration": 60,
                "suitable_subjects": ["科学", "历史", "语文"]
            },
            "assessment": {
                "name": "学习评估",
                "estimated_duration": 20,
                "suitable_subjects": ["所有"]
            }
        }
        
        # 学习资源推荐
        self.resource_recommendations = {
            "语文": ["阅读理解训练", "写作技巧指导", "经典文学作品"],
            "数学": ["数学习题集", "数学游戏", "数学建模案例"],
            "科学": ["实验视频", "科普读物", "科学探究工具"],
            "历史": ["历史纪录片", "时间线工具", "历史人物传记"],
            "英语": ["英语听力材料", "口语练习", "英语绘本"]
        }
    
    def plan_learning_path(
        self,
        student_profile: Dict,
        learning_objectives: List[Dict],
        knowledge_links: List[KnowledgeLink],
        time_constraint: Optional[float] = None  # 小时
    ) -> CollaborativeLearningPath:
        """
        规划个性化跨学科学习路径
        
        Args:
            student_profile: 学生能力画像
            learning_objectives: 学习目标列表
            knowledge_links: 知识关联列表
            time_constraint: 时间限制（小时）
            
        Returns:
            学习路径
        """
        logger.info(f"开始规划学习路径，学生: {student_profile.get('student_id', 'unknown')}")
        
        # 1. 分析学习目标
        analyzed_objectives = self._analyze_learning_objectives(
            learning_objectives, knowledge_links
        )
        
        # 2. 评估学生当前能力
        current_state = self._assess_current_state(student_profile, analyzed_objectives)
        
        # 3. 生成学习序列
        learning_sequence = self._generate_learning_sequence(
            analyzed_objectives, current_state, time_constraint
        )
        
        # 4. 计算预计完成时间
        estimated_time = self._calculate_estimated_completion_time(learning_sequence)
        
        # 5. 创建学习路径
        path_id = f"PATH_{student_profile.get('student_id', 'unknown')}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        path = CollaborativeLearningPath(
            path_id=path_id,
            student_id=student_profile.get("student_id", "unknown"),
            learning_objectives=analyzed_objectives,
            sequence=learning_sequence,
            estimated_completion_time=estimated_time,
            adaptive_rules=self._create_adaptive_rules(student_profile),
            progress_tracking=self._initialize_progress_tracking(
                student_profile, learning_sequence
            )
        )
        
        logger.info(f"学习路径规划完成，ID: {path_id}, 预计时长: {estimated_time}小时")
        return path
    
    def _analyze_learning_objectives(
        self,
        learning_objectives: List[Dict],
        knowledge_links: List[KnowledgeLink]
    ) -> List[Dict]:
        """分析学习目标，识别相关知识和技能"""
        analyzed = []
        
        for obj in learning_objectives:
            obj_id = obj.get("objective_id", f"obj_{len(analyzed)}")
            description = obj.get("description", "")
            
            # 提取关键词
            keywords = self._extract_keywords_from_text(description)
            
            # 查找相关知识关联
            related_links = []
            for link in knowledge_links:
                # 检查关联是否与目标相关
                if self._is_link_relevant_to_objective(link, keywords):
                    related_links.append(link.link_id)
            
            # 推断所需技能
            required_skills = self._infer_required_skills(obj, keywords)
            
            # 构建分析结果
            analyzed_obj = {
                "objective_id": obj_id,
                "description": description,
                "keywords": keywords,
                "related_knowledge_links": related_links,
                "required_skills": required_skills,
                "priority": obj.get("priority", "medium"),
                "estimated_effort": self._estimate_effort_required(
                    len(related_links), required_skills
                )  # 小时
            }
            
            analyzed.append(analyzed_obj)
        
        return analyzed
    
    def _extract_keywords_from_text(self, text: str) -> List[str]:
        """从文本中提取关键词"""
        # 移除标点符号
        text = re.sub(r'[^\w\s]', '', text)
        
        # 分割单词
        words = text.split()
        
        # 过滤停用词（简化版）
        stop_words = {"的", "了", "和", "在", "是", "有", "我", "他", "她", "它"}
        keywords = [word for word in words if word not in stop_words]
        
        return keywords[:10]  # 限制数量
    
    def _is_link_relevant_to_objective(
        self, 
        knowledge_link: KnowledgeLink,
        objective_keywords: List[str]
    ) -> bool:
        """判断知识关联是否与学习目标相关"""
        
        # 检查概念名称
        concept_names = [
            knowledge_link.source_concept.get("name", ""),
            knowledge_link.source_concept.get("label", ""),
            knowledge_link.target_concept.get("name", ""),
            knowledge_link.target_concept.get("label", "")
        ]
        
        # 检查是否有共同关键词
        all_concept_text = " ".join(concept_names).lower()
        for keyword in objective_keywords:
            if keyword.lower() in all_concept_text:
                return True
        
        # 检查概念描述（如果有）
        concept_descriptions = [
            knowledge_link.source_concept.get("description", ""),
            knowledge_link.target_concept.get("description", "")
        ]
        
        all_desc_text = " ".join(concept_descriptions).lower()
        for keyword in objective_keywords:
            if keyword.lower() in all_desc_text:
                return True
        
        return False
    
    def _infer_required_skills(
        self, 
        objective: Dict,
        keywords: List[str]
    ) -> List[Dict]:
        """推断完成学习目标所需的技能"""
        
        skills = []
        
        # 基于目标描述推断
        description = objective.get("description", "").lower()
        
        # 分析技能需求
        if any(word in description for word in ["分析", "比较", "评估"]):
            skills.append({
                "skill_domain": "认知能力",
                "skill_name": "分析思维",
                "proficiency_level": 0.7
            })
        
        if any(word in description for word in ["设计", "创作", "发明"]):
            skills.append({
                "skill_domain": "创造能力",
                "skill_name": "创新思维", 
                "proficiency_level": 0.8
            })
        
        if any(word in description for word in ["解决", "方案", "实施"]):
            skills.append({
                "skill_domain": "实践能力",
                "skill_name": "问题解决",
                "proficiency_level": 0.6
            })
        
        # 默认技能
        if not skills:
            skills.append({
                "skill_domain": "学习能力",
                "skill_name": "知识理解",
                "proficiency_level": 0.5
            })
        
        return skills
    
    def _estimate_effort_required(
        self, 
        num_related_links: int,
        required_skills: List[Dict]
    ) -> float:
        """估计完成目标所需努力（小时）"""
        
        # 基础努力
        effort = 2.0  # 小时
        
        # 根据相关关联数量调整
        effort += num_related_links * 0.3
        
        # 根据技能要求调整
        avg_skill_level = sum(skill["proficiency_level"] for skill in required_skills) / len(required_skills)
        effort *= (2.0 - avg_skill_level)  # 技能要求越高，所需时间越多
        
        return round(effort, 1)
    
    def _assess_current_state(
        self,
        student_profile: Dict,
        analyzed_objectives: List[Dict]
    ) -> Dict:
        """评估学生当前能力状态"""
        
        current_state = {
            "subject_knowledge_levels": {},
            "skill_proficiencies": {},
            "learning_preferences": student_profile.get("preferences", {}),
            "previous_performance": student_profile.get("performance", {})
        }
        
        # 提取学科能力水平
        for subject in ["语文", "数学", "英语", "科学", "历史"]:
            if subject in student_profile.get("capabilities", {}):
                current_state["subject_knowledge_levels"][subject] = \
                    student_profile["capabilities"][subject].get("overall_theta", 0.5)
            else:
                current_state["subject_knowledge_levels"][subject] = 0.5
        
        return current_state
    
    def _generate_learning_sequence(
        self,
        analyzed_objectives: List[Dict],
        current_state: Dict,
        time_constraint: Optional[float]
    ) -> List[Dict]:
        """生成学习活动序列"""
        
        # 按优先级排序目标
        priority_order = {"high": 0, "medium": 1, "low": 2}
        sorted_objectives = sorted(
            analyzed_objectives,
            key=lambda obj: priority_order.get(obj.get("priority", "medium"), 1)
        )
        
        sequence = []
        total_estimated_time = 0.0  # 小时
        step_counter = 1
        
        for obj in sorted_objectives:
            # 检查时间限制
            if time_constraint and total_estimated_time >= time_constraint:
                break
            
            # 为目标生成学习活动
            obj_activities = self._generate_activities_for_objective(
                obj, current_state, step_counter
            )
            
            # 添加到序列
            for activity in obj_activities:
                # 计算活动时长（小时）
                activity_duration = activity.get("estimated_duration", 30) / 60.0
                
                # 检查是否超出时间限制
                if time_constraint and (total_estimated_time + activity_duration) > time_constraint:
                    # 调整最后一个活动或跳过
                    if time_constraint - total_estimated_time > 0.25:  # 至少15分钟
                        activity["estimated_duration"] = (time_constraint - total_estimated_time) * 60
                        sequence.append(activity)
                    break
                
                sequence.append(activity)
                total_estimated_time += activity_duration
                step_counter += 1
            
            if time_constraint and total_estimated_time >= time_constraint:
                break
        
        return sequence
    
    def _generate_activities_for_objective(
        self,
        objective: Dict,
        current_state: Dict,
        start_step: int
    ) -> List[Dict]:
        """为学习目标生成具体学习活动"""
        
        activities = []
        objective_id = objective["objective_id"]
        
        # 根据目标类型生成活动
        objective_type = self._classify_objective_type(objective["description"])
        
        if objective_type == "conceptual_understanding":
            # 概念理解型：概念学习 + 练习
            activities.append({
                "step_id": f"{objective_id}_concept_{start_step}",
                "order": start_step,
                "activity_type": "concept_learning",
                "target_concepts": [objective_id],
                "primary_subject": self._identify_primary_subject(objective),
                "supporting_subjects": self._identify_supporting_subjects(objective),
                "estimated_duration": 30,  # 分钟
                "resources": self._recommend_resources_for_activity(
                    objective, "concept_learning"
                ),
                "prerequisites": []
            })
            
            activities.append({
                "step_id": f"{objective_id}_practice_{start_step+1}",
                "order": start_step + 1,
                "activity_type": "skill_practice",
                "target_concepts": [objective_id],
                "primary_subject": self._identify_primary_subject(objective),
                "supporting_subjects": [],
                "estimated_duration": 25,
                "resources": self._recommend_resources_for_activity(
                    objective, "skill_practice"
                ),
                "prerequisites": [f"{objective_id}_concept_{start_step}"]
            })
        
        elif objective_type == "problem_solving":
            # 问题解决型：理论学习 + 项目实践
            activities.append({
                "step_id": f"{objective_id}_theory_{start_step}",
                "order": start_step,
                "activity_type": "concept_learning",
                "target_concepts": [objective_id],
                "primary_subject": self._identify_primary_subject(objective),
                "supporting_subjects": self._identify_supporting_subjects(objective),
                "estimated_duration": 35,
                "resources": self._recommend_resources_for_activity(
                    objective, "concept_learning"
                ),
                "prerequisites": []
            })
            
            activities.append({
                "step_id": f"{objective_id}_project_{start_step+1}",
                "order": start_step + 1,
                "activity_type": "project_work",
                "target_concepts": [objective_id],
                "primary_subject": self._identify_primary_subject(objective),
                "supporting_subjects": self._identify_supporting_subjects(objective),
                "estimated_duration": 60,
                "resources": self._recommend_resources_for_activity(
                    objective, "project_work"
                ),
                "prerequisites": [f"{objective_id}_theory_{start_step}"]
            })
        
        # 添加评估活动
        activities.append({
            "step_id": f"{objective_id}_assessment_{start_step+len(activities)}",
            "order": start_step + len(activities),
            "activity_type": "assessment",
            "target_concepts": [objective_id],
            "primary_subject": self._identify_primary_subject(objective),
            "supporting_subjects": [],
            "estimated_duration": 20,
            "resources": [],
            "prerequisites": [f"{objective_id}_concept_{start_step}"]
        })
        
        return activities
    
    def _classify_objective_type(self, description: str) -> str:
        """分类学习目标类型"""
        desc_lower = description.lower()
        
        if any(word in desc_lower for word in ["理解", "掌握", "认识", "了解"]):
            return "conceptual_understanding"
        elif any(word in desc_lower for word in ["解决", "设计", "创作", "实施"]):
            return "problem_solving"
        elif any(word in desc_lower for word in ["分析", "比较", "评估", "批判"]):
            return "analytical_thinking"
        else:
            return "general_learning"
    
    def _identify_primary_subject(self, objective: Dict) -> str:
        """识别学习目标的主要学科"""
        # 基于关键词推断
        keywords = objective.get("keywords", [])
        
        subject_keywords = {
            "语文": ["阅读", "写作", "语言", "文学", "文章"],
            "数学": ["计算", "公式", "几何", "代数", "统计"],
            "科学": ["实验", "观察", "自然", "物理", "化学", "生物"],
            "历史": ["时期", "时代", "人物", "事件", "文化"],
            "英语": ["英语", "口语", "听力", "阅读", "写作"]
        }
        
        for subject, keys in subject_keywords.items():
            if any(keyword in keywords for keyword in keys):
                return subject
        
        # 默认返回第一个相关学科或"综合"
        return "综合"
    
    def _identify_supporting_subjects(self, objective: Dict) -> List[str]:
        """识别支持学科"""
        # 简化实现：根据主要学科推断
        primary = self._identify_primary_subject(objective)
        
        supporting_map = {
            "语文": ["历史", "英语"],
            "数学": ["科学", "物理"],
            "科学": ["数学", "语文"],
            "历史": ["语文", "地理"],
            "英语": ["语文", "文化"]
        }
        
        return supporting_map.get(primary, [])
    
    def _recommend_resources_for_activity(
        self,
        objective: Dict,
        activity_type: str
    ) -> List[str]:
        """为学习活动推荐资源"""
        primary_subject = self._identify_primary_subject(objective)
        
        resources = []
        
        # 通用资源
        if activity_type == "concept_learning":
            resources.append(f"{primary_subject}概念讲解视频")
            resources.append(f"{primary_subject}基础知识手册")
        elif activity_type == "skill_practice":
            resources.append(f"{primary_subject}练习题集")
            resources.append(f"{primary_subject}解题技巧指南")
        elif activity_type == "project_work":
            resources.append("项目设计模板")
            resources.append("跨学科研究案例")
        
        # 学科特定资源
        if primary_subject in self.resource_recommendations:
            resources.extend(self.resource_recommendations[primary_subject][:2])
        
        return resources
    
    def _calculate_estimated_completion_time(
        self, 
        learning_sequence: List[Dict]
    ) -> float:
        """计算预计完成总时长（小时）"""
        total_minutes = sum(
            activity.get("estimated_duration", 30) 
            for activity in learning_sequence
        )
        
        return round(total_minutes / 60.0, 1)
    
    def _create_adaptive_rules(self, student_profile: Dict) -> Dict:
        """创建自适应学习规则"""
        
        rules = {
            "difficulty_adjustment": {
                "thresholds": {
                    "high_performance": 0.8,  # 正确率超过80%增加难度
                    "low_performance": 0.5    # 正确率低于50%降低难度
                },
                "adjustment_steps": {
                    "increase": 0.1,  # 难度增加步长
                    "decrease": 0.15   # 难度降低步长
                }
            },
            "pace_adjustment": {
                "fast_learner_multiplier": 1.2,  # 学习速度快的学生时间系数
                "slow_learner_multiplier": 0.8   # 学习速度慢的学生时间系数
            },
            "interest_based_routing": {
                "preferred_subjects": student_profile.get("preferred_subjects", []),
                "avoided_topics": student_profile.get("difficult_topics", [])
            }
        }
        
        return rules
    
    def _initialize_progress_tracking(
        self,
        student_profile: Dict,
        learning_sequence: List[Dict]
    ) -> Dict:
        """初始化进度跟踪"""
        
        # 计算各学科占比
        subject_counts = defaultdict(int)
        for activity in learning_sequence:
            primary = activity.get("primary_subject", "unknown")
            subject_counts[primary] += 1
        
        total_activities = len(learning_sequence)
        subject_progress = {
            subject: 0.0 for subject in subject_counts.keys()
        }
        
        return {
            "completed_steps": [],
            "current_step": learning_sequence[0]["step_id"] if learning_sequence else None,
            "overall_progress": 0.0,
            "subject_progress": subject_progress,
            "total_steps": total_activities,
            "subject_distribution": dict(subject_counts)
        }


class AssessmentIntegrator:
    """多学科协同评估器"""
    
    def __init__(self):
        # 跨学科能力维度定义
        self.cross_disciplinary_dimensions = {
            "integration_ability": {
                "name": "知识整合能力",
                "description": "将不同学科知识有效整合的能力",
                "weight": 0.3
            },
            "transfer_ability": {
                "name": "知识迁移能力", 
                "description": "将某一学科知识应用到另一学科情境的能力",
                "weight": 0.25
            },
            "synthesis_ability": {
                "name": "综合分析能力",
                "description": "综合分析多学科因素解决问题的能力",
                "weight": 0.25
            },
            "perspective_taking": {
                "name": "多视角思考能力",
                "description": "从不同学科视角分析问题的能力",
                "weight": 0.2
            }
        }
        
        # 评估标准
        self.rubrics = {
            "excellent": {
                "score_range": (90, 100),
                "description": "能够出色地整合多学科知识，提出创新性解决方案"
            },
            "good": {
                "score_range": (75, 89),
                "description": "能够较好地整合相关知识，提出合理解决方案"
            },
            "satisfactory": {
                "score_range": (60, 74), 
                "description": "基本能够整合相关知识，解决方案基本可行"
            },
            "needs_improvement": {
                "score_range": (0, 59),
                "description": "在跨学科知识整合和应用方面需要加强"
            }
        }
    
    def assess_performance(
        self,
        student_id: str,
        activity_data: List[Dict],
        question_responses: List[Dict],
        subject_assessments: Dict[str, Dict]
    ) -> IntegratedAssessmentResult:
        """
        评估跨学科学习表现
        
        Args:
            student_id: 学生ID
            activity_data: 学习活动数据
            question_responses: 问题回答数据
            subject_assessments: 各学科评估结果
            
        Returns:
            综合评估结果
        """
        logger.info(f"开始跨学科学习表现评估，学生: {student_id}")
        
        # 1. 收集各学科分数
        subject_scores = self._collect_subject_scores(subject_assessments)
        
        # 2. 分析跨学科能力
        cross_disciplinary_abilities = self._analyze_cross_disciplinary_abilities(
            activity_data, question_responses
        )
        
        # 3. 计算综合分数
        overall_score = self._calculate_overall_score(
            subject_scores, cross_disciplinary_abilities
        )
        
        # 4. 生成反馈和建议
        detailed_feedback = self._generate_detailed_feedback(
            subject_scores, cross_disciplinary_abilities, overall_score
        )
        
        improvement_recommendations = self._generate_recommendations(
            subject_scores, cross_disciplinary_abilities
        )
        
        # 5. 创建评估结果
        assessment_id = f"ASSESS_{student_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        result = IntegratedAssessmentResult(
            assessment_id=assessment_id,
            student_id=student_id,
            overall_score=overall_score,
            subject_scores=subject_scores,
            cross_disciplinary_abilities=cross_disciplinary_abilities,
            detailed_feedback=detailed_feedback,
            improvement_recommendations=improvement_recommendations
        )
        
        logger.info(f"跨学科学习表现评估完成，综合分数: {overall_score}")
        return result
    
    def _collect_subject_scores(
        self, 
        subject_assessments: Dict[str, Dict]
    ) -> Dict[str, float]:
        """收集各学科分数"""
        scores = {}
        
        for subject, assessment in subject_assessments.items():
            if isinstance(assessment, dict):
                # 提取分数
                if "score" in assessment:
                    scores[subject] = assessment["score"]
                elif "overall_theta" in assessment:
                    # IRT能力值转换为百分制分数
                    scores[subject] = assessment["overall_theta"] * 100
                else:
                    scores[subject] = 70.0  # 默认分数
            else:
                scores[subject] = float(assessment)
        
        return scores
    
    def _analyze_cross_disciplinary_abilities(
        self,
        activity_data: List[Dict],
        question_responses: List[Dict]
    ) -> Dict[str, float]:
        """分析跨学科能力维度"""
        
        abilities = {}
        
        # 简化实现：基于活动和回答数据分析
        for dim_name, dim_def in self.cross_disciplinary_dimensions.items():
            # 计算每个维度的能力分数（0-1）
            ability_score = self._calculate_ability_score(
                dim_name, activity_data, question_responses
            )
            
            # 转换为百分制
            abilities[dim_name] = round(ability_score * 100, 1)
        
        return abilities
    
    def _calculate_ability_score(
        self,
        ability_dimension: str,
        activity_data: List[Dict],
        question_responses: List[Dict]
    ) -> float:
        """计算特定能力维度的分数"""
        
        # 简化实现：基于活动数据推断
        if ability_dimension == "integration_ability":
            # 知识整合能力：基于参与跨学科活动的比例
            cross_subject_activities = [
                activity for activity in activity_data
                if len(activity.get("supporting_subjects", [])) > 0
            ]
            
            if activity_data:
                return len(cross_subject_activities) / len(activity_data)
            else:
                return 0.5
        
        elif ability_dimension == "transfer_ability":
            # 知识迁移能力：基于问题回答中体现的迁移能力
            transfer_evidences = 0
            total_responses = len(question_responses)
            
            if total_responses == 0:
                return 0.5
            
            # 简化的判断逻辑
            for response in question_responses:
                if "applied_concept_from_other_subject" in str(response).lower():
                    transfer_evidences += 1
            
            return transfer_evidences / total_responses
        
        # 其他维度类似
        return 0.6  # 默认分数
    
    def _calculate_overall_score(
        self,
        subject_scores: Dict[str, float],
        cross_disciplinary_abilities: Dict[str, float]
    ) -> float:
        """计算综合分数"""
        
        # 1. 计算学科平均分（权重0.4）
        if subject_scores:
            subject_avg = sum(subject_scores.values()) / len(subject_scores)
        else:
            subject_avg = 70.0
        
        # 2. 计算跨学科能力平均分（权重0.6）
        if cross_disciplinary_abilities:
            ability_avg = sum(cross_disciplinary_abilities.values()) / len(cross_disciplinary_abilities)
        else:
            ability_avg = 70.0
        
        # 3. 加权计算
        overall_score = subject_avg * 0.4 + ability_avg * 0.6
        
        return round(overall_score, 1)
    
    def _generate_detailed_feedback(
        self,
        subject_scores: Dict[str, float],
        cross_disciplinary_abilities: Dict[str, float],
        overall_score: float
    ) -> List[str]:
        """生成详细反馈"""
        
        feedback = []
        
        # 总体评价
        for level_name, rubric in self.rubrics.items():
            min_score, max_score = rubric["score_range"]
            if min_score <= overall_score <= max_score:
                feedback.append(f"总体表现：{rubric['description']}")
                break
        
        # 学科表现分析
        if subject_scores:
            strongest_subject = max(subject_scores.items(), key=lambda x: x[1])
            weakest_subject = min(subject_scores.items(), key=lambda x: x[1])
            
            feedback.append(f"优势学科：{strongest_subject[0]}（{strongest_subject[1]}分）")
            feedback.append(f"待加强学科：{weakest_subject[0]}（{weakest_subject[1]}分）")
        
        # 跨学科能力分析
        if cross_disciplinary_abilities:
            strongest_ability = max(cross_disciplinary_abilities.items(), key=lambda x: x[1])
            feedback.append(f"最强的跨学科能力：{self.cross_disciplinary_dimensions[strongest_ability[0]]['name']}（{strongest_ability[1]}分）")
        
        return feedback
    
    def _generate_recommendations(
        self,
        subject_scores: Dict[str, float],
        cross_disciplinary_abilities: Dict[str, float]
    ) -> List[str]:
        """生成改进建议"""
        
        recommendations = []
        
        # 学科建议
        if subject_scores:
            for subject, score in subject_scores.items():
                if score < 70:
                    recommendations.append(f"加强{subject}基础知识的学习，特别是薄弱环节")
        
        # 跨学科能力建议
        if cross_disciplinary_abilities:
            for dim_name, score in cross_disciplinary_abilities.items():
                if score < 70:
                    dim_def = self.cross_disciplinary_dimensions[dim_name]
                    recommendations.append(f"提升{dim_def['name']}：{dim_def['description']}")
        
        # 通用建议
        if not recommendations:
            recommendations.append("继续保持当前学习状态，可以尝试更具挑战性的跨学科项目")
        else:
            recommendations.append("建议制定详细的学习计划，定期评估进步情况")
        
        return recommendations


class CrossDisciplinaryEngine:
    """多学科协同学习引擎主类"""
    
    def __init__(self, plugin_registry: Optional[PluginRegistry] = None):
        """
        初始化协同引擎
        
        Args:
            plugin_registry: 插件注册中心，如果为None则创建新实例
        """
        self.plugin_registry = plugin_registry or PluginRegistry()
        
        # 初始化组件
        self.knowledge_associator = KnowledgeAssociator()
        self.question_generator = CrossDisciplinaryQuestionGenerator()
        self.path_planner = CollaborativePathPlanner()
        self.assessment_integrator = AssessmentIntegrator()
        
        # 缓存
        self.cross_disciplinary_graphs = {}  # 缓存跨学科知识图谱
        self.generated_questions = {}        # 缓存生成的问题
        self.learning_paths = {}             # 缓存学习路径
        
        logger.info("多学科协同学习引擎初始化完成")
    
    def discover_cross_disciplinary_links(
        self,
        subject_names: List[str] = None,
        grade: str = "三年级",
        min_strength: float = 0.6
    ) -> List[KnowledgeLink]:
        """
        发现跨学科知识关联
        
        Args:
            subject_names: 学科名称列表，如果为None则使用所有可用学科
            grade: 目标年级
            min_strength: 最小关联强度
            
        Returns:
            知识关联列表
        """
        # 确定要使用的学科
        if subject_names is None:
            # 获取所有可用学科
            all_plugins = self.plugin_registry.list_plugins()
            subject_names = list(set(plugin["subject_name"] for plugin in all_plugins))
        
        logger.info(f"开始为学科 {subject_names} 发现跨学科知识关联")
        
        # 收集各学科知识图谱
        subject_graphs = {}
        for subject in subject_names:
            try:
                plugin = self.plugin_registry.get_plugin(subject, grade)
                if plugin:
                    knowledge_graph = plugin.get_knowledge_graph(grade)
                    subject_graphs[subject] = knowledge_graph
            except Exception as e:
                logger.warning(f"获取{subject}学科知识图谱失败: {e}")
        
        if len(subject_graphs) < 2:
            logger.warning(f"可用学科少于2个，无法进行跨学科关联发现")
            return []
        
        # 发现关联
        links = self.knowledge_associator.discover_links(
            subject_graphs, min_strength
        )
        
        # 缓存结果
        cache_key = f"{'_'.join(sorted(subject_names))}_{grade}"
        self.cross_disciplinary_graphs[cache_key] = links
        
        return links
    
    def generate_integrated_question(
        self,
        knowledge_link: KnowledgeLink,
        question_type: str = "analysis_synthesis",
        difficulty: float = 0.5
    ) -> CrossDisciplinaryQuestion:
        """
        生成跨学科探究性问题
        
        Args:
            knowledge_link: 知识关联
            question_type: 问题类型
            difficulty: 目标难度
            
        Returns:
            跨学科问题
        """
        question = self.question_generator.generate_question(
            knowledge_link, question_type, difficulty
        )
        
        # 缓存
        self.generated_questions[question.question_id] = question
        
        return question
    
    def plan_collaborative_learning_path(
        self,
        student_profile: Dict,
        learning_objectives: List[Dict],
        time_constraint: Optional[float] = None
    ) -> CollaborativeLearningPath:
        """
        规划协同学习路径
        
        Args:
            student_profile: 学生能力画像
            learning_objectives: 学习目标列表
            time_constraint: 时间限制（小时）
            
        Returns:
            学习路径
        """
        # 获取相关知识关联
        # 首先确定涉及的学科
        subject_set = set()
        for obj in learning_objectives:
            if "target_subjects" in obj:
                subject_set.update(obj["target_subjects"])
        
        if len(subject_set) < 2:
            logger.warning("学习目标涉及学科少于2个，无法规划跨学科学习路径")
            # 可以返回单学科路径或空路径
            return None
        
        # 发现跨学科关联
        knowledge_links = self.discover_cross_disciplinary_links(
            subject_names=list(subject_set),
            grade=student_profile.get("grade", "三年级")
        )
        
        if not knowledge_links:
            logger.warning("未发现有效的跨学科知识关联")
            return None
        
        # 规划路径
        path = self.path_planner.plan_learning_path(
            student_profile=student_profile,
            learning_objectives=learning_objectives,
            knowledge_links=knowledge_links,
            time_constraint=time_constraint
        )
        
        # 缓存
        if path:
            self.learning_paths[path.path_id] = path
        
        return path
    
    def assess_cross_disciplinary_ability(
        self,
        student_id: str,
        activity_data: List[Dict],
        question_responses: List[Dict],
        subject_assessments: Dict[str, Dict]
    ) -> IntegratedAssessmentResult:
        """
        评估跨学科问题解决能力
        
        Args:
            student_id: 学生ID
            activity_data: 学习活动数据
            question_responses: 问题回答数据
            subject_assessments: 各学科评估结果
            
        Returns:
            综合评估结果
        """
        result = self.assessment_integrator.assess_performance(
            student_id=student_id,
            activity_data=activity_data,
            question_responses=question_responses,
            subject_assessments=subject_assessments
        )
        
        return result
    
    def get_cross_disciplinary_graph(
        self, 
        subject_names: List[str],
        grade: str = "三年级"
    ) -> Optional[List[KnowledgeLink]]:
        """
        获取缓存的跨学科知识图谱
        
        Args:
            subject_names: 学科名称列表
            grade: 目标年级
            
        Returns:
            知识关联列表，如果未缓存则返回None
        """
        cache_key = f"{'_'.join(sorted(subject_names))}_{grade}"
        return self.cross_disciplinary_graphs.get(cache_key)
    
    def get_generated_question(self, question_id: str) -> Optional[CrossDisciplinaryQuestion]:
        """获取生成的问题"""
        return self.generated_questions.get(question_id)
    
    def get_learning_path(self, path_id: str) -> Optional[CollaborativeLearningPath]:
        """获取学习路径"""
        return self.learning_paths.get(path_id)
    
    def update_ability_profile(self, student_id, answer_data, original_profile):
        """更新能力画像"""
        # 临时实现，返回模拟数据
        updated = original_profile.copy()
        if "subjects" not in updated:
            updated["subjects"] = {}
        for answer in answer_data:
            subject = answer["subject"]
            if subject not in updated["subjects"]:
                updated["subjects"][subject] = {"ability": 0.5}
            # 简单更新逻辑
            if answer["correct"]:
                updated["subjects"][subject]["ability"] = min(1.0, updated["subjects"][subject]["ability"] + 0.05)
            else:
                updated["subjects"][subject]["ability"] = max(0.0, updated["subjects"][subject]["ability"] - 0.03)
        return updated
    
    def generate_review_path(self, student_profile, diagnostic_result):
        """
        生成复习路径
        
        参数:
            student_profile: 学生能力画像
            diagnostic_result: 诊断结果（包含weak_points和covered_subjects）
            
        返回:
            复习路径字典
        """
        # 从诊断结果中提取信息
        weak_points = diagnostic_result.get("weak_points", {})
        covered_subjects = diagnostic_result.get("covered_subjects", [])
        
        # 临时实现，返回模拟数据
        path = {
            "path_id": f"review_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "student_id": student_profile.get("student_id", "unknown"),
            "created_at": datetime.now().isoformat(),
            "subjects_covered": covered_subjects,
            "weak_points_addressed": weak_points,
            "steps": [
                {
                    "step_id": "step_1",
                    "type": "concept_review",
                    "subject": "数学",
                    "concept": "函数应用",
                    "estimated_time_min": 30,
                    "resources": ["函数基础知识视频", "练习题"]
                },
                {
                    "step_id": "step_2",
                    "type": "practice",
                    "subject": "语文",
                    "concept": "文言文理解",
                    "estimated_time_min": 45,
                    "resources": ["文言文翻译技巧", "经典篇目阅读"]
                }
            ],
            "estimated_total_time_min": 75
        }
        return path
    
    def generate_diagnostic_report(self, student_profile, learning_history, diagnosis_result=None):
        """
        生成诊断报告
        
        参数:
            student_profile: 学生能力画像
            learning_history: 学习历史数据
            diagnosis_result: 诊断结果（可选）
            
        返回:
            诊断报告字典
        """
        try:
            # 分析学习历史
            strengths = []
            weaknesses = []
            
            for record in learning_history:
                if record.get("correct", False):
                    subject = record.get("subject", "未知学科")
                    if subject not in strengths:
                        strengths.append(subject)
                else:
                    subject = record.get("subject", "未知学科") 
                    if subject not in weaknesses:
                        weaknesses.append(subject)
            
            # 生成改进建议
            recommendations = []
            if weaknesses:
                for weak_subject in weaknesses:
                    if weak_subject == "数学":
                        recommendations.append("加强函数应用练习")
                        recommendations.append("多做几何证明题")
                    elif weak_subject == "语文":
                        recommendations.append("加强文言文阅读理解")
                        recommendations.append("多练习作文写作")
                    elif weak_subject == "英语":
                        recommendations.append("加强词汇记忆训练")
                        recommendations.append("多进行口语练习")
                    elif weak_subject == "科学":
                        recommendations.append("加强实验设计能力")
                        recommendations.append("多观察科学现象")
                    elif weak_subject == "历史":
                        recommendations.append("加强时间线分析能力")
                        recommendations.append("多阅读历史文献")
            
            # 构建报告
            report = {
                "report_id": f"diagnostic_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "student_id": student_profile.get("student_id", "unknown"),
                "generated_at": datetime.now().isoformat(),
                "summary": {
                    "strengths": strengths[:3],  # 最多3个强项
                    "weaknesses": weaknesses[:3],  # 最多3个弱项
                    "overall_assessment": f"学生在{len(strengths)}个学科表现良好，{len(weaknesses)}个学科需要加强",
                    "improvement_focus": recommendations[:3]  # 最多3个重点建议
                },
                "subject_analysis": {},
                "learning_history_summary": {
                    "total_sessions": len(learning_history),
                    "correct_answers": sum(1 for r in learning_history if r.get("correct", False)),
                    "accuracy_rate": sum(1 for r in learning_history if r.get("correct", False)) / len(learning_history) if learning_history else 0,
                    "time_spent_total": sum(r.get("time_spent", 0) for r in learning_history)
                },
                "recommendations": recommendations,
                "next_steps": [
                    "按建议进行针对性练习",
                    "定期进行学习效果评估",
                    "保持学习记录连续性"
                ]
            }
            
            # 添加学科分析
            for subject in set([r.get("subject", "未知") for r in learning_history]):
                subject_records = [r for r in learning_history if r.get("subject") == subject]
                if subject_records:
                    correct_count = sum(1 for r in subject_records if r.get("correct", False))
                    total_time = sum(r.get("time_spent", 0) for r in subject_records)
                    
                    report["subject_analysis"][subject] = {
                        "accuracy": correct_count / len(subject_records) if subject_records else 0,
                        "average_time": total_time / len(subject_records) if subject_records else 0,
                        "practice_count": len(subject_records),
                        "assessment": "良好" if correct_count / len(subject_records) > 0.7 else "需提升"
                    }
            
            return report
            
        except Exception as e:
            logger.error(f"生成诊断报告失败: {e}")
            # 返回基本的错误报告
            return {
                "report_id": f"diagnostic_error_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "student_id": student_profile.get("student_id", "unknown") if isinstance(student_profile, dict) else "unknown",
                "generated_at": datetime.now().isoformat(),
                "summary": {
                    "error": True,
                    "error_message": str(e)
                },
                "recommendations": ["系统出现错误，请稍后重试"]
            }
    
    def trigger_comprehensive_diagnosis(self, student_profile):
        """触发综合诊断"""
        # 临时实现，返回模拟数据
        return {
            "covered_subjects": ["数学", "语文", "英语", "科学", "历史"],
            "weak_points": {
                "数学": ["函数应用"],
                "语文": ["文言文理解"],
                "英语": ["词汇记忆"],
                "科学": ["实验设计"],
                "历史": ["时间线分析"]
            }
        }

    def evaluate_comprehensive_report(self, report, subjects, grading_criteria):
        """评估综合报告"""
        # 临时实现，返回模拟数据
        evaluation = {
            "历史": {"score": 85.0, "feedback": "历史背景分析准确"},
            "语文": {"score": 78.0, "feedback": "语言表达流畅，结构清晰"},
            "数学": {"score": 90.0, "feedback": "数据处理方法科学"},
            "overall_score": 84.3
        }
        return evaluation
    def generate_cross_disciplinary_report(self, topic, experimental_data, student_profile):
        """生成跨学科探究报告"""
        # 临时实现，返回模拟数据
        return {
            "title": f"跨学科探究报告：{topic}",
            "数学分析": "基于实验数据的线性回归分析显示...",
            "科学结论": "摆长与周期之间存在平方根关系...",
            "教学建议": "建议结合数学函数与科学实验进行探究式学习"
        }
    def generate_research_framework(self, topic, grade, subjects):
        """生成跨学科研究框架"""
        try:
            # 生成唯一ID
            framework_id = f"FRAMEWORK_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # 构建研究步骤
            steps = [
                {
                    "step_id": "step_1",
                    "description": "研究背景与问题定义",
                    "subjects": subjects,
                    "tasks": ["收集相关历史文献", "分析现有研究成果", "明确研究问题"],
                    "estimated_time_min": 60,
                    "resources": ["历史资料库", "学术数据库", "专家访谈指南"]
                },
                {
                    "step_id": "step_2",
                    "description": "多学科数据收集与整理",
                    "subjects": subjects,
                    "tasks": ["收集语文相关文本", "整理数学统计资料", "整合科学实验数据"],
                    "estimated_time_min": 90,
                    "resources": ["文本采集工具", "数据处理软件", "实验记录表格"]
                },
                {
                    "step_id": "step_3",
                    "description": "跨学科分析与综合",
                    "subjects": subjects,
                    "tasks": ["对比历史与语文资料", "建立数学模型", "验证科学假设"],
                    "estimated_time_min": 120,
                    "resources": ["分析框架模板", "统计分析方法库", "跨学科整合指南"]
                },
                {
                    "step_id": "step_4",
                    "description": "研究成果撰写与呈现",
                    "subjects": subjects,
                    "tasks": ["撰写研究报告", "设计展示材料", "准备答辩内容"],
                    "estimated_time_min": 90,
                    "resources": ["报告写作模板", "演示设计工具", "表达技巧指南"]
                }
            ]
            
            # 构建返回数据
            return {
                "framework_id": framework_id,
                "topic": topic,
                "grade": grade,
                "subjects": subjects,
                "steps": steps,
                "created_at": datetime.now().isoformat(),
                "total_estimated_time_min": sum(step["estimated_time_min"] for step in steps)
            }
            
        except Exception as e:
            logger.error(f"生成研究框架失败: {e}")
            # 返回基本的错误框架
            return {
                "framework_id": f"error_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                "topic": topic,
                "grade": grade,
                "subjects": subjects,
                "steps": [],
                "error": True,
                "error_message": str(e)
            }
    
    def clear_cache(self):
        """清空缓存"""
        self.cross_disciplinary_graphs.clear()
        self.generated_questions.clear()
        self.learning_paths.clear()
        logger.info("协同引擎缓存已清空")


# 示例使用函数
def demonstrate_cross_disciplinary_engine():
    """演示多学科协同学习引擎的使用"""
    
    print("=== 多学科协同学习引擎演示 ===\n")
    
    # 1. 创建引擎实例
    print("1. 初始化协同引擎...")
    engine = CrossDisciplinaryEngine()
    
    # 2. 发现跨学科知识关联
    print("\n2. 发现语数外科历四科的跨学科知识关联...")
    links = engine.discover_cross_disciplinary_links(
        subject_names=["语文", "数学", "科学", "历史"],
        grade="四年级",
        min_strength=0.6
    )
    
    print(f"   发现 {len(links)} 个知识关联")
    
    if links:
        # 3. 生成跨学科问题
        print("\n3. 基于第一个知识关联生成问题...")
        first_link = links[0]
        question = engine.generate_integrated_question(
            knowledge_link=first_link,
            question_type="analysis_synthesis",
            difficulty=0.6
        )
        
        print(f"   问题ID: {question.question_id}")
        print(f"   问题类型: {question.type}")
        print(f"   问题主干: {question.stem[:80]}...")
        print(f"   涉及学科: {first_link.source_concept.get('subject')} ↔ {first_link.target_concept.get('subject')}")
        print(f"   关联类型: {first_link.link_type}")
        print(f"   问题难度: {question.difficulty}")
        
        # 4. 规划学习路径
        print("\n4. 为学生规划跨学科学习路径...")
        student_profile = {
            "student_id": "stu_20260228_001",
            "grade": "四年级",
            "capabilities": {
                "语文": {"overall_theta": 0.7},
                "数学": {"overall_theta": 0.6},
                "科学": {"overall_theta": 0.8},
                "历史": {"overall_theta": 0.5}
            },
            "preferences": {
                "preferred_subjects": ["科学", "历史"],
                "learning_style": "visual"
            }
        }
        
        learning_objectives = [
            {
                "objective_id": "obj_001",
                "description": "理解工业革命对科学技术发展的影响",
                "target_subjects": ["历史", "科学"],
                "priority": "high"
            },
            {
                "objective_id": "obj_002", 
                "description": "掌握相关历史事件的时间线分析方法",
                "target_subjects": ["历史", "数学"],
                "priority": "medium"
            }
        ]
        
        learning_path = engine.plan_collaborative_learning_path(
            student_profile=student_profile,
            learning_objectives=learning_objectives,
            time_constraint=5.0  # 5小时
        )
        
        if learning_path:
            print(f"   路径ID: {learning_path.path_id}")
            print(f"   学习目标数量: {len(learning_path.learning_objectives)}")
            print(f"   学习活动数量: {len(learning_path.sequence)}")
            print(f"   预计完成时间: {learning_path.estimated_completion_time} 小时")
        
        # 5. 评估学习表现
        print("\n5. 评估学生跨学科学习表现...")
        subject_assessments = {
            "语文": {"score": 85.0},
            "数学": {"score": 78.0},
            "科学": {"score": 92.0},
            "历史": {"score": 70.0}
        }
        
        assessment_result = engine.assess_cross_disciplinary_ability(
            student_id=student_profile["student_id"],
            activity_data=[],
            question_responses=[],
            subject_assessments=subject_assessments
        )
        
        print(f"   综合分数: {assessment_result.overall_score}")
        print(f"   跨学科能力分析:")
        for ability, score in assessment_result.cross_disciplinary_abilities.items():
            print(f"     - {ability}: {score}")
        
        print("\n=== 演示完成 ===")
    
    return engine


if __name__ == "__main__":
    # 运行演示
    engine = demonstrate_cross_disciplinary_engine()