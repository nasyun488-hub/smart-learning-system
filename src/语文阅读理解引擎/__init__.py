"""
语文阅读理解引擎包
包含文本理解、情感分析、作文批改三大模块
"""

from .text_understanding import TextUnderstanding
from .sentiment_analysis import SentimentAnalyzer
from .essay_grading import EssayGrader

__version__ = "1.0.0"
__all__ = ["TextUnderstanding", "SentimentAnalyzer", "EssayGrader"]