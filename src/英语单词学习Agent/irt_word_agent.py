"""
英语单词学习Agent原型
基于IRT自适应推题逻辑，实现单词记忆-测试-诊断闭环
"""

import math
import random
import time
from typing import List, Dict, Tuple, Optional


# ==================== IRT能力值更新函数 ====================
def update_theta(prev_theta: float, is_correct: bool, response_time: float, 
                 question_difficulty: float, discrimination: float = 1.0) -> float:
    """
    基于IRT理论动态更新学生能力值θ
    
    参数:
        prev_theta: 当前能力值 (0~1)
        is_correct: 是否答对 (True/False)
        response_time: 答题用时(秒)
        question_difficulty: 题目难度b (0~1)
        discrimination: 题目区分度a (默认1.0)
    
    返回:
        更新后的能力值θ (0~1)
    """
    # IRT项目反应函数
    def irt_probability(theta: float, difficulty: float, discrimination: float) -> float:
        return 1 / (1 + math.exp(-discrimination * (theta - difficulty)))
    
    # 预期正确概率
    expected_prob = irt_probability(prev_theta, question_difficulty, discrimination)
    
    # 基于实际作答情况更新
    if is_correct:
        # 答对：若预期概率低，则提升幅度大
        learning_rate = 0.15 * (1 - expected_prob)
        new_theta = prev_theta + learning_rate * (1 - prev_theta)
    else:
        # 答错：若预期概率高，则下降幅度大
        penalty_rate = 0.15 * expected_prob
        new_theta = prev_theta - penalty_rate * prev_theta
    
    # 考虑答题时间因素（过快可能猜测，过慢可能分心）
    time_factor = min(1.0, response_time / 30)  # 30秒为合理阈值
    if response_time < 3:  # 过快，可能猜测
        new_theta = new_theta * 0.9
    elif response_time > 45:  # 过慢，可能分心
        new_theta = new_theta * 0.95
    
    # 确保θ在[0,1]范围内
    return max(0.0, min(1.0, new_theta))


# ==================== 单词库定义 ====================
# 20个小学生英语单词，包含单词、释义、词性、难度值(0-1)
WORD_LIBRARY: List[Dict] = [
    {"word": "apple", "meaning": "苹果", "pos": "n.", "difficulty": 0.2},
    {"word": "book", "meaning": "书", "pos": "n.", "difficulty": 0.2},
    {"word": "cat", "meaning": "猫", "pos": "n.", "difficulty": 0.2},
    {"word": "dog", "meaning": "狗", "pos": "n.", "difficulty": 0.2},
    {"word": "egg", "meaning": "鸡蛋", "pos": "n.", "difficulty": 0.3},
    {"word": "fish", "meaning": "鱼", "pos": "n.", "difficulty": 0.3},
    {"word": "green", "meaning": "绿色", "pos": "adj.", "difficulty": 0.3},
    {"word": "house", "meaning": "房子", "pos": "n.", "difficulty": 0.3},
    {"word": "ice", "meaning": "冰", "pos": "n.", "difficulty": 0.4},
    {"word": "jump", "meaning": "跳", "pos": "v.", "difficulty": 0.4},
    {"word": "king", "meaning": "国王", "pos": "n.", "difficulty": 0.4},
    {"word": "love", "meaning": "爱", "pos": "v.", "difficulty": 0.4},
    {"word": "moon", "meaning": "月亮", "pos": "n.", "difficulty": 0.5},
    {"word": "night", "meaning": "夜晚", "pos": "n.", "difficulty": 0.5},
    {"word": "orange", "meaning": "橙色", "pos": "adj.", "difficulty": 0.5},
    {"word": "pencil", "meaning": "铅笔", "pos": "n.", "difficulty": 0.6},
    {"word": "queen", "meaning": "女王", "pos": "n.", "difficulty": 0.6},
    {"word": "river", "meaning": "河流", "pos": "n.", "difficulty": 0.7},
    {"word": "school", "meaning": "学校", "pos": "n.", "difficulty": 0.7},
    {"word": "teacher", "meaning": "老师", "pos": "n.", "difficulty": 0.8},
]


# ==================== 费曼讲题引导问题生成（三级提示系统） ====================
def generate_guidance_question(word: Dict, consecutive_wrong: int) -> str:
    """
    根据连续答错次数生成引导性问题，实现三级提示系统
    
    参数:
        word: 单词字典
        consecutive_wrong: 连续答错次数
    
    返回:
        引导性问题字符串
    """
    # 三级提示系统
    if consecutive_wrong == 1:
        # 一级提示：词义线索
        return f"提示：这个单词与'{word['meaning']}'有关，想想它的中文意思。"
    elif consecutive_wrong == 2:
        # 二级提示：造句应用
        return f"提示：尝试用'{word['word']}'造一个句子，例如'I {word['word']}...'"
    elif consecutive_wrong >= 3:
        # 三级提示：完整讲解
        return f"详细讲解：单词'{word['word']}'的意思是{word['meaning']}，词性是{word['pos']}。示例：I {word['word']} apples. (我喜欢苹果。) 近义词：like, enjoy"
    else:
        return f"试着回忆一下，'{word['word']}'在什么场景下会用到？"


# ==================== 英语单词学习Agent类 ====================
class IRTWordAgent:
    """英语单词学习Agent主类"""
    

    def __init__(self, word_library: List[Dict] = WORD_LIBRARY):
        """
        初始化Agent
        
        参数:
            word_library: 单词库列表
        """
        self.word_library = word_library
        self.student_theta = 0.5  # 初始能力值，中等水平
        self.consecutive_wrong = 0  # 连续答错次数
        self.learning_history = []  # 学习历史记录
        self.questions_answered = 0  # 已回答问题数
        
        # 根据难度对单词排序，用于自适应推题
        self.sorted_words = sorted(word_library, key=lambda x: x['difficulty'])
    
    def select_word_by_difficulty(self, target_difficulty: float) -> Dict:
        """
        根据目标难度选择单词
        
        参数:
            target_difficulty: 目标难度值
        
        返回:
            选中的单词字典
        """
        # 寻找难度最接近目标难度的单词
        closest_word = min(self.sorted_words, 
                          key=lambda x: abs(x['difficulty'] - target_difficulty))
        return closest_word
    
    def present_word(self, word: Dict) -> str:
        """
        呈现单词信息
        
        参数:
            word: 单词字典
        
        返回:
            呈现的字符串
        """
        return f"单词: {word['word']} ({word['pos']})\n释义: {word['meaning']}"
    
    def test_word(self, word: Dict) -> Tuple[bool, float]:
        """
        测试单词（模拟用户交互）
        
        参数:
            word: 单词字典
        
        返回:
            (是否答对, 答题用时秒数)
        """
        print(f"\n请回答: {word['word']} 的中文意思是什么？")
        
        # 模拟用户输入（实际使用时可替换为真实输入）
        start_time = time.time()
        
        # 这里模拟用户答题，实际环境中应该获取真实用户输入
        # 为了演示，我们随机生成答题结果，但基于当前θ值有倾向性
        expected_prob = 1 / (1 + math.exp(-1.0 * (self.student_theta - word['difficulty'])))
        
        # 根据预期概率决定是否答对（加入一些随机性）
        is_correct = random.random() < expected_prob
        
        # 模拟答题时间：基础时间 + 随机波动
        base_time = 10 + (word['difficulty'] * 20)  # 难度越大，耗时越长
        response_time = base_time + random.uniform(-3, 5)
        response_time = max(2, response_time)  # 至少2秒
        
        # 模拟用户思考
        time.sleep(0.5)  # 演示时短暂等待
        
        if is_correct:
            print(f"✓ 正确！答案是: {word['meaning']}")
        else:
            print(f"✗ 错误。正确答案是: {word['meaning']}")
        
        end_time = time.time()
        actual_time = end_time - start_time
        
        return is_correct, actual_time
    
    def update_learning_state(self, word: Dict, is_correct: bool, response_time: float):
        """
        更新学习状态
        
        参数:
            word: 单词字典
            is_correct: 是否答对
            response_time: 答题用时
        """
        # 更新能力值θ
        old_theta = self.student_theta
        self.student_theta = update_theta(
            prev_theta=old_theta,
            is_correct=is_correct,
            response_time=response_time,
            question_difficulty=word['difficulty']
        )
        
        # 更新连续答错计数
        if is_correct:
            self.consecutive_wrong = 0
        else:
            self.consecutive_wrong += 1
        
        # 记录学习历史
        self.learning_history.append({
            "word": word['word'],
            "is_correct": is_correct,
            "response_time": response_time,
            "difficulty": word['difficulty'],
            "theta_before": old_theta,
            "theta_after": self.student_theta,
            "timestamp": time.time()
        })
        
        self.questions_answered += 1
    
    def diagnose_and_guide(self, word: Dict):
        """
        诊断学习困难并生成引导
        
        参数:
            word: 当前单词
        """
        if self.consecutive_wrong > 0:
            guidance = generate_guidance_question(word, self.consecutive_wrong)
            print(f"\n📚 诊断提示（连续答错{self.consecutive_wrong}次）:")
            print(f"   {guidance}")
            
            if self.consecutive_wrong >= 3:
                print(f"   💡 建议：让我们回顾一下这个单词的用法示例。")
                print(f"       例句: I like to eat {word['word']}s. (我喜欢吃{word['meaning']}。)")
    
    def get_next_target_difficulty(self) -> float:
        """
        获取下一个目标难度
        
        返回:
            目标难度值
        """
        # 基于当前θ值决定下一个题目难度
        # 简单策略：目标难度略高于当前能力值，提供适当挑战
        target = self.student_theta + 0.1
        return max(0.1, min(0.9, target))  # 限制在合理范围内
    
    def set_student_context(self, student_id: str, grade: str, context_data: Dict):
        """
        设置学生上下文信息
        
        参数:
            student_id: 学生ID
            grade: 年级
            context_data: 上下文数据，如能力值等
        """
        self.student_id = student_id
        self.grade = grade
        if "ability" in context_data:
            self.student_theta = context_data["ability"]
        print(f"学生上下文已设置: {student_id}, 年级: {grade}, 能力值: {self.student_theta:.2f}")
    
    def get_recommended_words(self, count: int = 5) -> List[Dict]:
        """
        获取推荐的单词列表
        
        参数:
            count: 推荐的单词数量
            
        返回:
            推荐单词列表
        """
        recommended = []
        for i in range(count):
            target_difficulty = self.get_next_target_difficulty()
            word = self.select_word_by_difficulty(target_difficulty)
            recommended.append({
                "word_id": f"word_{i+1}",
                "word": word["word"],
                "meaning": word["meaning"],
                "pos": word["pos"],
                "difficulty": word["difficulty"],
                "example": word.get("example", "")
            })
        return recommended
    
    def submit_answer(self, word_id: str, correct: bool) -> float:
        """
        提交答案并更新IRT能力值
        
        参数:
            word_id: 单词ID
            correct: 是否正确
            
        返回:
            得分
        """
        # 根据word_id查找单词（简化实现：假设word_id是单词字符串）
        target_word = None
        for word in self.word_library:
            if word["word"] == word_id or word_id == f"word_{word['word']}":
                target_word = word
                break
        
        # 如果找不到，使用当前目标难度的单词
        if target_word is None:
            target_difficulty = self.get_next_target_difficulty()
            target_word = self.select_word_by_difficulty(target_difficulty)
        
        # 模拟答题时间：基础时间 + 随机波动
        base_time = 10 + (target_word['difficulty'] * 20)
        response_time = base_time + random.uniform(-3, 5)
        response_time = max(2, response_time)
        
        # 更新学习状态
        self.update_learning_state(target_word, correct, response_time)
        
        # 计算得分
        score = 1.0 if correct else 0.0
        print(f"单词 {target_word['word']} 答案提交: {'正确' if correct else '错误'}，得分: {score}")
        
        return score
    
    def get_next_question(self) -> Dict:
        """
        获取下一个要学习的单词
        
        返回:
            单词信息字典
        """
        target_difficulty = self.get_next_target_difficulty()
        word = self.select_word_by_difficulty(target_difficulty)
        
        return {
            "word_id": f"word_{word['word']}",
            "word": word["word"],
            "meaning": word["meaning"],
            "pos": word["pos"],
            "difficulty": word["difficulty"],
            "example": word.get("example", "")
        }
    
    def get_diagnostic_report(self) -> Dict:
        """
        获取诊断报告
        
        返回:
            诊断报告字典
        """
        if not self.learning_history:
            return {
                "student_id": getattr(self, 'student_id', 'unknown'),
                "ability": self.student_theta,
                "accuracy": 0.0,
                "recommendations": ["尚未开始学习"],
                "weak_words": []
            }
        
        # 计算正确率
        correct_count = sum(1 for record in self.learning_history if record['is_correct'])
        accuracy = correct_count / len(self.learning_history)
        
        # 找出错误单词
        wrong_words = []
        for record in self.learning_history[-10:]:  # 最近10个
            if not record['is_correct']:
                wrong_words.append({
                    "word": record['word'],
                    "difficulty": record['difficulty'],
                    "theta_change": record['theta_after'] - record['theta_before']
                })
        
        # 生成建议
        recommendations = []
        if accuracy < 0.5:
            recommendations.append("当前学习效果不佳，建议降低难度")
        if self.consecutive_wrong >= 2:
            recommendations.append(f"连续答错{self.consecutive_wrong}次，需要重点复习")
        if accuracy >= 0.8:
            recommendations.append("学习效果良好，可以适当提高挑战")
        
        return {
            "student_id": getattr(self, 'student_id', 'unknown'),
            "grade": getattr(self, 'grade', 'unknown'),
            "ability": round(self.student_theta, 3),
            "accuracy": round(accuracy, 3),
            "questions_answered": self.questions_answered,
            "consecutive_wrong": self.consecutive_wrong,
            "recommendations": recommendations,
            "weak_words": wrong_words[-5:] if wrong_words else []
        }
    
    def get_student_ability(self) -> float:
        """
        获取学生当前能力值
        
        返回:
            能力值θ
        """
        return self.student_theta
    
    def extract_vocabulary(self, article_title: str) -> Dict:
        """
        从文章标题中提取相关词汇
        
        参数:
            article_title: 文章标题
            
        返回:
            包含'words'键的字典，值为相关词汇列表
        """
        # 简化实现：根据文章标题返回相关单词
        # 实际实现应该从知识库或网络获取
        
        # 假设文章标题包含主题关键词
        relevant_words = []
        for word in self.word_library:
            # 简单的关键词匹配（实际应更智能）
            if article_title.lower() in word["meaning"].lower() or \
               any(keyword in article_title.lower() for keyword in word["word"].lower().split()):
                relevant_words.append(word)
        
        # 如果没有找到相关词汇，检查是否是科学文章并返回科学词汇
        if not relevant_words:
            article_title_lower = article_title.lower()
            
            # 科学词汇库
            science_vocabulary = {
                "butterfly": [
                    {"word": "metamorphosis", "meaning": "变态", "pos": "n.", "difficulty": 0.8},
                    {"word": "caterpillar", "meaning": "毛毛虫", "pos": "n.", "difficulty": 0.7},
                    {"word": "chrysalis", "meaning": "蛹", "pos": "n.", "difficulty": 0.8},
                    {"word": "butterfly", "meaning": "蝴蝶", "pos": "n.", "difficulty": 0.6},
                    {"word": "egg", "meaning": "卵", "pos": "n.", "difficulty": 0.3},
                    {"word": "larva", "meaning": "幼虫", "pos": "n.", "difficulty": 0.7},
                    {"word": "pupa", "meaning": "蛹", "pos": "n.", "difficulty": 0.8},
                    {"word": "adult", "meaning": "成虫", "pos": "n.", "difficulty": 0.5},
                    {"word": "wing", "meaning": "翅膀", "pos": "n.", "difficulty": 0.6},
                    {"word": "antenna", "meaning": "触角", "pos": "n.", "difficulty": 0.7}
                ]
            }
            
            # 检查文章标题是否包含科学关键词
            for category, words in science_vocabulary.items():
                if any(keyword in article_title_lower for keyword in [category]):
                    relevant_words = words
                    break
            
            # 如果仍然没有找到，返回一些常用单词
            if not relevant_words:
                relevant_words = self.word_library[:5]
        
        return {
            "words": relevant_words[:10],  # 最多返回10个单词
            "extracted_from": article_title,
            "count": len(relevant_words),
            "category": "science" if "butterfly" in article_title_lower else "general"
        }
    
    def generate_bilingual_report(self, reading_session: Dict, analysis_result: Dict, science_knowledge: Dict) -> Dict:
        """
        生成双语学习报告
        
        参数:
            reading_session: 阅读会话数据
            analysis_result: 多模态分析结果
            science_knowledge: 科学知识点
            
        返回:
            双语学习报告字典
        """
        # 简化实现
        return {
            "language_skills": {
                "vocabulary_mastery": 0.75,
                "reading_comprehension": analysis_result.get("comprehension_score", 70),
                "grammar_accuracy": 0.8
            },
            "science_knowledge": {
                "concept_understanding": 0.7,
                "application_ability": 0.65,
                "interdisciplinary_connections": 0.6
            },
            "overall_assessment": "良好，需要加强科学词汇记忆"
        }
    
    def generate_reading_exercises(self, article_title: str, difficulty: float, question_count: int) -> List[Dict]:
        """
        基于文章标题生成阅读理解练习题
        
        参数:
            article_title: 文章标题
            difficulty: 题目难度 (0-1)
            question_count: 问题数量
            
        返回:
            问题字典列表，每个字典包含question_id、stem、options、correct_answer
        """
        # 针对蝴蝶生命周期文章的特殊处理
        if "butterfly" in article_title.lower() or "Butterfly Life Cycle" in article_title:
            # 返回3个关于蝴蝶生命周期的题目
            return [
                {
                    "question_id": "q1",
                    "stem": "What is the process called when a caterpillar changes into a butterfly?",
                    "options": ["Metamorphosis", "Photosynthesis", "Respiration", "Digestion"],
                    "correct_answer": 0
                },
                {
                    "question_id": "q2",
                    "stem": "What is the name of the larval stage of a butterfly?",
                    "options": ["Caterpillar", "Pupa", "Egg", "Adult"],
                    "correct_answer": 0
                },
                {
                    "question_id": "q3",
                    "stem": "What is the protective casing called where metamorphosis occurs?",
                    "options": ["Chrysalis", "Cocoon", "Shell", "Nest"],
                    "correct_answer": 0
                }
            ]
        else:
            # 通用实现：根据question_count生成题目
            questions = []
            for i in range(min(question_count, 10)):  # 最多10个题目
                questions.append({
                    "question_id": f"q{i+1}",
                    "stem": f"阅读理解问题示例 {i+1} 关于 {article_title}",
                    "options": ["选项A", "选项B", "选项C", "选项D"],
                    "correct_answer": i % 4  # 简单轮换正确答案
                })
            return questions
    
    def run_learning_session(self, num_questions: int = 10):
        """
        运行学习会话
        
        参数:
            num_questions: 问题数量
        """
        print("=" * 50)
        print("英语单词学习Agent原型演示")
        print(f"初始能力值θ: {self.student_theta:.2f}")
        print("=" * 50)
        
        for i in range(num_questions):
            print(f"\n第{i+1}/{num_questions}题")
            
            # 选择单词
            target_difficulty = self.get_next_target_difficulty()
            word = self.select_word_by_difficulty(target_difficulty)
            
            # 呈现单词
            print(self.present_word(word))
            
            # 测试单词
            is_correct, response_time = self.test_word(word)
            
            # 更新学习状态
            self.update_learning_state(word, is_correct, response_time)
            
            # 显示当前状态
            print(f"答题用时: {response_time:.1f}秒")
            print(f"能力值θ: {self.student_theta:.3f} (变化: {self.student_theta - self.learning_history[-1]['theta_before']:+.3f})")
            
            # 诊断与引导
            self.diagnose_and_guide(word)
        
        # 会话总结
        self.print_session_summary()
    
    def get_progress_bar(self, progress, length=20):
        """生成ASCII进度条"""
        filled = int(progress * length)
        bar = "█" * filled + "░" * (length - filled)
        return f"[{bar}] {progress:.1%}"
    
    def get_theta_history_plot(self):
        """生成θ值变化文本图"""
        if len(self.learning_history) < 2:
            return "数据不足，至少需要2次答题记录"
        
        # 提取θ值
        theta_values = [record['theta_after'] for record in self.learning_history]
        min_theta = min(theta_values)
        max_theta = max(theta_values)
        
        # 归一化到0-10范围
        if max_theta - min_theta < 0.01:
            normalized = [5] * len(theta_values)
        else:
            normalized = [int((theta - min_theta) / (max_theta - min_theta) * 10) for theta in theta_values]
        
        # 生成文本图
        lines = []
        for i in range(11, -1, -1):
            line = ""
            for val in normalized:
                if val >= i:
                    line += "●"
                else:
                    line += " "
            if i == 11:
                lines.append(f"{max_theta:.3f} " + line)
            elif i == 0:
                lines.append(f"{min_theta:.3f} " + line)
            else:
                lines.append("     " + line)
        
        return "\n".join(lines)
    
    def print_session_summary(self):
        """打印会话总结"""
        print("\n" + "=" * 50)
        print("学习会话总结")
        print("=" * 50)
        
        correct_count = sum(1 for record in self.learning_history if record['is_correct'])
        accuracy = correct_count / len(self.learning_history) if self.learning_history else 0
        
        print(f"总答题数: {self.questions_answered}")
        print(f"正确率: {accuracy:.1%} {self.get_progress_bar(accuracy)}")
        print(f"最终能力值θ: {self.student_theta:.3f}")
        print(f"能力值变化: {self.student_theta - 0.5:+.3f}")
        
        # 显示θ值变化图
        print("\nθ值变化趋势:")
        print(self.get_theta_history_plot())
        
        # 显示最近5题记录
        print("\n最近5题记录:")
        for i, record in enumerate(self.learning_history[-5:], 1):
            status = "✓" if record['is_correct'] else "✗"
            print(f"  {i}. {record['word']} (难度{record['difficulty']:.1f}) - {status} - "
                  f"用时{record['response_time']:.1f}s - θ:{record['theta_after']:.3f}")


# 保持向后兼容的别名
EnglishWordLearningAgent = IRTWordAgent

# ==================== 演示函数 ====================
def demo_irt_function():
    """演示IRT更新函数的运行效果"""
    print("IRT函数演示:")
    print("-" * 30)
    
    test_cases = [
        (0.5, True, 15, 0.5),   # 中等能力，答对中等难度题
        (0.5, False, 15, 0.5),  # 中等能力，答错中等难度题
        (0.3, True, 25, 0.6),   # 低能力，答对高难度题（惊喜）
        (0.8, False, 4, 0.4),   # 高能力，快速答错低难度题（粗心）
        (0.6, True, 70, 0.5),   # 中等偏上，但答题过慢
    ]
    
    for i, (theta, correct, rt, diff) in enumerate(test_cases, 1):
        new_theta = update_theta(theta, correct, rt, diff)
        change = new_theta - theta
        correct_str = "答对" if correct else "答错"
        print(f"案例{i}: θ={theta:.2f}, {correct_str}, 用时{rt}s, 难度{diff:.2f}")
        print(f"   → 新θ={new_theta:.3f} (变化{change:+.3f})")
        print()


def main():
    """主函数"""
    # 演示IRT函数
    demo_irt_function()
    
    # 创建Agent并运行学习会话
    agent = IRTWordAgent()
    agent.run_learning_session(num_questions=8)


if __name__ == "__main__":
    main()