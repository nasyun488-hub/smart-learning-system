import json
import logging
import os
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class SciencePlugin:
    """科学学科插件实现"""
    
    def __init__(self, subject_name: str = "科学", version: str = "1.0.0"):
        self.subject_name = subject_name
        self.version = version
        self.config = {}
        self.knowledge_graph = {}
        self.assessment_rubrics = {}
        
        # 初始化插件
        self._load_resources()
        
    def _load_resources(self):
        """加载插件资源"""
        try:
            # 获取当前文件所在目录
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            # 加载知识图谱
            grade3_path = os.path.join(current_dir, 'knowledge_graph', 'grade3_concepts.json')
            with open(grade3_path, 'r', encoding='utf-8') as f:
                self.knowledge_graph['grade3'] = json.load(f)
            
            grade4_path = os.path.join(current_dir, 'knowledge_graph', 'grade4_experiments.json')
            with open(grade4_path, 'r', encoding='utf-8') as f:
                self.knowledge_graph['grade4'] = json.load(f)
            
            # 加载评估规则
            rubrics_path = os.path.join(current_dir, 'assessment', 'rubrics.json')
            with open(rubrics_path, 'r', encoding='utf-8') as f:
                self.assessment_rubrics = json.load(f)
                
            logger.info(f"科学插件v{self.version}资源加载完成")
            
        except FileNotFoundError as e:
            logger.error(f"资源文件缺失: {e}")
            # 提供默认数据结构以避免崩溃
            self._create_default_resources()
    
    def _create_default_resources(self):
        """创建默认资源数据（用于演示）"""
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
    
    def get_knowledge_graph(self, grade: str = None) -> Dict:
        """获取知识图谱"""
        if grade:
            # 将中文年级转换为key
            grade_map = {
                '三年级': 'grade3',
                '四年级': 'grade4',
                '五年级': 'grade5',
                '六年级': 'grade6'
            }
            grade_key = grade_map.get(grade, f"grade{grade}")
            return self.knowledge_graph.get(grade_key, {})
        return self.knowledge_graph
    
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        """生成科学练习题"""
        exercises = []
        
        # 基于难度选择知识点
        target_concepts = self._select_concepts_by_difficulty(difficulty)
        
        for i in range(min(count, len(target_concepts))):
            concept = target_concepts[i]
            
            # 生成不同类型题目
            if concept.get("type") == "scientific_concept":
                exercise = self._generate_concept_question(concept, difficulty)
            elif concept.get("type") == "experiment_operation":
                exercise = self._generate_experiment_question(concept, difficulty)
            else:
                exercise = self._generate_reasoning_question(concept, difficulty)
            
            if exercise:
                exercises.append(exercise)
        
        return exercises
    
    def _select_concepts_by_difficulty(self, target_difficulty: float) -> List[Dict]:
        """根据难度选择知识点"""
        all_concepts = []
        for grade_data in self.knowledge_graph.values():
            if isinstance(grade_data, dict) and "nodes" in grade_data:
                all_concepts.extend(grade_data["nodes"])
            elif isinstance(grade_data, list):
                all_concepts.extend(grade_data)
        
        if not all_concepts:
            # 返回演示数据
            return [
                {'id': 'SCI_003_001', 'type': 'scientific_concept', 'name': '水的三态变化', 'difficulty': 0.6},
                {'id': 'EXP_004_001', 'type': 'experiment_operation', 'name': '测量空气质量实验', 'difficulty': 0.7}
            ]
        
        # 按难度与目标难度差异排序
        sorted_concepts = sorted(
            all_concepts,
            key=lambda x: abs(x.get("difficulty", 0.5) - target_difficulty)
        )
        
        return sorted_concepts[:20]  # 返回最接近的20个
    
    def _generate_concept_question(self, concept: Dict, difficulty: float) -> Dict:
        """生成概念理解题目"""
        question_id = f"SCI_Q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{concept['id']}"
        
        # 根据难度生成不同复杂度的题目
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
    
    def evaluate_answer(self, student_answer: str, standard_answer: str) -> Dict:
        """评估学生答案"""
        # 简单实现：文本相似度评估
        similarity = self._calculate_similarity(student_answer, standard_answer)
        
        # 根据相似度打分
        score = similarity * 100
        
        # 生成反馈
        if similarity > 0.8:
            feedback = "回答准确，理解到位！"
            suggestion = "可以尝试解释相关现象或设计验证实验。"
        elif similarity > 0.5:
            feedback = "基本正确，但可以更精确。"
            suggestion = f"注意区分：{standard_answer}"
        else:
            feedback = "理解有偏差，需要进一步学习。"
            suggestion = f"建议复习知识点：{standard_answer}"
        
        return {
            "score": round(score, 1),
            "similarity": round(similarity, 3),
            "feedback": feedback,
            "suggestion": suggestion,
            "evaluation_time": datetime.now().isoformat()
        }
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度（简化版）"""
        if not text1 or not text2:
            return 0.0
        
        # 转换为小写并分词
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        # 计算Jaccard相似度
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def get_teaching_resources(self, topic: str) -> List[Dict]:
        """获取教学资源"""
        # 模拟返回资源
        resources = [
            {
                "type": "video",
                "title": f"{topic}教学视频",
                "url": f"https://example.com/videos/{topic}.mp4",
                "duration": "15:30",
                "suitable_for": ["教师", "学生"],
                "description": f"详细讲解{topic}的基本概念和实际应用"
            },
            {
                "type": "experiment_guide",
                "title": f"{topic}实验操作手册",
                "file_path": f"docs/experiments/{topic}.pdf",
                "pages": 10,
                "required_materials": ["基本实验器材", "测量工具"],
                "difficulty_level": "中等"
            },
            {
                "type": "assessment_rubric",
                "title": f"{topic}评估标准",
                "criteria": [
                    {"name": "概念理解", "max_score": 40},
                    {"name": "实验操作", "max_score": 30},
                    {"name": "科学推理", "max_score": 30}
                ]
            }
        ]
        
        return resources
    
    def configure(self, config: Dict) -> bool:
        """配置插件"""
        self.config.update(config)
        logger.info(f"科学插件配置更新: {config}")
        return True
    
    def get_plugin_info(self) -> Dict:
        """获取插件信息"""
        return {
            "plugin_id": "science_sujiao_v1.0.0",
            "subject_name": self.subject_name,
            "version": self.version,
            "supported_grades": ["三年级", "四年级", "五年级", "六年级"],
            "capabilities": [
                "科学概念学习",
                "实验模拟与操作指导",
                "科学推理能力评估",
                "教学资源推荐"
            ]
        }