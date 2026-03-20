"""
数学学科插件实现
继承SubjectPlugin基类，实现完整的数学学科功能
"""

import json
import logging
import os
import random
from typing import Dict, List, Optional, Any

from src.plugin_framework.base_plugin import SubjectPlugin

logger = logging.getLogger(__name__)


class MathPlugin(SubjectPlugin):
    """苏教版数学学科插件"""

    def __init__(self, plugin_id: str = "math_sujiao_v1.0.0", 
                    subject_name: str = "数学", 
                    version: str = "1.0.0"):
        """
        初始化数学插件

        Args:
            plugin_id: 插件唯一标识符
            subject_name: 学科名称
            version: 插件版本
        """
        super().__init__(plugin_id, subject_name, version)

        # 扩展配置
        self.config = {
            "error_diagnosis_enabled": True,
            "knowledge_graph_depth": 3,
            "variant_generation_mode": "adaptive",
            "ocr_language": "chi_sim+eng"
        }

        # 知识图谱数据
        self.knowledge_graph = {}

        # 加载资源
        self._load_resources()

    def _load_resources(self):
        """加载插件资源文件"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))

            # 尝试加载知识图谱文件，如果不存在则创建默认
            kg_path = os.path.join(current_dir, "knowledge_graph.json")
            if os.path.exists(kg_path):
                with open(kg_path, 'r', encoding='utf-8') as f:
                    self.knowledge_graph = json.load(f)
                logger.info(f"加载数学知识图谱: {kg_path}")
            else:
                logger.warning("数学知识图谱文件缺失，创建默认知识图谱")
                self._create_default_knowledge_graph()

            logger.info(f"数学插件v{self.version}资源加载完成")

        except Exception as e:
            logger.error(f"资源加载失败: {e}")
            self._create_default_knowledge_graph()

    def _create_default_knowledge_graph(self):
        """创建默认的苏教版数学知识图谱"""
        self.knowledge_graph = {
            "nodes": [
                # 三年级上册
                {
                    "id": "MATH_3_1_001",
                    "name": "万以内的数的认识",
                    "standard_code": "苏教版数学三年级上册P5",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.4,
                    "category": "数与代数",
                    "prerequisites": [],
                    "related_skills": ["数的读写", "数的大小比较"]
                },
                {
                    "id": "MATH_3_1_002",
                    "name": "加法",
                    "standard_code": "苏教版数学三年级上册P25",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.3,
                    "category": "数与代数",
                    "prerequisites": ["MATH_2_1_001"],  # 二年级加减法基础
                    "related_skills": ["进位加法", "连加"]
                },
                {
                    "id": "MATH_3_1_003",
                    "name": "减法",
                    "standard_code": "苏教版数学三年级上册P35",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.35,
                    "category": "数与代数",
                    "prerequisites": ["MATH_3_1_002"],
                    "related_skills": ["退位减法", "连减"]
                },
                {
                    "id": "MATH_3_1_004",
                    "name": "乘法",
                    "standard_code": "苏教版数学三年级上册P45",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.6,
                    "category": "数与代数",
                    "prerequisites": ["MATH_3_1_002"],
                    "related_skills": ["乘法口诀", "连乘"]
                },
                {
                    "id": "MATH_3_1_005",
                    "name": "除法",
                    "standard_code": "苏教版数学三年级上册P55",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.65,
                    "category": "数与代数",
                    "prerequisites": ["MATH_3_1_004"],
                    "related_skills": ["平均分", "除法运算"]
                },

                # 三年级下册
                {
                    "id": "MATH_3_2_001",
                    "name": "长方形周长",
                    "standard_code": "苏教版数学三年级下册P45",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.7,
                    "category": "图形与几何",
                    "prerequisites": ["MATH_3_1_002", "MATH_3_1_004"],
                    "related_skills": ["长方形面积", "正方形周长"]
                },
                {
                    "id": "MATH_3_2_002",
                    "name": "正方形周长",
                    "standard_code": "苏教版数学三年级下册P48",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.65,
                    "category": "图形与几何",
                    "prerequisites": ["MATH_3_2_001"],
                    "related_skills": ["正方形面积", "长方形周长"]
                },
                {
                    "id": "MATH_3_2_003",
                    "name": "长方形面积",
                    "standard_code": "苏教版数学三年级下册P55",
                    "subject": "数学",
                    "grade": "三年级",
                    "difficulty": 0.75,
                    "category": "图形与几何",
                    "prerequisites": ["MATH_3_2_001"],
                    "related_skills": ["面积单位", "正方形面积"]
                },

                # 四年级上册
                {
                    "id": "MATH_4_1_001",
                    "name": "大数的认识",
                    "standard_code": "苏教版数学四年级上册P5",
                    "subject": "数学",
                    "grade": "四年级",
                    "difficulty": 0.5,
                    "category": "数与代数",
                    "prerequisites": ["MATH_3_1_001"],
                    "related_skills": ["亿以内数的读写", "数位顺序表"]
                },
                {
                    "id": "MATH_4_1_002",
                    "name": "三位数乘两位数",
                    "standard_code": "苏教版数学四年级上册P25",
                    "subject": "数学",
                    "grade": "四年级",
                    "difficulty": 0.6,
                    "category": "数与代数",
                    "prerequisites": ["MATH_3_1_004"],
                    "related_skills": ["乘法运算律", "估算"]
                },

                # 五年级上册
                {
                    "id": "MATH_5_1_001",
                    "name": "小数乘法",
                    "standard_code": "苏教版数学五年级上册P15",
                    "subject": "数学",
                    "grade": "五年级",
                    "difficulty": 0.7,
                    "category": "数与代数",
                    "prerequisites": ["MATH_4_1_002"],
                    "related_skills": ["小数点的处理", "乘法估算"]
                },
                {
                    "id": "MATH_5_1_002",
                    "name": "小数除法",
                    "standard_code": "苏教版数学五年级上册P35",
                    "subject": "数学",
                    "grade": "五年级",
                    "difficulty": 0.75,
                    "category": "数与代数",
                    "prerequisites": ["MATH_5_1_001"],
                    "related_skills": ["循环小数", "近似值"]
                },

                # 六年级上册
                {
                    "id": "MATH_6_1_001",
                    "name": "分数乘法",
                    "standard_code": "苏教版数学六年级上册P15",
                    "subject": "数学",
                    "grade": "六年级",
                    "difficulty": 0.8,
                    "category": "数与代数",
                    "prerequisites": ["MATH_5_1_002"],
                    "related_skills": ["约分", "简便运算"]
                },
                {
                    "id": "MATH_6_1_002",
                    "name": "分数除法",
                    "standard_code": "苏教版数学六年级上册P35",
                    "subject": "数学",
                    "grade": "六年级",
                    "difficulty": 0.85,
                    "category": "数与代数",
                    "prerequisites": ["MATH_6_1_001"],
                    "related_skills": ["倒数", "方程"]
                }
            ],
            "edges": [
                # 三年级内部关系
                {
                    "source_id": "MATH_3_1_002",
                    "target_id": "MATH_3_1_004",
                    "relation_type": "前置知识点",
                    "weight": 0.8,
                    "description": "掌握加法是学习乘法的基础"
                },
                {
                    "source_id": "MATH_3_1_004",
                    "target_id": "MATH_3_1_005",
                    "relation_type": "前置知识点",
                    "weight": 0.85,
                    "description": "理解乘法有助于学习除法"
                },
                {
                    "source_id": "MATH_3_1_002",
                    "target_id": "MATH_3_2_001",
                    "relation_type": "应用场景",
                    "weight": 0.7,
                    "description": "长方形周长计算需要加法运算"
                },
                {
                    "source_id": "MATH_3_1_004",
                    "target_id": "MATH_3_2_001",
                    "relation_type": "应用场景",
                    "weight": 0.9,
                    "description": "长方形周长公式包含乘法运算"
                },
                {
                    "source_id": "MATH_3_2_001",
                    "target_id": "MATH_3_2_002",
                    "relation_type": "相似概念",
                    "weight": 0.85,
                    "description": "理解长方形周长有助于学习正方形周长"
                },
                {
                    "source_id": "MATH_3_2_001",
                    "target_id": "MATH_3_2_003",
                    "relation_type": "进阶关系",
                    "weight": 0.75,
                    "description": "周长概念是面积学习的基础"
                },

                # 跨年级关系
                {
                    "source_id": "MATH_3_1_001",
                    "target_id": "MATH_4_1_001",
                    "relation_type": "进阶关系",
                    "weight": 0.8,
                    "description": "万以内数的认识是大数认识的基础"
                },
                {
                    "source_id": "MATH_3_1_004",
                    "target_id": "MATH_4_1_002",
                    "relation_type": "进阶关系",
                    "weight": 0.85,
                    "description": "简单乘法到复杂乘法的进阶"
                },
                {
                    "source_id": "MATH_4_1_002",
                    "target_id": "MATH_5_1_001",
                    "relation_type": "进阶关系",
                    "weight": 0.75,
                    "description": "整数乘法到小数乘法的过渡"
                },
                {
                    "source_id": "MATH_5_1_001",
                    "target_id": "MATH_5_1_002",
                    "relation_type": "前置知识点",
                    "weight": 0.9,
                    "description": "小数乘法是小数除法的基础"
                },
                {
                    "source_id": "MATH_5_1_002",
                    "target_id": "MATH_6_1_001",
                    "relation_type": "进阶关系",
                    "weight": 0.8,
                    "description": "小数运算到分数运算的过渡"
                }
            ]
        }

    def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict:
        """
        获取数学知识图谱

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

    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        """
        生成数学练习题

        Args:
            difficulty: 难度系数（0.0-1.0）
            count: 题目数量

        Returns:
            练习题列表
        """
        exercises = []

        # 根据难度确定题目类型分布
        if difficulty < 0.3:
            # 初级：基础计算题
            exercise_types = ["加法", "减法", "乘法口诀", "简单除法"]
            grade_level = "三年级"
        elif difficulty < 0.6:
            # 中级：复杂计算和应用题
            exercise_types = ["三位数乘两位数", "小数加减", "分数基础", "简单几何"]
            grade_level = "四五年级"
        else:
            # 高级：综合应用题
            exercise_types = ["分数乘除", "方程", "复杂几何", "统计图表"]
            grade_level = "六年级"

        for i in range(count):
            # 随机选择题目类型
            exercise_type = random.choice(exercise_types)

            # 生成不同难度的题目
            if difficulty < 0.3:
                # 简单题目
                if exercise_type == "加法":
                    a = random.randint(10, 99)
                    b = random.randint(10, 99)
                    question = f"{a} + {b} = ?"
                    answer = str(a + b)
                elif exercise_type == "减法":
                    a = random.randint(50, 99)
                    b = random.randint(10, 49)
                    question = f"{a} - {b} = ?"
                    answer = str(a - b)
                elif exercise_type == "乘法口诀":
                    a = random.randint(1, 9)
                    b = random.randint(1, 9)
                    question = f"{a} × {b} = ?"
                    answer = str(a * b)
                else:  # 简单除法
                    a = random.randint(1, 9)
                    b = random.randint(1, 9)
                    product = a * b
                    question = f"{product} ÷ {a} = ?"
                    answer = str(b)

            elif difficulty < 0.6:
                # 中等题目
                if exercise_type == "三位数乘两位数":
                    a = random.randint(100, 999)
                    b = random.randint(10, 99)
                    question = f"{a} × {b} = ?"
                    answer = str(a * b)
                elif exercise_type == "小数加减":
                    a = round(random.uniform(1, 10), 1)
                    b = round(random.uniform(0.1, 5), 1)
                    question = f"{a} + {b} = ?"
                    answer = str(round(a + b, 1))
                elif exercise_type == "分数基础":
                    numerator = random.randint(1, 5)
                    denominator = random.randint(2, 8)
                    question = f"把 {numerator}/{denominator} 化为最简分数"
                    # 简化分数
                    from math import gcd
                    divisor = gcd(numerator, denominator)
                    answer = f"{numerator//divisor}/{denominator//divisor}"
                else:  # 简单几何
                    shape = random.choice(["长方形", "正方形"])
                    if shape == "长方形":
                        length = random.randint(5, 15)
                        width = random.randint(3, 10)
                        question = f"一个长方形长{length}厘米，宽{width}厘米，求它的周长"
                        answer = str(2 * (length + width))
                    else:  # 正方形
                        side = random.randint(4, 12)
                        question = f"一个正方形边长{side}厘米，求它的周长"
                        answer = str(4 * side)

            else:
                # 困难题目
                if exercise_type == "分数乘除":
                    a_num = random.randint(1, 4)
                    a_den = random.randint(2, 6)
                    b_num = random.randint(1, 3)
                    b_den = random.randint(2, 5)
                    question = f"计算: ({a_num}/{a_den}) × ({b_num}/{b_den})"
                    answer = f"{a_num * b_num}/{a_den * b_den}"
                elif exercise_type == "方程":
                    a = random.randint(2, 5)
                    b = random.randint(5, 15)
                    question = f"解方程: {a}x + 3 = {b}"
                    answer = str((b - 3) / a)
                elif exercise_type == "复杂几何":
                    shape = random.choice(["长方体", "圆柱"])
                    if shape == "长方体":
                        l = random.randint(5, 10)
                        w = random.randint(3, 7)
                        h = random.randint(2, 5)
                        question = f"一个长方体长{l}cm，宽{w}cm，高{h}cm，求它的体积"
                        answer = str(l * w * h)
                    else:  # 圆柱
                        r = random.randint(2, 5)
                        h = random.randint(4, 10)
                        question = f"一个圆柱底面半径{r}cm，高{h}cm，求它的体积（π取3.14）"
                        answer = str(round(3.14 * r * r * h, 2))
                else:  # 统计图表
                    question = "某班学生数学成绩如下：85, 90, 78, 92, 88, 95, 80。求平均分（保留一位小数）"
                    scores = [85, 90, 78, 92, 88, 95, 80]
                    answer = str(round(sum(scores) / len(scores), 1))

            exercise = {
                "id": f"MATH_EX_{i+1:03d}",
                "type": exercise_type,
                "grade_level": grade_level,
                "difficulty": difficulty,
                "question": question,
                "answer": answer,
                "hints": [f"仔细阅读题目要求", f"检查计算步骤是否正确"]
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
        # 简单评估：直接比较字符串是否相等（忽略空格和大小写）
        student_clean = student_answer.strip().lower()
        standard_clean = standard_answer.strip().lower()

        is_correct = student_clean == standard_clean

        # 计算得分
        score = 1.0 if is_correct else 0.0

        # 提供反馈
        if is_correct:
            feedback = "回答正确！"
            suggestion = "继续保持，可以挑战更高难度的题目。"
        else:
            feedback = f"回答错误。正确答案是：{standard_answer}"
            suggestion = "建议复习相关知识点，注意计算细节。"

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
        return "数学"

    def get_supported_grades(self) -> List[str]:
        """
        获取支持的年级列表

        Returns:
            支持的年级字符串列表
        """
        return ["三年级", "四年级", "五年级", "六年级"]

    def generate_exercise(self, topic: str, difficulty: float) -> Dict:
        """
        基于主题和难度生成单个数学练习题

        Args:
            topic: 主题（如"加法"、"长方形周长"等）
            difficulty: 难度系数（0.0-1.0）

        Returns:
            练习题字典
        """
        # 重用现有的generate_exercises逻辑，但只返回一个题目
        exercises = self.generate_exercises(difficulty, count=1)

        if exercises:
            exercise = exercises[0]
            # 更新主题信息
            exercise["topic"] = topic
            exercise["type"] = topic

            # 为简单起见，我们调整题目文本以匹配主题
            if topic == "加法":
                a = random.randint(10, 99)
                b = random.randint(10, 99)
                exercise["question"] = f"{a} + {b} = ?"
                exercise["answer"] = str(a + b)
            elif topic == "减法":
                a = random.randint(50, 99)
                b = random.randint(10, 49)
                exercise["question"] = f"{a} - {b} = ?"
                exercise["answer"] = str(a - b)
            elif topic == "乘法":
                a = random.randint(2, 9)
                b = random.randint(2, 9)
                exercise["question"] = f"{a} × {b} = ?"
                exercise["answer"] = str(a * b)
            elif topic == "除法":
                divisor = random.randint(2, 6)
                quotient = random.randint(3, 9)
                dividend = divisor * quotient
                exercise["question"] = f"{dividend} ÷ {divisor} = ?"
                exercise["answer"] = str(quotient)
            elif topic == "长方形周长":
                length = random.randint(5, 20)
                width = random.randint(3, 15)
                exercise["question"] = f"一个长方形长{length}厘米，宽{width}厘米，求它的周长"
                exercise["answer"] = str(2 * (length + width))
            elif topic == "长方形面积":
                length = random.randint(5, 20)
                width = random.randint(3, 15)
                exercise["question"] = f"一个长方形长{length}厘米，宽{width}厘米，求它的面积"
                exercise["answer"] = str(length * width)

            return exercise

        # 默认返回
        return {
            "id": f"MATH_EX_{topic}_{int(difficulty*10):02d}",
            "topic": topic,
            "difficulty": difficulty,
            "question": f"关于{topic}的练习题",
            "answer": "答案",
            "hints": ["仔细阅读题目", "检查计算过程"],
            "knowledge_points": []
        }

    def analyze_mistake(self, question_data: Dict, student_answer: str) -> Dict:
        """
        分析数学错题并溯源知识点

        Args:
            question_data: 题目数据，包含题目信息、标准答案等
            student_answer: 学生答案

        Returns:
            错题分析结果
        """
        # 提取题目信息
        question_text = question_data.get("question", "")
        standard_answer = question_data.get("answer", "")
        topic = question_data.get("topic", "未知")
        difficulty = question_data.get("difficulty", 0.5)

        # 1. 评估答案
        evaluation = self.evaluate_answer(student_answer, standard_answer)

        # 2. 提取知识点
        knowledge_points = []
        if topic in ["加法", "减法", "乘法", "除法"]:
            # 映射到标准代码
            code_map = {
                "加法": "MATH_3_1_002",
                "减法": "MATH_3_1_003",
                "乘法": "MATH_3_1_004",
                "除法": "MATH_3_1_005"
            }
            standard_code = code_map.get(topic, "")

            knowledge_points.append({
                "name": topic,
                "standard_code": standard_code,
                "confidence": 0.9,
                "matched_keyword": topic
            })
        elif topic in ["长方形周长", "正方形周长", "长方形面积", "正方形面积"]:
            code_map = {
                "长方形周长": "MATH_3_2_001",
                "正方形周长": "MATH_3_2_002",
                "长方形面积": "MATH_3_2_003",
                "正方形面积": "MATH_3_2_004"
            }
            standard_code = code_map.get(topic, "")

            knowledge_points.append({
                "name": topic,
                "standard_code": standard_code,
                "confidence": 0.9,
                "matched_keyword": topic
            })
        else:
            # 通用知识点
            knowledge_points.append({
                "name": topic,
                "standard_code": f"MATH_通用_001",
                "confidence": 0.7,
                "matched_keyword": "数学题目"
            })

        # 3. 知识图谱溯源
        primary_knowledge = None
        if knowledge_points:
            primary_knowledge = knowledge_points[0]

            # 在知识图谱中查找节点
            for node in self.knowledge_graph.get("nodes", []):
                if node["name"] == primary_knowledge["name"]:
                    primary_knowledge["node_details"] = {
                        "id": node["id"],
                        "standard_code": node["standard_code"],
                        "grade": node["grade"],
                        "difficulty": node["difficulty"],
                        "prerequisites": node["prerequisites"],
                        "related_skills": node.get("related_skills", [])
                    }
                    break

        # 4. 生成改进建议
        suggestions = []
        if not evaluation["is_correct"]:
            suggestions.append("仔细检查计算过程，避免粗心错误")

            if topic in ["加法", "减法", "乘法", "除法"]:
                suggestions.append(f"加强{topic}运算练习，掌握基本运算法则")

                if difficulty > 0.5:
                    suggestions.append("练习复杂运算，提高计算准确率")

            if topic in ["长方形周长", "正方形周长", "长方形面积", "正方形面积"]:
                suggestions.append(f"复习{topic}公式，理解公式含义")

                if difficulty > 0.6:
                    suggestions.append("加强几何应用题训练，提高问题解决能力")

            # 根据难度提供额外建议
            if difficulty < 0.3:
                suggestions.append("从基础题目开始练习，逐步提高")
            elif difficulty < 0.7:
                suggestions.append("多做中等难度题目，巩固知识点")
            else:
                suggestions.append("挑战高难度题目，锻炼综合解题能力")

        # 5. 整合分析结果
        return {
            "question_analysis": {
                "text": question_text,
                "topic": topic,
                "difficulty": difficulty,
                "standard_answer": standard_answer
            },
            "student_answer": student_answer,
            "evaluation": evaluation,
            "knowledge_points": knowledge_points,
            "primary_knowledge": primary_knowledge,
            "improvement_suggestions": suggestions,
            "recommended_actions": [
                "完成相关知识点练习",
                "复习前置知识点",
                "尝试变式题训练"
            ],
            "diagnosis_summary": "错题分析完成，已识别知识薄弱点并提供针对性改进建议"
        }

    def diagnose_mistake(self, question_data, student_answer):
        """
        诊断数学错题（API规范统一方法）

        Args:
            question_data: 题目数据字典
            student_answer: 学生答案字符串

        Returns:
            错题诊断结果字典
        """
        # 直接调用现有的analyze_mistake方法，确保接口统一
        return self.analyze_mistake(question_data, student_answer)

    def generate_variant(self, original_text, knowledge_points, count=3):
        """
        生成变式题（API规范统一方法）

        Args:
            original_text: 原题文本
            knowledge_points: 知识点列表
            count: 生成变式题数量

        Returns:
            变式题列表
        """
        # 导入数学错题诊断引擎中的VariantGenerator
        import sys
        import os

        # 添加必要的路径
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        if base_dir not in sys.path:
            sys.path.append(base_dir)

        try:
            from src.数学错题诊断引擎.variant_generation import VariantGenerator
            generator = VariantGenerator()
            return generator.generate_variants(original_text, knowledge_points, count)
        except ImportError:
            # 备用实现：返回简单变式题
            import random
            variants = []
            for i in range(count):
                variants.append({
                    "id": f"MATH_VAR_{i+1:03d}",
                    "original_text": original_text,
                    "variant_text": f"变式{i+1}: {original_text}",
                    "difficulty": 0.5,
                    "knowledge_points": knowledge_points
                })
            return variants

    def get_learning_path(self, student_level, target_topic):
        """
        获取学习路径（API规范统一方法）

        Args:
            student_level: 学生当前水平（0-1）
            target_topic: 目标知识点

        Returns:
            学习路径字典
        """
        # 基于学生水平和目标知识点生成学习路径
        import random

        if student_level < 0.3:
            difficulty = "easy"
            steps = 5
        elif student_level < 0.6:
            difficulty = "medium"
            steps = 4
        else:
            difficulty = "hard"
            steps = 3

        # 生成学习步骤
        learning_steps = []
        for i in range(steps):
            step_type = random.choice(["视频学习", "练习巩固", "测试评估", "错态分析"])
            step_duration = random.randint(10, 30)  # 分钟

            learning_steps.append({
                "step_number": i + 1,
                "type": step_type,
                "duration": step_duration,
                "description": f"第{i+1}步：{step_type}，预计{step_duration}分钟"
            })

        return {
            "target_topic": target_topic,
            "student_level": student_level,
            "recommended_difficulty": difficulty,
            "learning_steps": steps,
            "detailed_steps": learning_steps,
            "path_description": f"从基础到掌握{target_topic}的学习路径",
            "estimated_duration": f"{sum(s['duration'] for s in learning_steps)}分钟"
        }
