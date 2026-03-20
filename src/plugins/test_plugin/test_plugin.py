"""
测试插件实现
用于验证插件框架功能
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from src.plugin_framework.base_plugin import SubjectPlugin

logger = logging.getLogger(__name__)


class TestPlugin(SubjectPlugin):
    """测试插件"""
    
    def __init__(self, subject_name: str = "数学", version: str = "1.0.0"):
        super().__init__(
            plugin_id="test_plugin_v1.0.0",
            subject_name=subject_name,
            version=version
        )
        self.knowledge_graph = {
            "三年级": {
                "nodes": [
                    {
                        "id": "MATH_003_001",
                        "type": "concept",
                        "name": "加减法",
                        "difficulty": 0.3
                    },
                    {
                        "id": "MATH_003_002",
                        "type": "concept",
                        "name": "乘法初步",
                        "difficulty": 0.5
                    }
                ]
            },
            "四年级": {
                "nodes": [
                    {
                        "id": "MATH_004_001",
                        "type": "concept",
                        "name": "小数",
                        "difficulty": 0.6
                    }
                ]
            }
        }
    
    def get_knowledge_graph(self, grade: Optional[str] = None) -> Dict:
        """获取知识图谱"""
        if grade:
            return self.knowledge_graph.get(grade, {})
        return self.knowledge_graph
    
    def generate_exercises(self, difficulty: float, count: int = 10) -> List[Dict]:
        """生成练习题"""
        exercises = []
        
        for i in range(min(count, 5)):
            exercise = {
                "question_id": f"TEST_Q_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{i}",
                "type": "multiple_choice",
                "stem": f"测试题目 {i+1}，难度 {difficulty}",
                "options": ["选项A", "选项B", "选项C", "选项D"],
                "correct_index": i % 4,
                "difficulty": difficulty,
                "explanation": "这是测试题目"
            }
            exercises.append(exercise)
        
        return exercises
    
    def evaluate_answer(self, student_answer: str, standard_answer: str) -> Dict:
        """评估学生答案"""
        # 简单实现：如果答案相同则得满分
        score = 100 if student_answer == standard_answer else 0
        
        return {
            "score": score,
            "feedback": "答对了！" if score == 100 else "再试试看",
            "suggestion": "继续保持" if score == 100 else "需要更多练习",
            "evaluation_time": datetime.now().isoformat()
        }
    
    def on_load(self) -> bool:
        """插件加载回调"""
        logger.info(f"测试插件 v{self.version} 加载成功")
        return True
    
    def on_unload(self) -> bool:
        """插件卸载回调"""
        logger.info(f"测试插件 v{self.version} 卸载成功")
        return True