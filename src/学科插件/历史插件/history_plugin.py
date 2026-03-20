"""
历史学科插件实现
继承SubjectPlugin基类，实现完整的历史学科功能
"""

import json
import logging
import os
import re
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

from src.plugin_framework.base_plugin import SubjectPlugin

logger = logging.getLogger(__name__)


class HistoryPlugin(SubjectPlugin):
    """苏教版历史学科插件"""
    
    def __init__(self, plugin_id: str = "history_sujiao_v1.0.0", 
                 subject_name: str = "历史", 
                 version: str = "1.0.0"):
        """
        初始化历史插件
        
        Args:
            plugin_id: 插件唯一标识符
            subject_name: 学科名称
            version: 插件版本
        """
        super().__init__(plugin_id, subject_name, version)
        
        # 扩展配置
        self.config = {
            "timeline_analysis_enabled": True,
            "max_event_connections": 20,
            "default_historical_thinking_threshold": 0.7,
            "assessment_weights": {
                "chronological_understanding": 0.4,
                "cause_effect_analysis": 0.4,
                "historical_significance": 0.2
            }
        }
        
        # 知识图谱数据
        self.knowledge_graph = {}
        
        # 评估量规
        self.assessment_rubrics = {}
        
        # 时间线分析状态
        self.timeline_states = {}
        
        # 加载资源
        self._load_resources()
    
    def _load_resources(self):
        """加载插件资源文件"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            # 加载知识图谱文件
            grade_files = {
                'grade3_early': 'grade3_early_humans.json',
                'grade3_farming': 'grade3_primitive_farming.json',
                'grade4_shang_zhou': 'grade4_shang_zhou.json',
                'grade5_qin_han': 'grade5_qin_han.json',
                'grade6_sui_tang_ming_qing': 'grade6_sui_tang_ming_qing.json'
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
                logger.info("加载历史评估量规")
            else:
                logger.warning("评估量规文件缺失")
                self._create_default_rubrics()
            
            logger.info(f"历史插件v{self.version}资源加载完成")
            
        except Exception as e:
            logger.error(f"资源加载失败: {e}")
            self._create_default_resources()
    
    def _create_default_resources(self):
        """创建默认资源数据"""
        self.knowledge_graph = {
            'grade3_early': {
                'nodes': [
                    {
                        'id': 'yuanmou_man',
                        'type': 'early_human',
                        'label': '元谋人',
                        'period': '旧石器时代早期',
                        'time_range': '距今约170万年',
                        'location': '云南省元谋县',
                        'characteristics': ['我国境内目前已确认的最早古人类'],
                        'significance': '揭开了中国历史的第一页'
                    }
                ],
                'edges': []
            }
        }
        
        self._create_default_rubrics()
    
    def _create_default_rubrics(self):
        """创建默认评估量规"""
        self.assessment_rubrics = {
            "historical_thinking_rubrics": [
                {
                    "dimension": "时序理解",
                    "levels": [
                        {
                            "level": "良好",
                            "criteria": ["能基本排列历史事件顺序"]
                        }
                    ]
                }
            ]
        }
    
    def get_timeline(self, grade: Optional[str] = None, limit: int = 10) -> Dict:
        """
        获取历史时间线数据
        
        Args:
            grade: 年级（可选），如"三年级"、"四年级"等
            limit: 返回的最大事件数量
            
        Returns:
            时间线数据，包含按时间顺序排列的历史事件列表
        """
        # 获取知识图谱数据
        kg_data = self.get_knowledge_graph(grade)
        nodes = kg_data.get("nodes", [])
        
        # 提取事件信息
        events = []
        for node in nodes:
            event = {
                "id": node.get("id", ""),
                "label": node.get("label", ""),
                "time_range": node.get("time_range", ""),
                "period": node.get("period", ""),
                "location": node.get("location", ""),
                "characteristics": node.get("characteristics", []),
                "significance": node.get("significance", "")
            }
            events.append(event)
        
        # 按时间范围排序（简化处理，实际需要解析时间）
        # 这里只是按原顺序返回，实际实现需要更复杂的时间解析
        return {
            "events": events[:limit],
            "total_events": len(events),
            "grade": grade or "所有年级"
        }
    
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
        获取历史知识图谱
        
        Args:
            grade: 年级（可选），如"三年级"、"四年级"等
            
        Returns:
            知识图谱数据
        """
        if grade:
            # 将年级转换为对应的知识图谱键
            grade_mapping = {
                "三年级": ["grade3_early", "grade3_farming"],
                "四年级": ["grade4_shang_zhou"],
                "五年级": ["grade5_qin_han"],
                "六年级": ["grade6_sui_tang_ming_qing"]
            }
            
            if grade in grade_mapping:
                result = {"nodes": [], "edges": []}
                for grade_key in grade_mapping[grade]:
                    if grade_key in self.knowledge_graph:
                        kg = self.knowledge_graph[grade_key]
                        result["nodes"].extend(kg.get("nodes", []))
                        result["edges"].extend(kg.get("edges", []))
                return result
        
        # 返回所有知识图谱
        all_nodes = []
        all_edges = []
        for grade_key, kg in self.knowledge_graph.items():
            all_nodes.extend(kg.get("nodes", []))
            all_edges.extend(kg.get("edges", []))
        
        return {
            "nodes": all_nodes,
            "edges": all_edges,
            "grade_summary": {
                "total_nodes": len(all_nodes),
                "total_edges": len(all_edges),
                "available_grades": ["三年级", "四年级", "五年级", "六年级"]
            }
        }
    
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        """
        生成历史练习题
        
        Args:
            difficulty: 难度系数（0.0-1.0）
            count: 题目数量
            
        Returns:
            练习题列表
        """
        exercises = []
        
        # 根据难度确定题目类型分布
        if difficulty < 0.3:
            # 初级：基础记忆题
            question_types = ["chronological_order", "basic_facts", "matching"]
        elif difficulty < 0.7:
            # 中级：理解分析题
            question_types = ["cause_effect", "comparison", "historical_significance"]
        else:
            # 高级：综合应用题
            question_types = ["evidence_analysis", "historical_debate", "perspective_taking"]
        
        # 从知识图谱中选择节点
        all_nodes = []
        for grade_key, kg in self.knowledge_graph.items():
            all_nodes.extend(kg.get("nodes", []))
        
        if len(all_nodes) < count:
            count = len(all_nodes)
        
        # 随机选择节点（简化：取前count个）
        selected_nodes = all_nodes[:count]
        
        # 根据节点类型生成题目
        for i, node in enumerate(selected_nodes):
            exercise_type = question_types[i % len(question_types)]
            
            if exercise_type == "chronological_order":
                exercise = self._generate_chronological_question(node, difficulty)
            elif exercise_type == "cause_effect":
                exercise = self._generate_cause_effect_question(node, difficulty)
            elif exercise_type == "historical_significance":
                exercise = self._generate_significance_question(node, difficulty)
            else:
                exercise = self._generate_basic_facts_question(node, difficulty)
            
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
        # 实现历史学科的评估逻辑
        similarity_score = self._calculate_historical_answer_similarity(
            student_answer, standard_answer
        )
        
        # 基于相似度计算得分
        score = similarity_score * 100
        
        # 使用历史评估量规生成详细反馈
        detailed_feedback = self._generate_historical_feedback(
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
    
    # ==================== 扩展功能：时间线分析 ====================
    
    def start_timeline_analysis(self, student_id: str, topic: str) -> Dict:
        """
        开始时间线分析流程
        
        Args:
            student_id: 学生标识符
            topic: 分析主题
            
        Returns:
            初始分析状态
        """
        analysis_id = f"TL_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{student_id}"
        
        self.timeline_states[analysis_id] = {
            "analysis_id": analysis_id,
            "student_id": student_id,
            "topic": topic,
            "current_step": "event_identification",
            "steps_completed": [],
            "identified_events": [],
            "timeline_data": [],
            "causal_connections": [],
            "conclusions": [],
            "start_time": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "status": "in_progress"
        }
        
        logger.info(f"开始时间线分析: {analysis_id} - {topic}")
        
        return {
            "analysis_id": analysis_id,
            "current_step": "event_identification",
            "guidance": "请识别与这个主题相关的历史事件。好的历史事件应该具体、有时间、有地点、有人物。",
            "examples": self._get_timeline_examples(topic)
        }
    
    def submit_event(self, analysis_id: str, event: Dict) -> Dict:
        """
        提交历史事件
        
        Args:
            analysis_id: 分析ID
            event: 历史事件信息
            
        Returns:
            反馈和下一步指导
        """
        if analysis_id not in self.timeline_states:
            return {"error": "分析ID不存在"}
        
        state = self.timeline_states[analysis_id]
        state["identified_events"].append({
            "event": event,
            "submitted_at": datetime.now().isoformat(),
            "evaluation": self._evaluate_historical_event(event)
        })
        
        # 检查是否完成事件识别步骤
        if len(state["identified_events"]) >= 3:
            state["steps_completed"].append("event_identification")
            state["current_step"] = "timeline_construction"
            next_guidance = "现在请将识别的事件按时间顺序排列，构建时间线。"
        else:
            next_guidance = "请再识别一个相关事件，以便更好地构建时间线。"
        
        state["last_updated"] = datetime.now().isoformat()
        
        return {
            "analysis_id": analysis_id,
            "event_evaluation": state["identified_events"][-1]["evaluation"],
            "current_step": state["current_step"],
            "guidance": next_guidance,
            "events_count": len(state["identified_events"])
        }
    
    def submit_timeline(self, analysis_id: str, timeline: Dict) -> Dict:
        """
        提交时间线
        
        Args:
            analysis_id: 分析ID
            timeline: 时间线数据
            
        Returns:
            反馈和下一步指导
        """
        if analysis_id not in self.timeline_states:
            return {"error": "分析ID不存在"}
        
        state = self.timeline_states[analysis_id]
        state["timeline_data"] = timeline
        
        # 评估时间线
        timeline_evaluation = self._evaluate_timeline(timeline)
        state["timeline_data"]["evaluation"] = timeline_evaluation
        
        # 进入因果关系分析阶段
        state["steps_completed"].append("timeline_construction")
        state["current_step"] = "causal_analysis"
        
        state["last_updated"] = datetime.now().isoformat()
        
        return {
            "analysis_id": analysis_id,
            "timeline_evaluation": timeline_evaluation,
            "current_step": state["current_step"],
            "guidance": "请分析事件之间的因果关系，构建因果链。",
            "causal_analysis_template": self._get_causal_analysis_template()
        }
    
    # ==================== 辅助方法 ====================
    
    def _generate_chronological_question(self, node: Dict, difficulty: float) -> Dict:
        """生成时序理解题目"""
        question = f"请将以下历史事件按时间先后顺序排列："
        
        # 构造选项（简化）
        options = [
            {"id": "A", "text": node.get("label", "")},
            {"id": "B", "text": "相关事件1"},
            {"id": "C", "text": "相关事件2"},
            {"id": "D", "text": "相关事件3"}
        ]
        
        return {
            "id": f"chrono_{node.get('id', '')}",
            "type": "chronological_order",
            "question": question,
            "options": options,
            "correct_answer": "A",
            "explanation": f"这个事件发生在{node.get('time_range', '')}",
            "difficulty": difficulty,
            "points": 10
        }
    
    def _generate_cause_effect_question(self, node: Dict, difficulty: float) -> Dict:
        """生成因果关系题目"""
        question = f"分析{node.get('label', '')}的主要原因和结果是什么？"
        
        return {
            "id": f"cause_{node.get('id', '')}",
            "type": "cause_effect_analysis",
            "question": question,
            "expected_elements": ["主要原因", "直接结果", "长期影响"],
            "scoring_rubric": self.assessment_rubrics.get("historical_thinking_rubrics", [])[1],
            "difficulty": difficulty,
            "points": 15
        }
    
    def _generate_significance_question(self, node: Dict, difficulty: float) -> Dict:
        """生成历史意义评价题目"""
        question = f"评价{node.get('label', '')}的历史意义。"
        
        return {
            "id": f"signif_{node.get('id', '')}",
            "type": "historical_significance",
            "question": question,
            "evaluation_criteria": ["历史贡献", "时代影响", "后世评价"],
            "scoring_rubric": self.assessment_rubrics.get("historical_thinking_rubrics", [])[2],
            "difficulty": difficulty,
            "points": 20
        }
    
    def _generate_basic_facts_question(self, node: Dict, difficulty: float) -> Dict:
        """生成基础知识题目"""
        question = f"{node.get('label', '')}发生在哪个时期？"
        
        options = [
            {"id": "A", "text": node.get("period", "正确答案")},
            {"id": "B", "text": "错误选项1"},
            {"id": "C", "text": "错误选项2"},
            {"id": "D", "text": "错误选项3"}
        ]
        
        return {
            "id": f"fact_{node.get('id', '')}",
            "type": "multiple_choice",
            "question": question,
            "options": options,
            "correct_answer": "A",
            "explanation": f"根据历史记载，{node.get('label', '')}发生在{node.get('period', '')}",
            "difficulty": difficulty,
            "points": 5
        }
    
    def _calculate_historical_answer_similarity(self, student_answer: str, standard_answer: str) -> float:
        """计算历史答案相似度（简化实现）"""
        # 去除标点和空白
        student_clean = re.sub(r'[^\w]', ' ', student_answer.lower()).strip()
        standard_clean = re.sub(r'[^\w]', ' ', standard_answer.lower()).strip()
        
        if not student_clean or not standard_clean:
            return 0.0
        
        # 计算词重叠
        student_words = set(student_clean.split())
        standard_words = set(standard_clean.split())
        
        if not student_words or not standard_words:
            return 0.0
        
        intersection = len(student_words.intersection(standard_words))
        union = len(student_words.union(standard_words))
        
        return intersection / union if union > 0 else 0.0
    
    def _generate_historical_feedback(self, student_answer: str, standard_answer: str, similarity: float) -> Dict:
        """生成历史学科详细反馈"""
        if similarity >= 0.8:
            overall = "优秀！你的回答准确、完整，展现了良好的历史理解能力。"
            strengths = ["准确把握历史事实", "逻辑清晰", "表达准确"]
            suggestions = ["可以尝试从多角度分析历史事件", "思考历史现象的长期影响"]
        elif similarity >= 0.6:
            overall = "良好。你的回答基本正确，但可以更加完善。"
            strengths = ["掌握了主要历史事实", "基本理解历史关系"]
            suggestions = ["注意历史事件的细节", "加强因果关系的分析"]
        elif similarity >= 0.4:
            overall = "及格。你的回答有些部分正确，但需要进一步学习。"
            strengths = ["知道一些历史知识", "有初步的历史认识"]
            suggestions = ["系统复习相关历史时期", "注意历史时间的准确性"]
        else:
            overall = "需要提高。你的回答与标准答案差异较大。"
            strengths = ["愿意尝试回答问题"]
            suggestions = ["重新学习相关历史内容", "注意历史事实的准确性"]
        
        return {
            "overall": overall,
            "strengths": strengths,
            "suggestions": suggestions,
            "areas_for_improvement": ["历史时序理解", "因果分析能力", "历史评价深度"],
            "dimensions": [
                {"dimension": "时序理解", "score": similarity * 4},
                {"dimension": "因果分析", "score": similarity * 4},
                {"dimension": "历史意义", "score": similarity * 4}
            ]
        }
    
    def _evaluate_historical_event(self, event: Dict) -> Dict:
        """评估历史事件的描述"""
        # 简化评估
        completeness_score = 0
        if event.get("time"):
            completeness_score += 1
        if event.get("location"):
            completeness_score += 1
        if event.get("description"):
            completeness_score += 1
        
        return {
            "completeness_score": completeness_score,
            "max_score": 3,
            "feedback": f"事件描述完整性：{completeness_score}/3",
            "suggestions": ["提供具体时间", "说明地点", "描述事件过程"] if completeness_score < 3 else []
        }
    
    def _evaluate_timeline(self, timeline: Dict) -> Dict:
        """评估时间线"""
        events = timeline.get("events", [])
        chronological_correct = all(
            events[i].get("time") <= events[i+1].get("time")
            for i in range(len(events)-1)
            if events[i].get("time") and events[i+1].get("time")
        )
        
        return {
            "chronological_correct": chronological_correct,
            "event_count": len(events),
            "feedback": "时间线顺序正确" if chronological_correct else "时间线顺序需要调整",
            "suggestions": ["检查事件时间准确性", "确保时间顺序正确"] if not chronological_correct else []
        }
    
    def _get_timeline_examples(self, topic: str) -> List[str]:
        """获取时间线分析示例"""
        examples = [
            "例如：秦统一中国（公元前221年）→汉武帝时期（公元前141-87年）→唐朝建立（618年）",
            "例如：元谋人（距今170万年）→北京人（距今70-20万年）→山顶洞人（距今3万年）",
            "例如：夏朝建立（约公元前2070年）→商朝建立（约公元前1600年）→西周建立（公元前1046年）"
        ]
        
        return examples
    
    def _get_causal_analysis_template(self) -> Dict:
        """获取因果关系分析模板"""
        return {
            "cause_effect_pairs": [
                {
                    "cause": "原因描述",
                    "effect": "结果描述",
                    "connection_type": "直接/间接/根本"
                }
            ],
            "causal_chain": "原因1 → 原因2 → 结果",
            "multiple_causality": ["原因A", "原因B", "原因C"],
            "long_term_impact": "长期影响描述"
        }
    
    def on_load(self) -> bool:
        """插件加载回调"""
        logger.info(f"历史插件v{self.version}加载成功")
        return True
    
    def on_unload(self) -> bool:
        """插件卸载回调"""
        logger.info(f"历史插件v{self.version}卸载成功")
        return True