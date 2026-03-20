"""
多模态学情分析引擎包
整合语音、视觉、文本三模态融合分析功能
"""

from .voice_analysis import VoiceAnalyzer
from .visual_analysis import VisualAnalyzer
from .text_analysis import TextAnalyzer
from .fusion_algorithm import MultimodalFusion
from .data_generator import DemoDataGenerator
from .main import MultimodalLearningAnalyzer

# 保持向后兼容的别名
MultimodalAnalyzer = MultimodalLearningAnalyzer

__version__ = "1.0.0"
__all__ = [
    "VoiceAnalyzer",
    "VisualAnalyzer",
    "TextAnalyzer",
    "MultimodalFusion",
    "DemoDataGenerator",
    "MultimodalLearningAnalyzer",
    "MultimodalAnalyzer"
]