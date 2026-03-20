"""
英语学科插件实现
继承SubjectPlugin基类，包装现有IRTWordAgent功能
"""

import json
import logging
import os
import random
from typing import Dict, List, Optional, Any

from src.plugin_framework.base_plugin import SubjectPlugin

# 导入现有英语单词学习Agent
import sys
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
try:
    from src.英语单词学习Agent.irt_word_agent import IRTWordAgent, WORD_LIBRARY
    has_irt_agent = True
except ImportError as e:
    logger = logging.getLogger(__name__)
    logger.warning(f"无法导入IRTWordAgent: {e}")
    has_irt_agent = False
    # 创建简化版WORD_LIBRARY备用
    WORD_LIBRARY = [
        {
            "word": "apple",
            "pos": "noun",
            "meaning": "苹果",
            "difficulty": 0.3,
            "examples": ["I eat an apple every day."]
        },
        {
            "word": "book",
            "pos": "noun",
            "meaning": "书",
            "difficulty": 0.2,
            "examples": ["I read a book."]
        },
        {
            "word": "cat",
            "pos": "noun",
            "meaning": "猫",
            "difficulty": 0.25,
            "examples": ["The cat is cute."]
        },
        {
            "word": "dog",
            "pos": "noun",
            "meaning": "狗",
            "difficulty": 0.25,
            "examples": ["The dog is running."]
        },
        {
            "word": "elephant",
            "pos": "noun",
            "meaning": "大象",
            "difficulty": 0.6,
            "examples": ["The elephant has a long trunk."]
        },
        {
            "word": "friend",
            "pos": "noun",
            "meaning": "朋友",
            "difficulty": 0.4,
            "examples": ["She is my best friend."]
        },
        {
            "word": "green",
            "pos": "adjective",
            "meaning": "绿色的",
            "difficulty": 0.35,
            "examples": ["The grass is green."]
        },
        {
            "word": "happy",
            "pos": "adjective",
            "meaning": "快乐的",
            "difficulty": 0.45,
            "examples": ["I am happy today."]
        },
        {
            "word": "ice",
            "pos": "noun",
            "meaning": "冰",
            "difficulty": 0.5,
            "examples": ["The ice is cold."]
        },
        {
            "word": "jump",
            "pos": "verb",
            "meaning": "跳",
            "difficulty": 0.55,
            "examples": ["I can jump high."]
        }
    ]

logger = logging.getLogger(__name__)


class EnglishPlugin(SubjectPlugin):
    """苏教版英语学科插件"""
    
    def __init__(self, plugin_id: str = "english_sujiao_v1.0.0", 
                 subject_name: str = "英语", 
                 version: str = "1.0.0"):
        """
        初始化英语插件
        
        Args:
            plugin_id: 插件唯一标识符
            subject_name: 学科名称
            version: 插件版本
        """
        super().__init__(plugin_id, subject_name, version)
        
        # 扩展配置
        self.config = {
            "irt_learning_enabled": True,
            "vocabulary_extraction_mode": "contextual",
            "bilingual_report_level": 2,
            "adaptive_question_count": 10
        }
        
        # 知识图谱数据
        self.knowledge_graph = {}
        
        # 单词库
        self.word_library = WORD_LIBRARY
        
        # IRT Agent实例
        self.irt_agent = None
        if has_irt_agent:
            try:
                self.irt_agent = IRTWordAgent(self.word_library)
                logger.info("IRTWordAgent实例创建成功")
            except Exception as e:
                logger.error(f"IRTWordAgent实例创建失败: {e}")
                self.irt_agent = None
        
        # 加载资源
        self._load_resources()
    
    def _load_resources(self):
        """加载插件资源文件"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            # 尝试加载知识图谱文件
            kg_path = os.path.join(current_dir, "knowledge_graph.json")
            if os.path.exists(kg_path):
                with open(kg_path, 'r', encoding='utf-8') as f:
                    self.knowledge_graph = json.load(f)
                logger.info(f"加载英语知识图谱: {kg_path}")
            else:
                logger.warning("英语知识图谱文件缺失，创建默认知识图谱")
                self._create_default_knowledge_graph()
            
            logger.info(f"英语插件v{self.version}资源加载完成")
            
        except Exception as e:
            logger.error(f"资源加载失败: {e}")
            self._create_default_knowledge_graph()
    
    def _create_default_knowledge_graph(self):
        """创建默认的苏教版英语知识图谱"""
        self.knowledge_graph = {
            "nodes": [
                # 三年级上册 - 基础单词
                {
                    "id": "ENG_3_1_001",
                    "name": "颜色类单词",
                    "standard_code": "苏教版英语三年级上册P8",
                    "subject": "英语",
                    "grade": "三年级",
                    "difficulty": 0.3,
                    "category": "基础词汇",
                    "prerequisites": [],
                    "related_skills": ["颜色识别", "颜色表达"],
                    "keywords": ["red", "blue", "yellow", "green", "black", "white"]
                },
                {
                    "id": "ENG_3_1_002",
                    "name": "动物类单词",
                    "standard_code": "苏教版英语三年级上册P15",
                    "subject": "英语",
                    "grade": "三年级",
                    "difficulty": 0.35,
                    "category": "基础词汇",
                    "prerequisites": [],
                    "related_skills": ["动物识别", "动物描述"],
                    "keywords": ["cat", "dog", "bird", "fish", "rabbit", "panda"]
                },
                # 三年级下册 - 日常用语
                {
                    "id": "ENG_3_2_001",
                    "name": "问候语",
                    "standard_code": "苏教版英语三年级下册P5",
                    "subject": "英语",
                    "grade": "三年级",
                    "difficulty": 0.25,
                    "category": "日常用语",
                    "prerequisites": [],
                    "related_skills": ["礼貌用语", "简单对话"],
                    "keywords": ["hello", "hi", "good morning", "good afternoon", "goodbye"]
                },
                {
                    "id": "ENG_3_2_002",
                    "name": "数字1-20",
                    "standard_code": "苏教版英语三年级下册P12",
                    "subject": "英语",
                    "grade": "三年级",
                    "difficulty": 0.4,
                    "category": "基础词汇",
                    "prerequisites": [],
                    "related_skills": ["数数", "数字表达"],
                    "keywords": ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
                },
                
                # 四年级上册 - 扩展词汇
                {
                    "id": "ENG_4_1_001",
                    "name": "家庭成员",
                    "standard_code": "苏教版英语四年级上册P8",
                    "subject": "英语",
                    "grade": "四年级",
                    "difficulty": 0.45,
                    "category": "扩展词汇",
                    "prerequisites": ["ENG_3_2_001"],
                    "related_skills": ["家庭介绍", "关系表达"],
                    "keywords": ["father", "mother", "brother", "sister", "grandfather", "grandmother"]
                },
                {
                    "id": "ENG_4_1_002",
                    "name": "学校物品",
                    "standard_code": "苏教版英语四年级上册P15",
                    "subject": "英语",
                    "grade": "四年级",
                    "difficulty": 0.5,
                    "category": "扩展词汇",
                    "prerequisites": ["ENG_3_2_002"],
                    "related_skills": ["物品描述", "学校生活"],
                    "keywords": ["book", "pen", "pencil", "ruler", "eraser", "bag"]
                },
                
                # 五年级上册 - 动词和时态
                {
                    "id": "ENG_5_1_001",
                    "name": "日常动作动词",
                    "standard_code": "苏教版英语五年级上册P10",
                    "subject": "英语",
                    "grade": "五年级",
                    "difficulty": 0.6,
                    "category": "语法词汇",
                    "prerequisites": ["ENG_4_1_001"],
                    "related_skills": ["动作描述", "日常活动"],
                    "keywords": ["run", "jump", "read", "write", "sing", "dance", "swim"]
                },
                {
                    "id": "ENG_5_1_002",
                    "name": "一般现在时",
                    "standard_code": "苏教版英语五年级上册P18",
                    "subject": "英语",
                    "grade": "五年级",
                    "difficulty": 0.65,
                    "category": "语法知识",
                    "prerequisites": ["ENG_5_1_001"],
                    "related_skills": ["时态运用", "句子构成"],
                    "keywords": ["do", "does", "am", "is", "are", "usually", "often"]
                },
                
                # 六年级上册 - 综合能力
                {
                    "id": "ENG_6_1_001",
                    "name": "比较级和最高级",
                    "standard_code": "苏教版英语六年级上册P12",
                    "subject": "英语",
                    "grade": "六年级",
                    "difficulty": 0.75,
                    "category": "语法知识",
                    "prerequisites": ["ENG_5_1_002"],
                    "related_skills": ["比较表达", "程度描述"],
                    "keywords": ["bigger", "biggest", "smaller", "smallest", "better", "best"]
                },
                {
                    "id": "ENG_6_1_002",
                    "name": "简单句复合句",
                    "standard_code": "苏教版英语六年级上册P22",
                    "subject": "英语",
                    "grade": "六年级",
                    "difficulty": 0.8,
                    "category": "句法知识",
                    "prerequisites": ["ENG_6_1_001"],
                    "related_skills": ["句子扩展", "逻辑连接"],
                    "keywords": ["and", "but", "or", "because", "so", "if"]
                }
            ],
            "edges": [
                # 基础词汇进阶关系
                {
                    "source_id": "ENG_3_1_001",
                    "target_id": "ENG_3_1_002",
                    "relation_type": "并列关系",
                    "weight": 0.5,
                    "description": "颜色和动物都是基础词汇类别"
                },
                {
                    "source_id": "ENG_3_2_001",
                    "target_id": "ENG_3_2_002",
                    "relation_type": "并列关系",
                    "weight": 0.5,
                    "description": "问候语和数字都是日常用语基础"
                },
                
                # 跨年级进阶关系
                {
                    "source_id": "ENG_3_2_001",
                    "target_id": "ENG_4_1_001",
                    "relation_type": "进阶关系",
                    "weight": 0.7,
                    "description": "从简单问候到家庭介绍的能力进阶"
                },
                {
                    "source_id": "ENG_4_1_001",
                    "target_id": "ENG_5_1_001",
                    "relation_type": "进阶关系",
                    "weight": 0.75,
                    "description": "从名词词汇到动词词汇的能力拓展"
                },
                {
                    "source_id": "ENG_5_1_001",
                    "target_id": "ENG_5_1_002",
                    "relation_type": "应用关系",
                    "weight": 0.8,
                    "description": "动词在时态中的运用"
                },
                {
                    "source_id": "ENG_5_1_002",
                    "target_id": "ENG_6_1_001",
                    "relation_type": "进阶关系",
                    "weight": 0.85,
                    "description": "从基本时态到比较级表达的语法深化"
                },
                {
                    "source_id": "ENG_6_1_001",
                    "target_id": "ENG_6_1_002",
                    "relation_type": "进阶关系",
                    "weight": 0.9,
                    "description": "从词汇比较到句子结构的综合能力提升"
                },
                
                # 跨领域联系
                {
                    "source_id": "ENG_3_2_002",
                    "target_id": "ENG_4_1_002",
                    "relation_type": "应用关系",
                    "weight": 0.6,
                    "description": "数字在学校物品数量描述中的应用"
                }
            ]
        }
    
    def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict:
        """
        获取英语知识图谱
        
        Args:
            grade: 年级（可选），如"三年级"、"四年级"等
            
        Returns:
            知识图谱数据
        """
        if grade:
            # 筛选指定年级的节点和相关的边
            grade_nodes = [node for node in self.knowledge_graph["nodes"] if node["grade"] == grade]
            node_ids = {node["id"] for node in grade_nodes}
            
            # 筛选包含这些节点的边
            grade_edges = []
            for edge in self.knowledge_graph["edges"]:
                if edge["source_id"] in node_ids or edge["target_id"] in node_ids:
                    grade_edges.append(edge)
            
            return {
                "nodes": grade_nodes,
                "edges": grade_edges,
                "grade_summary": {
                    "total_nodes": len(grade_nodes),
                    "total_edges": len(grade_edges),
                    "grade": grade
                }
            }
        
        # 返回所有知识图谱
        return self.knowledge_graph
    
    def extract_vocabulary(self, article_title: str) -> Dict:
        """
        从文章标题中提取相关词汇
        
        特别注意：统一API接口，确保返回标准格式（包含words字段的字典列表）
        
        Args:
            article_title: 文章标题
            
        Returns:
            包含'words'键的字典，值为相关词汇列表
        """
        # 如果有IRT Agent，使用其方法
        if self.irt_agent and hasattr(self.irt_agent, 'extract_vocabulary'):
            try:
                result = self.irt_agent.extract_vocabulary(article_title)
                # 确保返回格式正确
                if isinstance(result, dict) and "words" in result:
                    return result
                else:
                    logger.warning("IRTWordAgent.extract_vocabulary返回格式不符合预期，进行转换")
            except Exception as e:
                logger.error(f"调用IRTWordAgent.extract_vocabulary失败: {e}")
        
        # 备用实现：基于文章标题提取相关词汇
        relevant_words = []
        
        # 简单的关键词匹配
        article_lower = article_title.lower()
        for word_info in self.word_library:
            word = word_info["word"].lower()
            meaning = word_info["meaning"].lower()
            
            # 检查文章标题是否包含单词或释义
            if word in article_lower or any(keyword in article_lower for keyword in meaning.split()):
                relevant_words.append(word_info)
        
        # 如果没有找到相关词汇，返回一些基础单词
        if not relevant_words:
            relevant_words = self.word_library[:5]
        
        # 确保返回标准格式
        return {"words": relevant_words}
    
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        """
        生成英语练习题
        
        Args:
            difficulty: 难度系数（0.0-1.0）
            count: 题目数量
            
        Returns:
            练习题列表
        """
        exercises = []
        
        # 根据难度确定题目类型分布
        if difficulty < 0.3:
            # 初级：基础单词和简单句子
            exercise_types = ["单词拼写", "图片选词", "简单翻译", "填空"]
            grade_level = "三年级"
        elif difficulty < 0.6:
            # 中级：语法和阅读理解
            exercise_types = ["语法选择", "阅读理解", "句子重组", "短文填空"]
            grade_level = "四五年级"
        else:
            # 高级：写作和综合运用
            exercise_types = ["作文写作", "情景对话", "听力理解", "综合测试"]
            grade_level = "六年级"
        
        for i in range(count):
            # 随机选择题目类型
            exercise_type = random.choice(exercise_types)
            
            # 生成不同难度的题目
            if difficulty < 0.3:
                # 简单题目
                if exercise_type == "单词拼写":
                    word_info = random.choice(self.word_library[:10])
                    question = f"根据中文意思写出英文单词：{word_info['meaning']}"
                    answer = word_info["word"]
                elif exercise_type == "图片选词":
                    options = ["cat", "dog", "bird", "fish"]
                    correct = random.choice(options)
                    question = f"选择与'猫'对应的英文单词："
                    answer = "cat"
                elif exercise_type == "简单翻译":
                    sentence = "I am a student."
                    question = f"翻译句子：{sentence}"
                    answer = "我是一个学生。"
                else:  # 填空
                    sentence = "I ___ a book."
                    question = f"填空：{sentence}"
                    answer = "read"
            
            elif difficulty < 0.6:
                # 中等题目
                if exercise_type == "语法选择":
                    question = "选择正确的句子："
                    options = [
                        "He go to school every day.",
                        "He goes to school every day.",
                        "He is go to school every day."
                    ]
                    answer = "He goes to school every day."
                elif exercise_type == "阅读理解":
                    passage = "Tom is a boy. He is ten years old. He likes playing football. He has a dog named Max."
                    question = f"阅读短文回答问题：\n\n{passage}\n\n问题：How old is Tom?"
                    answer = "Ten years old."
                elif exercise_type == "句子重组":
                    words = ["I", "to", "school", "go", "every", "day"]
                    question = f"将单词组成正确的句子：{', '.join(words)}"
                    answer = "I go to school every day."
                else:  # 短文填空
                    passage = "My name __ Tom. I __ 10 years old. I like __ football."
                    question = f"填空：{passage}"
                    answer = "is, am, playing"
            
            else:
                # 困难题目
                if exercise_type == "作文写作":
                    topic = "My Family"
                    question = f"写一篇关于'{topic}'的英语作文（至少50词）"
                    answer = "示例：My family has four people. My father is a teacher. My mother is a doctor. I have a younger brother. We love each other."
                elif exercise_type == "情景对话":
                    scenario = "在图书馆借书"
                    question = f"根据情景编写对话：{scenario}"
                    answer = "A: Can I borrow this book? B: Yes, here is your library card. A: Thank you. B: You're welcome."
                elif exercise_type == "听力理解":
                    question = "听力理解题：听一段关于学校生活的短文，回答相关问题。"
                    answer = "答案因听力内容而异。"
                else:  # 综合测试
                    question = "综合测试包含语法、阅读、写作等多个部分，全面评估英语能力。"
                    answer = "综合测试的答案需根据具体题目确定。"
            
            exercise = {
                "id": f"ENG_EX_{i+1:03d}",
                "type": exercise_type,
                "grade_level": grade_level,
                "difficulty": difficulty,
                "question": question,
                "answer": answer,
                "hints": [f"注意英语语法规则", f"联系上下文理解", f"检查单词拼写"]
            }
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
        # 英语答案评估，考虑拼写、语法等
        student_clean = student_answer.strip().lower()
        standard_clean = standard_answer.strip().lower()
        
        # 简单字符串匹配
        if student_clean == standard_clean:
            is_correct = True
            score = 1.0
        else:
            # 部分匹配评估
            # 对于英语，可能需要更复杂的评估（如语法分析、同义词等）
            # 这里简化处理：计算单词级别的相似度
            import re
            student_words = set(re.findall(r'[a-zA-Z]+', student_clean))
            standard_words = set(re.findall(r'[a-zA-Z]+', standard_clean))
            
            if not student_words:
                is_correct = False
                score = 0.0
            else:
                common_words = student_words.intersection(standard_words)
                match_ratio = len(common_words) / max(len(standard_words), 1)
                
                is_correct = match_ratio > 0.6
                score = match_ratio
        
        # 提供反馈
        if score >= 0.9:
            feedback = "Excellent! Your answer is perfect."
            suggestion = "Keep up the good work!"
        elif score >= 0.7:
            feedback = "Good job! Your answer is mostly correct."
            suggestion = "Pay attention to minor details."
        elif score >= 0.5:
            feedback = "Not bad, but needs improvement."
            suggestion = "Review grammar rules and vocabulary."
        else:
            feedback = "There's room for improvement."
            suggestion = "Practice more with basic exercises."
        
        return {
            "is_correct": is_correct,
            "score": score,
            "feedback": feedback,
            "suggestion": suggestion,
            "student_answer": student_answer,
            "standard_answer": standard_answer
        }
    
    def get_subject_name(self) -> str:
        """
        获取学科名称
        
        Returns:
            学科名称字符串
        """
        return "英语"
    
    def get_supported_grades(self) -> List[str]:
        """
        获取支持的年级列表
        
        Returns:
            支持的年级字符串列表
        """
        return ["三年级", "四年级", "五年级", "六年级"]
    def generate_word_learning_plan(self, student_level: float) -> Dict:
        """
        基于IRT能力值生成个性化单词学习计划
        
        Args:
            student_level: 学生当前IRT能力值（0-1）
            
        Returns:
            单词学习计划字典，包含推荐单词、学习路径、预期目标等
        """
        # 如果有IRT Agent，使用其功能
        if self.irt_agent:
            try:
                # 获取推荐单词
                recommended_words = self.irt_agent.get_recommended_words(count=10)
                
                # 基于能力值确定学习阶段
                if student_level < 0.3:
                    stage = "初级"
                    focus = "基础词汇记忆"
                    daily_target = "5个新单词"
                elif student_level < 0.6:
                    stage = "中级"
                    focus = "词汇应用与语法"
                    daily_target = "8个新单词+复习"
                else:
                    stage = "高级"
                    focus = "综合运用与扩展"
                    daily_target = "10个新单词+情景练习"
                
                # 构建学习路径
                learning_path = []
                for i, word in enumerate(recommended_words):
                    learning_path.append({
                        "step": i + 1,
                        "word": word["word"],
                        "meaning": word["meaning"],
                        "pos": word["pos"],
                        "difficulty": word["difficulty"],
                        "practice_type": "记忆+应用" if i % 2 == 0 else "测试+巩固"
                    })
                
                return {
                    "student_level": student_level,
                    "learning_stage": stage,
                    "focus_area": focus,
                    "daily_target": daily_target,
                    "total_words": len(recommended_words),
                    "duration_weeks": 4,
                    "learning_path": learning_path,
                    "assessment_schedule": [
                        {"week": 1, "type": "基础测试"},
                        {"week": 2, "type": "应用测试"},
                        {"week": 3, "type": "综合测试"},
                        {"week": 4, "type": "期末评估"}
                    ]
                }
            except Exception as e:
                logger.error(f"生成单词学习计划时出错: {e}")
        
        # 备用实现
        return {
            "student_level": student_level,
            "learning_stage": "基础",
            "focus_area": "单词记忆",
            "daily_target": "5个新单词",
            "total_words": 20,
            "duration_weeks": 4,
            "learning_path": [
                {
                    "step": 1,
                    "word": "apple",
                    "meaning": "苹果",
                    "pos": "noun",
                    "difficulty": 0.3,
                    "practice_type": "记忆"
                },
                {
                    "step": 2,
                    "word": "book",
                    "meaning": "书",
                    "pos": "noun",
                    "difficulty": 0.2,
                    "practice_type": "应用"
                }
            ],
            "assessment_schedule": [
                {"week": 1, "type": "周测试"},
                {"week": 4, "type": "月评估"}
            ]
        }
    
    def evaluate_word_mastery(self, word_list: List[str]) -> Dict:
        """
        评估学生对指定单词列表的掌握程度
        
        Args:
            word_list: 单词列表
            
        Returns:
            掌握程度评估报告，包含每个单词的掌握度和综合建议
        """
        # 如果有IRT Agent，使用学习历史进行评估
        mastery_results = []
        total_words = len(word_list)
        
        if self.irt_agent and hasattr(self.irt_agent, 'learning_history'):
            # 从学习历史中提取相关记录
            for word in word_list:
                # 查找该单词的学习记录
                word_records = [
                    record for record in self.irt_agent.learning_history 
                    if record.get("word") == word
                ]
                
                if word_records:
                    # 计算正确率
                    correct_count = sum(1 for r in word_records if r.get("is_correct", False))
                    total_attempts = len(word_records)
                    accuracy = correct_count / total_attempts if total_attempts > 0 else 0
                    
                    # 最近一次是否正确
                    recent_correct = word_records[-1].get("is_correct", False) if word_records else False
                    
                    # 确定掌握等级
                    if accuracy >= 0.8:
                        mastery_level = "精通"
                        suggestion = "可以进入下一阶段学习"
                    elif accuracy >= 0.6:
                        mastery_level = "掌握"
                        suggestion = "需要定期复习巩固"
                    elif accuracy >= 0.4:
                        mastery_level = "熟悉"
                        suggestion = "建议增加练习次数"
                    else:
                        mastery_level = "初学"
                        suggestion = "需要重点学习和记忆"
                else:
                    # 没有学习记录
                    accuracy = 0
                    recent_correct = False
                    mastery_level = "未学习"
                    suggestion = "建议开始学习这个单词"
                
                mastery_results.append({
                    "word": word,
                    "accuracy": round(accuracy, 3),
                    "recent_correct": recent_correct,
                    "mastery_level": mastery_level,
                    "suggestion": suggestion
                })
        else:
            # 备用实现：基于单词难度随机生成掌握度
            for word in word_list:
                # 查找单词信息
                word_info = None
                for w in self.word_library:
                    if w.get("word") == word:
                        word_info = w
                        break
                
                if word_info:
                    difficulty = word_info.get("difficulty", 0.5)
                    # 模拟掌握度（与难度负相关）
                    simulated_accuracy = max(0.1, min(0.9, 0.8 - difficulty * 0.5 + random.uniform(-0.2, 0.2)))
                    
                    if simulated_accuracy >= 0.7:
                        mastery_level = "掌握"
                    elif simulated_accuracy >= 0.5:
                        mastery_level = "熟悉"
                    else:
                        mastery_level = "初学"
                else:
                    simulated_accuracy = random.uniform(0.3, 0.7)
                    mastery_level = "熟悉"
                
                mastery_results.append({
                    "word": word,
                    "accuracy": round(simulated_accuracy, 3),
                    "recent_correct": random.choice([True, False]),
                    "mastery_level": mastery_level,
                    "suggestion": f"建议通过练习提高掌握度"
                })
        
        # 计算综合掌握度
        if mastery_results:
            avg_accuracy = sum(r["accuracy"] for r in mastery_results) / len(mastery_results)
            
            if avg_accuracy >= 0.8:
                overall_level = "优秀"
                overall_suggestion = "单词掌握程度很好，可以挑战更高级内容"
            elif avg_accuracy >= 0.6:
                overall_level = "良好"
                overall_suggestion = "单词掌握程度良好，建议继续巩固"
            elif avg_accuracy >= 0.4:
                overall_level = "一般"
                overall_suggestion = "需要加强学习和练习"
            else:
                overall_level = "待提高"
                overall_suggestion = "建议制定系统的学习计划"
        else:
            avg_accuracy = 0
            overall_level = "无数据"
            overall_suggestion = "请开始学习并积累数据"
        
        return {
            "word_count": total_words,
            "average_accuracy": round(avg_accuracy, 3),
            "overall_mastery_level": overall_level,
            "overall_suggestion": overall_suggestion,
            "detailed_results": mastery_results
        }
    def get_next_question(self) -> Dict:
        """
        获取下一个要学习的单词（API规范统一方法）
        
        Returns:
            单词信息字典
        """
        # 如果有IRT Agent，使用其方法
        if self.irt_agent and hasattr(self.irt_agent, 'get_next_question'):
            try:
                return self.irt_agent.get_next_question()
            except Exception as e:
                logger.error(f"调用IRTWordAgent.get_next_question失败: {e}")
        
        # 备用实现：从单词库中选择一个单词
        if self.word_library:
            word = random.choice(self.word_library)
            return {
                "word_id": f"word_{word['word']}",
                "word": word["word"],
                "meaning": word["meaning"],
                "pos": word.get("pos", "noun"),
                "difficulty": word.get("difficulty", 0.5),
                "example": word.get("example", "")
            }
        
        # 返回默认值
        return {
            "word_id": "word_default",
            "word": "hello",
            "meaning": "你好",
            "pos": "noun",
            "difficulty": 0.3,
            "example": "Hello, how are you?"
        }
    
    def submit_answer(self, word_id: str, correct: bool) -> float:
        """
        提交答案并更新IRT能力值（API规范统一方法）
        
        Args:
            word_id: 单词ID
            correct: 是否正确
            
        Returns:
            得分（0.0-1.0）
        """
        # 如果有IRT Agent，使用其方法
        if self.irt_agent and hasattr(self.irt_agent, 'submit_answer'):
            try:
                return self.irt_agent.submit_answer(word_id, correct)
            except Exception as e:
                logger.error(f"调用IRTWordAgent.submit_answer失败: {e}")
        
        # 备用实现：模拟得分
        score = 1.0 if correct else 0.0
        logger.info(f"单词 {word_id} 答案提交: {'正确' if correct else '错误'}，得分: {score}")
        return score
    
    def get_diagnostic_report(self) -> Dict:
        """
        获取诊断报告（API规范统一方法）
        
        Returns:
            诊断报告字典
        """
        # 如果有IRT Agent，使用其方法
        if self.irt_agent and hasattr(self.irt_agent, 'get_diagnostic_report'):
            try:
                return self.irt_agent.get_diagnostic_report()
            except Exception as e:
                logger.error(f"调用IRTWordAgent.get_diagnostic_report失败: {e}")
        
        # 备用实现：生成简单诊断报告
        if not self.word_library:
            return {
                "student_id": "unknown",
                "total_words": 0,
                "total_questions": 0,
                "correct_rate": 0.0,
                "ability_level": 0.0,
                "weak_words": [],
                "improvement_suggestions": ["开始学习单词"],
                "report_timestamp": time.time()
            }
        
        # 模拟一些数据
        total_words = len(self.word_library)
        total_questions = min(100, total_words * 5)
        correct_rate = random.uniform(0.3, 0.8)
        ability_level = correct_rate
        
        # 模拟薄弱单词
        weak_words = []
        if total_words > 5:
            sample_words = random.sample(self.word_library, min(3, total_words))
            for word_info in sample_words:
                weak_words.append({
                    "word": word_info["word"],
                    "meaning": word_info["meaning"],
                    "accuracy": random.uniform(0.1, 0.4),
                    "suggestion": "需要加强记忆和练习"
                })
        
        # 生成改进建议
        if ability_level < 0.4:
            suggestions = ["从基础单词开始学习", "每天坚持学习10个单词", "多做练习题"]
        elif ability_level < 0.7:
            suggestions = ["巩固已学单词", "尝试更高难度的单词", "练习造句"]
        else:
            suggestions = ["挑战综合运用", "练习英文写作", "尝试英语对话"]
        
        return {
            "student_id": "unknown",
            "total_words": total_words,
            "total_questions": total_questions,
            "correct_rate": round(correct_rate, 3),
            "ability_level": round(ability_level, 3),
            "weak_words": weak_words,
            "improvement_suggestions": suggestions,
            "report_timestamp": time.time()
        }
