"""
科学学科插件实现
继承SubjectPlugin基类，实现完整的科学学科功能
"""

import json
import logging
import os
import re
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

from src.plugin_framework.base_plugin import SubjectPlugin

logger = logging.getLogger(__name__)


class SciencePlugin(SubjectPlugin):
    """苏教版科学学科插件"""
    
    def __init__(self, plugin_id: str = "science_sujiao_v1.0.0", 
                 subject_name: str = "科学", 
                 version: str = "1.0.0"):
        """
        初始化科学插件
        
        Args:
            plugin_id: 插件唯一标识符
            subject_name: 学科名称
            version: 插件版本
        """
        super().__init__(plugin_id, subject_name, version)
        
        # 扩展配置
        self.config = {
            "experiment_simulation_enabled": True,
            "max_concurrent_experiments": 3,
            "default_curiosity_threshold": 0.6,
            "assessment_weights": {
                "conceptual": 0.4,
                "experimental": 0.35,
                "reasoning": 0.25
            }
        }
        
        # 知识图谱数据
        self.knowledge_graph = {}
        
        # 评估量规
        self.assessment_rubrics = {}
        
        # 探究式学习流程状态
        self.inquiry_states = {}
        
        # 加载资源
        self._load_resources()
    
    def _load_resources(self):
        """加载插件资源文件"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            # 加载知识图谱文件
            grade_files = {
                'grade3': 'grade3_concepts.json',
                'grade4': 'grade4_experiments.json',
                'grade5': 'grade5_principles.json',
                'grade6': 'grade6_observations.json'
            }
            
            for grade_key, filename in grade_files.items():
                filepath = os.path.join(current_dir, 'knowledge_graph', filename)
                if os.path.exists(filepath):
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self.knowledge_graph[grade_key] = json.load(f)
                    logger.info(f"加载{grade_key}知识图谱: {filename}")
                else:
                    logger.warning(f"知识图谱文件缺失: {filename}")
            
            # 加载评估量规
            rubrics_path = os.path.join(current_dir, 'assessment', 'rubrics.json')
            if os.path.exists(rubrics_path):
                with open(rubrics_path, 'r', encoding='utf-8') as f:
                    self.assessment_rubrics = json.load(f)
                logger.info("加载科学评估量规")
            else:
                logger.warning("评估量规文件缺失")
                self._create_default_rubrics()
            
            logger.info(f"科学插件v{self.version}资源加载完成")
            
        except Exception as e:
            logger.error(f"资源加载失败: {e}")
            self._create_default_resources()
    
    def _create_default_resources(self):
        """创建默认资源数据"""
        self.knowledge_graph = {
            'grade3': {
                'nodes': [
                    {
                        'id': 'SCI_003_001',
                        'type': 'scientific_concept',
                        'name': '水的三态变化',
                        'difficulty': 0.6,
                        'core_idea': '水在不同温度下呈现固态、液态、气态'
                    }
                ]
            },
            'grade4': {
                'nodes': [
                    {
                        'id': 'EXP_004_001',
                        'type': 'experiment_operation',
                        'name': '测量空气质量实验',
                        'difficulty': 0.7
                    }
                ]
            }
        }
        
        self.assessment_rubrics = {
            'conceptual_understanding': {
                'name': '概念理解',
                'indicators': ['定义掌握', '关系理解', '迁移应用']
            }
        }
    
    def _create_default_rubrics(self):
        """创建默认评估量规"""
        self.assessment_rubrics = {
            "assessment_framework": {
                "name": "苏教版科学学科评估框架",
                "version": "1.0",
                "subject": "科学",
                "description": "基于新课标核心素养的科学学科评估标准",
                "dimensions": [
                    {
                        "id": "dim_conceptual",
                        "name": "概念理解",
                        "description": "准确掌握科学概念的本质和内涵",
                        "weight": 0.4,
                        "sub_dimensions": [
                            {
                                "id": "sub_def",
                                "name": "定义掌握",
                                "description": "能够准确表述科学概念的定义",
                                "indicators": [
                                    "能用规范的科学语言描述概念",
                                    "能识别概念的正误表述",
                                    "能解释概念的关键特征"
                                ]
                            }
                        ]
                    }
                ]
            }
        }
    
    # ==================== SubjectPlugin抽象方法实现 ====================
    
    def get_supported_grades(self) -> List[str]:
        """
        获取支持的年级列表
        
        Returns:
            支持的年级字符串列表
        """
        return ["三年级", "四年级", "五年级", "六年级"]
    
    def get_subject_name(self) -> str:
        """
        获取学科名称
        
        Returns:
            学科名称字符串
        """
        return self.subject_name
    
    def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict:
        """
        获取知识图谱
        
        Args:
            grade: 年级（如"三年级"），可选
            
        Returns:
            知识图谱数据
        """
        if grade:
            grade_map = {
                '三年级': 'grade3',
                '四年级': 'grade4',
                '五年级': 'grade5',
                '六年级': 'grade6'
            }
            grade_key = grade_map.get(grade, f"grade{grade}")
            return self.knowledge_graph.get(grade_key, {})
        return self.knowledge_graph
    
    def get_topic_info(self, topic_name: str) -> Dict:
        """
        获取特定主题的详细信息
        
        Args:
            topic_name: 主题名称
            
        Returns:
            主题信息字典
        """
        # 模拟实现，返回蝴蝶生命周期的信息
        if topic_name == "蝴蝶生命周期" or topic_name == "Butterfly Life Cycle":
            return {
                "title": "蝴蝶生命周期",
                "description": "蝴蝶从卵到成虫的完整变化过程，包括卵、幼虫（毛毛虫）、蛹和成虫四个阶段。",
                "stages": [
                    {"name": "卵", "duration": "3-7天", "description": "雌蝴蝶在宿主植物上产卵"},
                    {"name": "幼虫", "duration": "2-4周", "description": "毛毛虫阶段，大量进食生长"},
                    {"name": "蛹", "duration": "1-2周", "description": "蛹化阶段，内部组织重构"},
                    {"name": "成虫", "duration": "1-4周", "description": "蝴蝶阶段，繁殖后代"}
                ],
                "key_concepts": ["完全变态", "宿主植物", "蛹化", "羽化"],
                "educational_resources": [
                    {"type": "video", "title": "蝴蝶生命周期动画", "url": "https://example.com/butterfly-life-cycle"},
                    {"type": "worksheet", "title": "蝴蝶生命周期填空练习", "url": "https://example.com/worksheet"}
                ]
            }
        # 默认返回空字典
        return {}
    
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        """
        生成科学练习题
        
        Args:
            difficulty: 目标难度值（0-1）
            count: 题目数量
            
        Returns:
            练习题列表
        """
        exercises = []
        
        # 基于难度选择知识点
        target_concepts = self._select_concepts_by_difficulty(difficulty)
        
        for i in range(min(count, len(target_concepts))):
            concept = target_concepts[i]
            concept_type = concept.get("type", "scientific_concept")
            
            # 根据节点类型生成不同题目
            if concept_type == "scientific_concept":
                exercise = self._generate_concept_question(concept, difficulty)
            elif concept_type == "experiment_operation":
                exercise = self._generate_experiment_question(concept, difficulty)
            elif concept_type == "scientific_principle":
                exercise = self._generate_principle_question(concept, difficulty)
            elif concept_type == "observation_record":
                exercise = self._generate_observation_question(concept, difficulty)
            else:
                exercise = self._generate_reasoning_question(concept, difficulty)
            
            if exercise:
                exercises.append(exercise)
        
        return exercises
    
    def evaluate_answer(self, student_answer: str, standard_answer: str) -> Dict:
        """
        评估学生答案
        
        Args:
            student_answer: 学生答案
            standard_answer: 标准答案
            
        Returns:
            评估结果，包含得分、反馈等信息
        """
        # 实现更精细的评估逻辑
        similarity_score = self._calculate_similarity(student_answer, standard_answer)
        
        # 基于相似度计算得分
        score = similarity_score * 100
        
        # 使用评估量规生成详细反馈
        detailed_feedback = self._generate_detailed_feedback(
            student_answer, standard_answer, similarity_score
        )
        
        return {
            "score": round(score, 1),
            "similarity": round(similarity_score, 3),
            "feedback": detailed_feedback["overall"],
            "suggestions": detailed_feedback["suggestions"],
            "strengths": detailed_feedback["strengths"],
            "areas_for_improvement": detailed_feedback["areas_for_improvement"],
            "evaluation_time": datetime.now().isoformat(),
            "assessment_dimensions": detailed_feedback["dimensions"]
        }
    
    # ==================== 扩展功能：探究式学习流程 ====================
    
    def start_scientific_inquiry(self, student_id: str, topic: str) -> Dict:
        """
        开始科学探究流程
        
        Args:
            student_id: 学生标识符
            topic: 探究主题
            
        Returns:
            初始探究状态
        """
        inquiry_id = f"INQ_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{student_id}"
        
        self.inquiry_states[inquiry_id] = {
            "inquiry_id": inquiry_id,
            "student_id": student_id,
            "topic": topic,
            "current_step": "question_formulation",
            "steps_completed": [],
            "questions": [],
            "experiment_design": {},
            "observation_data": [],
            "conclusions": [],
            "start_time": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "status": "in_progress"
        }
        
        logger.info(f"开始科学探究: {inquiry_id} - {topic}")
        
        return {
            "inquiry_id": inquiry_id,
            "current_step": "question_formulation",
            "guidance": "请提出关于这个主题的科学问题。好的科学问题应该具体、可观察、可验证。",
            "examples": self._get_inquiry_examples(topic)
        }
    
    def submit_question(self, inquiry_id: str, question: str) -> Dict:
        """
        提交科学问题
        
        Args:
            inquiry_id: 探究ID
            question: 提出的科学问题
            
        Returns:
            反馈和下一步指导
        """
        if inquiry_id not in self.inquiry_states:
            return {"error": "探究ID不存在"}
        
        state = self.inquiry_states[inquiry_id]
        state["questions"].append({
            "question": question,
            "submitted_at": datetime.now().isoformat(),
            "evaluation": self._evaluate_scientific_question(question)
        })
        
        # 检查是否完成问题提出步骤
        if len(state["questions"]) >= 2:
            state["steps_completed"].append("question_formulation")
            state["current_step"] = "experiment_design"
            next_guidance = "现在请为你的科学问题设计一个实验方案。"
        else:
            next_guidance = "请再提出一个相关的问题，以便更好地聚焦研究。"
        
        state["last_updated"] = datetime.now().isoformat()
        
        return {
            "inquiry_id": inquiry_id,
            "question_evaluation": state["questions"][-1]["evaluation"],
            "current_step": state["current_step"],
            "guidance": next_guidance,
            "questions_count": len(state["questions"])
        }
    
    def submit_experiment_design(self, inquiry_id: str, design: Dict) -> Dict:
        """
        提交实验设计方案
        
        Args:
            inquiry_id: 探究ID
            design: 实验设计方案
            
        Returns:
            反馈和下一步指导
        """
        if inquiry_id not in self.inquiry_states:
            return {"error": "探究ID不存在"}
        
        state = self.inquiry_states[inquiry_id]
        state["experiment_design"] = design
        
        # 评估实验设计
        design_evaluation = self._evaluate_experiment_design(design)
        state["experiment_design"]["evaluation"] = design_evaluation
        
        # 进入数据收集阶段
        state["steps_completed"].append("experiment_design")
        state["current_step"] = "data_collection"
        
        state["last_updated"] = datetime.now().isoformat()
        
        return {
            "inquiry_id": inquiry_id,
            "design_evaluation": design_evaluation,
            "current_step": state["current_step"],
            "guidance": "请按照你的实验方案进行操作，并记录观察数据。",
            "data_recording_template": self._get_data_template(design)
        }
    
    def submit_observation_data(self, inquiry_id: str, data: Dict) -> Dict:
        """
        提交观察数据
        
        Args:
            inquiry_id: 探究ID
            data: 观察数据
            
        Returns:
            反馈和下一步指导
        """
        if inquiry_id not in self.inquiry_states:
            return {"error": "探究ID不存在"}
        
        state = self.inquiry_states[inquiry_id]
        state["observation_data"].append({
            "data": data,
            "submitted_at": datetime.now().isoformat()
        })
        
        # 检查是否完成数据收集
        if len(state["observation_data"]) >= 3:
            state["steps_completed"].append("data_collection")
            state["current_step"] = "conclusion_analysis"
            next_guidance = "请基于你的观察数据进行分析，得出科学结论。"
        else:
            next_guidance = "请继续收集更多数据，以确保结果的可靠性。"
        
        state["last_updated"] = datetime.now().isoformat()
        
        return {
            "inquiry_id": inquiry_id,
            "current_step": state["current_step"],
            "data_count": len(state["observation_data"]),
            "guidance": next_guidance
        }
    
    def submit_conclusion(self, inquiry_id: str, conclusion: Dict) -> Dict:
        """
        提交科学结论
        
        Args:
            inquiry_id: 探究ID
            conclusion: 科学结论
            
        Returns:
            反馈和探究总结
        """
        if inquiry_id not in self.inquiry_states:
            return {"error": "探究ID不存在"}
        
        state = self.inquiry_states[inquiry_id]
        state["conclusions"].append({
            "conclusion": conclusion,
            "submitted_at": datetime.now().isoformat()
        })
        
        # 评估结论
        conclusion_evaluation = self._evaluate_scientific_conclusion(conclusion, state["observation_data"])
        
        # 完成整个探究流程
        state["steps_completed"].append("conclusion_analysis")
        state["current_step"] = "completed"
        state["status"] = "completed"
        state["completed_at"] = datetime.now().isoformat()
        
        # 生成探究报告
        report = self._generate_inquiry_report(inquiry_id)
        
        state["last_updated"] = datetime.now().isoformat()
        
        return {
            "inquiry_id": inquiry_id,
            "status": "completed",
            "conclusion_evaluation": conclusion_evaluation,
            "overall_assessment": report["overall_assessment"],
            "report_summary": report["summary"],
            "next_steps": "科学探究已完成，你可以根据评估反馈进一步改进你的研究。"
        }
    
    # ==================== 辅助方法 ====================
    
    def _select_concepts_by_difficulty(self, target_difficulty: float) -> List[Dict]:
        """根据难度选择知识点"""
        all_concepts = []
        for grade_data in self.knowledge_graph.values():
            if isinstance(grade_data, dict) and "nodes" in grade_data:
                all_concepts.extend(grade_data["nodes"])
            elif isinstance(grade_data, list):
                all_concepts.extend(grade_data)
        
        if not all_concepts:
            # 返回默认演示数据
            return [
                {'id': 'SCI_003_001', 'type': 'scientific_concept', 'name': '水的三态变化', 'difficulty': 0.6},
                {'id': 'EXP_004_001', 'type': 'experiment_operation', 'name': '测量空气质量实验', 'difficulty': 0.7}
            ]
        
        # 按难度与目标难度差异排序
        sorted_concepts = sorted(
            all_concepts,
            key=lambda x: abs(x.get("difficulty", 0.5) - target_difficulty)
        )
        
        return sorted_concepts[:20]
    
    def _generate_concept_question(self, concept: Dict, difficulty: float) -> Dict:
        """生成概念理解题目"""
        question_id = f"SCI_Q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{concept['id']}"
        
        if difficulty < 0.4:
            # 简单题：定义识别
            return {
                "question_id": question_id,
                "type": "multiple_choice",
                "stem": f"下列哪个是关于'{concept['name']}'的正确描述？",
                "options": [
                    concept.get('core_idea', f"{concept['name']}的基本概念"),
                    f"{concept['name']}的反面例子",
                    f"与{concept['name']}相关的其他概念",
                    f"{concept['name']}的错误理解"
                ],
                "correct_index": 0,
                "concept_id": concept["id"],
                "difficulty": concept.get("difficulty", 0.5),
                "explanation": f"本题考查对'{concept['name']}'基本概念的理解。"
            }
        else:
            # 较难题：应用分析
            return {
                "question_id": question_id,
                "type": "short_answer",
                "stem": f"请举例说明'{concept['name']}'在生活中的应用：",
                "concept_id": concept["id"],
                "difficulty": concept.get("difficulty", 0.5),
                "expected_keywords": ["实际应用", "生活场景", "具体例子"],
                "scoring_criteria": [
                    {"criterion": "举例准确性", "weight": 0.4},
                    {"criterion": "解释清晰度", "weight": 0.3},
                    {"criterion": "应用相关性", "weight": 0.3}
                ]
            }
    
    def _generate_experiment_question(self, concept: Dict, difficulty: float) -> Dict:
        """生成实验操作题目"""
        question_id = f"EXP_Q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{concept['id']}"
        
        return {
            "question_id": question_id,
            "type": "procedure_ordering",
            "stem": f"请正确排列'{concept['name']}'的实验步骤：",
            "shuffled_steps": [
                "准备实验材料",
                "进行实验操作",
                "记录实验数据",
                "分析实验结果",
                "撰写实验报告"
            ],
            "correct_order": [0, 1, 2, 3, 4],
            "concept_id": concept["id"],
            "difficulty": concept.get("difficulty", 0.5),
            "explanation": "实验应按照准备、操作、记录、分析、报告的合理顺序进行。"
        }
    
    def _generate_principle_question(self, concept: Dict, difficulty: float) -> Dict:
        """生成科学原理题目"""
        question_id = f"PRI_Q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{concept['id']}"
        
        return {
            "question_id": question_id,
            "type": "logical_deduction",
            "stem": f"基于'{concept['name']}'的原理，推断下列哪种情况最可能发生：",
            "scenarios": [
                f"应用{concept['name']}的实际场景1",
                f"应用{concept['name']}的实际场景2",
                f"应用{concept['name']}的实际场景3",
                f"应用{concept['name']}的实际场景4"
            ],
            "correct_index": 1,
            "concept_id": concept["id"],
            "difficulty": concept.get("difficulty", 0.5),
            "explanation": f"根据{concept['name']}的科学原理，可以推导出相应的结果。"
        }
    
    def _generate_observation_question(self, concept: Dict, difficulty: float) -> Dict:
        """生成观察记录题目"""
        question_id = f"OBS_Q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{concept['id']}"
        
        return {
            "question_id": question_id,
            "type": "data_analysis",
            "stem": f"请分析以下关于'{concept['name']}'的观察数据，得出合理结论：",
            "data_sample": concept.get("data_recording_format", {}),
            "concept_id": concept["id"],
            "difficulty": concept.get("difficulty", 0.5),
            "analysis_requirements": [
                "数据趋势描述",
                "可能原因分析",
                "科学结论推导"
            ]
        }
    
    def _generate_reasoning_question(self, concept: Dict, difficulty: float) -> Dict:
        """生成科学推理题目"""
        question_id = f"REA_Q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{concept['id']}"
        
        return {
            "question_id": question_id,
            "type": "logical_deduction",
            "stem": f"基于'{concept['name']}'的原理，推断下列哪种情况最可能发生：",
            "scenarios": [
                "在标准大气压下，水在90°C时沸腾",
                "在高原地区，水在100°C时沸腾",
                "在水中加盐，水的沸点会升高",
                "增大气压，水的沸点会降低"
            ],
            "correct_index": 2,
            "concept_id": concept["id"],
            "difficulty": concept.get("difficulty", 0.5),
            "explanation": "根据科学原理，水中溶解物质会增加沸点，符合物理化学规律。"
        }
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度"""
        if not text1 or not text2:
            return 0.0
        
        # 转换为小写并分词
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        # 计算Jaccard相似度
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def _generate_detailed_feedback(self, student_answer: str, standard_answer: str, similarity: float) -> Dict:
        """生成详细评估反馈"""
        feedback = {
            "overall": "",
            "strengths": [],
            "areas_for_improvement": [],
            "suggestions": [],
            "dimensions": []
        }
        
        # 根据相似度生成总体反馈
        if similarity > 0.8:
            feedback["overall"] = "回答准确，理解到位！"
            feedback["strengths"].append("概念理解准确")
            feedback["strengths"].append("表述清晰完整")
        elif similarity > 0.5:
            feedback["overall"] = "基本正确，但可以更精确。"
            feedback["strengths"].append("基本概念掌握")
            feedback["areas_for_improvement"].append("需要更准确的表述")
        else:
            feedback["overall"] = "理解有偏差，需要进一步学习。"
            feedback["areas_for_improvement"].append("核心概念理解不足")
            feedback["suggestions"].append(f"建议复习：{standard_answer}")
        
        # 添加维度评估
        feedback["dimensions"] = [
            {
                "dimension": "概念理解",
                "score": similarity * 100,
                "comment": "基于答案相似度的概念理解评估"
            }
        ]
        
        return feedback
    
    def _get_inquiry_examples(self, topic: str) -> List[str]:
        """获取探究主题的示例问题"""
        examples_map = {
            "水的三态变化": [
                "温度如何影响水的状态变化？",
                "不同海拔地区水的沸点有什么不同？"
            ],
            "空气的性质": [
                "空气占据空间的证据有哪些？",
                "如何证明空气有质量？"
            ],
            "热胀冷缩": [
                "为什么铁轨之间要留缝隙？",
                "温度计的工作原理是什么？"
            ]
        }
        
        return examples_map.get(topic, [
            "这个现象背后的科学原理是什么？",
            "影响这个现象的因素有哪些？"
        ])
    
    def _evaluate_scientific_question(self, question: str) -> Dict:
        """评估科学问题的质量"""
        # 检查问题特征
        has_question_mark = "?" in question
        is_specific = len(question.split()) > 4
        has_scientific_keywords = any(word in question.lower() for word in 
                                     ["为什么", "如何", "什么", "影响", "关系", "原理"])
        
        quality_score = 0.0
        if has_question_mark:
            quality_score += 0.3
        if is_specific:
            quality_score += 0.4
        if has_scientific_keywords:
            quality_score += 0.3
        
        feedback = ""
        if quality_score > 0.8:
            feedback = "这是一个优秀的科学问题，具体、可验证。"
        elif quality_score > 0.5:
            feedback = "这是一个合理的科学问题，可以进一步具体化。"
        else:
            feedback = "这个问题需要更明确的科学探究方向。"
        
        return {
            "score": round(quality_score * 100, 1),
            "feedback": feedback,
            "indicators": {
                "has_question_mark": has_question_mark,
                "is_specific": is_specific,
                "has_scientific_keywords": has_scientific_keywords
            }
        }
    
    def _evaluate_experiment_design(self, design: Dict) -> Dict:
        """评估实验设计方案"""
        # 检查设计要素
        has_hypothesis = "hypothesis" in design and design["hypothesis"]
        has_materials = "materials" in design and len(design["materials"]) > 0
        has_procedure = "procedure" in design and len(design["procedure"]) > 0
        has_control = "control_variables" in design and len(design["control_variables"]) > 0
        
        completeness_score = 0.0
        if has_hypothesis:
            completeness_score += 0.3
        if has_materials:
            completeness_score += 0.2
        if has_procedure:
            completeness_score += 0.3
        if has_control:
            completeness_score += 0.2
        
        feedback = ""
        if completeness_score > 0.8:
            feedback = "实验设计完整，变量控制合理。"
        elif completeness_score > 0.5:
            feedback = "实验设计基本合理，需要补充细节。"
        else:
            feedback = "实验设计需要进一步完善，明确假设和变量控制。"
        
        return {
            "score": round(completeness_score * 100, 1),
            "feedback": feedback,
            "strengths": [],
            "suggestions": ["确保测量方法的准确性", "考虑重复实验提高可靠性"]
        }
    
    def _get_data_template(self, design: Dict) -> Dict:
        """获取数据记录模板"""
        return {
            "measurements": ["时间", "温度", "观察值"],
            "observations": ["现象描述", "异常情况", "环境条件"],
            "calculations": ["平均值", "变化率", "百分比"]
        }
    
    def _evaluate_scientific_conclusion(self, conclusion: Dict, observation_data: List) -> Dict:
        """评估科学结论"""
        # 简单评估逻辑
        if not conclusion:
            return {
                "score": 0,
                "feedback": "结论不完整",
                "criteria_met": 0,
                "total_criteria": 3
            }
        
        criteria_met = 0
        if "main_finding" in conclusion:
            criteria_met += 1
        if "supporting_evidence" in conclusion:
            criteria_met += 1
        if "limitations" in conclusion or "future_research" in conclusion:
            criteria_met += 1
        
        score = (criteria_met / 3) * 100
        
        feedback = ""
        if score > 80:
            feedback = "结论严谨，证据充分。"
        elif score > 50:
            feedback = "结论基本合理，需要加强证据支持。"
        else:
            feedback = "结论需要进一步基于数据推导。"
        
        return {
            "score": round(score, 1),
            "feedback": feedback,
            "criteria_met": criteria_met,
            "total_criteria": 3
        }
    
    def _generate_inquiry_report(self, inquiry_id: str) -> Dict:
        """生成探究报告"""
        state = self.inquiry_states.get(inquiry_id, {})
        
        # 简单报告生成
        report = {
            "inquiry_id": inquiry_id,
            "student_id": state.get("student_id", ""),
            "topic": state.get("topic", ""),
            "start_time": state.get("start_time", ""),
            "completion_time": state.get("completed_at", ""),
            "questions_asked": len(state.get("questions", [])),
            "data_points": len(state.get("observation_data", [])),
            "conclusions_drawn": len(state.get("conclusions", [])),
            "overall_assessment": "探究流程完整",
            "summary": f"本次关于'{state.get('topic', '')}'的科学探究顺利完成，共提出{len(state.get('questions', []))}个问题，收集{len(state.get('observation_data', []))}组数据，得出{len(state.get('conclusions', []))}条结论。",
            "recommendations": [
                "进一步深化数据分析",
                "扩展研究范围",
                "验证结论的普遍性"
            ]
        }
        
        return report
    
    # ==================== 额外功能方法 ====================
    
    def get_supported_node_types(self) -> List[str]:
        """获取支持的节点类型"""
        return [
            "scientific_concept",
            "experiment_operation", 
            "scientific_principle",
            "observation_record"
        ]
    
    def get_inquiry_progress(self, inquiry_id: str) -> Optional[Dict]:
        """获取探究进度"""
        return self.inquiry_states.get(inquiry_id)
    
    def list_available_topics(self, grade: str) -> List[str]:
        """获取指定年级的可用主题"""
        grade_map = {
            '三年级': 'grade3',
            '四年级': 'grade4',
            '五年级': 'grade5',
            '六年级': 'grade6'
        }
        
        grade_key = grade_map.get(grade)
        if not grade_key or grade_key not in self.knowledge_graph:
            return []
        
        nodes = self.knowledge_graph[grade_key].get("nodes", [])
        topics = []
        for node in nodes:
            if "name" in node:
                topics.append(node["name"])
        
        return topics
    
    # ==================== 重写父类方法 ====================
    
    def configure(self, config: Dict) -> bool:
        """配置插件"""
        self.config.update(config)
        logger.info(f"科学插件配置更新: {config}")
        return True
    
    def get_plugin_info(self) -> Dict:
        """获取插件信息"""
        info = super().get_plugin_info()
        info.update({
            "supported_grades": ["三年级", "四年级", "五年级", "六年级"],
            "node_types_supported": self.get_supported_node_types(),
            "capabilities": [
                "科学概念学习",
                "实验模拟与操作指导", 
                "科学推理能力评估",
                "教学资源推荐",
                "探究式学习流程支持"
            ]
        })
        return info
    
    def on_load(self) -> bool:
        """插件加载回调"""
        logger.info(f"科学插件v{self.version}加载成功")
        return True
    
    def on_unload(self) -> bool:
        """插件卸载回调"""
        logger.info("科学插件卸载完成")
        return True